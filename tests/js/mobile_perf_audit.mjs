// iPhone-class mobile web performance audit for Rogersville Skate World.
// Boots the live game in headless Chromium at 390x844 / DPR 2, then reports
// boot payload, time-to-playable, WebGL renderer stats, and 180-frame hitch
// distributions at spawn and during chunk traversal.
//
// Run: node tests/js/mobile_perf_audit.mjs
// Optional: RSW_AUDIT_OUT=path.json  RSW_AUDIT_LABEL=before|after
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync, writeFileSync, mkdirSync } from 'node:fs';
import { extname, join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createConnection } from 'node:net';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const VIEWPORT = { width: 390, height: 844, deviceScaleFactor: 2, mobile: true };
const SAMPLE_FRAMES = 180;
const BOOT_TIMEOUT_MS = 120000;
const IPHONE_UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.6099.119 Mobile/15E148 Safari/604.1';
const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  '/usr/bin/google-chrome-stable',
  '/opt/google/chrome/google-chrome',
  '/usr/bin/google-chrome',
].filter(Boolean);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.glb': 'model/gltf-binary',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.wasm': 'application/wasm',
  '.bin': 'application/octet-stream',
  '.webmanifest': 'application/manifest+json',
};

function percentile(sorted, p) {
  if (!sorted.length) return null;
  const i = Math.min(sorted.length - 1, Math.max(0, Math.ceil((p / 100) * sorted.length) - 1));
  return sorted[i];
}

function summarizeFrames(samples) {
  const sorted = samples.slice().sort((a, b) => a - b);
  const sum = samples.reduce((n, v) => n + v, 0);
  return {
    n: samples.length,
    p50: percentile(sorted, 50),
    p95: percentile(sorted, 95),
    max: sorted.length ? sorted[sorted.length - 1] : null,
    mean: samples.length ? sum / samples.length : null,
    over33: samples.filter(v => v > 33.34).length,
    over50: samples.filter(v => v > 50).length,
    over100: samples.filter(v => v > 100).length,
  };
}

function glbInfo(id) {
  const p = join(ROOT, 'models', id, id + '.glb');
  if (!existsSync(p)) return { id, bytes: 0, texPx: 0, missing: true };
  const d = readFileSync(p);
  const ln = d.readUInt32LE(12);
  const j = JSON.parse(d.subarray(20, 20 + ln).toString());
  let texPx = 0;
  const binOff = 20 + ln + 8;
  for (const im of j.images || []) {
    const bv = j.bufferViews[im.bufferView];
    const off = binOff + (bv.byteOffset || 0);
    if (d[off] === 0x89) texPx += d.readUInt32BE(off + 16) * d.readUInt32BE(off + 20);
  }
  return { id, bytes: d.length, texPx, missing: false };
}

function bootGateCensus() {
  const layout = JSON.parse(readFileSync(join(ROOT, 'data/game/layout_corridor.json'), 'utf8'));
  const overrides = JSON.parse(readFileSync(join(ROOT, 'data/game/building_overrides.json'), 'utf8'));
  const placement = JSON.parse(readFileSync(join(ROOT, 'data/game/placement.json'), 'utf8'));
  const spawn = [26, -630];
  const near = (anchor, r) => Array.isArray(anchor)
    && Math.hypot(anchor[0] - spawn[0], anchor[1] - spawn[1]) <= r;
  const ids = [
    'base-house',
    ...['crate', 'fridge', 'toolbox', 'duffel', 'fuelcan'].map(x => 'loot-' + x),
    ...['campfire', 'bedroll', 'stash', 'fence', 'gate', 'door', 'workbench',
      'water-collector', 'garden-plot', 'beacon', 'board-rack', 'barricade']
      .map(x => 'base-' + x),
    'prop-town-sign', 'prop-quarantine-barricade', 'prop-burned-car',
    'prop-bridge-out-board',
    ...layout.placements.filter(p => near(p.anchor, 600)).map(p => p.modelId),
    ...(overrides.buildings || []).filter(b => near(b.anchor, 700)).map(b => b.id),
    ...(placement.parked_cars || []).filter(c => near(c.anchor, 600)).map(c => c.model_id),
    'rider-a-slate', 'skateboard', 'sedan',
  ];
  const uniq = [...new Set(ids.filter(Boolean))];
  let bytes = 0, texPx = 0;
  const missing = [];
  for (const id of uniq) {
    const info = glbInfo(id);
    if (info.missing) missing.push(id);
    bytes += info.bytes;
    texPx += info.texPx;
  }
  const heroes = ['rider-a-slate', 'skateboard', 'sedan'].map(glbInfo);
  const heroBytes = heroes.reduce((n, h) => n + h.bytes, 0);
  const heroTex = heroes.reduce((n, h) => n + h.texPx, 0);
  return {
    models: uniq.length,
    mb: bytes / 1048576,
    mp: texPx / 1e6,
    missing,
    heroes: {
      models: heroes.length,
      mb: heroBytes / 1048576,
      mp: heroTex / 1e6,
      files: heroes,
    },
    pass: uniq.length <= 34 && (bytes / 1048576) <= 10 && (texPx / 1e6) <= 18 && missing.length === 0,
    headroom: {
      models: 34 - uniq.length,
      mb: 10 - bytes / 1048576,
      mp: 18 - texPx / 1e6,
    },
  };
}

function findChrome() {
  for (const p of CHROME_CANDIDATES) {
    if (p && existsSync(p) && !p.includes('/usr/local/bin/google-chrome')) return p;
  }
  throw new Error('No Chrome binary found');
}

function waitPort(port, timeoutMs = 15000) {
  const start = Date.now();
  return new Promise((resolveWait, reject) => {
    const tryOnce = () => {
      const sock = createConnection({ port, host: '127.0.0.1' }, () => {
        sock.end();
        resolveWait();
      });
      sock.on('error', () => {
        sock.destroy();
        if (Date.now() - start > timeoutMs) reject(new Error('Chrome CDP port did not open'));
        else setTimeout(tryOnce, 50);
      });
    };
    tryOnce();
  });
}

class Cdp {
  constructor(ws) {
    this.ws = ws;
    this.next = 1;
    this.pending = new Map();
    this.events = [];
    ws.addEventListener('message', ev => {
      const msg = JSON.parse(typeof ev.data === 'string' ? ev.data : ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
        else resolve(msg.result);
      } else if (msg.method) {
        this.events.push(msg);
      }
    });
  }
  send(method, params = {}, sessionId) {
    const id = this.next++;
    const payload = { id, method, params };
    if (sessionId) payload.sessionId = sessionId;
    this.ws.send(JSON.stringify(payload));
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      setTimeout(() => {
        if (this.pending.has(id)) {
          this.pending.delete(id);
          reject(new Error('CDP timeout: ' + method));
        }
      }, 600000);
    });
  }
}

async function launchChrome(chromePath, userDataDir) {
  const port = 9333 + Math.floor(Math.random() * 200);
  const args = [
    '--headless=new',
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--disable-gpu-sandbox',
    '--enable-unsafe-swiftshader',
    '--use-gl=angle',
    '--use-angle=swiftshader-webgl',
    '--ignore-gpu-blocklist',
    '--autoplay-policy=no-user-gesture-required',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${userDataDir}`,
    `--window-size=${VIEWPORT.width},${VIEWPORT.height}`,
    '--no-first-run',
    '--no-default-browser-check',
    'about:blank',
  ];
  const child = spawn(chromePath, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = '';
  child.stderr.on('data', d => { stderr += d.toString(); });
  child.on('exit', code => {
    if (code && code !== 0) stderr += `\nchrome exited ${code}`;
  });
  await waitPort(port);
  const version = await fetch(`http://127.0.0.1:${port}/json/version`).then(r => r.json());
  const ws = new WebSocket(version.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve);
    ws.addEventListener('error', reject);
  });
  return { child, cdp: new Cdp(ws), port, stderr: () => stderr, ws };
}

function startStaticServer() {
  const server = createServer((req, res) => {
    try {
      const url = new URL(req.url, 'http://127.0.0.1');
      let rel = decodeURIComponent(url.pathname);
      if (rel === '/') rel = '/index.html';
      const file = resolve(ROOT, '.' + rel);
      if (!file.startsWith(ROOT) || !existsSync(file) || !statSync(file).isFile()) {
        res.writeHead(404);
        res.end('not found');
        return;
      }
      const type = MIME[extname(file)] || 'application/octet-stream';
      res.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' });
      res.end(readFileSync(file));
    } catch (err) {
      res.writeHead(500);
      res.end(String(err && err.message || err));
    }
  });
  return new Promise(resolveServer => {
    server.listen(0, '127.0.0.1', () => {
      resolveServer({ server, port: server.address().port });
    });
  });
}

async function evaluate(cdp, sessionId, expression, timeoutMs = 30000) {
  const result = await Promise.race([
    cdp.send('Runtime.evaluate', {
      expression,
      awaitPromise: true,
      returnByValue: true,
      timeout: timeoutMs,
    }, sessionId),
    new Promise((_, reject) => setTimeout(() => reject(new Error('evaluate timeout')), timeoutMs + 1000)),
  ]);
  if (result.exceptionDetails) {
    const text = result.exceptionDetails.text || 'evaluate failed';
    const desc = result.exceptionDetails.exception && result.exceptionDetails.exception.description;
    throw new Error(desc || text);
  }
  return result.result ? result.result.value : undefined;
}

async function waitFor(cdp, sessionId, expression, timeoutMs, label) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const v = await evaluate(cdp, sessionId, expression, 5000);
      if (v) return v;
    } catch (e) { /* boot still racing */ }
    await new Promise(r => setTimeout(r, 200));
  }
  throw new Error('timeout waiting for ' + label);
}

const SNAPSHOT_JS = `(() => {
  const rsw = window.__rsw || {};
  const renderer = rsw.renderer;
  const info = renderer && renderer.info ? renderer.info : null;
  const mem = info && info.memory ? info.memory : {};
  const render = info && info.render ? info.render : {};
  return {
    mode: rsw.state && rsw.state.mode,
    player: rsw.player ? { x: rsw.player.x, y: rsw.player.y, v: rsw.player.v } : null,
    pixelRatio: renderer ? renderer.getPixelRatio() : null,
    coarse: window.matchMedia('(pointer: coarse)').matches,
    dpr: window.devicePixelRatio,
    inner: [window.innerWidth, window.innerHeight],
    phoneSkippedMap: !!rsw.blenderMapSkippedPhone,
    blenderMap: !!rsw.blenderMap,
    loadState: window.__rswLoadScreen && window.__rswLoadScreen.state,
    loadProgress: window.__rswLoadScreen && window.__rswLoadScreen.progress && window.__rswLoadScreen.progress(),
    chunkStats: rsw.chunkStats || (rsw.chunkStream && rsw.chunkStream.debug && rsw.chunkStream.debug()) || null,
    staticBatch: rsw.staticBatch || null,
    instancing: rsw.instancing || null,
    lastFrameError: rsw.lastFrameError || null,
    worldCalls: rsw.worldCalls ?? null,
    worldTris: rsw.worldTris ?? null,
    renderer: {
      calls: render.calls ?? null,
      triangles: render.triangles ?? null,
      geometries: mem.geometries ?? null,
      textures: mem.textures ?? null,
      programs: info && info.programs ? info.programs.length : null,
    },
    boot: window.__rswBoot && window.__rswBoot.dump ? window.__rswBoot.dump() : null,
    heap: performance.memory ? {
      used: performance.memory.usedJSHeapSize,
      total: performance.memory.totalJSHeapSize,
    } : null,
  };
})()`;

const FORCE_RENDER_JS = `(() => {
  const rsw = window.__rsw;
  if (!rsw || !rsw.renderer || !rsw.scene || !rsw.camera) return null;
  const renderer = rsw.renderer;
  renderer.info.reset();
  renderer.info.autoReset = false;
  renderer.render(rsw.scene, rsw.camera);
  const mem = renderer.info.memory;
  const render = renderer.info.render;
  const out = {
    calls: render.calls,
    triangles: render.triangles,
    geometries: mem.geometries,
    textures: mem.textures,
    programs: (renderer.info.programs || []).length,
  };
  renderer.info.autoReset = true;
  return out;
})()`;

const FRAME_SAMPLER_JS = (n) => `new Promise(resolve => {
  const samples = [];
  let last = performance.now();
  function tick(now) {
    samples.push(now - last);
    last = now;
    if (samples.length >= ${n}) resolve(samples);
    else requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})`;

async function collectPayload(cdp, sessionId) {
  const entries = await evaluate(cdp, sessionId, `performance.getEntriesByType('resource').map(e => ({
    name: e.name, type: e.initiatorType, transfer: e.transferSize || 0,
    encoded: e.encodedBodySize || 0, decoded: e.decodedBodySize || 0, duration: e.duration
  }))`);
  const nav = await evaluate(cdp, sessionId, `(() => {
    const n = performance.getEntriesByType('navigation')[0];
    return n ? { transfer: n.transferSize || 0, encoded: n.encodedBodySize || 0, decoded: n.decodedBodySize || 0, duration: n.duration } : null;
  })()`);
  const resources = entries || [];
  const encoded = resources.reduce((n, e) => n + (e.encoded || 0), 0) + (nav ? nav.encoded : 0);
  const decoded = resources.reduce((n, e) => n + (e.decoded || 0), 0) + (nav ? nav.decoded : 0);
  const transfer = resources.reduce((n, e) => n + (e.transfer || 0), 0) + (nav ? nav.transfer : 0);
  const glb = resources.filter(e => String(e.name || '').includes('.glb'));
  return {
    resourceCount: resources.length,
    transferBytes: transfer,
    encodedBytes: encoded,
    decodedBytes: decoded,
    glbCount: glb.length,
    glbEncodedBytes: glb.reduce((n, e) => n + (e.encoded || 0), 0),
    navigation: nav,
  };
}

async function sampleFrames(cdp, sessionId, n) {
  const samples = await evaluate(cdp, sessionId, FRAME_SAMPLER_JS(n), Math.max(180000, n * 2000));
  return { samples, stats: summarizeFrames(samples || []) };
}

async function main() {
  const label = process.env.RSW_AUDIT_LABEL || 'run';
  const outPath = process.env.RSW_AUDIT_OUT || join(ROOT, 'audit_renders', `mobile_perf_${label}.json`);
  const gate = bootGateCensus();
  const chromePath = findChrome();
  const { server, port } = await startStaticServer();
  const userDataDir = join('/tmp', `rsw-mobile-audit-${process.pid}`);
  mkdirSync(userDataDir, { recursive: true });
  const launched = await launchChrome(chromePath, userDataDir);
  const { cdp, child, ws } = launched;
  const report = {
    label,
    method: {
      browser: chromePath,
      viewport: VIEWPORT,
      sampleFrames: SAMPLE_FRAMES,
      order: [
        'boot-to-load-ready',
        'payload-at-ready',
        'dismiss-and-begin-survival',
        'spawn-renderer-stats',
        'spawn-180-frames-stationary',
        'movement-180-frames-gas',
        'chunk-traversal-teleports',
        'traversal-180-frames',
        'traversal-renderer-stats',
      ],
      renderer: 'headless Chromium + ANGLE SwiftShader (software WebGL; not a physical iPhone GPU)',
      frameClock: 'in-page requestAnimationFrame deltas',
    },
    bootGate: gate,
    startedAt: new Date().toISOString(),
  };

  try {
    const targets = await cdp.send('Target.getTargets');
    let page = (targets.targetInfos || []).find(t => t.type === 'page');
    if (!page) {
      const created = await cdp.send('Target.createTarget', { url: 'about:blank' });
      page = { targetId: created.targetId };
    }
    const attached = await cdp.send('Target.attachToTarget', { targetId: page.targetId, flatten: true });
    const sessionId = attached.sessionId;
    await cdp.send('Page.enable', {}, sessionId);
    await cdp.send('Runtime.enable', {}, sessionId);
    await cdp.send('Network.enable', {}, sessionId);
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: VIEWPORT.width,
      height: VIEWPORT.height,
      deviceScaleFactor: VIEWPORT.deviceScaleFactor,
      mobile: true,
      screenWidth: VIEWPORT.width,
      screenHeight: VIEWPORT.height,
    }, sessionId);
    await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: true }, sessionId);
    await cdp.send('Emulation.setUserAgentOverride', { userAgent: IPHONE_UA }, sessionId);
    await cdp.send('Emulation.setEmitTouchEventsForMouse', { enabled: true }, sessionId);

    const url = `http://127.0.0.1:${port}/index.html?audit=${Date.now()}`;
    const t0 = Date.now();
    await cdp.send('Page.navigate', { url }, sessionId);

    await waitFor(cdp, sessionId,
      `window.__rswLoadScreen && (window.__rswLoadScreen.state === 'ready' || window.__rswLoadScreen.state === 'failed')`,
      BOOT_TIMEOUT_MS, 'load screen ready');
    const readyMs = Date.now() - t0;
    const readySnap = await evaluate(cdp, sessionId, SNAPSHOT_JS);
    if (readySnap.loadState === 'failed') throw new Error('load screen failed');
    report.boot = {
      readyMs,
      snapshot: readySnap,
      payload: await collectPayload(cdp, sessionId),
    };

    await evaluate(cdp, sessionId, `(() => {
      const ls = document.getElementById('load-screen');
      if (ls) ls.click();
      const btn = document.getElementById('survive-btn');
      if (btn) btn.click();
      return true;
    })()`);
    await waitFor(cdp, sessionId, `window.__rsw && window.__rsw.state && window.__rsw.state.mode === 'play'`, 20000, 'play mode');
    const playableMs = Date.now() - t0;
    report.boot.playableMs = playableMs;

    await evaluate(cdp, sessionId, `new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))`);
    report.spawn = {
      snapshot: await evaluate(cdp, sessionId, SNAPSHOT_JS),
      renderer: await evaluate(cdp, sessionId, FORCE_RENDER_JS),
    };
    report.spawn.frames = (await sampleFrames(cdp, sessionId, SAMPLE_FRAMES)).stats;

    await evaluate(cdp, sessionId, `window.__rsw.input && (window.__rsw.input.gas = true)`);
    // input may not be on __rsw; drive via keyboard as well.
    await evaluate(cdp, sessionId, `window.__rsw && window.__rsw.input && (window.__rsw.input.gas = true)`);
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'w', code: 'KeyW', windowsVirtualKeyCode: 87, text: 'w' }, sessionId);
    report.movement = {
      frames: (await sampleFrames(cdp, sessionId, SAMPLE_FRAMES)).stats,
      snapshot: await evaluate(cdp, sessionId, SNAPSHOT_JS),
    };
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'w', code: 'KeyW', windowsVirtualKeyCode: 87 }, sessionId);

    const hops = [
      [26, -630],
      [26, -540],
      [80, -400],
      [154, -683],
      [400, -900],
      [1200, -1600],
    ];
    const hopStats = [];
    for (const [x, y] of hops) {
      await evaluate(cdp, sessionId, `window.__rsw.atmosphere.teleport(${x}, ${y})`);
      await evaluate(cdp, sessionId, `new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r))))`);
      hopStats.push({
        x, y,
        snapshot: await evaluate(cdp, sessionId, SNAPSHOT_JS),
        renderer: await evaluate(cdp, sessionId, FORCE_RENDER_JS),
      });
    }
    report.traversal = {
      hops: hopStats,
      frames: (await sampleFrames(cdp, sessionId, SAMPLE_FRAMES)).stats,
      renderer: await evaluate(cdp, sessionId, FORCE_RENDER_JS),
      snapshot: await evaluate(cdp, sessionId, SNAPSHOT_JS),
    };

    report.ok = gate.pass
      && report.spawn.frames.n === SAMPLE_FRAMES
      && report.movement.frames.n === SAMPLE_FRAMES
      && report.traversal.frames.n === SAMPLE_FRAMES
      && !report.spawn.snapshot.lastFrameError;
    report.finishedAt = new Date().toISOString();
  } catch (err) {
    report.ok = false;
    report.error = String(err && err.stack || err);
  } finally {
    try { ws.close(); } catch (e) {}
    try { child.kill('SIGKILL'); } catch (e) {}
    server.close();
  }

  mkdirSync(dirname(outPath), { recursive: true });
  writeFileSync(outPath, JSON.stringify(report, null, 2));
  const line = (name, obj) => console.log(name, JSON.stringify(obj));
  console.log('mobile_perf_audit', label, report.ok ? 'PASS' : 'FAIL');
  line('bootGate', {
    models: gate.models, mb: Number(gate.mb.toFixed(3)), mp: Number(gate.mp.toFixed(3)),
    pass: gate.pass, headroom: gate.headroom, heroes: { mb: Number(gate.heroes.mb.toFixed(3)), mp: Number(gate.heroes.mp.toFixed(3)) },
  });
  if (report.boot) {
    line('boot', {
      readyMs: report.boot.readyMs,
      playableMs: report.boot.playableMs,
      encodedBytes: report.boot.payload.encodedBytes,
      decodedBytes: report.boot.payload.decodedBytes,
      glbCount: report.boot.payload.glbCount,
      glbEncodedBytes: report.boot.payload.glbEncodedBytes,
      coarse: report.boot.snapshot && report.boot.snapshot.coarse,
      phoneSkippedMap: report.boot.snapshot && report.boot.snapshot.phoneSkippedMap,
    });
  }
  if (report.spawn) line('spawn', { renderer: report.spawn.renderer, frames: report.spawn.frames, chunks: report.spawn.snapshot && report.spawn.snapshot.chunkStats, staticBatch: report.spawn.snapshot && report.spawn.snapshot.staticBatch });
  if (report.movement) line('movement', { frames: report.movement.frames, player: report.movement.snapshot && report.movement.snapshot.player });
  if (report.traversal) line('traversal', { frames: report.traversal.frames, renderer: report.traversal.renderer, chunks: report.traversal.snapshot && report.traversal.snapshot.chunkStats });
  if (report.error) console.error(report.error);
  console.log('wrote', outPath);
  process.exit(report.ok ? 0 : 1);
}

main();

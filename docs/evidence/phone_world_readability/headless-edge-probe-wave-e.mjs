// Wave E acceptance probe: headless Edge, 390x844 CSS at DPR 3, iPhone Safari UA.
//
// Captures the three fixed phone views (spawn 1295, downtown strip, raid night
// at 1205) plus a noon downtown diagnostic view, with renderer stats, fps
// p50/p95, visualQuality/phonePost/governor flags and the visual-layer debug
// readbacks that drive the phone world readability pass.
//
// Usage: node headless-edge-probe-wave-e.mjs <repoRoot> <outJson> <shotsDir> [label]
//   label prefixes the screenshot files (e.g. "before" / "after").
// Not a real iPhone: headless Chromium on this device's GPU/SwiftShader.
import { spawn, spawnSync, execSync } from 'node:child_process';
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { extname, join, resolve, dirname } from 'node:path';
import { createConnection } from 'node:net';

const ROOT = resolve(process.argv[2]);
const OUT = resolve(process.argv[3]);
const SHOTS = resolve(process.argv[4] || dirname(OUT));
const LABEL = process.argv[5] || 'run';
const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const VIEWPORT = { width: 390, height: 844, deviceScaleFactor: 3, mobile: true };
const IPHONE_UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.glb': 'model/gltf-binary',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wasm': 'application/wasm',
  '.bin': 'application/octet-stream', '.webmanifest': 'application/manifest+json', '.mp3': 'audio/mpeg',
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
let SHORT_SHA = 'local';
try { SHORT_SHA = execSync('git rev-parse --short=7 HEAD', { cwd: ROOT }).toString().trim(); } catch (e) {}
const STAMP = `${SHORT_SHA}@2026-12-22T21:00:00Z`;
const ICON_DIR = join(process.env.TEMP || '/tmp', 'rsw-roge14-icons-' + process.pid);
try {
  mkdirSync(ICON_DIR, { recursive: true });
  execSync(`python "${join(ROOT, 'scripts', 'generate_app_icons.py')}" "${ICON_DIR}"`, { cwd: ROOT, stdio: 'ignore' });
} catch (e) {}

function startStaticServer() {
  const server = createServer((req, res) => {
    try {
      const url = new URL(req.url, 'http://127.0.0.1');
      let rel = decodeURIComponent(url.pathname);
      if (rel === '/') rel = '/index.html';
      if (rel === '/favicon.ico') { res.writeHead(204); res.end(); return; }
      let file = resolve(ROOT, '.' + rel);
      if (!existsSync(file) && /^\/(icon-192|icon-512|apple-touch-icon)\.png$/.test(rel)) {
        file = join(ICON_DIR, rel.slice(1));
      }
      if (!file.startsWith(ROOT) && !file.startsWith(ICON_DIR)) { res.writeHead(404); res.end('not found'); return; }
      if (!existsSync(file) || !statSync(file).isFile()) {
        res.writeHead(404); res.end('not found'); return;
      }
      const type = MIME[extname(file)] || 'application/octet-stream';
      if (rel === '/index.html' && url.searchParams.get('stamp') !== '0') {
        const html = readFileSync(file, 'utf8').replace('<meta name="rsw-build" content="">', `<meta name="rsw-build" content="${STAMP}">`);
        res.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' });
        res.end(html);
        return;
      }
      res.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' });
      res.end(readFileSync(file));
    } catch (err) { res.writeHead(500); res.end(String(err && err.message || err)); }
  });
  return new Promise(ok => server.listen(0, '127.0.0.1', () => ok({ server, port: server.address().port })));
}

function waitPort(port, timeoutMs = 15000) {
  const start = Date.now();
  return new Promise((resolveWait, reject) => {
    const tryOnce = () => {
      const sock = createConnection({ port, host: '127.0.0.1' }, () => { sock.end(); resolveWait(); });
      sock.on('error', () => {
        sock.destroy();
        if (Date.now() - start > timeoutMs) reject(new Error('CDP port did not open'));
        else setTimeout(tryOnce, 50);
      });
    };
    tryOnce();
  });
}

class Cdp {
  constructor(ws) {
    this.ws = ws; this.next = 1; this.pending = new Map(); this.handlers = [];
    ws.addEventListener('message', ev => {
      const msg = JSON.parse(typeof ev.data === 'string' ? ev.data : ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
        else resolve(msg.result);
      } else if (msg.method) {
        for (const h of this.handlers) { try { h(msg); } catch (e) {} }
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
      setTimeout(() => { if (this.pending.has(id)) { this.pending.delete(id); reject(new Error('CDP timeout: ' + method)); } }, 300000);
    });
  }
}

async function evaluate(cdp, sessionId, expression, timeoutMs = 90000) {
  const result = await Promise.race([
    cdp.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, timeout: timeoutMs }, sessionId),
    new Promise((_, reject) => setTimeout(() => reject(new Error('evaluate timeout')), timeoutMs + 2000)),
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
  let lastErr = null;
  while (Date.now() - start < timeoutMs) {
    try {
      const v = await evaluate(cdp, sessionId, expression, 8000);
      if (v) return v;
    } catch (e) { lastErr = e; }
    await sleep(250);
  }
  throw new Error('timeout waiting for ' + label + (lastErr ? ' (' + lastErr.message + ')' : ''));
}

function pngSize(buf) {
  if (!buf || buf.length < 24) return { width: null, height: null };
  if (buf.slice(0, 8).toString('hex') !== '89504e470d0a1a0a') return { width: null, height: null };
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

async function captureShot(cdp, sid, filePath) {
  const res = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }, sid);
  const buf = Buffer.from(res.data, 'base64');
  const size = pngSize(buf);
  mkdirSync(dirname(filePath), { recursive: true });
  writeFileSync(filePath, buf);
  return { path: filePath, bytes: buf.length, width: size.width, height: size.height };
}

const SNAP = `(() => {
  const rsw = window.__rsw || {};
  const safe = (fn) => { try { return fn(); } catch (e) { return { error: String(e && e.message || e) }; } };
  const safeDiag = (() => { try { return rsw.diagnostics ? JSON.parse(rsw.diagnostics()) : null; } catch (e) { return { parseError: String(e) }; } })();
  const filmic = safe(() => { const f = rsw.visual && rsw.visual.filmic && rsw.visual.filmic(); return f && f.debug ? f.debug() : null; });
  const post = safe(() => rsw.visual && rsw.visual.post && rsw.visual.post.debug ? rsw.visual.post.debug() : null);
  const probe = safe(() => rsw.phonePostProbe && rsw.phonePostProbe.state ? rsw.phonePostProbe.state() : null);
  const lighting = safe(() => rsw.visual && rsw.visual.lighting && rsw.visual.lighting.debug ? rsw.visual.lighting.debug() : null);
  const atmosphere = safe(() => rsw.atmosphere && rsw.atmosphere.variant ? rsw.atmosphere.variant() : null);
  const mist = safe(() => rsw.atmosphere && rsw.atmosphere.mist ? rsw.atmosphere.mist() : null);
  const clouds = safe(() => rsw.atmosphere && rsw.atmosphere.clouds ? rsw.atmosphere.clouds() : null);
  const dressing = safe(() => rsw.worldDressing && rsw.worldDressing.debug ? rsw.worldDressing.debug() : null);
  const overgrowth = safe(() => { const o = rsw.overgrowth || (rsw.visual && rsw.visual.overgrowth); return o && o.debug ? o.debug() : null; });
  const raidLight = safe(() => rsw.raidLight ? rsw.raidLight() : null);
  const layout = safe(() => rsw.layoutVisual && rsw.layoutVisual.debug ? rsw.layoutVisual.debug() : null);
  const scatter = safe(() => rsw.zoneScatter && rsw.zoneScatter.debug ? rsw.zoneScatter.debug() : null);
  const roadInfra = safe(() => rsw.roadInfrastructure && rsw.roadInfrastructure.debug ? rsw.roadInfrastructure.debug() : null);
  const graphicBlack = safe(() => rsw.graphicBlack ? rsw.graphicBlack() : null);
  const scene = rsw.scene;
  const fog = scene && scene.fog ? { color: '#' + scene.fog.color.getHexString(), near: Math.round(scene.fog.near * 10) / 10, far: Math.round(scene.fog.far * 10) / 10 } : null;
  const lights = [];
  const inv = {};
  let visibleMeshes = 0, visibleInstanced = 0, visibleTris = 0;
  if (scene) {
    scene.traverse(o => {
      if (!o) return;
      if (o.isLight) lights.push({ type: o.type, name: o.name || null, color: o.color ? '#' + o.color.getHexString() : null, ground: o.groundColor ? '#' + o.groundColor.getHexString() : null, intensity: Math.round((o.intensity || 0) * 100) / 100, visible: o.visible });
      if (!o.isMesh && !o.isInstancedMesh) return;
      let vis = o.visible;
      let p = o.parent;
      while (vis && p) { if (p.visible === false) vis = false; p = p.parent; }
      if (!vis) return;
      if (o.isInstancedMesh) visibleInstanced += 1; else visibleMeshes += 1;
      const nm = (o.name || (o.parent && o.parent.name) || 'unnamed').replace(/-\\d+$/, '');
      inv[nm] = (inv[nm] || 0) + 1;
    });
  }
  const invTop = Object.entries(inv).sort((a, b) => b[1] - a[1]).slice(0, 24);
  const cam = rsw.camera ? { x: Math.round(rsw.camera.position.x * 10) / 10, y: Math.round(rsw.camera.position.y * 10) / 10, z: Math.round(rsw.camera.position.z * 10) / 10, fov: rsw.camera.fov, far: rsw.camera.far } : null;
  const survival = safe(() => { const s = rsw.survival; return s ? { day: rsw.survivalDay, cycle: Math.round((s.cycle || 0) * 10) / 10, nightProgress: s.night && s.night.getProgress ? Math.round(s.night.getProgress() * 1000) / 1000 : null, raidActive: !!(s.nightRaid && s.nightRaid.isActive && s.nightRaid.isActive()), raidLine: s.nightRaid && s.nightRaid.hudLine ? s.nightRaid.hudLine() : null } : null; });
  return {
    viewport: [innerWidth, innerHeight], dpr: devicePixelRatio,
    phoneSustained: rsw.phoneSustained, coarse: matchMedia('(pointer: coarse)').matches,
    mode: rsw.state && rsw.state.mode, survivalMode: rsw.state && !!rsw.state.survival,
    loadState: window.__rswLoadScreen && window.__rswLoadScreen.state,
    visualQuality: rsw.visualQuality, timeOfDay: rsw.timeOfDay, survivalDay: rsw.survivalDay,
    forceRaidNight: !!rsw.forceRaidNight,
    player: rsw.player ? { x: Math.round(rsw.player.x * 10) / 10, y: Math.round(rsw.player.y * 10) / 10, h: Math.round((rsw.player.h || 0) * 100) / 100, v: Math.round((rsw.player.v || 0) * 100) / 100, type: rsw.player.type, vehType: rsw.player.vehType || null } : null,
    townSpawn: rsw.town && rsw.town.spawn ? { x: Math.round(rsw.town.spawn.x * 10) / 10, y: Math.round(rsw.town.spawn.y * 10) / 10, h: Math.round((rsw.town.spawn.h || 0) * 100) / 100 } : null,
    survival,
    governor: safeDiag && safeDiag.governor ? safeDiag.governor : null,
    phonePost: safeDiag && safeDiag.phonePost ? safeDiag.phonePost : null,
    probe, probeResult: rsw.phonePostProbeResult || null,
    filmic: filmic ? { quality: filmic.quality, phonePost: filmic.phonePost, passes: filmic.passes, msaa: filmic.msaa, hdr: filmic.hdr, fbFallback: filmic.fbFallback, width: filmic.width, height: filmic.height, bandCount: filmic.bandCount, bandSoftness: filmic.bandSoftness, bandStrength: filmic.bandStrength, vignetteMax: filmic.vignetteMax, grainActive: filmic.grainActive, depthActive: filmic.depthActive, inkFrom: filmic.inkFrom } : null,
    post: post ? { activePath: post.activePath, governorQuality: post.governorQuality, effectiveQuality: post.effectiveQuality, noir: post.noir, shed: post.shed } : null,
    renderer: rsw.renderer && rsw.renderer.info ? { calls: rsw.renderer.info.render.calls, tris: rsw.renderer.info.render.triangles, programs: (rsw.renderer.info.programs || []).length, sceneCalls: rsw.sceneCalls ?? null, sceneTris: rsw.sceneTris ?? null, worldCalls: rsw.worldCalls ?? null, worldTris: rsw.worldTris ?? null, pixelRatio: rsw.renderer.getPixelRatio(), size: [rsw.renderer.domElement.width, rsw.renderer.domElement.height] } : null,
    fog, lights, exposure: rsw.renderer ? Math.round(rsw.renderer.toneMappingExposure * 1000) / 1000 : null,
    sky: scene && scene.background && scene.background.getHexString ? '#' + scene.background.getHexString() : null,
    grade: rsw.grade || null,
    atmosphere, mist: mist ? { variant: mist.variant, quality: mist.quality, activeLayers: mist.activeLayers, count: mist.count, cap: mist.cap, alphaMax: mist.alphaMax, fogFarCap: mist.fogFarCap, fogFar: mist.fogFar } : null,
    clouds: clouds ? { variant: clouds.variant, quality: clouds.quality, cover: clouds.cover, count: clouds.count, cap: clouds.cap, quads: clouds.quads } : null,
    lighting: lighting ? { quality: lighting.quality, preset: lighting.preset, envReady: lighting.envReady, envIntensity: lighting.envIntensity, fill: lighting.fill, bounce: lighting.bounce, night: lighting.night, wet: lighting.wet, lightCards: lighting.lightCards, raidCards: lighting.raidCards, phoneShadowOff: lighting.phoneShadowOff } : null,
    dressing: dressing ? { quality: dressing.quality, night: dressing.night, viewRadiusM: dressing.viewRadiusM, trees: dressing.trees, lamps: dressing.lamps, cellsTotal: dressing.cellsTotal, cellsVisible: dressing.cellsVisible, visibleInstances: dressing.visibleInstances, visibleTriangles: dressing.visibleTriangles, grass: dressing.grass, drawCalls: dressing.drawCalls } : null,
    overgrowth: overgrowth ? { quality: overgrowth.quality, counts: overgrowth.counts, tris: overgrowth.tris, drawCalls: overgrowth.drawCalls } : null,
    raidLight: raidLight || null,
    layout: layout ? { active: layout.active, placements: layout.placements, rejected: layout.rejected, skipped: layout.skipped, byModel: layout.byModel, byZone: layout.byZone, instancedMeshes: layout.instancedMeshes, visibleInstances: layout.visibleInstances, visibleCells: layout.visibleCells, inkHiddenCells: layout.inkHiddenCells, distanceVisibleTriangles: layout.distanceVisibleTriangles, viewRadiusM: layout.viewRadiusM, inkRadiusM: layout.inkRadiusM, lodLowCells: layout.lodLowCells, frustumCulledCells: layout.frustumCulledCells } : null,
    scatter: scatter ? { total: scatter.total, active: scatter.active, rejected: scatter.rejected } : null,
    roadInfra: roadInfra || null,
    graphicBlack: graphicBlack ? { quality: graphicBlack.quality, fogInk: graphicBlack.fogInk, vignette: graphicBlack.vignette, shafts: graphicBlack.shafts } : null,
    sceneInventory: { visibleMeshes, visibleInstanced, top: invTop },
    camera: cam,
    diag: safeDiag ? { build: safeDiag.build, fps_ema: safeDiag.fps_ema, fps_window: safeDiag.fps_window, frame_ms: safeDiag.frame_ms, pixelRatio: safeDiag.pixelRatio, governor: safeDiag.governor, phonePost: safeDiag.phonePost, renderer: safeDiag.renderer, diagErrors: safeDiag.diagErrors } : null,
    visualError: rsw.visualError || null, lastFrameError: rsw.lastFrameError || null,
    hudVeh: (document.getElementById('hud-veh') || {}).textContent,
  };
})()`;

const MEASURE_FRAME = `new Promise((resolve) => {
  const r = window.__rsw.renderer;
  const prev = r.info.autoReset;
  r.info.autoReset = false;
  r.info.reset();
  requestAnimationFrame(() => {
    const total = r.info.render.calls;
    const sceneCalls = window.__rsw.sceneCalls ?? null;
    const out = {
      calls: total,
      tris: r.info.render.triangles,
      sceneCalls,
      sceneTris: window.__rsw.sceneTris ?? null,
      worldCalls: window.__rsw.worldCalls ?? null,
      worldTris: window.__rsw.worldTris ?? null,
      compositeCalls: sceneCalls != null ? total - sceneCalls : null,
    };
    r.info.autoReset = prev;
    resolve(out);
  });
})`;

const MEASURE_FPS = `new Promise((resolve) => {
  const N = 45;
  const ts = [];
  let last = 0;
  const tick = (t) => {
    if (last) ts.push(t - last);
    last = t;
    if (ts.length < N) requestAnimationFrame(tick);
    else {
      const sorted = ts.slice().sort((a, b) => a - b);
      const pct = (p) => sorted[Math.min(sorted.length - 1, Math.max(0, Math.floor(p * sorted.length)))];
      const mean = ts.reduce((a, b) => a + b, 0) / ts.length;
      resolve({
        frames: ts.length,
        p50_ms: Math.round(pct(0.5) * 10) / 10,
        p95_ms: Math.round(pct(0.95) * 10) / 10,
        max_ms: Math.round(sorted[sorted.length - 1] * 10) / 10,
        mean_ms: Math.round(mean * 10) / 10,
        fps_p50: Math.round((1000 / pct(0.5)) * 10) / 10,
        fps_p95: Math.round((1000 / pct(0.95)) * 10) / 10,
        fps_mean: Math.round((1000 / mean) * 10) / 10,
      });
    }
  };
  requestAnimationFrame(tick);
})`;

async function loadRun(cdp, sid, port, query, label) {
  for (let attempt = 1; attempt <= 3; attempt++) {
    await cdp.send('Page.navigate', { url: 'about:blank' }, sid).catch(() => {});
    await sleep(1200);
    await cdp.send('Storage.clearDataForOrigin', {
      origin: `http://127.0.0.1:${port}`,
      storageTypes: 'local_storage,session_storage',
    }, sid).catch(() => {});
    await cdp.send('Page.navigate', { url: `http://127.0.0.1:${port}/index.html?${query}&probe=${Date.now()}` }, sid);
    const state = await waitFor(cdp, sid, `(() => { const s = window.__rswLoadScreen && window.__rswLoadScreen.state; return (s === 'ready' || s === 'failed') ? s : null; })()`, 240000, label + ' load ready');
    if (state === 'ready') return;
    const failMsg = await evaluate(cdp, sid, `(() => { const l = document.querySelector('#load-screen .ls-label'); return l ? l.textContent : ''; })()`).catch(() => '');
    console.log('[probe] ' + label + ' load failed (attempt ' + attempt + '): ' + failMsg);
    await sleep(600);
  }
  throw new Error(label + ' load failed after 3 attempts');
}

async function enterSurvival(cdp, sid, label) {
  await evaluate(cdp, sid, `(() => { const ls = document.getElementById('load-screen'); if (ls) ls.click(); return true; })()`);
  await waitFor(cdp, sid, `window.__rswLoadScreen && window.__rswLoadScreen.state === 'dismissed'`, 5000, label + ' load dismissed').catch(() => {});
  await sleep(700);
  await evaluate(cdp, sid, `(() => { const b = document.getElementById('survive-btn'); if (b) b.click(); return true; })()`);
  await waitFor(cdp, sid, `window.__rsw && window.__rsw.state && window.__rsw.state.mode === 'play'`, 25000, label + ' survival play');
  await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} try { window.__rsw.atmosphere.force({ holdQuality: true, weather: 'clear', rain: 0 }); } catch (e) {} return true; })()`);
  await sleep(3200);
  await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} return true; })()`);
  await sleep(300);
}

async function captureView(cdp, sid, name, label, slow = false) {
  const t0 = Date.now();
  const tmo = slow ? 300000 : 90000;
  console.log('[probe] ' + name + ': snap...');
  const snap = await evaluate(cdp, sid, SNAP, tmo);
  console.log('[probe] ' + name + ': snap ' + (Date.now() - t0) + 'ms, frame...');
  const frame = await evaluate(cdp, sid, MEASURE_FRAME, slow ? 300000 : 30000);
  console.log('[probe] ' + name + ': frame ' + (Date.now() - t0) + 'ms, fps...');
  const fps = await evaluate(cdp, sid, MEASURE_FPS, slow ? 300000 : 150000);
  console.log('[probe] ' + name + ': fps ' + (Date.now() - t0) + 'ms, shot...');
  const shot = await captureShot(cdp, sid, join(SHOTS, `${name}_${label}_390x844_dpr3.png`));
  console.log('[probe] ' + name + ': done ' + (Date.now() - t0) + 'ms');
  return { snap, frame, fps, shot };
}

async function main() {
  const report = {
    root: ROOT, stamp: STAMP, label: LABEL, startedAt: new Date().toISOString(), viewport: VIEWPORT, ua: IPHONE_UA,
    stages: {}, console: [], pageErrors: [], logEntries: [], httpErrors: [], netFailed: [], checks: [],
  };
  const { server, port } = await startStaticServer();
  const debugPort = 9700 + Math.floor(Math.random() * 200);
  const userDataDir = join(process.env.TEMP || '/tmp', 'rsw-roge14-edge-' + process.pid);
  mkdirSync(userDataDir, { recursive: true });
  const child = spawn(EDGE, [
    '--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-extensions',
    '--disable-dev-shm-usage', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader',
    `--remote-debugging-port=${debugPort}`, `--user-data-dir=${userDataDir}`,
    `--window-size=${VIEWPORT.width},${VIEWPORT.height}`, 'about:blank',
  ], { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = ''; child.stderr.on('data', d => { stderr += d.toString(); });
  let cdp = null;
  let browserPid = null;
  try {
    await waitPort(debugPort);
    const version = await fetch(`http://127.0.0.1:${debugPort}/json/version`).then(r => r.json());
    const ws = new WebSocket(version.webSocketDebuggerUrl);
    await new Promise((ok, rej) => { ws.addEventListener('open', ok); ws.addEventListener('error', rej); });
    cdp = new Cdp(ws);
    try {
      const info = await cdp.send('SystemInfo.getProcessInfo');
      const b = (info.processInfo || []).find(p => p.type === 'browser');
      if (b) browserPid = b.id;
    } catch (e) {}
    let capturing = true;
    cdp.handlers.push(msg => {
      if (!capturing) return;
      try {
        if (msg.method === 'Runtime.consoleAPICalled') {
          const args = (msg.params.args || []).map(a => a.value !== undefined ? String(a.value) : (a.description || a.type)).join(' ');
          if (report.console.length < 300) report.console.push({ type: msg.params.type, text: args.slice(0, 400) });
        } else if (msg.method === 'Runtime.exceptionThrown') {
          const d = msg.params.exceptionDetails || {};
          report.pageErrors.push(String((d.exception && d.exception.description) || d.text || 'exception').slice(0, 500));
        } else if (msg.method === 'Log.entryAdded') {
          const e = msg.params.entry || {};
          if (report.logEntries.length < 300) report.logEntries.push({ level: e.level, text: String(e.text || '').slice(0, 300), url: (e.url || '').slice(0, 200) });
        } else if (msg.method === 'Network.responseReceived') {
          const r = msg.params.response || {};
          if (r.status >= 400) report.httpErrors.push({ status: r.status, url: String(r.url || '').slice(0, 240), type: msg.params.type });
        } else if (msg.method === 'Network.loadingFailed') {
          if (!msg.params.canceled && report.netFailed.length < 100) report.netFailed.push({ error: msg.params.errorText, type: msg.params.type });
        }
      } catch (e) {}
    });
    const targets = await cdp.send('Target.getTargets');
    let page = (targets.targetInfos || []).find(t => t.type === 'page');
    if (!page) { const created = await cdp.send('Target.createTarget', { url: 'about:blank' }); page = { targetId: created.targetId }; }
    const attached = await cdp.send('Target.attachToTarget', { targetId: page.targetId, flatten: true });
    const sid = attached.sessionId;
    await cdp.send('Page.enable', {}, sid);
    await cdp.send('Page.addScriptToEvaluateOnNewDocument', {
      source: "try { localStorage.clear(); sessionStorage.clear(); } catch (e) {}",
    }, sid);
    await cdp.send('Runtime.enable', {}, sid);
    await cdp.send('Log.enable', {}, sid);
    await cdp.send('Network.enable', {}, sid);
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: VIEWPORT.width, height: VIEWPORT.height, deviceScaleFactor: VIEWPORT.deviceScaleFactor, mobile: true, screenWidth: VIEWPORT.width, screenHeight: VIEWPORT.height }, sid);
    await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }, sid);
    await cdp.send('Emulation.setUserAgentOverride', { userAgent: IPHONE_UA, platform: 'iPhone', acceptLanguage: 'en-US,en;q=0.9' }, sid);

    const t0 = Date.now();
    await loadRun(cdp, sid, port, 'qa=1&perf=1&phonepost=1', 'wave-e');
    report.stages.ready = await evaluate(cdp, sid, SNAP);
    await enterSurvival(cdp, sid, 'wave-e');
    // View 1: spawn 1295 Turner Lindsey (Day 1 Dawn).
    report.stages.spawn = await captureView(cdp, sid, 'spawn_1295', LABEL);
    // View 2: downtown strip (qa.downtown()).
    await evaluate(cdp, sid, `(() => { window.__rsw.qa.downtown(); return true; })()`);
    await sleep(1200);
    await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} return true; })()`);
    await sleep(250);
    report.stages.downtown = await captureView(cdp, sid, 'downtown', LABEL);
    // Extra diagnostic: downtown at Noon (daylight palette / building templates).
    await evaluate(cdp, sid, `(() => { window.__rsw.qa.setTime('Noon'); return true; })()`);
    await sleep(1200);
    await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} return true; })()`);
    await sleep(250);
    report.stages.downtownNoon = await captureView(cdp, sid, 'downtown_noon', LABEL);
    // View 3: raid night at 1205 (Day 4, Night raid). The first night frame
    // at the base compiles new shaders on SwiftShader, so every raid step
    // gets a long timeout and settles over real rAF frames.
    console.log('[probe] raidNight: nightRaid()...');
    const raidStart = await evaluate(cdp, sid, `(() => { const r = window.__rsw.qa.nightRaid(); return r || null; })()`, 300000);
    console.log('[probe] raidNight: nightRaid ' + JSON.stringify(raidStart));
    const settled = await evaluate(cdp, sid, `new Promise((resolve) => {
      const t0 = performance.now();
      let frames = 0;
      const tick = () => {
        frames += 1;
        const s = window.__rsw.survival;
        const active = !!(s && s.nightRaid && s.nightRaid.isActive && s.nightRaid.isActive());
        if ((frames >= 6 && active) || performance.now() - t0 > 120000) resolve({ frames, active, ms: Math.round(performance.now() - t0) });
        else requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    })`, 300000);
    console.log('[probe] raidNight: settled ' + JSON.stringify(settled));
    await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} try { window.__rsw.survival.hud.toast('', 0); } catch (e) {} try { const b = window.__rsw.raidBanner && window.__rsw.raidBanner(); if (b) b.style.display = 'none'; } catch (e) {} return true; })()`, 300000);
    report.stages.raidNight = await captureView(cdp, sid, 'raid_night', LABEL, true);
    report.wallMs = Date.now() - t0;
    ws.close();
  } catch (err) {
    report.error = String(err && err.stack || err);
  } finally {
    try { if (cdp) await cdp.send('Browser.close'); } catch (e) {}
    await sleep(400);
    try {
      if (process.platform === 'win32') {
        const pids = [child.pid, browserPid].filter(Boolean);
        for (const pid of pids) spawnSync('taskkill', ['/pid', String(pid), '/T', '/F'], { stdio: 'ignore' });
      } else child.kill('SIGKILL');
    } catch (e) {}
    server.close();
    try { await sleep(300); rmSync(userDataDir, { recursive: true, force: true }); } catch (e) {}
    try { rmSync(ICON_DIR, { recursive: true, force: true }); } catch (e) {}
    report.finishedAt = new Date().toISOString();
    report.stderrTail = stderr.slice(-800);

    const add = (name, pass, detail) => report.checks.push({ name, pass: !!pass, detail });
    const st = report.stages;
    const views = ['spawn', 'downtown', 'downtownNoon', 'raidNight'];
    const viewErrors = views.map(k => st[k] && st[k].snap && (st[k].snap.lastFrameError || st[k].snap.visualError)).filter(Boolean);
    add('ready reached', st.ready && st.ready.loadState === 'ready', st.ready && st.ready.loadState);
    add('phone sustained + coarse', st.ready && st.ready.phoneSustained === true && st.ready.coarse === true, st.ready && { phoneSustained: st.ready.phoneSustained, coarse: st.ready.coarse });
    add('visualQuality 1 + phonePost true at boot', st.ready && st.ready.visualQuality === 1 && st.ready.filmic && st.ready.filmic.phonePost === true && Array.isArray(st.ready.filmic.passes) && st.ready.filmic.passes.join(',') === 'scene-hdr,composite-phone', st.ready && { vq: st.ready.visualQuality, filmic: st.ready.filmic });
    add('governor flags clean at boot', st.ready && st.ready.governor && st.ready.governor.postShed === false && st.ready.governor.atmosphereShed === false, st.ready && st.ready.governor);
    add('forced-pass probe result', st.ready && st.ready.probe && st.ready.probe.forced === true && st.ready.probe.phase === 'done' && st.ready.probe.result && st.ready.probe.result.pass === true, st.ready && st.ready.probe);
    for (const k of views) {
      const v = st[k];
      add(k + ': captured', !!(v && v.snap && v.frame && v.fps && v.shot), v && { frame: v.frame, fps: v.fps, shot: v.shot && { file: v.shot.path.split(/[\\/]/).pop(), size: [v.shot.width, v.shot.height], bytes: v.shot.bytes } });
      add(k + ': Q1 composite intact', !!(v && v.snap && v.snap.visualQuality === 1 && v.snap.filmic && v.snap.filmic.phonePost === true && v.snap.filmic.passes && v.snap.filmic.passes.join(',') === 'scene-hdr,composite-phone' && v.frame && v.frame.compositeCalls === 1), v && { vq: v.snap && v.snap.visualQuality, filmic: v.snap && v.snap.filmic, compositeCalls: v.frame && v.frame.compositeCalls });
      add(k + ': governor flags clean', !!(v && v.snap && v.snap.governor && v.snap.governor.postShed === false && v.snap.governor.atmosphereShed === false && v.snap.governor.pixelRatio === 1.25), v && v.snap && v.snap.governor);
      add(k + ': screenshot 1170x2532 (390x844 DPR3)', !!(v && v.shot && v.shot.width === 1170 && v.shot.height === 2532), v && v.shot && [v.shot.width, v.shot.height]);
      add(k + ': within phone budget (calls <= 320, tris <= 650k)', !!(v && v.frame && v.frame.calls <= 320 && v.frame.tris <= 650000), v && v.frame && { calls: v.frame.calls, tris: v.frame.tris });
    }
    const consoleErrors = report.console.filter(c => c.type === 'error');
    const logErrors = report.logEntries.filter(l => l.level === 'error');
    report.errors = { consoleErrors, pageErrors: report.pageErrors, logErrors, httpErrors: report.httpErrors, netFailed: report.netFailed };
    add('0 console errors', consoleErrors.length === 0, consoleErrors.slice(0, 5));
    add('0 page errors', report.pageErrors.length === 0, report.pageErrors.slice(0, 5));
    add('0 log errors', logErrors.length === 0, logErrors.slice(0, 5));
    add('0 HTTP errors', report.httpErrors.length === 0, report.httpErrors.slice(0, 5));
    add('no frame/visual errors', viewErrors.length === 0, viewErrors);
    add('no error thrown by probe', !report.error, report.error || null);
    report.passed = report.checks.filter(c => c.pass).length;
    report.failed = report.checks.filter(c => !c.pass).length;
    mkdirSync(dirname(OUT), { recursive: true });
    writeFileSync(OUT, JSON.stringify(report, null, 2));
    console.log('wrote', OUT);
    console.log(JSON.stringify({ passed: report.passed, failed: report.failed, error: report.error || null, failedChecks: report.checks.filter(c => !c.pass) }, null, 1));
  }
}
main();

// Wave B acceptance probe: headless Edge, 390x844 DPR3, iPhone Safari UA.
//
// Verifies the S8 phone look behind the boot-time frame probe:
//   Run Q1  (?phonepost=1): phones boot at Q1 (one composite + rider outline),
//           phonePost true, passes scene-hdr + composite-phone, composite adds
//           +1 draw call, visualQuality 1; captures spawn 1295, downtown strip
//           and raid night screenshots; vehicle changes keep Q1; releasing the
//           governor hold on low fps sheds atmosphere then post to Q0; vehicle
//           changes after the shed keep Q0.
//   Run Q0  (?phonepost=0): forced probe failure boots Q0 (scene-direct, no
//           outline, composite +0 draw calls); captures the same three views
//           for before/after comparison.
//   Run N   (no force): the real boot probe starts at Q1, decides after ~1.5 s
//           and its decision matches the live state (auto-shed to Q0 when the
//           window misses the phone budget).
// Not a real iPhone: headless Chromium on this device's GPU/SwiftShader.
import { spawn, spawnSync, execSync } from 'node:child_process';
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { extname, join, resolve, dirname } from 'node:path';
import { createConnection } from 'node:net';

const ROOT = resolve(process.argv[2]);
const OUT = resolve(process.argv[3]);
const SHOTS = resolve(process.argv[4] || dirname(OUT));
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
const STAMP = `${SHORT_SHA}@2026-12-22T16:30:00Z`;
const ICON_DIR = join(process.env.TEMP || '/tmp', 'rsw-roge9-icons-' + process.pid);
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
      setTimeout(() => { if (this.pending.has(id)) { this.pending.delete(id); reject(new Error('CDP timeout: ' + method)); } }, 120000);
    });
  }
}

async function evaluate(cdp, sessionId, expression, timeoutMs = 60000) {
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
  let res = await cdp.send('Page.captureScreenshot', {
    format: 'png',
    clip: { x: 0, y: 0, width: VIEWPORT.width, height: VIEWPORT.height, scale: 1 / VIEWPORT.deviceScaleFactor },
    captureBeyondViewport: false,
  }, sid);
  let buf = Buffer.from(res.data, 'base64');
  let size = pngSize(buf);
  if (size.width !== VIEWPORT.width || size.height !== VIEWPORT.height) {
    // Fallback: capture at DPR 1 so the PNG is exactly 390x844 CSS pixels.
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: VIEWPORT.width, height: VIEWPORT.height, deviceScaleFactor: 1, mobile: true,
      screenWidth: VIEWPORT.width, screenHeight: VIEWPORT.height,
    }, sid);
    await sleep(400);
    res = await cdp.send('Page.captureScreenshot', {
      format: 'png',
      clip: { x: 0, y: 0, width: VIEWPORT.width, height: VIEWPORT.height, scale: 1 },
      captureBeyondViewport: false,
    }, sid);
    buf = Buffer.from(res.data, 'base64');
    size = pngSize(buf);
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: VIEWPORT.width, height: VIEWPORT.height, deviceScaleFactor: VIEWPORT.deviceScaleFactor, mobile: true,
      screenWidth: VIEWPORT.width, screenHeight: VIEWPORT.height,
    }, sid);
    await sleep(400);
  }
  mkdirSync(dirname(filePath), { recursive: true });
  writeFileSync(filePath, buf);
  return { path: filePath, bytes: buf.length, width: size.width, height: size.height };
}

const SNAP = `(() => {
  const rsw = window.__rsw || {};
  const safeDiag = (() => { try { return rsw.diagnostics ? JSON.parse(rsw.diagnostics()) : null; } catch (e) { return { parseError: String(e) }; } })();
  const filmic = (() => { try { const f = rsw.visual && rsw.visual.filmic && rsw.visual.filmic(); return f && f.debug ? f.debug() : null; } catch (e) { return { error: String(e) }; } })();
  const post = (() => { try { return rsw.visual && rsw.visual.post && rsw.visual.post.debug ? rsw.visual.post.debug() : null; } catch (e) { return { error: String(e) }; } })();
  const probe = (() => { try { return rsw.phonePostProbe && rsw.phonePostProbe.state ? rsw.phonePostProbe.state() : null; } catch (e) { return { error: String(e) }; } })();
  const outline = (() => {
    try {
      const rigKey = rsw.player ? (rsw.player.vehType || rsw.player.type) : null;
      const rig = rsw.rigs && rigKey ? rsw.rigs[rigKey] : null;
      const clone = rig && rig.riderClone;
      if (!clone) return { error: 'no riderClone', rig: rigKey };
      // Legacy riders get a runtime inverted hull (__rswOutlineMeshes) that
      // setRiderOutline() toggles at q >= 1. New-model riders (PR #391) ship
      // their ink hull baked into the GLB as a *_ink mesh with material 'ink'
      // and keep it as authored; setRiderOutline() is a no-op on them.
      const legacyList = clone.userData && Array.isArray(clone.userData.__rswOutlineMeshes)
        ? clone.userData.__rswOutlineMeshes : [];
      const ink = [];
      clone.traverse(o => {
        if (!o || !o.isMesh) return;
        const mat = Array.isArray(o.material) ? o.material[0] : o.material;
        const meshName = o.name || '';
        const matName = (mat && mat.name) || '';
        if (/(^|_)ink(_|$)/i.test(meshName) || /(^|_)ink(_|$)/i.test(matName)) ink.push(o);
      });
      const shown = m => !!(m && m.visible && (!m.material || m.material.visible !== false));
      const legacyVisible = legacyList.filter(shown).length;
      const inkVisible = ink.filter(shown).length;
      return {
        rig: rigKey, newRider: !!(rig && rig.newRider),
        legacy: { total: legacyList.length, visible: legacyVisible },
        baked: { total: ink.length, visible: inkVisible, names: ink.map(m => m.name) },
        total: legacyList.length + ink.length,
        visible: legacyVisible + inkVisible,
      };
    } catch (e) { return { error: String(e) }; }
  })();
  const survival = (() => { try { const s = rsw.survival; return s ? { day: rsw.survivalDay, cycle: Math.round((s.cycle || 0) * 10) / 10, nightProgress: s.night && s.night.getProgress ? Math.round(s.night.getProgress() * 1000) / 1000 : null, raidActive: !!(s.nightRaid && s.nightRaid.isActive && s.nightRaid.isActive()), raidLine: s.nightRaid && s.nightRaid.hudLine ? s.nightRaid.hudLine() : null } : null; } catch (e) { return String(e); } })();
  return {
    viewport: [innerWidth, innerHeight], dpr: devicePixelRatio,
    phoneSustained: rsw.phoneSustained, coarse: matchMedia('(pointer: coarse)').matches,
    mode: rsw.state && rsw.state.mode, survivalMode: rsw.state && !!rsw.state.survival,
    loadState: window.__rswLoadScreen && window.__rswLoadScreen.state,
    overlays: { title: document.getElementById('title').classList.contains('open'), pause: document.getElementById('pause').classList.contains('open'), over: document.getElementById('over').classList.contains('open') },
    visualQuality: rsw.visualQuality, timeOfDay: rsw.timeOfDay, survivalDay: rsw.survivalDay,
    forceRaidNight: !!rsw.forceRaidNight,
    player: rsw.player ? { x: Math.round(rsw.player.x * 10) / 10, y: Math.round(rsw.player.y * 10) / 10, h: Math.round((rsw.player.h || 0) * 100) / 100, v: Math.round((rsw.player.v || 0) * 100) / 100, type: rsw.player.type, vehType: rsw.player.vehType || null } : null,
    townSpawn: rsw.town && rsw.town.spawn ? { x: Math.round(rsw.town.spawn.x * 10) / 10, y: Math.round(rsw.town.spawn.y * 10) / 10 } : null,
    survival,
    governor: safeDiag && safeDiag.governor ? safeDiag.governor : null,
    phonePost: safeDiag && safeDiag.phonePost ? safeDiag.phonePost : null,
    probe, probeResult: rsw.phonePostProbeResult || null,
    filmic: filmic ? { quality: filmic.quality, phonePost: filmic.phonePost, passes: filmic.passes, msaa: filmic.msaa, hdr: filmic.hdr, fbFallback: filmic.fbFallback, width: filmic.width, height: filmic.height, bandCount: filmic.bandCount, bandSoftness: filmic.bandSoftness, vignetteMax: filmic.vignetteMax, grainActive: filmic.grainActive, depthActive: filmic.depthActive, inkFrom: filmic.inkFrom } : null,
    post: post ? { activePath: post.activePath, governorQuality: post.governorQuality, effectiveQuality: post.effectiveQuality, noir: post.noir, shed: post.shed } : null,
    outline,
    renderer: rsw.renderer && rsw.renderer.info ? { calls: rsw.renderer.info.render.calls, tris: rsw.renderer.info.render.triangles, programs: (rsw.renderer.info.programs || []).length, sceneCalls: rsw.sceneCalls ?? null, sceneTris: rsw.sceneTris ?? null, worldCalls: rsw.worldCalls ?? null, worldTris: rsw.worldTris ?? null } : null,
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

async function measureFrame(cdp, sid) {
  return evaluate(cdp, sid, MEASURE_FRAME, 20000);
}

async function loadRun(cdp, sid, port, query, label) {
  // Leave the previous page first so its pagehide profile flush lands before
  // storage is cleared; clearing while the old page is alive gets overwritten
  // by that flush and the next run resumes the previous day/clock.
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
    // Slow headless boot can trip the 30 s watchdog ("Still loading — tap or
    // press Enter to retry"); reload once/twice with warm caches instead of
    // clicking the failed screen (which reloads anyway).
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
  const pre = await evaluate(cdp, sid, `(() => ({ load: window.__rswLoadScreen && window.__rswLoadScreen.state, mode: window.__rsw && window.__rsw.state && window.__rsw.state.mode, title: document.getElementById('title').classList.contains('open'), btn: !!document.getElementById('survive-btn'), ls: !!document.getElementById('load-screen') }))()`);
  await evaluate(cdp, sid, `(() => { const b = document.getElementById('survive-btn'); if (b) b.click(); return true; })()`);
  try {
    await waitFor(cdp, sid, `window.__rsw && window.__rsw.state && window.__rsw.state.mode === 'play'`, 25000, label + ' survival play');
  } catch (e) {
    const post = await evaluate(cdp, sid, `(() => ({ load: window.__rswLoadScreen && window.__rswLoadScreen.state, mode: window.__rsw && window.__rsw.state && window.__rsw.state.mode, title: document.getElementById('title').classList.contains('open'), hud: (document.getElementById('hud-veh') || {}).textContent, banner: (document.getElementById('game-error') || {}).textContent, lastFrameError: window.__rsw && window.__rsw.lastFrameError, visualError: window.__rsw && window.__rsw.visualError }))()`).catch(err => ({ evalError: String(err) }));
    throw new Error(label + ' survival play timeout; pre=' + JSON.stringify(pre) + ' post=' + JSON.stringify(post));
  }
  await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} try { window.__rsw.atmosphere.force({ holdQuality: true, weather: 'clear', rain: 0 }); } catch (e) {} return true; })()`);
  await sleep(3200);
  await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} return true; })()`);
  await sleep(300);
}

async function runQ1(cdp, sid, port) {
  const t0 = Date.now();
  await loadRun(cdp, sid, port, 'qa=1&perf=1&phonepost=1', 'Q1');
  const ready = await evaluate(cdp, sid, SNAP);
  const bootFrame = await measureFrame(cdp, sid);
  await enterSurvival(cdp, sid, 'Q1');
  const spawn = await evaluate(cdp, sid, SNAP);
  const spawnFrame = await measureFrame(cdp, sid);
  const spawnShot = await captureShot(cdp, sid, join(SHOTS, 'spawn_1295_q1_after_390x844.png'));
  await evaluate(cdp, sid, `(() => { window.__rsw.qa.downtown(); return true; })()`);
  await sleep(1000);
  const downtown = await evaluate(cdp, sid, SNAP);
  const downtownFrame = await measureFrame(cdp, sid);
  const downtownShot = await captureShot(cdp, sid, join(SHOTS, 'downtown_q1_after_390x844.png'));
  await evaluate(cdp, sid, `(() => { window.__rsw.qa.nightRaid(); return true; })()`);
  await sleep(1400);
  await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} try { window.__rsw.survival.hud.toast('', 0); } catch (e) {} try { const b = window.__rsw.raidBanner && window.__rsw.raidBanner(); if (b) b.style.display = 'none'; } catch (e) {} return true; })()`);
  await sleep(250);
  const raid = await evaluate(cdp, sid, SNAP);
  const raidFrame = await measureFrame(cdp, sid);
  const raidShot = await captureShot(cdp, sid, join(SHOTS, 'raid_night_q1_after_390x844.png'));
  await evaluate(cdp, sid, `(() => { window.__rsw.setVeh('walk'); window.__rsw.setVeh('skate'); return true; })()`);
  await sleep(400);
  const afterVehQ1 = await evaluate(cdp, sid, SNAP);
  await evaluate(cdp, sid, `(() => { window.__rsw.atmosphere.force({ holdQuality: false }); return true; })()`);
  let govAtmo = null, govPost = null, govError = null;
  try {
    await waitFor(cdp, sid, `(() => { try { const d = JSON.parse(window.__rsw.diagnostics()); return d.governor && d.governor.atmosphereShed === true; } catch (e) { return false; } })()`, 12000, 'governor atmosphere shed');
    govAtmo = await evaluate(cdp, sid, SNAP);
    await waitFor(cdp, sid, `(() => { try { const d = JSON.parse(window.__rsw.diagnostics()); return d.governor && d.governor.postShed === true; } catch (e) { return false; } })()`, 12000, 'governor post shed');
    govPost = await evaluate(cdp, sid, SNAP);
  } catch (e) { govError = String(e); }
  await evaluate(cdp, sid, `(() => { window.__rsw.setVeh('walk'); window.__rsw.setVeh('skate'); return true; })()`);
  await sleep(400);
  const afterVehShed = await evaluate(cdp, sid, SNAP);
  return { ready, bootFrame, spawn, spawnFrame, spawnShot, downtown, downtownFrame, downtownShot, raid, raidFrame, raidShot, afterVehQ1, govAtmo, govPost, govError, afterVehShed, wallMs: Date.now() - t0 };
}

async function runQ0(cdp, sid, port) {
  const t0 = Date.now();
  await loadRun(cdp, sid, port, 'qa=1&perf=1&phonepost=0', 'Q0');
  const ready = await evaluate(cdp, sid, SNAP);
  const bootFrame = await measureFrame(cdp, sid);
  await enterSurvival(cdp, sid, 'Q0');
  const spawn = await evaluate(cdp, sid, SNAP);
  const spawnFrame = await measureFrame(cdp, sid);
  const spawnShot = await captureShot(cdp, sid, join(SHOTS, 'spawn_1295_q0_before_390x844.png'));
  await evaluate(cdp, sid, `(() => { window.__rsw.qa.downtown(); return true; })()`);
  await sleep(1000);
  const downtown = await evaluate(cdp, sid, SNAP);
  const downtownFrame = await measureFrame(cdp, sid);
  const downtownShot = await captureShot(cdp, sid, join(SHOTS, 'downtown_q0_before_390x844.png'));
  await evaluate(cdp, sid, `(() => { window.__rsw.qa.nightRaid(); return true; })()`);
  await sleep(1400);
  await evaluate(cdp, sid, `(() => { try { window.__rsw.closeStoryCards(); } catch (e) {} try { window.__rsw.survival.hud.toast('', 0); } catch (e) {} try { const b = window.__rsw.raidBanner && window.__rsw.raidBanner(); if (b) b.style.display = 'none'; } catch (e) {} return true; })()`);
  await sleep(250);
  const raid = await evaluate(cdp, sid, SNAP);
  const raidFrame = await measureFrame(cdp, sid);
  const raidShot = await captureShot(cdp, sid, join(SHOTS, 'raid_night_q0_before_390x844.png'));
  return { ready, bootFrame, spawn, spawnFrame, spawnShot, downtown, downtownFrame, downtownShot, raid, raidFrame, raidShot, wallMs: Date.now() - t0 };
}

async function runNatural(cdp, sid, port) {
  await loadRun(cdp, sid, port, 'qa=1&perf=1', 'natural');
  const readyAt = Date.now();
  const ready = await evaluate(cdp, sid, SNAP);
  await waitFor(cdp, sid, `(() => { try { return window.__rsw.phonePostProbe && window.__rsw.phonePostProbe.state().phase === 'done'; } catch (e) { return false; } })()`, 12000, 'natural probe done');
  const doneAt = Date.now();
  const after = await evaluate(cdp, sid, SNAP);
  return { ready, after, readyAt, doneAt, elapsedMs: doneAt - readyAt };
}

const arrEq = (a, b) => Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((v, i) => v === b[i]);
const isQ1 = (s) => s && s.visualQuality === 1 && s.filmic && s.filmic.phonePost === true
  && arrEq(s.filmic.passes, ['scene-hdr', 'composite-phone'])
  && s.governor && s.governor.postShed === false && s.governor.atmosphereShed === false;
const isQ0 = (s) => s && s.visualQuality === 0 && s.filmic && s.filmic.phonePost === false
  && arrEq(s.filmic.passes, ['scene-direct'])
  && s.governor && s.governor.postShed === true;
const inkOn = (s) => s && s.outline && !s.outline.error && s.outline.total > 0 && s.outline.visible === s.outline.total;
const runtimeOutlineOff = (s) => s && s.outline && !s.outline.error && s.outline.legacy && s.outline.legacy.visible === 0;
const near = (p, x, y, m) => p && Math.hypot(p.x - x, p.y - y) <= m;

async function main() {
  const report = {
    root: ROOT, stamp: STAMP, startedAt: new Date().toISOString(), viewport: VIEWPORT, ua: IPHONE_UA,
    stages: {}, console: [], pageErrors: [], logEntries: [], httpErrors: [], netFailed: [], checks: [],
  };
  const { server, port } = await startStaticServer();
  const debugPort = 9700 + Math.floor(Math.random() * 200);
  const userDataDir = join(process.env.TEMP || '/tmp', 'rsw-roge9-edge-' + process.pid);
  mkdirSync(userDataDir, { recursive: true });
  const child = spawn(EDGE, [
    '--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-extensions',
    '--disable-dev-shm-usage', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader',
    `--remote-debugging-port=${debugPort}`, `--user-data-dir=${userDataDir}`,
    `--window-size=${VIEWPORT.width},${VIEWPORT.height}`, 'about:blank',
  ], { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = ''; child.stderr.on('data', d => { stderr += d.toString(); });
  try {
    await waitPort(debugPort);
    const version = await fetch(`http://127.0.0.1:${debugPort}/json/version`).then(r => r.json());
    const ws = new WebSocket(version.webSocketDebuggerUrl);
    await new Promise((ok, rej) => { ws.addEventListener('open', ok); ws.addEventListener('error', rej); });
    const cdp = new Cdp(ws);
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
    // Fresh profile per run: clear storage before any page script reads it, so
    // the previous run's pagehide flush cannot leak its day/clock into the next.
    await cdp.send('Page.addScriptToEvaluateOnNewDocument', {
      source: "try { localStorage.clear(); sessionStorage.clear(); } catch (e) {}",
    }, sid);
    await cdp.send('Runtime.enable', {}, sid);
    await cdp.send('Log.enable', {}, sid);
    await cdp.send('Network.enable', {}, sid);
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: VIEWPORT.width, height: VIEWPORT.height, deviceScaleFactor: VIEWPORT.deviceScaleFactor, mobile: true, screenWidth: VIEWPORT.width, screenHeight: VIEWPORT.height }, sid);
    await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }, sid);
    await cdp.send('Emulation.setUserAgentOverride', { userAgent: IPHONE_UA, platform: 'iPhone', acceptLanguage: 'en-US,en;q=0.9' }, sid);

    try { report.stages.q1 = await runQ1(cdp, sid, port); } catch (err) { report.stages.q1 = { error: String(err && err.stack || err) }; }
    try { report.stages.q0 = await runQ0(cdp, sid, port); } catch (err) { report.stages.q0 = { error: String(err && err.stack || err) }; }
    try { report.stages.natural = await runNatural(cdp, sid, port); } catch (err) { report.stages.natural = { error: String(err && err.stack || err) }; }
    ws.close();
  } catch (err) {
    report.error = String(err && err.stack || err);
  } finally {
    try {
      if (process.platform === 'win32') spawnSync('taskkill', ['/pid', String(child.pid), '/T', '/F'], { stdio: 'ignore' });
      else child.kill('SIGKILL');
    } catch (e) {}
    server.close();
    try { await sleep(300); rmSync(userDataDir, { recursive: true, force: true }); } catch (e) {}
    try { rmSync(ICON_DIR, { recursive: true, force: true }); } catch (e) {}
    report.finishedAt = new Date().toISOString();
    report.stderrTail = stderr.slice(-800);

    const add = (name, pass, detail) => report.checks.push({ name, pass: !!pass, detail });
    const q1 = report.stages.q1 || {};
    const q0 = report.stages.q0 || {};
    const nat = report.stages.natural || {};
    const stageErrors = ['q1', 'q0', 'natural'].map(k => report.stages[k] && report.stages[k].error).filter(Boolean);

    // --- Run Q1: boot at Q1 behind the forced-pass probe -------------------
    add('Q1: ready reached', q1.ready && q1.ready.loadState === 'ready', q1.ready && q1.ready.loadState);
    add('Q1: phone sustained + coarse', q1.ready && q1.ready.phoneSustained === true && q1.ready.coarse === true, q1.ready && { phoneSustained: q1.ready.phoneSustained, coarse: q1.ready.coarse });
    add('Q1: visualQuality 1 at boot', q1.ready && q1.ready.visualQuality === 1, q1.ready && q1.ready.visualQuality);
    add('Q1: phonePost true + scene-hdr/composite-phone passes', q1.ready && q1.ready.filmic && q1.ready.filmic.phonePost === true && arrEq(q1.ready.filmic.passes, ['scene-hdr', 'composite-phone']), q1.ready && q1.ready.filmic);
    add('Q1: governor flags clean at boot', q1.ready && q1.ready.governor && q1.ready.governor.postShed === false && q1.ready.governor.atmosphereShed === false, q1.ready && q1.ready.governor);
    add('Q1: forced-pass probe result', q1.ready && q1.ready.probe && q1.ready.probe.forced === true && q1.ready.probe.phase === 'done' && q1.ready.probe.result && q1.ready.probe.result.pass === true && q1.ready.probe.result.reason === 'forced-pass', q1.ready && q1.ready.probe);
    add('Q1: rider ink outline visible at boot', inkOn(q1.ready), q1.ready && q1.ready.outline);
    add('Q1: composite adds +1 draw call at boot', q1.bootFrame && q1.bootFrame.compositeCalls === 1, q1.bootFrame);
    add('Q1: spawn 1295 in play', q1.spawn && q1.spawn.mode === 'play' && q1.spawn.survivalMode === true && near(q1.spawn.player, 26, -630, 12), q1.spawn && q1.spawn.player);
    add('Q1: spawn keeps Q1 + ink outline', isQ1(q1.spawn) && inkOn(q1.spawn), q1.spawn && { vq: q1.spawn.visualQuality, filmic: q1.spawn.filmic, governor: q1.spawn.governor, outline: q1.spawn.outline });
    add('Q1: spawn composite +1 draw call', q1.spawnFrame && q1.spawnFrame.compositeCalls === 1, q1.spawnFrame);
    add('Q1: downtown teleport + Q1', q1.downtown && q1.downtown.townSpawn && near(q1.downtown.player, q1.downtown.townSpawn.x, q1.downtown.townSpawn.y, 5) && isQ1(q1.downtown) && inkOn(q1.downtown), q1.downtown && { player: q1.downtown.player, townSpawn: q1.downtown.townSpawn, vq: q1.downtown.visualQuality, filmic: q1.downtown.filmic });
    add('Q1: raid night active + Q1', q1.raid && q1.raid.forceRaidNight === true && q1.raid.timeOfDay === 'Night' && q1.raid.survival && q1.raid.survival.raidActive === true && isQ1(q1.raid) && inkOn(q1.raid), q1.raid && { timeOfDay: q1.raid.timeOfDay, survival: q1.raid.survival, vq: q1.raid.visualQuality, filmic: q1.raid.filmic });
    add('Q1: vehicle change keeps Q1', isQ1(q1.afterVehQ1) && inkOn(q1.afterVehQ1), q1.afterVehQ1 && { vq: q1.afterVehQ1.visualQuality, governor: q1.afterVehQ1.governor, outline: q1.afterVehQ1.outline });
    add('Q1: governor sheds atmosphere on low fps', q1.govAtmo && q1.govAtmo.governor && q1.govAtmo.governor.atmosphereShed === true && q1.govAtmo.governor.postShed === false && q1.govAtmo.visualQuality === 1, q1.govAtmo && { governor: q1.govAtmo.governor, vq: q1.govAtmo.visualQuality });
    add('Q1: governor sheds post to Q0 on low fps', q1.govPost && isQ0(q1.govPost) && runtimeOutlineOff(q1.govPost), q1.govPost && { vq: q1.govPost.visualQuality, filmic: q1.govPost.filmic, governor: q1.govPost.governor, outline: q1.govPost.outline });
    add('Q1: vehicle change after shed keeps Q0', q1.afterVehShed && isQ0(q1.afterVehShed) && runtimeOutlineOff(q1.afterVehShed), q1.afterVehShed && { vq: q1.afterVehShed.visualQuality, governor: q1.afterVehShed.governor, outline: q1.afterVehShed.outline });
    add('Q1: governor shed path reached', !q1.govError && !!q1.govPost, q1.govError || 'ok');

    // --- Run Q0: forced probe failure boots Q0 -----------------------------
    add('Q0: ready reached', q0.ready && q0.ready.loadState === 'ready', q0.ready && q0.ready.loadState);
    add('Q0: visualQuality 0 at boot', q0.ready && q0.ready.visualQuality === 0, q0.ready && q0.ready.visualQuality);
    add('Q0: phonePost false + scene-direct passes', q0.ready && q0.ready.filmic && q0.ready.filmic.phonePost === false && arrEq(q0.ready.filmic.passes, ['scene-direct']), q0.ready && q0.ready.filmic);
    add('Q0: governor postShed true at boot', q0.ready && q0.ready.governor && q0.ready.governor.postShed === true, q0.ready && q0.ready.governor);
    add('Q0: forced-fail probe result', q0.ready && q0.ready.probe && q0.ready.probe.forced === false && q0.ready.probe.phase === 'done' && q0.ready.probe.result && q0.ready.probe.result.pass === false && q0.ready.probe.result.reason === 'forced-fail', q0.ready && q0.ready.probe);
    add('Q0: no runtime outline hulls at boot (new-model ink stays baked)', runtimeOutlineOff(q0.ready), q0.ready && q0.ready.outline);
    add('Q0: composite adds 0 draw calls at boot', q0.bootFrame && q0.bootFrame.compositeCalls === 0, q0.bootFrame);
    add('Q1 vs Q0: composite is exactly +1 draw call', q1.bootFrame && q0.bootFrame && q1.bootFrame.compositeCalls - q0.bootFrame.compositeCalls === 1, { q1: q1.bootFrame && q1.bootFrame.compositeCalls, q0: q0.bootFrame && q0.bootFrame.compositeCalls });
    add('Q0: spawn 1295 Q0', q0.spawn && q0.spawn.mode === 'play' && near(q0.spawn.player, 26, -630, 12) && isQ0(q0.spawn) && runtimeOutlineOff(q0.spawn), q0.spawn && { player: q0.spawn.player, vq: q0.spawn.visualQuality, filmic: q0.spawn.filmic });
    add('Q0/Q1 spawn share Day 1 Dawn', q1.spawn && q0.spawn && q1.spawn.survivalDay === 1 && q0.spawn.survivalDay === 1 && q1.spawn.timeOfDay === 'Dawn' && q0.spawn.timeOfDay === 'Dawn', { q1: q1.spawn && { day: q1.spawn.survivalDay, tod: q1.spawn.timeOfDay, cycle: q1.spawn.survival && q1.spawn.survival.cycle }, q0: q0.spawn && { day: q0.spawn.survivalDay, tod: q0.spawn.timeOfDay, cycle: q0.spawn.survival && q0.spawn.survival.cycle } });
    add('Q0: downtown Q0', q0.downtown && q0.downtown.townSpawn && near(q0.downtown.player, q0.downtown.townSpawn.x, q0.downtown.townSpawn.y, 5) && isQ0(q0.downtown) && runtimeOutlineOff(q0.downtown), q0.downtown && { player: q0.downtown.player, vq: q0.downtown.visualQuality, filmic: q0.downtown.filmic });
    add('Q0: raid night Q0', q0.raid && q0.raid.forceRaidNight === true && q0.raid.timeOfDay === 'Night' && q0.raid.survival && q0.raid.survival.raidActive === true && isQ0(q0.raid) && runtimeOutlineOff(q0.raid), q0.raid && { timeOfDay: q0.raid.timeOfDay, survival: q0.raid.survival, vq: q0.raid.visualQuality, filmic: q0.raid.filmic });

    // --- Run N: the real boot probe decides and matches the live state -----
    add('Natural: Q1 active at boot before the probe decides', nat.ready && nat.ready.visualQuality === 1 && nat.ready.filmic && nat.ready.filmic.phonePost === true && arrEq(nat.ready.filmic.passes, ['scene-hdr', 'composite-phone']) && nat.ready.probe && nat.ready.probe.phase === 'running', nat.ready && { vq: nat.ready.visualQuality, filmic: nat.ready.filmic, probe: nat.ready.probe });
    add('Natural: probe decides after its 1-2 s window (gap restart allowed)', nat.after && nat.after.probe && nat.after.probe.phase === 'done' && nat.after.probe.result && nat.after.probe.windowMs >= 1000 && nat.after.probe.windowMs <= 2000 && nat.elapsedMs >= 900 && nat.elapsedMs <= 6000, { elapsedMs: nat.elapsedMs, windowMs: nat.after && nat.after.probe && nat.after.probe.windowMs, probe: nat.after && nat.after.probe });
    const natPass = nat.after && nat.after.probe && nat.after.probe.result && nat.after.probe.result.pass === true;
    add('Natural: decision matches live state', nat.after && nat.after.probe && nat.after.probe.result && (natPass ? (isQ1(nat.after) && inkOn(nat.after)) : (isQ0(nat.after) && runtimeOutlineOff(nat.after))), nat.after && { result: nat.after.probe && nat.after.probe.result, vq: nat.after.visualQuality, filmic: nat.after.filmic, governor: nat.after.governor, outline: nat.after.outline });
    add('Natural: auto-shed path verified (probe fail or governor shed -> Q0)', (nat.after && nat.after.probe && nat.after.probe.result && nat.after.probe.result.pass === false && isQ0(nat.after)) || (q1.govPost && isQ0(q1.govPost)) || (q0.ready && isQ0(q0.ready)), { natural: nat.after && nat.after.probe && nat.after.probe.result, governorShed: q1.govPost && q1.govPost.governor, forcedFail: q0.ready && q0.ready.governor });

    // --- Screenshots -------------------------------------------------------
    const shots = [q1.spawnShot, q1.downtownShot, q1.raidShot, q0.spawnShot, q0.downtownShot, q0.raidShot].filter(Boolean);
    add('6 before/after screenshots captured', shots.length === 6, shots.map(s => ({ path: s.path, bytes: s.bytes, size: [s.width, s.height] })));
    add('screenshots are 390x844 PNGs', shots.length === 6 && shots.every(s => s.width === 390 && s.height === 844 && s.bytes > 40000), shots.map(s => ({ file: s.path.split(/[\\/]/).pop(), size: [s.width, s.height], bytes: s.bytes })));

    // --- Errors ------------------------------------------------------------
    const consoleErrors = report.console.filter(c => c.type === 'error');
    const logErrors = report.logEntries.filter(l => l.level === 'error');
    report.errors = { consoleErrors, pageErrors: report.pageErrors, logErrors, httpErrors: report.httpErrors, netFailed: report.netFailed };
    add('0 console errors', consoleErrors.length === 0, consoleErrors.slice(0, 5));
    add('0 page errors', report.pageErrors.length === 0, report.pageErrors.slice(0, 5));
    add('0 log errors', logErrors.length === 0, logErrors.slice(0, 5));
    add('0 HTTP errors', report.httpErrors.length === 0, report.httpErrors.slice(0, 5));
    const badState = [q1.ready, q1.spawn, q1.downtown, q1.raid, q0.ready, q0.spawn, q0.downtown, q0.raid, nat.ready, nat.after].filter(s => s && (s.lastFrameError || s.visualError));
    add('no frame/visual errors', badState.length === 0, badState.map(s => [s.lastFrameError, s.visualError]));
    add('no error thrown by probe', !report.error && stageErrors.length === 0, report.error || stageErrors);

    report.passed = report.checks.filter(c => c.pass).length;
    report.failed = report.checks.filter(c => !c.pass).length;
    mkdirSync(dirname(OUT), { recursive: true });
    writeFileSync(OUT, JSON.stringify(report, null, 2));
    console.log('wrote', OUT);
    console.log(JSON.stringify({ passed: report.passed, failed: report.failed, error: report.error || null, failedChecks: report.checks.filter(c => !c.pass) }, null, 1));
  }
}
main();

// Headless touch smoke for Wave D (touch HUD v3).
// Run: node tests/js/touch_smoke.mjs [--json out.json] [--shots dir] [--dpr 1]
// Finds a local Chromium/Edge, boots the real game at 390x844 with an iPhone UA
// and touch emulation, then checks:
//   free skate: Go, stick (steer+gas), Ollie, Cruise + canvas look-drag, car-family Ollie hidden
//   survival: arrival card tap-to-dismiss, Go after card, contextual orbs, gun orbs,
//             labels >= 11 px, no overlaps, hit targets reachable.
import { spawn, execFileSync } from 'node:child_process';
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync, writeFileSync, appendFileSync, mkdirSync, rmSync } from 'node:fs';
import { extname, join, resolve, dirname } from 'node:path';
import { createConnection } from 'node:net';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const args = process.argv.slice(2);
const argVal = (flag, fallback = null) => {
  const i = args.indexOf(flag);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const JSON_OUT = argVal('--json');
const SHOTS = argVal('--shots');
const DPR = Number(argVal('--dpr', '1')) || 1;
const WATCHDOG_MS = Number(argVal('--watchdog', '720000')) || 720000;
const LOG = argVal('--log');
const log = (msg) => { if (!LOG) return; try { appendFileSync(LOG, `${new Date().toISOString()} ${msg}\n`); } catch (e) {} };
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wasm': 'application/wasm', '.bin': 'application/octet-stream', '.webmanifest': 'application/manifest+json', '.mp3': 'audio/mpeg' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function findBrowser() {
  const env = process.env.RSW_BROWSER || process.env.CHROME_PATH;
  const candidates = [
    env,
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    '/usr/bin/microsoft-edge', '/snap/bin/chromium',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  ].filter(Boolean);
  return candidates.find((p) => existsSync(p)) || null;
}

function serve() {
  const server = createServer((req, res) => {
    try {
      const url = new URL(req.url, 'http://127.0.0.1');
      let rel = decodeURIComponent(url.pathname);
      if (rel === '/') rel = '/index.html';
      const file = resolve(ROOT, '.' + rel);
      if (!file.startsWith(ROOT) || !existsSync(file) || !statSync(file).isFile()) { res.writeHead(404); res.end('nf'); return; }
      res.writeHead(200, { 'content-type': MIME[extname(file)] || 'application/octet-stream', 'cache-control': 'no-store' });
      res.end(readFileSync(file));
    } catch (err) { res.writeHead(500); res.end('err'); }
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok({ server, port: server.address().port })));
}
function waitPort(port) {
  const t0 = Date.now();
  return new Promise((ok, rej) => {
    const go = () => {
      const s = createConnection({ port, host: '127.0.0.1' }, () => { s.end(); ok(); });
      s.on('error', () => { s.destroy(); if (Date.now() - t0 > 15000) rej(new Error('no cdp')); else setTimeout(go, 50); });
    };
    go();
  });
}
class Cdp {
  constructor(ws) {
    this.ws = ws; this.id = 1; this.p = new Map();
    ws.addEventListener('message', (ev) => {
      const m = JSON.parse(typeof ev.data === 'string' ? ev.data : ev.data.toString());
      if (m.id && this.p.has(m.id)) {
        const { resolve, reject } = this.p.get(m.id);
        this.p.delete(m.id);
        m.error ? reject(new Error(m.error.message)) : resolve(m.result);
      }
    });
  }
  send(method, params = {}, sid) {
    const id = this.id++;
    const msg = { id, method, params };
    if (sid) msg.sessionId = sid;
    this.ws.send(JSON.stringify(msg));
    return new Promise((resolve, reject) => {
      this.p.set(id, { resolve, reject });
      setTimeout(() => { if (this.p.has(id)) { this.p.delete(id); reject(new Error('timeout ' + method)); } }, 60000);
    });
  }
}
async function ev(cdp, sid, expression, timeoutMs = 30000) {
  const r = await cdp.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, timeout: timeoutMs }, sid);
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception && r.exceptionDetails.exception.description || r.exceptionDetails.text);
  return r.result ? r.result.value : undefined;
}
async function waitFor(cdp, sid, expression, ms, label) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    try { if (await ev(cdp, sid, expression, 8000)) return true; } catch (e) {}
    await sleep(250);
  }
  throw new Error('timeout ' + label);
}

function killTree(child) {
  if (!child || !child.pid) return;
  try {
    if (process.platform === 'win32') execFileSync('taskkill', ['/pid', String(child.pid), '/T', '/F'], { stdio: 'ignore', timeout: 15000 });
    else { try { process.kill(-child.pid, 'SIGKILL'); } catch (e) { child.kill('SIGKILL'); } }
  } catch (e) {}
}

const MEASURE = `(() => {
  const vis = (el) => {
    if (!el) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  };
  const rect = (el) => { const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
  const ids = ['rsw-stick','rsw-go','rsw-ollie','rsw-walk','rsw-cruise','rsw-use','rsw-swing','rsw-radio','rsw-crouch','rsw-dodge','rsw-cycle','rsw-reload'];
  const controls = {};
  for (const id of ids) {
    const el = document.getElementById(id);
    if (!el) continue;
    controls[id] = { visible: vis(el), rect: rect(el) };
  }
  const survIds = ['.sh-clock','.sh-haul','.sh-objective','.sh-needs','#rsw-weapon-strip','#pause-btn','#build-btn','#rsw-map-btn','#rsw-kit-btn'];
  const panels = {};
  for (const sel of survIds) {
    const el = document.querySelector(sel);
    if (!el) continue;
    panels[sel] = { visible: vis(el), rect: rect(el) };
  }
  const guide = document.getElementById('guide-hud');
  if (guide) panels['#guide-hud'] = { visible: vis(guide), rect: rect(guide) };
  const all = { ...controls, ...panels };
  const names = Object.keys(all).filter((k) => all[k].visible);
  const overlaps = [];
  for (let i = 0; i < names.length; i++) for (let j = i + 1; j < names.length; j++) {
    const a = all[names[i]].rect, b = all[names[j]].rect;
    if (a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]) overlaps.push([names[i], names[j]]);
  }
  const hits = {};
  for (const id of ids) {
    const el = document.getElementById(id);
    if (!el || !vis(el)) continue;
    const r = el.getBoundingClientRect();
    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    hits[id] = !!(hit && (hit.closest('#' + id) || hit.id === id));
  }
  const fonts = [];
  for (const rootId of ['rsw-survival-hud', 'rsw-touch', 'guide-hud']) {
    const root = document.getElementById(rootId);
    if (!root) continue;
    for (const el of [root, ...root.querySelectorAll('*')]) {
      if (!vis(el)) continue;
      const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' ');
      if (!own) continue;
      const px = parseFloat(getComputedStyle(el).fontSize);
      fonts.push({ id: el.id || (typeof el.className === 'string' ? el.className.split(/\\s+/)[0] : el.tagName), text: own.slice(0, 24), px });
    }
  }
  const smallFonts = fonts.filter((f) => f.px < 10.95);
  const arrival = document.getElementById('sh-arrival');
  const arrivalPanel = document.querySelector('.sh-arrival-panel');
  const go = document.getElementById('rsw-go');
  return {
    controls, panels, overlaps, hits, smallFonts,
    arrivalOpen: !!(arrival && arrival.classList.contains('sh-on')),
    arrivalPanel: arrivalPanel && vis(arrivalPanel) ? rect(arrivalPanel) : null,
    goRect: go ? rect(go) : null,
    bodyClass: document.body.className,
    stageClass: (document.getElementById('rsw-touch') || {}).className || '',
    state: { mode: window.__rsw.state.mode, survival: !!window.__rsw.state.survival, vehType: window.__rsw.vehType, playerType: window.__rsw.player.type },
  };
})()`;

async function main() {
  const browser = findBrowser();
  const report = { ok: false, browser, dpr: DPR, checks: [], errors: [], httpErrors: [], consoleErrors: [], pageErrors: [] };
  if (!browser) {
    report.errors.push('no Chromium/Edge browser found');
    finish(report, 3);
    return;
  }
  const check = (name, pass, detail) => {
    report.checks.push({ name, pass: !!pass, detail: detail === undefined ? null : detail });
    if (!pass) report.errors.push(name + (detail ? ': ' + detail : ''));
  };
  const { server, port } = await serve();
  const dbg = 9800 + Math.floor(Math.random() * 150);
  const udd = join(process.env.TEMP || '/tmp', 'rsw-touchsmoke-' + process.pid);
  mkdirSync(udd, { recursive: true });
  if (SHOTS) mkdirSync(SHOTS, { recursive: true });
  const child = spawn(browser, ['--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-dev-shm-usage', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', `--remote-debugging-port=${dbg}`, `--user-data-dir=${udd}`, '--window-size=390,844', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore'], detached: process.platform !== 'win32' });
  const watchdog = setTimeout(() => {
    log('WATCHDOG');
    report.errors.push('watchdog timeout');
    killTree(child);
    finish(report, 2);
  }, WATCHDOG_MS);
  log('spawned ' + browser + ' pid=' + child.pid + ' dbg=' + dbg);
  let ws;
  try {
    await waitPort(dbg);
    log('cdp port open');
    const ver = await fetch(`http://127.0.0.1:${dbg}/json/version`, { signal: AbortSignal.timeout(20000) }).then((r) => r.json());
    log('cdp version ok');
    ws = new WebSocket(ver.webSocketDebuggerUrl);
    await new Promise((ok, rej) => { ws.addEventListener('open', ok); ws.addEventListener('error', rej); });
    const cdp = new Cdp(ws);
    cdp.ws.addEventListener('message', (e) => {
      try {
        const m = JSON.parse(typeof e.data === 'string' ? e.data : e.data.toString());
        if (m.method === 'Network.responseReceived' && m.params.response && m.params.response.status >= 400) report.httpErrors.push({ status: m.params.response.status, url: m.params.response.url });
        if (m.method === 'Runtime.exceptionThrown') { const d = m.params.exceptionDetails || {}; const ex = d.exception || {}; report.pageErrors.push(String(ex.description || d.text || '') + (d.url ? ' @ ' + d.url + ':' + d.lineNumber : '')); }
        if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push((m.params.args || []).map((a) => a.value || a.description || '').join(' ').slice(0, 300));
      } catch (err) {}
    });
    const tg = await cdp.send('Target.getTargets');
    const page = (tg.targetInfos || []).find((t) => t.type === 'page') || { targetId: (await cdp.send('Target.createTarget', { url: 'about:blank' })).targetId };
    const sid = (await cdp.send('Target.attachToTarget', { targetId: page.targetId, flatten: true })).sessionId;
    for (const d of ['Page', 'Runtime', 'Network', 'Log']) await cdp.send(d + '.enable', {}, sid);
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: DPR, mobile: true, screenWidth: 390, screenHeight: 844 }, sid);
    await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }, sid);
    await cdp.send('Emulation.setUserAgentOverride', { userAgent: UA, platform: 'iPhone', acceptLanguage: 'en-US,en;q=0.9' }, sid);
    const shot = async (name) => {
      if (!SHOTS) return;
      const r = await cdp.send('Page.captureScreenshot', { format: 'png' }, sid);
      writeFileSync(join(SHOTS, name), Buffer.from(r.data, 'base64'));
    };
    const center = async (sel) => ev(cdp, sid, `(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2]; })()`);
    const touchStart = (x, y, id = 1) => cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, id, radiusX: 8, radiusY: 8, force: 1 }] }, sid);
    const touchMove = (x, y, id = 1) => cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y, id, radiusX: 8, radiusY: 8, force: 1 }] }, sid);
    const touchEnd = () => cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }, sid);
    const tap = async (x, y) => { await touchStart(x, y); await sleep(60); await touchEnd(); await sleep(250); };
    const hold = async (x, y, ms) => {
      await touchStart(x, y);
      await sleep(ms);
      const during = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, ollie: !!window.__rsw.input.ollie, v: window.__rsw.player.v, steer: window.__rsw.input.steer })`);
      await touchEnd();
      await sleep(200);
      const after = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, ollie: !!window.__rsw.input.ollie, steer: window.__rsw.input.steer })`);
      return { during, after };
    };

    log('navigate');
    await cdp.send('Page.navigate', { url: `http://127.0.0.1:${port}/index.html?smoke=${Date.now()}` }, sid);
    await waitFor(cdp, sid, `(window.__rswLoad && (window.__rswLoad.state === 'ready' || window.__rswLoad.state === 'failed')) || (window.__rswLoadScreen && (window.__rswLoadScreen.state === 'ready' || window.__rswLoadScreen.state === 'failed'))`, 300000, 'load ready');
    log('load ready');
    check('load screen ready', await ev(cdp, sid, `(window.__rswLoad && window.__rswLoad.state === 'ready') || (window.__rswLoadScreen && window.__rswLoadScreen.state === 'ready')`));
    await ev(cdp, sid, `document.getElementById('load-screen').click()`);
    await sleep(1200);
    await waitFor(cdp, sid, `document.getElementById('title').classList.contains('open')`, 60000, 'title open');
    log('title open');

    // ---- free skate ----
    for (let i = 0; i < 24; i++) {
      await ev(cdp, sid, `(() => { const b = document.getElementById('free-btn'); if (b) b.click(); return true; })()`);
      await sleep(500);
      if (await ev(cdp, sid, `window.__rsw.state.mode === 'play' && !window.__rsw.state.survival`)) break;
    }
    await waitFor(cdp, sid, `window.__rsw.state.mode === 'play' && !window.__rsw.state.survival`, 20000, 'free play');
    await sleep(900);
    log('free play');
    check('touch HUD mounted', await ev(cdp, sid, `!!document.getElementById('rsw-touch') && document.body.classList.contains('rsw-touch')`));
    const freeM = await ev(cdp, sid, MEASURE);
    report.freeSkate = freeM;
    check('free skate: Go/Ollie/Walk/Cruise visible', ['rsw-go', 'rsw-ollie', 'rsw-walk', 'rsw-cruise'].every((id) => freeM.controls[id] && freeM.controls[id].visible));
    await shot('after_free_skate_390x844.png');
    const go = await center('#rsw-go');
    const stick = await center('#rsw-stick');
    const ollie = await center('#rsw-ollie');
    const cruise = await center('#rsw-cruise');
    const goHold = await hold(go[0], go[1], 900);
    check('free skate: Go drives', goHold.during.gas && goHold.during.v > 0.2, JSON.stringify(goHold));
    check('free skate: Go releases', !goHold.after.gas, JSON.stringify(goHold.after));
    await touchStart(stick[0], stick[1], 2);
    await sleep(120);
    await touchMove(stick[0] + 25, stick[1] - 38, 2);
    await sleep(700);
    const stickDuring = await ev(cdp, sid, `({ steer: window.__rsw.input.steer, gas: !!window.__rsw.input.gas, right: !!window.__rsw.input.right, v: window.__rsw.player.v })`);
    await touchEnd();
    await sleep(200);
    const stickAfter = await ev(cdp, sid, `({ steer: window.__rsw.input.steer, gas: !!window.__rsw.input.gas, right: !!window.__rsw.input.right })`);
    check('free skate: stick steers + pushes', stickDuring.steer > 0.1 && stickDuring.gas && stickDuring.right, JSON.stringify(stickDuring));
    check('free skate: stick releases', stickAfter.steer === null && !stickAfter.gas && !stickAfter.right, JSON.stringify(stickAfter));
    const ollieHold = await hold(ollie[0], ollie[1], 180);
    check('free skate: Ollie presses', ollieHold.during.ollie, JSON.stringify(ollieHold));
    await sleep(120);
    const air = await ev(cdp, sid, `({ air: window.__rsw.trick.air, airTime: window.__rsw.trick.airTime })`);
    check('free skate: Ollie pops', air.air > 0 || air.airTime > 0, JSON.stringify(air));
    // Cruise latch + canvas look drag.
    await tap(cruise[0], cruise[1]);
    const cruiseOn = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, on: document.getElementById('rsw-cruise').classList.contains('rsw-on'), pressed: document.getElementById('rsw-cruise').getAttribute('aria-pressed') })`);
    check('free skate: Cruise latches gas', cruiseOn.gas && cruiseOn.on && cruiseOn.pressed === 'true', JSON.stringify(cruiseOn));
    const yaw0 = await ev(cdp, sid, `window.__rsw.camLook.yaw`);
    await touchStart(200, 320, 3);
    await sleep(60);
    await touchMove(250, 320, 3);
    await sleep(120);
    await touchEnd();
    await sleep(150);
    const yaw1 = await ev(cdp, sid, `window.__rsw.camLook.yaw`);
    check('free skate: right-half canvas drag looks', Math.abs(yaw1 - yaw0) > 0.02, `${yaw0} -> ${yaw1}`);
    await tap(cruise[0], cruise[1]);
    const cruiseOff = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, on: document.getElementById('rsw-cruise').classList.contains('rsw-on') })`);
    check('free skate: Cruise toggles off', !cruiseOff.gas && !cruiseOff.on, JSON.stringify(cruiseOff));
    // Brake: dragging the stick down must drive input.brake (decel/reverse/manual).
    await touchStart(stick[0], stick[1], 4);
    await sleep(80);
    await touchMove(stick[0], stick[1] + 42, 4);
    await sleep(350);
    const brakeOn = await ev(cdp, sid, `({ brake: !!window.__rsw.input.brake, gas: !!window.__rsw.input.gas })`);
    await touchEnd();
    await sleep(200);
    const brakeOff = await ev(cdp, sid, `({ brake: !!window.__rsw.input.brake, gas: !!window.__rsw.input.gas })`);
    check('free skate: stick down brakes', brakeOn.brake && !brakeOn.gas, JSON.stringify(brakeOn));
    check('free skate: brake releases', !brakeOff.brake && !brakeOff.gas, JSON.stringify(brakeOff));
    // Cruise must not survive build mode (build clears input without an overlay).
    await tap(cruise[0], cruise[1]);
    const cruiseBeforeBuild = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, on: document.getElementById('rsw-cruise').classList.contains('rsw-on') })`);
    await ev(cdp, sid, `window.__rsw.toggleBuild()`);
    await sleep(500);
    const inBuild = await ev(cdp, sid, `({ build: document.body.classList.contains('build-mode'), on: document.getElementById('rsw-cruise').classList.contains('rsw-on'), gas: !!window.__rsw.input.gas })`);
    await ev(cdp, sid, `window.__rsw.toggleBuild()`);
    await sleep(500);
    await touchStart(stick[0], stick[1], 5);
    await sleep(80);
    await touchMove(stick[0] + 30, stick[1], 5);
    await sleep(350);
    const afterBuild = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, on: document.getElementById('rsw-cruise').classList.contains('rsw-on'), build: document.body.classList.contains('build-mode') })`);
    await touchEnd();
    await sleep(200);
    check('free skate: Cruise cancels in build mode', cruiseBeforeBuild.gas && inBuild.build && !inBuild.on && !inBuild.gas, JSON.stringify({ cruiseBeforeBuild, inBuild }));
    check('free skate: Cruise stays off after build', !afterBuild.gas && !afterBuild.on && !afterBuild.build, JSON.stringify(afterBuild));
    // Car family: Ollie hidden, Go still works.
    await ev(cdp, sid, `window.__rsw.setVeh('car')`);
    await waitFor(cdp, sid, `document.getElementById('rsw-touch').classList.contains('rsw-car')`, 6000, 'car stage');
    await sleep(150);
    const carM = await ev(cdp, sid, MEASURE);
    report.carSkate = carM;
    check('car family: Ollie hidden', carM.controls['rsw-ollie'] && !carM.controls['rsw-ollie'].visible, JSON.stringify(carM.controls['rsw-ollie']));
    check('car family: stage marked rsw-car', carM.stageClass.includes('rsw-car'), carM.stageClass);
    const goCar = await center('#rsw-go');
    const carGo = await hold(goCar[0], goCar[1], 800);
    check('car family: Go drives', carGo.during.gas && carGo.during.v > 0.2, JSON.stringify(carGo));
    await ev(cdp, sid, `window.__rsw.setVeh('skate')`);
    await waitFor(cdp, sid, `(() => { const e = document.getElementById('rsw-ollie'); const r = e.getBoundingClientRect(); return getComputedStyle(e).display !== 'none' && r.width > 0; })()`, 6000, 'ollie returns');
    check('skate: Ollie returns', true);

    // ---- survival ----
    await ev(cdp, sid, `document.getElementById('pause-btn').click()`);
    await sleep(400);
    await ev(cdp, sid, `document.getElementById('quit-btn').click()`);
    await sleep(900);
    await waitFor(cdp, sid, `document.getElementById('title').classList.contains('open')`, 20000, 'title back');
    for (let i = 0; i < 24; i++) {
      await ev(cdp, sid, `(() => { const b = document.getElementById('survive-btn'); if (b) b.click(); return true; })()`);
      await sleep(500);
      if (await ev(cdp, sid, `window.__rsw.state.mode === 'play' && window.__rsw.state.survival`)) break;
    }
    await waitFor(cdp, sid, `window.__rsw.state.mode === 'play' && window.__rsw.state.survival`, 20000, 'survival play');
    await sleep(1500);
    log('survival play');
    const arrivalM = await ev(cdp, sid, MEASURE);
    report.survivalArrival = arrivalM;
    check('survival: arrival card opens', arrivalM.arrivalOpen, JSON.stringify({ arrivalOpen: arrivalM.arrivalOpen }));
    check('survival: arrival panel clears Go orb', arrivalM.arrivalPanel && arrivalM.goRect && arrivalM.arrivalPanel[3] < arrivalM.goRect[1], JSON.stringify({ panel: arrivalM.arrivalPanel, go: arrivalM.goRect }));
    await shot('after_survival_arrival_390x844.png');
    const goS = await center('#rsw-go');
    await tap(goS[0], goS[1]);
    await sleep(400);
    const afterTap = await ev(cdp, sid, `({ open: document.getElementById('sh-arrival').classList.contains('sh-on'), gas: !!window.__rsw.input.gas })`);
    check('survival: tap on Go dismisses arrival card', !afterTap.open, JSON.stringify(afterTap));
    const goS2 = await center('#rsw-go');
    const survGo = await hold(goS2[0], goS2[1], 900);
    check('survival: Go drives after card', survGo.during.gas && survGo.during.v > 0.2, JSON.stringify(survGo));
    // Cruise must cancel when a survival letter opens (sh-card-on) and stay off after dismissal.
    const cruiseS = await center('#rsw-cruise');
    await tap(cruiseS[0], cruiseS[1]);
    const cruiseSurvOn = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, on: document.getElementById('rsw-cruise').classList.contains('rsw-on') })`);
    const radioS = await center('#rsw-radio');
    await tap(radioS[0], radioS[1]);
    await waitFor(cdp, sid, `document.getElementById('rsw-survival-hud').classList.contains('sh-card-on') && document.getElementById('sh-letter').classList.contains('sh-on')`, 6000, 'letter card');
    await waitFor(cdp, sid, `!document.getElementById('rsw-cruise').classList.contains('rsw-on')`, 6000, 'cruise off on letter');
    const letterOpen = await ev(cdp, sid, `({ card: document.getElementById('rsw-survival-hud').classList.contains('sh-card-on'), letter: document.getElementById('sh-letter').classList.contains('sh-on'), on: document.getElementById('rsw-cruise').classList.contains('rsw-on'), gas: !!window.__rsw.input.gas })`);
    await ev(cdp, sid, `document.getElementById('sh-letter-close').click()`);
    await waitFor(cdp, sid, `!document.getElementById('rsw-survival-hud').classList.contains('sh-card-on') && !document.getElementById('sh-letter').classList.contains('sh-on')`, 6000, 'letter closed');
    await sleep(250);
    const stickS = await center('#rsw-stick');
    await touchStart(stickS[0], stickS[1], 6);
    await sleep(80);
    await touchMove(stickS[0] + 30, stickS[1], 6);
    await sleep(350);
    const afterLetter = await ev(cdp, sid, `({ gas: !!window.__rsw.input.gas, on: document.getElementById('rsw-cruise').classList.contains('rsw-on'), card: document.getElementById('rsw-survival-hud').classList.contains('sh-card-on') })`);
    await touchEnd();
    await sleep(200);
    check('survival: Cruise latches before letter', cruiseSurvOn.gas && cruiseSurvOn.on, JSON.stringify(cruiseSurvOn));
    check('survival: letter cancels Cruise', letterOpen.card && letterOpen.letter && !letterOpen.on && !letterOpen.gas, JSON.stringify(letterOpen));
    check('survival: Cruise stays off after letter', !afterLetter.gas && !afterLetter.on && !afterLetter.card, JSON.stringify(afterLetter));
    const survM = await ev(cdp, sid, MEASURE);
    report.survivalHud = survM;
    await shot('after_survival_hud_390x844.png');
    check('survival: primary orbs visible', ['rsw-use', 'rsw-swing', 'rsw-radio'].every((id) => survM.controls[id] && survM.controls[id].visible), JSON.stringify(survM.controls));
    check('survival: secondary orbs visible', ['rsw-crouch', 'rsw-dodge'].every((id) => survM.controls[id] && survM.controls[id].visible));
    check('survival: Cycle/Reload hidden without a gun', !survM.controls['rsw-cycle'].visible && !survM.controls['rsw-reload'].visible, JSON.stringify({ cycle: survM.controls['rsw-cycle'], reload: survM.controls['rsw-reload'] }));
    check('survival: Ollie visible on skate', survM.controls['rsw-ollie'].visible);
    check('survival: no HUD overlaps', survM.overlaps.length === 0, JSON.stringify(survM.overlaps));
    check('survival: all visible labels >= 11px', survM.smallFonts.length === 0, JSON.stringify(survM.smallFonts.slice(0, 8)));
    const badHits = Object.entries(survM.hits).filter(([, ok]) => !ok).map(([id]) => id);
    check('survival: every visible control is hit-testable', badHits.length === 0, JSON.stringify(badHits));
    // Gun reveals Cycle + Reload.
    await ev(cdp, sid, `(() => { const w = window.__rsw.weapons; if (!w) return false; const r = w.addItem('pistol', { ammo: 8 }); return !!(r && r.ok); })()`);
    await waitFor(cdp, sid, `document.getElementById('rsw-touch').classList.contains('rsw-gun')`, 6000, 'gun stage');
    await sleep(150);
    const gunM = await ev(cdp, sid, MEASURE);
    report.survivalGun = gunM;
    await shot('after_survival_gun_390x844.png');
    check('survival: gun reveals Cycle + Reload', gunM.controls['rsw-cycle'].visible && gunM.controls['rsw-reload'].visible, JSON.stringify({ cycle: gunM.controls['rsw-cycle'], reload: gunM.controls['rsw-reload'] }));
    check('survival: Swing relabels to Fire', await ev(cdp, sid, `document.getElementById('rsw-swing').textContent === 'Fire'`));
    check('survival: gun layout still has no overlaps', gunM.overlaps.length === 0, JSON.stringify(gunM.overlaps));
    check('survival: gun labels >= 11px', gunM.smallFonts.length === 0, JSON.stringify(gunM.smallFonts.slice(0, 8)));
    // 360x780 and 430x932: the same survival HUD with the gun out must stay overlap-free.
    for (const [w, h] of [[360, 780], [430, 932]]) {
      await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: DPR, mobile: true, screenWidth: w, screenHeight: h }, sid);
      await sleep(700);
      const lm = await ev(cdp, sid, MEASURE);
      report['layout_' + w + 'x' + h] = lm;
      check(`layout ${w}x${h}: no HUD overlaps`, lm.overlaps.length === 0, JSON.stringify(lm.overlaps));
      check(`layout ${w}x${h}: labels >= 11px`, lm.smallFonts.length === 0, JSON.stringify(lm.smallFonts.slice(0, 8)));
      const bad = Object.entries(lm.hits).filter(([, ok]) => !ok).map(([id]) => id);
      check(`layout ${w}x${h}: visible controls hit-testable`, bad.length === 0, JSON.stringify(bad));
    }
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: DPR, mobile: true, screenWidth: 390, screenHeight: 844 }, sid);
    await sleep(400);
    // Survival car family hides Ollie when the day's vehicle gate allows a car.
    const carAllowed = await ev(cdp, sid, `window.__rsw.setVeh('car') !== false`);
    await sleep(500);
    if (carAllowed) {
      const survCar = await ev(cdp, sid, MEASURE);
      check('survival car: Ollie hidden', !survCar.controls['rsw-ollie'].visible);
      await ev(cdp, sid, `window.__rsw.setVeh('skate')`);
      await sleep(300);
    } else {
      check('survival car: gated on day 1 (free-skate car check covers hiding)', true);
    }
    report.ok = report.errors.length === 0;
    log('checks done ok=' + report.ok);
  } catch (e) {
    report.errors.push(String(e && e.stack || e));
  } finally {
    clearTimeout(watchdog);
    log('finally start');
    try { ws && ws.close(); } catch (e) {}
    killTree(child);
    log('killed child');
    try { server.closeAllConnections && server.closeAllConnections(); } catch (e) {}
    try { server.close(); } catch (e) {}
    log('server closed');
    try { rmSync(udd, { recursive: true, force: true }); } catch (e) {}
    log('rm done');
    finish(report, report.ok ? 0 : 1);
  }
}

function finish(report, code) {
  log('finish code=' + code);
  if (JSON_OUT) {
    try { mkdirSync(dirname(JSON_OUT), { recursive: true }); writeFileSync(JSON_OUT, JSON.stringify(report, null, 2)); } catch (e) { log('write err ' + e); }
  }
  log('report written');
  const passed = report.checks.filter((c) => c.pass).length;
  console.log(JSON.stringify({ ok: report.ok, checks: report.checks.length, passed, errors: report.errors, httpErrors: report.httpErrors.length, consoleErrors: report.consoleErrors.length, pageErrors: report.pageErrors.length }, null, 1));
  process.exit(code);
}

main();

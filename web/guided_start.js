// Guided start for a brand-new Survival run.
//
// One short objective at a time, top-centre on the phone HUD, with a world
// marker and an arrow. Steps finish by themselves with one short confirmation.
// State lives in its own key (rsw.guide.v1); base, raid and survival stores are
// read-only from here.
// F12 (v4): the guide folds into the story/mission plate. While a story beat or
// a mission owns the plate the guide shows no line, no chip and no marker; its
// own plate survives only for free roam after the early arc. v4 also saves the
// control-taught flags (stick, go, use, sneak, dodge, build) once each.

import { CAR_PARTS, STARTER_CAR_HOME } from './starter_car.js';
import { collapseStaticClone } from './static_batch.js';

export const GUIDE_STORAGE_KEY = 'rsw.guide.v1';
// v2 inserted the four car-parts beats after 'build' (indices 5-8), so a
// v1 save at step >= 5 shifts by 4 on load: morning/church/strip/done
// keep meaning exactly what they meant, nobody replays or skips a beat.
// v3 moves 'morning' ahead of the sedan parts: day 1 ends at the barricade
// and the radio call, the sedan is a day-2 job. A v2 save is remapped by id.
export const GUIDE_STATE_VERSION = 4;
// Controls taught once each by a 1.5 s highlight on the real on-screen button.
export const GUIDE_TAUGHT_IDS = Object.freeze(['stick', 'go', 'use', 'sneak', 'dodge', 'build']);
export const GUIDE_HOME_SITE_ID = 'turner-1205-white-house';
const V2_TO_V3_STEP = [0, 1, 2, 3, 4, 6, 7, 8, 9, 5, 10, 11, 12];
const CAR_PART_STEP_IDS = Object.freeze({
  'car-tire': 'tire', 'car-battery': 'battery', 'car-fuel': 'fuel',
});

export const GUIDE_STEPS = [
  { id: 'board',   text: 'Grab your board' },
  { id: 'loot',    text: 'Find a loot spot' },
  { id: 'home',    text: 'Ride to the white house at 1205' },
  { id: 'claim',   text: 'Claim the white house at 1205' },
  { id: 'build',   text: 'Barricade the front door' },
  { id: 'morning', text: 'Survive until morning' },
  { id: 'car-tire',    text: 'Sedan part 1/3: spare tire in the barn beside 1205' },
  { id: 'car-battery', text: 'Sedan part 2/3: battery in the garage north-east of 1295' },
  { id: 'car-fuel',    text: 'Sedan part 3/3: fuel can in the shed up Turner Lindsey' },
  { id: 'car-install', text: 'Install the parts in the sedan at 1295' },
  { id: 'church', text: 'Ride to First Light Chapel' },
  { id: 'strip', text: 'Push on to The Strip' },
];
export const GUIDE_DESTINATIONS = Object.freeze({
  church: Object.freeze({ x: 1065, y: -1091, radius: 50, name: 'First Light Chapel' }), // west of Turner Lane; radius reaches the road
  strip: Object.freeze({ x: 2180, y: -2650, radius: 45, name: 'The Strip' }),
});

export const GUIDE_HINTS = {
  board: 'Walk to the board. Step on it.',
  loot: 'First cache by the 1295 drive. Tap Use.',
  home: 'Follow Turner Lindsey about 140 m to 1205. Pass The Leaning Oak on your right.',
  claim: 'Stand on the white house lot. Tap the gold lot button: Claim this lot (or Move base here if you still have the old lot).',
  build: 'Tap Build base, then Barricade on the front door (or place a wall and door).',
  'car-tire': 'The sedan at 1295 is locked until it has a spare tire, a battery and fuel. The tire is inside the barn beside the white house. Tap Use at the barn.',
  'car-battery': 'Battery inside the garage north-east of 1295, across Turner Lindsey. Skate there, tap Use at the garage.',
  'car-fuel': 'Fuel can inside the small shed up Turner Lindsey, north of 1295. Tap Use at the shed.',
  'car-install': 'Back to the sedan in the 1295 drive. Tap Use beside it to install each part. The third one turns the key.',
  morning: 'Stay alive until dawn.',
  church: 'Follow Turner Lindsey to the real church at 51 Turner Lindsey. Bike is faster than the board now.',
  strip: 'Expeditions can span nights. Lee Street is a forward stash on the way.',
};

// While a story stage is active the story owns the objective plate. The guide
// then shows only this short hint chip: no step number, no arrow, no distance.
export const GUIDE_CHIPS = {
  board: 'Step on the board ahead',
  loot: 'Tap Use at the first cache by the 1295 drive',
  home: 'Ride to the white house at 1205',
  claim: 'Tap Claim this lot',
  build: 'Tap Build base, then Barricade the front door',
  morning: 'Stay alive until dawn',
  'car-tire': 'Sedan part 1/3: tire in the barn',
  'car-battery': 'Sedan part 2/3: battery in the garage',
  'car-fuel': 'Sedan part 3/3: fuel can in the shed',
  'car-install': 'Install the parts in the sedan at 1295',
  church: 'Ride to First Light Chapel',
  strip: 'Push on to The Strip',
};

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

export function pointInPoly(x, y, pts) {
  if (!Array.isArray(pts) || pts.length < 3) return false;
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = Number(pts[i][0]), yi = Number(pts[i][1]);
    const xj = Number(pts[j][0]), yj = Number(pts[j][1]);
    if (!finite(xi) || !finite(yi) || !finite(xj) || !finite(yj)) continue;
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

function distToSegment(px, py, ax, ay, bx, by) {
  const ex = bx - ax, ey = by - ay;
  const l2 = ex * ex + ey * ey || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - ax) * ex + (py - ay) * ey) / l2));
  return Math.hypot(px - (ax + ex * t), py - (ay + ey * t));
}

export function polygonDist(x, y, poly) {
  if (!Array.isArray(poly) || poly.length < 3) return Infinity;
  if (pointInPoly(x, y, poly)) return 0;
  let best = Infinity;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const d = distToSegment(x, y, Number(a[0]), Number(a[1]), Number(b[0]), Number(b[1]));
    if (d < best) best = d;
  }
  return best;
}

export function siteCenter(site) {
  if (!site) return null;
  if (Array.isArray(site.centre_m) && finite(Number(site.centre_m[0])) && finite(Number(site.centre_m[1]))) {
    return { x: Number(site.centre_m[0]), y: Number(site.centre_m[1]) };
  }
  const poly = site.polygon_m;
  if (Array.isArray(poly) && poly.length) {
    let sx = 0, sy = 0, n = 0;
    for (const p of poly) {
      const x = Number(p[0]), y = Number(p[1]);
      if (finite(x) && finite(y)) { sx += x; sy += y; n++; }
    }
    if (n) return { x: sx / n, y: sy / n };
  }
  return null;
}

export function nearestSite(sites, x, y) {
  let best = null, bestD = Infinity;
  for (const s of (sites || [])) {
    if (!s || !s.id) continue;
    const c = siteCenter(s);
    if (!c) continue;
    const polyD = Array.isArray(s.polygon_m) ? polygonDist(x, y, s.polygon_m) : Infinity;
    const d = finite(polyD) ? polyD : Math.hypot(c.x - x, c.y - y);
    if (d < bestD) { bestD = d; best = s; }
  }
  return best;
}

export function sanitizeGuideState(raw) {
  const s = raw && typeof raw === 'object' ? raw : {};
  let step = Math.round(Number(s.step));
  if (!Number.isFinite(step)) step = 0;
  // v1 -> v2: the car-parts beats were inserted at index 5.
  if (Number(s.v) < 2 && step >= 5) step += 4;
  // v2 -> v3: 'morning' moved ahead of the four sedan-part beats.
  if (Number(s.v) < 3) step = V2_TO_V3_STEP[Math.max(0, Math.min(12, step))] ?? step;
  step = Math.max(0, Math.min(GUIDE_STEPS.length, step));
  const day = Math.round(Number(s.armedDay));
  // v3 -> v4: control-taught flags. An old save already knows the controls, so
  // every control starts taught; only a fresh v4 save teaches them.
  let taught;
  if (s.taught && typeof s.taught === 'object') {
    taught = {};
    for (const id of GUIDE_TAUGHT_IDS) taught[id] = s.taught[id] === true;
  } else {
    taught = {};
    const legacy = Number(s.v) < 4;
    for (const id of GUIDE_TAUGHT_IDS) taught[id] = legacy;
  }
  return {
    v: GUIDE_STATE_VERSION,
    step,
    homeSiteId: typeof s.homeSiteId === 'string' && s.homeSiteId ? s.homeSiteId : null,
    armedDay: Number.isFinite(day) && day > 0 ? day : null,
    // True only for a save that began the guided start: it keeps the old
    // objective chain's HUD/toasts off even after the guide is finished.
    owns: s.owns === true,
    taught,
  };
}

function readState(storage) {
  if (!storage) return null;
  try {
    const raw = storage.getItem(GUIDE_STORAGE_KEY);
    if (!raw) return null;
    return sanitizeGuideState(JSON.parse(raw));
  } catch (e) { return null; }
}

const STYLE = `
#guide-hud{position:fixed;left:50%;top:calc(98px + env(safe-area-inset-top,0px));transform:translateX(-50%);width:min(92vw,380px);box-sizing:border-box;display:none;align-items:center;gap:8px;padding:0 5px 0 6px;border-radius:14px;background:rgba(12,16,20,.82);border:1px solid rgba(255,190,70,.62);box-shadow:0 4px 16px rgba(0,0,0,.38);color:#f7f3ea;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;pointer-events:none;z-index:8;min-height:46px;}
#guide-hud.guide-on{display:flex;}
/* F12: no hint chip and no guide-hint class. While the story or a mission
   owns the plate the guide panel is fully hidden (one objective line). */
#guide-arrow{flex:0 0 30px;width:30px;height:30px;border-radius:50%;background:#ffbe46;color:#20180a;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:900;line-height:1;box-shadow:0 0 10px rgba(255,190,70,.4);will-change:transform;}
#guide-main{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px;text-align:left;}
#guide-text{font-size:13px;font-weight:800;line-height:1.15;letter-spacing:.1px;color:#fff7e6;overflow-wrap:break-word;}
#guide-meta{font-size:10.5px;font-weight:700;line-height:1.1;color:#ffd88a;letter-spacing:.2px;white-space:nowrap;}
#guide-help{flex:0 0 44px;width:44px;height:44px;min-width:44px;min-height:44px;padding:0;margin:0;border-radius:50%;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);color:#f7f3ea;font:800 16px/1 system-ui,-apple-system,sans-serif;pointer-events:auto;touch-action:manipulation;cursor:pointer;display:flex;align-items:center;justify-content:center;}
#guide-help:active{background:rgba(255,190,70,.35);}
#guide-hud.guide-pulse{animation:guidePulse .6s ease;}
body:has(.overlay.open) #guide-hud,body:has(#rsw-survival-hud .sh-arrival.sh-on) #guide-hud,body:has(#rsw-survival-hud .sh-letter.sh-on) #guide-hud,body.photo-mode #guide-hud{opacity:0 !important;visibility:hidden !important;}
body.guide-claim-step #bb-action[data-mode="claim"]{outline:2px solid #ffe19a !important;outline-offset:2px;box-shadow:0 0 24px rgba(255,190,70,.9) !important;}
body.guide-build-step #bb-action[data-mode="own"]{outline:2px solid #ffe19a !important;outline-offset:2px;animation:guideBuildPulse 1.05s ease-in-out infinite !important;}
body.guide-build-step #pause-build-btn{outline:2px solid #ffe19a !important;outline-offset:2px;animation:guideBuildPulse 1.05s ease-in-out infinite !important;}
body.guide-build-step #bb-panel .bb-tile[data-type="floor"],body.guide-build-step #bb-panel .bb-tile[data-type="wall"],body.guide-build-step #bb-panel .bb-tile[data-type="door"]{border-color:#ffbe46 !important;box-shadow:0 0 0 1px #ffbe46 inset,0 0 12px rgba(255,190,70,.35) !important;}
body.guide-build-step #bb-house-row{border-radius:12px;box-shadow:0 0 0 2px #ffbe46,0 0 16px rgba(255,190,70,.45);}
@keyframes guidePulse{0%{transform:translateX(-50%) scale(1);}35%{transform:translateX(-50%) scale(1.045);}100%{transform:translateX(-50%) scale(1);}}
@keyframes guideBuildPulse{0%,100%{box-shadow:0 0 0 2px rgba(255,190,70,.7),0 0 12px rgba(255,190,70,.45);}50%{box-shadow:0 0 0 3px #ffe19a,0 0 28px rgba(255,190,70,.95);}}
@media (prefers-reduced-motion: reduce){
  #guide-hud.guide-pulse,body.guide-build-step #bb-action[data-mode="own"],body.guide-build-step #pause-build-btn{animation:none !important;}
}
`;

export function createGuidedStart(opts) {
  const THREE = opts.THREE;
  const scene = opts.scene;
  const camera = opts.camera;
  const storage = opts.storage || null;

  let state;
  const stored = readState(storage);
  if (stored) state = stored;
  else {
    // An existing save keeps the old HUD chain; only a new player sees the guide.
    let prior = false;
    try { prior = !!(opts.hasPriorProgress && opts.hasPriorProgress()); } catch (e) { prior = false; }
    const legacyTaught = {};
    for (const id of GUIDE_TAUGHT_IDS) legacyTaught[id] = true;
    state = sanitizeGuideState(prior
      ? { v: GUIDE_STATE_VERSION, step: GUIDE_STEPS.length, owns: false, taught: legacyTaught }
      : { v: GUIDE_STATE_VERSION, step: 0, owns: true, taught: {} });
  }
  const save = () => {
    try { if (storage) storage.setItem(GUIDE_STORAGE_KEY, JSON.stringify(state)); } catch (e) { /* in-memory only */ }
  };
  if (!stored) save();

  // ---------------------------------------------------------------- DOM ----
  let styleEl = document.getElementById('rsw-guide-style');
  if (!styleEl) {
    styleEl = document.createElement('style');
    styleEl.id = 'rsw-guide-style';
    styleEl.textContent = STYLE;
    document.head.appendChild(styleEl);
  }
  let panel = document.getElementById('guide-hud');
  if (!panel) {
    panel = document.createElement('div');
    panel.id = 'guide-hud';
    panel.setAttribute('role', 'status');
    panel.setAttribute('aria-live', 'polite');
    const arrow = document.createElement('span');
    arrow.id = 'guide-arrow';
    arrow.setAttribute('aria-hidden', 'true');
    arrow.innerHTML = '<svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true" focusable="false"><path d="M10 1.5 L15.6 8.6 L12.1 8.6 L12.1 18.5 L7.9 18.5 L7.9 8.6 L4.4 8.6 Z" fill="currentColor"/></svg>';
    const main = document.createElement('span');
    main.id = 'guide-main';
    const textEl = document.createElement('span');
    textEl.id = 'guide-text';
    const metaEl = document.createElement('span');
    metaEl.id = 'guide-meta';
    main.appendChild(textEl);
    main.appendChild(metaEl);
    const help = document.createElement('button');
    help.id = 'guide-help';
    help.type = 'button';
    help.textContent = '?';
    help.title = 'Show this goal again';
    help.setAttribute('aria-label', 'Show this goal again');
    panel.appendChild(arrow);
    panel.appendChild(main);
    panel.appendChild(help);
    document.body.appendChild(panel);
  }
  const arrowEl = panel.querySelector('#guide-arrow');
  const textEl = panel.querySelector('#guide-text');
  const metaEl = panel.querySelector('#guide-meta');
  const helpBtn = panel.querySelector('#guide-help');

  // ------------------------------------------------------------- marker ----
  const marker = new THREE.Group();
  marker.name = 'guide-marker';
  marker.visible = false;
  const beamMat = new THREE.MeshBasicMaterial({
    color: 0xffbe46, transparent: true, opacity: 0.28, depthWrite: false,
    depthTest: false, side: THREE.DoubleSide,
  });
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 16, 8, 1, true), beamMat);
  beam.position.y = 8;
  beam.renderOrder = 985;
  marker.add(beam);
  const ringMat = new THREE.MeshBasicMaterial({
    color: 0xffcf66, transparent: true, opacity: 0.85, depthWrite: false,
    depthTest: false, side: THREE.DoubleSide,
  });
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.66, 28), ringMat);
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = 0.08;
  ring.renderOrder = 986;
  marker.add(ring);
  const gemMat = new THREE.MeshBasicMaterial({ color: 0xffd36e, depthWrite: false, depthTest: false });
  const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.18, 0), gemMat);
  gem.position.y = 2.3;
  gem.renderOrder = 987;
  marker.add(gem);
  scene.add(marker);

  // ---------------------------------------------------------- board prop ---
  const boardGroup = new THREE.Group();
  boardGroup.name = 'guide-board';
  boardGroup.visible = false;
  scene.add(boardGroup);
  let boardPoint = null;
  let boardFilled = false;

  function fillBoard() {
    if (boardFilled) return;
    const tpl = opts.getBoardTemplate ? opts.getBoardTemplate() : null;
    if (tpl && typeof tpl.clone === 'function') {
      const copy = collapseStaticClone(tpl.clone(true));
      copy.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      boardGroup.add(copy);
    } else {
      // Tiny fallback so step 0 still has a visible board if a GLB failed.
      const deck = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.045, 0.23),
        new THREE.MeshLambertMaterial({ color: 0xc2452a }));
      deck.position.y = 0.12;
      boardGroup.add(deck);
      for (const sx of [-0.27, 0.27]) {
        for (const sz of [-0.13, 0.13]) {
          const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.05, 8),
            new THREE.MeshLambertMaterial({ color: 0x161a1c }));
          wheel.rotation.x = Math.PI / 2;
          wheel.position.set(sx, 0.06, sz);
          boardGroup.add(wheel);
        }
      }
    }
    boardFilled = true;
  }

  function placeBoard() {
    if (!boardPoint) return;
    fillBoard();
    const gy = opts.groundHeight ? opts.groundHeight(boardPoint.x, boardPoint.y) : 0;
    const y = finite(gy) ? gy : 0;
    boardGroup.position.set(boardPoint.x, y + 0.02, -boardPoint.y);
    boardGroup.rotation.set(0, 0.72, 0);
  }
  function showBoard(on) { boardGroup.visible = !!(on && boardFilled); }

  // ------------------------------------------------------------- runtime ---
  let elapsed = 0;
  let cooldown = 0;
  let target = null;
  let targetTimer = 0;
  let lootBaseline = null;
  let pulseTimer = null;
  let visible = false;
  let lastStepShown = -1;

  const active = () => state.step < GUIDE_STEPS.length;
  const currentStep = () => (active() ? GUIDE_STEPS[state.step] : null);
  const currentText = () => (active() ? GUIDE_STEPS[state.step].text : '');
  const getDay = () => {
    const d = opts.getDay ? Number(opts.getDay()) : 1;
    return finite(d) && d > 0 ? Math.round(d) : 1;
  };
  const player = () => opts.getPlayer() || { x: 0, y: 0 };
  const groundAt = (x, y) => {
    let g = 0;
    try { g = opts.groundHeight ? Number(opts.groundHeight(x, y)) : 0; } catch (e) { g = 0; }
    return finite(g) ? g : 0;
  };

  function pulsePanel() {
    panel.classList.remove('guide-pulse');
    void panel.offsetWidth;
    panel.classList.add('guide-pulse');
    if (pulseTimer) clearTimeout(pulseTimer);
    pulseTimer = setTimeout(() => { panel.classList.remove('guide-pulse'); pulseTimer = null; }, 650);
  }

  function currentEmptySet() {
    try {
      const nodes = opts.getLoot ? opts.getLoot().nodes() : [];
      return new Set(nodes.filter(n => n && n.empty).map(n => n.index));
    } catch (e) { return new Set(); }
  }

  function nearestLoot() {
    const loot = opts.getLoot ? opts.getLoot() : null;
    const nodes = loot ? loot.nodes() : [];
    const p = player();
    let best = null, bestD = Infinity;
    for (const n of nodes) {
      if (!n || n.empty) continue;
      const d = Math.hypot(n.x - p.x, n.y - p.y);
      if (d < bestD) { bestD = d; best = n; }
    }
    return best;
  }

  function siteById(id) {
    if (!id) return null;
    const sites = opts.getSites ? opts.getSites() : [];
    return sites.find(s => s && s.id === id) || null;
  }

  // B2: the white house at 1205 is the home lot. The profile's legacy base
  // (lee-st-house) or an old claim never resolves the guide's home.
  function resolveSite() {
    const homeLot = siteById(GUIDE_HOME_SITE_ID);
    if (homeLot) {
      if (state.homeSiteId !== GUIDE_HOME_SITE_ID) { state.homeSiteId = GUIDE_HOME_SITE_ID; save(); }
      return homeLot;
    }
    const claimed = opts.getClaimedSiteId ? opts.getClaimedSiteId() : null;
    if (claimed) {
      const s = siteById(claimed);
      if (s) {
        if (state.homeSiteId !== claimed) { state.homeSiteId = claimed; save(); }
        return s;
      }
    }
    if (state.homeSiteId) {
      const s = siteById(state.homeSiteId);
      if (s) return s;
    }
    const preferredId = opts.preferredSiteId || (typeof opts.getHouse === 'function' && opts.getHouse() ? opts.getHouse().siteId : null);
    if (preferredId) {
      const ps = siteById(preferredId);
      if (ps) {
        state.homeSiteId = preferredId;
        save();
        return ps;
      }
    }
    const p = player();
    const sites = opts.getSites ? opts.getSites() : [];
    const best = nearestSite(sites, p.x, p.y);
    if (best) {
      state.homeSiteId = best.id;
      save();
      return best;
    }
    return null;
  }

  function homeSite() {
    if (state.step !== 2 && state.step !== 3 && state.step !== 4) return null;
    return resolveSite();
  }

  // F12: the guide shows its own plate only in free roam after the early arc.
  // Everywhere else the story or the mission plate is the one objective line.
  function freeRoamGuide() {
    try { return !!(opts.isFreeRoamGuide && opts.isFreeRoamGuide()); } catch (e) { return false; }
  }
  function storyOwnsObjective() {
    try {
      if (opts.isFreeRoamGuide) return !freeRoamGuide();
      return !!(opts.isStoryPlateActive && opts.isStoryPlateActive());
    } catch (e) { return false; }
  }

  function helpText() {
    const step = currentStep();
    if (!step) return '';
    if (step.id === 'build' && opts.isBuildMode && opts.isBuildMode()) {
      return 'Place a floor first. Then add a wall and a door.';
    }
    return GUIDE_HINTS[step.id] || '';
  }

  function showToast(text, secs, useHud) {
    try {
      if (useHud && opts.hudToast) opts.hudToast(text, secs);
      else if (opts.toast) opts.toast(text, secs);
    } catch (e) { /* optional */ }
  }

  function onHelp(ev) {
    if (ev) { ev.preventDefault(); ev.stopPropagation(); }
    // F12: help is the goal-first help card (the same card the "?" button by
    // the rail opens). Fall back to the old toast only if no card is wired.
    try { if (opts.onHelpCard && opts.onHelpCard()) { pulsePanel(); return; } } catch (e) { /* fall through */ }
    if (!active() || !visible) return;
    const step = currentStep();
    const hint = helpText();
    showToast(step.text + '. ' + hint, 4.2, false);
    pulsePanel();
  }
  if (helpBtn && !helpBtn.dataset.bound) {
    helpBtn.dataset.bound = '1';
    helpBtn.addEventListener('click', onHelp);
  }

  function updateTarget(dt) {
    if (!active()) { target = null; return; }
    const p = player();
    if (state.step === 0) {
      target = boardPoint ? { x: boardPoint.x, y: boardPoint.y, kind: 'board' } : null;
      return;
    }
    if (state.step === 1) {
      targetTimer -= dt;
      const refresh = targetTimer <= 0 || !target || target.kind !== 'loot';
      targetTimer = Math.max(targetTimer, 0);
      if (refresh) {
        targetTimer = 0.4;
        const n = nearestLoot();
        if (n) target = { x: n.x, y: n.y, kind: 'loot', index: n.index };
        else if (target && target.kind === 'loot') {
          const still = (opts.getLoot ? opts.getLoot().nodes() : []).find(x => x.index === target.index);
          if (!still || still.empty) target = null;
        } else target = null;
      } else if (target && target.kind === 'loot') {
        const nodes = opts.getLoot ? opts.getLoot().nodes() : [];
        const still = nodes.find(x => x.index === target.index);
        if (!still || still.empty) { targetTimer = 0; }
      }
      return;
    }
    const partId = CAR_PART_STEP_IDS[currentStep()?.id];
    if (partId) {
      const part = CAR_PARTS.find((q) => q.id === partId);
      let route = null;
      const straight = Math.hypot(part.x - p.x, part.y - p.y);
      if (typeof opts.roadRoute === 'function' && straight > 16) {
        try {
          const r = opts.roadRoute({ x: p.x, y: p.y }, { x: part.x, y: part.y });
          if (r && r.next && finite(r.next.x) && finite(r.next.y)) {
            route = { next: { x: r.next.x, y: r.next.y }, distance: finite(r.distance) ? r.distance : null };
          }
        } catch (e) { route = null; }
      }
      target = { x: part.x, y: part.y, kind: currentStep().id, name: part.place, route };
      return;
    }
    if (currentStep()?.id === 'car-install') {
      const car = typeof opts.getCarPos === 'function' ? opts.getCarPos() : null;
      const dest = car && finite(car.x) && finite(car.y) ? car : STARTER_CAR_HOME;
      let route = null;
      const straight = Math.hypot(dest.x - p.x, dest.y - p.y);
      if (typeof opts.roadRoute === 'function' && straight > 16) {
        try {
          const r = opts.roadRoute({ x: p.x, y: p.y }, { x: dest.x, y: dest.y });
          if (r && r.next && finite(r.next.x) && finite(r.next.y)) {
            route = { next: { x: r.next.x, y: r.next.y }, distance: finite(r.distance) ? r.distance : null };
          }
        } catch (e) { route = null; }
      }
      target = { x: dest.x, y: dest.y, kind: 'car-install', name: 'the sedan at 1295', route };
      return;
    }
    const destStep = GUIDE_DESTINATIONS[currentStep()?.id];
    if (destStep) {
      let route = null;
      if (typeof opts.roadRoute === 'function') { try { const r = opts.roadRoute({x:p.x,y:p.y}, destStep); if (r?.next) route={next:r.next,distance:r.distance}; } catch(e){} }
      target = { x: destStep.x, y: destStep.y, kind: currentStep().id, name: destStep.name, route };
      return;
    }
    const site = homeSite();
    if (!site) { target = null; return; }
    const c = siteCenter(site);
    if (!c) { target = null; return; }
    const house = typeof opts.getHouse === 'function' ? opts.getHouse() : null;
    const houseDoor = typeof opts.getHouseDoor === 'function' ? opts.getHouseDoor() : null;
    const preferId = opts.preferredSiteId || (house ? house.siteId : null);
    const dest = (houseDoor && (site.id === GUIDE_HOME_SITE_ID || site.id === preferId)) ? { x: houseDoor.x, y: houseDoor.y } : c;
    let route = null;
    const straight = Math.hypot(dest.x - p.x, dest.y - p.y);
    if (typeof opts.roadRoute === 'function' && straight > 16) {
      try {
        const r = opts.roadRoute({ x: p.x, y: p.y }, { x: dest.x, y: dest.y });
        if (r && r.next && finite(r.next.x) && finite(r.next.y)) {
          route = { next: { x: r.next.x, y: r.next.y }, distance: finite(r.distance) ? r.distance : null };
        }
      } catch (e) { route = null; }
    }
    target = { x: dest.x, y: dest.y, kind: 'site', siteId: site.id, name: site.name || 'the house', route };
  }

  function syncMarker() {
    if (boardPoint && boardGroup.visible) {
      // The baked ground grid can arrive after run start: keep the prop seated.
      boardGroup.position.y = groundAt(boardPoint.x, boardPoint.y) + 0.02;
    }
    const buildOpen = !!(opts.isBuildMode && opts.isBuildMode());
    // One objective authority: while the story owns the plate there is no
    // second distance, no second world marker and no guide panel.
    const on = visible && active() && !buildOpen && freeRoamGuide() && !storyOwnsObjective() && target && finite(target.x) && finite(target.y);
    marker.visible = !!on;
    if (!on) return;
    marker.position.set(target.x, groundAt(target.x, target.y), -target.y);
  }

  function syncHighlight() {
    const on = !!visible && active() && freeRoamGuide();
    document.body.classList.toggle('guide-build-step', on && state.step === 4);
    document.body.classList.toggle('guide-claim-step', on && state.step === 3);
  }

  function syncVisibility() {
    const on = !!visible && active();
    // F12: folded while the story/mission plate is live: panel, marker and
    // hint chip all hide, and neither guide-active nor guide-hint is set, so
    // the story objective plate stays visible as the one line.
    const own = on && freeRoamGuide() && !storyOwnsObjective();
    panel.classList.toggle('guide-on', own);
    panel.classList.remove('guide-chip');
    panel.setAttribute('aria-hidden', on ? 'false' : 'true');
    document.body.classList.toggle('guide-active', own);
    document.body.classList.toggle('guide-free-roam', own);
    document.body.classList.remove('guide-hint');
    if (!own) {
      document.body.classList.remove('guide-build-step', 'guide-claim-step');
    }
    syncMarker();
    if (!on) showBoard(false);
    else if (state.step === 0 && boardPoint) {
      if (!boardGroup.visible) placeBoard();
      showBoard(true);
    } else showBoard(false);
  }

  function completeStep() {
    const idx = state.step;
    if (idx >= GUIDE_STEPS.length) return;
    let confirm = null;
    if (idx === 0) {
      if (opts.getOnFoot && opts.getOnFoot()) {
        try { opts.setVeh('skate'); } catch (e) { /* keep walking */ }
      }
      showBoard(false);
      confirm = 'Board ready. Go!';
    } else if (idx === 1) {
      // The shell's "Found ..." pickup toast is the one confirmation.
    } else if (idx === 2) {
      confirm = 'Loot is home.';
    } else if (idx === 3) {
      state.homeSiteId = GUIDE_HOME_SITE_ID;
      confirm = 'Lot claimed.';
    } else if (idx === 4) {
      const house = typeof opts.getHouse === 'function' ? opts.getHouse() : null;
      const ops = typeof opts.getHouseOpenings === 'function' ? opts.getHouseOpenings() : [];
      const claimed = opts.getClaimedSiteId ? opts.getClaimedSiteId() : null;
      confirm = (house && claimed === house.siteId && ops.some((o) => o && o.tier > 0))
        ? 'House barricaded.' : 'Wall and door built.';
    } else if (idx === 5) {
      confirm = 'You made it to morning.';
    } else if (idx === 6 || idx === 7 || idx === 8 || idx === 9) {
      // The take/install toast in game.js is the one confirmation.
    } else if (idx === 10) {
      confirm = 'First Light Chapel reached.';
    } else if (idx === 11) {
      confirm = 'The Strip reached. Expeditions span nights.';
    }
    state.step = idx + 1;
    if (state.step === 5) state.armedDay = getDay();
    if (state.step >= GUIDE_STEPS.length) state.armedDay = null;
    save();
    cooldown = 0.7;
    target = null;
    targetTimer = 0;
    lootBaseline = null;
    pulsePanel();
    if (confirm) {
      // The morning step replaces the dawn HUD toast; earlier steps replace any lingering
      // pickup or base message in the single top toast slot.
      showToast(confirm, 2.6, idx === 5);
    }
    if (idx !== 3) {
      try { if (opts.sound) opts.sound('point'); } catch (e) { /* optional */ }
    }
    if (state.step >= GUIDE_STEPS.length) {
      visible = false;
      syncVisibility();
      return;
    }
    syncText();
    syncHighlight();
    if (state.step === 1) lootBaseline = currentEmptySet();
    if (state.step === 2) {
      // Pick the home lot now and keep it steady through claim/build.
      resolveSite();
      targetTimer = 0;
    }
    updateTarget(0);
    syncMarker();
    syncPointsToCamera();
  }

  function checkDone() {
    const idx = state.step;
    const p = player();
    if (idx === 0) {
      if (!boardPoint) return false;
      if (opts.getOnFoot && !opts.getOnFoot()) return true;
      return Math.hypot(p.x - boardPoint.x, p.y - boardPoint.y) <= 1.9;
    }
    if (idx === 1) {
      if (!lootBaseline) { lootBaseline = currentEmptySet(); return false; }
      const now = currentEmptySet();
      for (const id of now) {
        if (!lootBaseline.has(id)) return true;
      }
      const nodes = opts.getLoot ? opts.getLoot().nodes() : [];
      if (nodes.length && nodes.every(n => n.empty)) return true;
      return false;
    }
    if (idx === 2) {
      const site = homeSite();
      if (!site) return false;
      const poly = site.polygon_m;
      if (Array.isArray(poly) && poly.length >= 3) return pointInPoly(p.x, p.y, poly);
      const c = siteCenter(site);
      return !!(c && Math.hypot(p.x - c.x, p.y - c.y) <= 2.5);
    }
    if (idx === 3) {
      const claimed = opts.getClaimedSiteId ? opts.getClaimedSiteId() : null;
      if (!claimed) return false;
      const home = homeSite();
      // Only the 1205 lot counts; a legacy Lee St claim never completes it.
      if (home && claimed !== home.id) return false;
      if (state.homeSiteId !== GUIDE_HOME_SITE_ID) { state.homeSiteId = GUIDE_HOME_SITE_ID; save(); }
      return true;
    }
    if (idx === 4) {
      const claimed = opts.getClaimedSiteId ? opts.getClaimedSiteId() : state.homeSiteId;
      if (!claimed) return false;
      const activeSite = opts.getActiveSite ? opts.getActiveSite() : null;
      if (activeSite && activeSite.id && activeSite.id !== claimed) return false;
      const house = typeof opts.getHouse === 'function' ? opts.getHouse() : null;
      if (house && claimed === house.siteId) {
        const ops = typeof opts.getHouseOpenings === 'function' ? opts.getHouseOpenings() : [];
        if (ops.some((o) => o && o.tier > 0)) return true;
      }
      const pieces = opts.getPieces ? opts.getPieces() : [];
      let wall = false, door = false;
      for (const piece of pieces) {
        if (!piece) continue;
        if (piece.hp !== undefined && !(piece.hp > 0)) continue;
        if (piece.type === 'wall') wall = true;
        else if (piece.type === 'door') door = true;
      }
      return wall && door;
    }
    const partId = CAR_PART_STEP_IDS[GUIDE_STEPS[idx]?.id];
    if (partId) {
      // Carried or already installed both count: parts found out of
      // guide order, or a legacy-unlocked sedan, never soft-lock a beat.
      const gate = typeof opts.getCarParts === 'function' ? opts.getCarParts() : null;
      if (!gate) return false;
      if (gate.unlocked) return true;
      const st = gate.parts && gate.parts[partId];
      return st === 'carried' || st === 'installed';
    }
    if (idx === 9) {
      const gate = typeof opts.getCarParts === 'function' ? opts.getCarParts() : null;
      return !!(gate && gate.unlocked);
    }
    if (idx === 5) {
      if (state.armedDay == null) { state.armedDay = getDay(); save(); }
      return getDay() > state.armedDay;
    }
    const dest = GUIDE_DESTINATIONS[GUIDE_STEPS[idx]?.id];
    if (dest) return Math.hypot(p.x - dest.x, p.y - dest.y) <= dest.radius;
    return false;
  }

  function distLabel(d) {
    if (!finite(d)) return '';
    if (d <= 2.5) return 'Here';
    if (d >= 1000) return (d / 1000).toFixed(1) + ' km';
    return Math.round(d) + ' m';
  }

  function syncPointsToCamera() {
    if (!target) return;
    const p = player();
    const straight = Math.hypot(target.x - p.x, target.y - p.y);
    const ax = target.route && target.route.next ? target.route.next.x : target.x;
    const ay = target.route && target.route.next ? target.route.next.y : target.y;
    const dx = ax - p.x, dy = ay - p.y;
    const d = (target.route && finite(target.route.distance) && straight > 6) ? target.route.distance : straight;
    metaEl.textContent = 'Step ' + (state.step + 1) + ' of ' + GUIDE_STEPS.length +
      (straight > 2.5 ? ' · ' + distLabel(d) : ' · Here');
    const dir = new THREE.Vector3();
    camera.getWorldDirection(dir);
    const camYaw = Math.atan2(dir.x, -dir.z);
    const targetYaw = Math.atan2(dx, dy);
    let rel = targetYaw - camYaw;
    while (rel > Math.PI) rel -= Math.PI * 2;
    while (rel < -Math.PI) rel += Math.PI * 2;
    if (straight <= 1.5) {
      arrowEl.style.transform = 'rotate(0deg)';
      arrowEl.style.opacity = '0.35';
    } else {
      arrowEl.style.transform = 'rotate(' + (rel * 180 / Math.PI).toFixed(1) + 'deg)';
      arrowEl.style.opacity = '1';
    }
  }

  function syncText() {
    const step = currentStep();
    if (!step) return;
    // One objective line: the guide's own text is shown only in free roam;
    // elsewhere the panel is hidden and the story/mission plate carries the line.
    textEl.textContent = step.text;
    if (lastStepShown !== state.step) {
      lastStepShown = state.step;
      metaEl.textContent = 'Step ' + (state.step + 1) + ' of ' + GUIDE_STEPS.length;
    }
  }

  // --------------------------------------------------------------- public ---
  function onRunStart() {
    const p = player();
    boardPoint = null;
    if (active() && state.step === 0) {
      const h = finite(Number(p.h)) ? Number(p.h) : 0;
      // Slightly ahead and to the right, so the rider never hides the board
      // from the chase camera and the arrow teaches its own direction early.
      const fx = Math.sin(h), fy = Math.cos(h);
      const rx = Math.cos(h), ry = -Math.sin(h);
      boardPoint = { x: p.x + fx * 2.6 + rx * 1.5, y: p.y + fy * 2.6 + ry * 1.5 };
      if (opts.getOnFoot && !opts.getOnFoot()) {
        try { opts.setVeh('walk'); } catch (e) { /* stay on current ride */ }
      }
      placeBoard();
      showBoard(true);
    } else {
      showBoard(false);
    }
    cooldown = 0;
    target = null;
    targetTimer = 0;
    lastStepShown = -1;
    if (active() && state.step === 5 && state.armedDay == null) {
      state.armedDay = getDay();
      save();
    }
    lootBaseline = active() && state.step === 1 ? currentEmptySet() : null;
    visible = true;
    syncHighlight();
    updateTarget(0);
    syncText();
    syncPointsToCamera();
    syncVisibility();
  }

  function stop() {
    visible = false;
    target = null;
    cooldown = 0;
    syncVisibility();
  }

  function update(dt, clockDt) {
    const d = Math.max(0, Number(dt) || 0);
    elapsed += d;
    const mode = opts.getMode ? opts.getMode() : 'play';
    const inSurvival = !!(opts.isSurvival && opts.isSurvival());
    if (!inSurvival || mode === 'title' || mode === 'loading') {
      visible = false;
      syncVisibility();
      return;
    }
    visible = active() && (mode === 'play' || mode === 'paused');
    if (!active()) { syncVisibility(); return; }
    syncText();
    updateTarget(d);
    syncPointsToCamera();
    syncHighlight();
    syncVisibility();

    if (d > 0) {
      gem.position.y = 2.3 + Math.sin(elapsed * 2.4) * 0.14;
      gem.rotation.y += d * 1.7;
      beamMat.opacity = 0.20 + 0.05 * Math.sin(elapsed * 2.8);
    }

    if (mode !== 'play') return;
    if (cooldown > 0) { cooldown = Math.max(0, cooldown - d); return; }
    if (state.step === 5 && state.armedDay == null) {
      state.armedDay = getDay();
      save();
    }
    let introOpen = false;
    try { introOpen = !!(opts.isIntroActive && opts.isIntroActive()); } catch (e) { introOpen = false; }
    if (introOpen) return;
    if (checkDone()) completeStep();
  }

  return {
    update,
    onRunStart,
    stop,
    isActive: active,
    isDone: () => !active(),
    ownsObjective: () => state.owns === true,
    stepIndex: () => state.step,
    stepCount: GUIDE_STEPS.length,
    currentText,
    helpText,
    hintChipText: () => { const s = currentStep(); return s ? (GUIDE_CHIPS[s.id] || s.text) : ''; },
    hintOnly: () => false,
    freeRoamPlate: () => !!(visible && active() && freeRoamGuide() && !storyOwnsObjective()),
    taught: () => ({ ...state.taught }),
    isTaught: (id) => state.taught[id] === true,
    markTaught: (id) => {
      if (!(id in state.taught) || state.taught[id]) return false;
      state.taught[id] = true;
      save();
      return true;
    },
    progress: () => ({ step: state.step, total: GUIDE_STEPS.length, homeSiteId: state.homeSiteId, armedDay: state.armedDay }),
    targetInfo: () => (target ? { ...target } : null),
    debugForceStep: (n) => {
      const step = Math.max(0, Math.min(GUIDE_STEPS.length, Math.round(Number(n) || 0)));
      state.step = step;
      state.armedDay = step === 5 ? getDay() : null;
      if (step === 0) lastStepShown = -1;
      save();
      lastStepShown = -1;
      target = null;
      targetTimer = 0;
      lootBaseline = step === 1 ? currentEmptySet() : null;
      if (step === 2) state.homeSiteId = null;
      if (step < 2) state.homeSiteId = state.homeSiteId || null;
      if (!active()) { visible = false; syncVisibility(); return; }
      visible = true;
      updateTarget(0);
      syncText();
      syncPointsToCamera();
      syncHighlight();
      syncVisibility();
    },
  };
}

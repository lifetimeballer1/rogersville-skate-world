// Load screen A+C guard: progress is real, monotonic, ready only when
// every boot stage completed; key-art bytes stay phone-cheap (one
// orientation variant downloaded, <=180KB, never blocks ready).
import { readFileSync, statSync } from 'node:fs';
import { createLoadTracker, LOAD_STAGES, LOAD_TIPS } from '../../web/load_screen.js';

let n = 0, fails = 0;
const ok = (c, m) => { n++; if (!c) { fails++; console.error('FAIL', m); } };

const t = createLoadTracker();
ok(t.progress() === 0, 'starts at 0');
ok(!t.isReady(), 'not ready at start');
t.tick('town', 1, 4);
const p1 = t.progress();
ok(p1 > 0 && p1 < 0.2, 'town quarter moves needle within its weight');
t.tick('town', 0, 4);
ok(t.progress() === p1, 'progress never moves backwards');
t.complete('town'); t.complete('items'); t.complete('layout'); t.complete('data');
ok(!t.isReady(), 'not ready until world build completes');
ok(t.progress() < 1, 'needle below 100 before world');
t.complete('world');
ok(t.isReady() && t.progress() === 1, 'ready at exactly 100 when all stages done');
ok(t.label().length > 0, 'stage label present');
ok(LOAD_STAGES.reduce((s, x) => s + x.weight, 0) === 100, 'stage weights sum to 100');
ok(LOAD_TIPS.length >= 4, 'rotating tips present');

const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
ok(game.includes("countGateModels('items', itemModelIds)"), 'gate models counted per model');
ok(game.includes("loadScreen.set('town'"), 'town byte progress wired');
ok(game.includes('loadScreen.ready()'), 'ready called after world build');
ok(game.includes('loadScreen.fail('), 'failure path wired');
const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(html.includes('id="load-screen"'), 'load screen in first paint HTML');
ok(html.includes('AFTER THE QUIET') && html.includes('ls-needle'), 'title + dial present');
ok(!html.includes('ls-sign'), 'road sign removed (Tension 2026-12-19)');
ok(html.includes('ls-scale') && html.includes('87.5') && html.includes('108.9')
  && html.includes('Tuning the radio'),
  'mock C: thin frequency scale 87.5-108.9 FM + tuning label present');
ok(!html.includes('ls-radio') && !html.includes('ls-knob') && !html.includes('ls-preset')
  && !html.includes('SOLID STATE') && !html.includes('ls-grille') && !html.includes('ls-plinth'),
  'no radio unit / knobs / sign / panel (Tension 2026-12-19, exactly mock C)');
const jsBytes = statSync(new URL('../../web/load_screen.js', import.meta.url)).size;
ok(jsBytes < 12000, `load_screen.js ${jsBytes}B under 12KB budget (no preload spike)`);
const artUris = html.match(/data:image\/webp;base64,[A-Za-z0-9+/=]+/g) || [];
ok(artUris.length === 2, 'portrait+landscape key art inlined as data URIs');
for (const u of artUris) ok(u.length <= 60000, `inlined key art ${u.length}B under phone budget`);
ok(html.includes('media="(orientation: portrait)"'), 'portrait variant selected by orientation (one download)');
ok(html.includes('fetchpriority="high"'), 'key art high priority');


// Menu unify + hidden loading (Tension 2026-12-19).
ok(html.includes('title-sub') && html.includes('#title.overlay { background: #020203'),
  'start menu: opaque noir, thin serif title + AFTER THE QUIET rule');
ok(game.includes("bg.className = 'title-bg'"), 'menu shares load-screen art (cloned, ships once)');
ok(game.includes('await loadBlenderMap()'), 'desktop ready gates on Blender map swap');
ok(game.includes('await Promise.all([placementReady, scatterReady])')
  && game.includes('await loadCars()') && game.includes('await initPlayerVehicles()'),
  'ready gates on placement/scatter, cars, rider rigs');
ok(game.includes("if (!PHONE_BOOT) { try { renderer.compile(scene, camera)"),
  'shader compile desktop-only (phone GPU spike = crash)');
ok(!game.includes("queueBootTrickle('blender-map'") && game.includes('blenderMapSkippedPhone'),
  'phone: Blender map NEVER loads (crash peak + visible road swap, played 2026-12-19)');
ok(!game.includes("queueBootTrickle('ground-grid'") && game.includes('if (!PHONE_BOOT) loadGroundGrid()'),
  'phone: baked ground grid skipped (DEM terrain already consistent, no reseat pop)');
const ls = (await import('node:fs')).readFileSync(new URL('../../web/load_screen.js', import.meta.url), 'utf8');
ok(ls.includes("addEventListener('click'") && !ls.includes("pointerdown', () => api.dismiss"),
  'tap-to-start dismisses on click, no menu click-through');
ok(ls.includes('Still loading'), 'slow-connection stall copy is wired on the existing label');
ok(ls.includes('stallTimer'), 'stall watchdog clears with the load screen');
ok(html.includes('#load-screen.gone { opacity: 0; pointer-events: auto; }'),
  'fading load screen still swallows clicks');
ok(html.includes('background: #020203;'), 'black body: no light flash before load screen');

// Survival-first menu copy: no stale skate-game pitch on the title.
ok(!html.includes('grind the storefront') && !html.includes('build at the strip')
  && !html.includes('night swarm') && !html.includes('made session'),
  'title: stale skate/sandbox copy gone');
ok(html.includes('Ride out from 1295 Turner Lindsey')
  && html.includes('get the sedan running, and build before dark'),
  'title: survival intro (1295, houses, sedan, build before dark)');
ok(html.indexOf('id="survive-btn"') < html.indexOf('id="play-btn"')
  && html.indexOf('id="free-btn"') < html.indexOf('Skate best'),
  'title: Begin · Survival primary, skate best sits with the skate modes');
ok(html.includes('no Google imagery') && html.includes('OpenStreetMap'),
  'title: OSM/USGS/Census attribution kept, no Google imagery');

console.log(`load_screen_test: ${n - fails}/${n} passed`);
process.exit(fails ? 1 : 0);

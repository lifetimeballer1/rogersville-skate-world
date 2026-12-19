// Slice 5: comic sprite VFX (web/comic_sprites.js) headless checks.
// Run: node tests/js/vfx_comic_sprites_test.mjs
import { readFileSync } from 'node:fs';
import { register } from 'node:module';
import { pathToFileURL } from 'node:url';

register('data:text/javascript,' + encodeURIComponent(`
import { existsSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
export async function resolve(specifier, context, next) {
  if (specifier === 'three') {
    const local = new URL('./web/three.module.js', pathToFileURL(process.cwd() + '/'));
    if (existsSync(local)) return { url: local.href, shortCircuit: true };
  }
  return next(specifier, context);
}
`));

let checks = 0;
const fails = [];
function ok(cond, msg) {
  checks++;
  if (!cond) { fails.push(msg); console.error('FAIL: ' + msg); }
}

// Minimal 2D canvas stub for the sheet painter.
function makeCtx() {
  const grad = { addColorStop() {} };
  const calls = { fill: 0, stroke: 0, radial: 0 };
  const ctx = new Proxy({
    canvas: null,
    createRadialGradient() { calls.radial++; return grad; },
    createLinearGradient() { return grad; },
    fill() { calls.fill++; },
    stroke() { calls.stroke++; },
  }, {
    get(target, prop) {
      if (prop in target) return target[prop];
      if (prop === 'calls') return calls;
      return function noop() {};
    },
    set(target, prop, value) { target[prop] = value; return true; },
  });
  return ctx;
}
const canvases = [];
globalThis.document = {
  createElement(tag) {
    if (tag !== 'canvas') return {};
    const c = { width: 0, height: 0, _ctx: null };
    c.getContext = () => (c._ctx || (c._ctx = makeCtx()));
    canvases.push(c);
    return c;
  },
};
globalThis.window = globalThis.window || {};

const mod = await import(pathToFileURL(process.cwd() + '/web/comic_sprites.js').href);
const { createComicSprites, COMIC_SHEET, COMIC_SPRITES, COMIC_PHONE_SPRITE_BUDGET, comicCapsForQuality } = mod;
const THREE = await import('three');

// ---- sheet + budgets -------------------------------------------------------
ok(COMIC_SHEET.size <= 256, 'sheet is small (<= 256 px)');
ok(COMIC_SHEET.cols === 4 && COMIC_SHEET.rows === 4 && COMIC_SHEET.count === 16, 'sheet is 4x4 = 16 cells');
const names = Object.keys(COMIC_SPRITES);
ok(names.length === 16, '16 named sprites in the sheet');
for (const need of ['dust', 'dustB', 'star', 'ring', 'muzzle', 'spark', 'smoke', 'ember', 'rainRing', 'drop', 'puff', 'burst']) {
  ok(typeof COMIC_SPRITES[need] === 'number', 'sheet has sprite: ' + need);
}
ok(new Set(names.map(n => COMIC_SPRITES[n])).size === 16, 'sprite cell ids are unique');
ok(COMIC_PHONE_SPRITE_BUDGET === 420, 'phone sprite budget is 420');
const c0 = comicCapsForQuality(0), c1 = comicCapsForQuality(1), c2 = comicCapsForQuality(2);
ok(c0.cap < c1.cap && c1.cap < c2.cap, 'caps increase with quality');
ok(c1.cap === COMIC_PHONE_SPRITE_BUDGET, 'quality 1 uses the phone budget');
ok(c0.cap >= 120 && c2.cap <= 1024, 'caps stay in a sane range');
ok(c1.drawCalls === 1 && c1.sheetTaps === 1, 'caps declare one draw call and one sheet tap');

// ---- module source: one sheet, fixed pool, one mesh -------------------------
const src = readFileSync('web/comic_sprites.js', 'utf8');
ok((src.match(/new THREE\.CanvasTexture/g) || []).length === 1, 'one CanvasTexture (one sheet)');
ok((src.match(/createElement\('canvas'\)/g) || []).length === 1, 'one canvas sheet built');
ok((src.match(/new THREE\.Mesh\(/g) || []).length === 1, 'one pooled mesh');
ok((src.match(/new THREE\.ShaderMaterial/g) || []).length === 1, 'one sprite material');
ok((src.match(/new Float32Array\(MAX_SPRITES\)/g) || []).length >= 18, 'fixed typed-array pool records');
ok(!/new (THREE\.)?(Vector|Color|Object|Array|Float32Array|Map|Set)\(/.test(src.slice(src.indexOf('function spawn('))),
  'no allocations in spawn/update pool path');

// ---- headless instantiation + every effect kind ----------------------------
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, 390 / 844, 0.1, 500);
const sprites = createComicSprites({ scene, camera, ground: () => 2.5 });
ok(canvases.length === 1, 'one canvas used for the whole sheet');
ok(canvases[0].width === 256 && canvases[0].height === 256, 'sheet canvas drawn at 256x256');
ok(canvases[0]._ctx.calls.radial >= 12, 'sheet shapes use gradient fills');
ok(canvases[0]._ctx.calls.stroke > 10, 'sheet shapes use ink outlines');
ok(scene.children.includes(sprites.group), 'group added to scene');
ok(sprites.group.children.length === 1, 'one child mesh in the group');
ok(sprites.group.children[0].renderOrder === 7, 'sprite mesh draws after vfx/screen pass');
ok(scene.children.some(c => c.isLight) === false, 'no lights added by comic sprites');

sprites.setQuality(2);
sprites.setPreset('Noon');
let d = sprites.debug();
ok(d.drawCalls === 1 && d.sheetTaps === 1, 'debug reports 1 draw call');
ok(d.sheet.size === 256 && d.sheet.cells === 16, 'debug reports one 256 px sheet');
ok(d.cap === 900 && d.live === 0, 'quality 2 cap 900, empty start');

sprites.footstep(1, 2.5, 3, 1);
ok(sprites.debug().live > 0, 'footstep spawns dust');
sprites.clear();
sprites.landingDust(1, 2.5, 3, 1.5);
ok(sprites.debug().live > 0, 'landingDust spawns dust');
sprites.clear();
sprites.impactStar(1, 2.5, 3, 1.2);
ok(sprites.debug().live >= 3, 'impactStar spawns star + ring + sparks');
sprites.clear();
sprites.muzzleFlash(1, 2.5, 3, 1, 0);
ok(sprites.debug().live >= 2, 'muzzleFlash spawns flash + ring');
sprites.clear();
sprites.hitSparks(1, 2.5, 3, 8, 1.2);
ok(sprites.debug().live >= 5, 'hitSparks spawns sparks');
sprites.clear();
sprites.bloodSplatter(1, 2.5, 3, 1.1);
ok(sprites.debug().live >= 3, 'bloodSplatter spawns ink burst');
sprites.clear();
sprites.raidDust(1, 2.5, 3, 1.5);
ok(sprites.debug().live >= 4, 'raidDust spawns puff burst');
sprites.clear();

const smoke = sprites.fireSmoke(1, 2.5, 3, 1);
for (let i = 0; i < 12; i++) smoke.update(0.05);
ok(sprites.debug().live > 0, 'campfire smoke emitter spawns');
const smokeLive = sprites.debug().live;
smoke.stop();
smoke.update(0.05);
sprites.clear();
const embers = sprites.fireEmbers(1, 2.5, 3, 1);
for (let i = 0; i < 12; i++) embers.update(0.05);
ok(sprites.debug().live > 0, 'campfire ember emitter spawns');
ok(smokeLive > 0, 'smoke handle was live');
embers.stop();
sprites.clear();

sprites.rainSplash(5, 2.5, -5, 0.18);
ok(sprites.debug().live === 1, 'one rainSplash adds one ring sprite');
sprites.clear();
const fakeSplash = {
  activeCount: 3,
  x: new Float32Array([1, 2, 3]),
  y: new Float32Array([4, 5, 6]),
  age: new Float32Array([0.01, 0.01, 0.2]),
  life: new Float32Array([0.4, 0.4, 0.4]),
  maxRadius: new Float32Array([0.16, 0.2, 0.16]),
};
sprites.rainSplashes(fakeSplash, () => 2.5);
ok(sprites.debug().live >= 2, 'rainSplashes spawns rings for fresh splashes only');
sprites.clear();

// ---- pooled cap + quality trim + lifecycle ---------------------------------
sprites.setQuality(1);
d = sprites.debug();
ok(d.cap === 420, 'quality 1 cap is 420 (phone)');
for (let i = 0; i < 400; i++) sprites.hitSparks(0, 2.5, 0, 10, 1.5);
d = sprites.debug();
ok(d.live <= 420, 'pool stays at or under the phone cap after spam');
ok(d.dropped > 0, 'spam beyond cap is dropped, not allocated');
ok(d.live === 420, 'pool fills exactly to the phone cap');
sprites.setQuality(0);
d = sprites.debug();
ok(d.cap === 180 && d.live === 180, 'lowering quality trims live sprites');
sprites.clear();
const spawnedBefore = sprites.debug().spawned;
for (let i = 0; i < 50; i++) sprites.footstep(0, 2.5, 0, 1);
ok(sprites.debug().spawned > spawnedBefore && sprites.debug().live > 0, 'effects still spawn at quality 0');
sprites.setQuality(2);
sprites.clear();
ok(sprites.debug().live === 0, 'clear empties the pool');
sprites.setEnabled(false);
sprites.impactStar(0, 2.5, 0, 1);
ok(sprites.debug().live === 0, 'disabled pool spawns nothing');
sprites.setEnabled(true);

// lifetime: after enough time every sprite is gone.
sprites.footstep(0, 2.5, 0, 1);
let frames = 0;
while (sprites.debug().live > 0 && frames < 100) { sprites.update(0.05); frames++; }
ok(sprites.debug().live === 0 && frames > 0, 'sprites expire and leave the pool');

sprites.setPreset('Night');
ok(sprites.debug().preset === 'Night', 'setPreset stores time of day');
sprites.setPreset('Noon');

// no per-hit allocation: repeated spawns do not add objects or change mesh count
const objsBefore = scene.children.length;
for (let i = 0; i < 500; i++) {
  sprites.footstep(i * 0.01, 2.5, 0, 1);
  sprites.hitSparks(0, 2.5, 0, 6, 1);
  sprites.update(0.016);
}
ok(scene.children.length === objsBefore && sprites.group.children.length === 1, 'repeated hits add no objects');
ok(canvases.length === 1, 'repeated hits create no new sheet canvas');

sprites.dispose();
ok(!scene.children.includes(sprites.group), 'dispose removes the group from the scene');
ok(sprites.debug().live === 0, 'debug works after dispose');

// ---- game.js wiring source guards ------------------------------------------
const game = readFileSync('web/game.js', 'utf8');
const weapons = readFileSync('web/weapons.js', 'utf8');
ok(game.includes("import { createComicSprites } from './comic_sprites.js';"), 'game imports comic_sprites');
ok(game.includes('comicVfx = createComicSprites({ scene, camera, ground: (x, z) => groundHeight(x, -z) });'), 'game builds the pool with the shared ground sampler');
ok(game.includes("window.__rsw.visualError = 'comicVfx: ' + err.message"), 'comic sprites soft-fail to visualError');
ok(game.includes('if (comicVfx) comicVfx.setQuality(aq);'), 'quality steps with the governor');
ok((game.match(/if \(comicVfx\) comicVfx\.setPreset\(name\);/g) || []).length >= 2, 'time-of-day preset wired to both TOD paths');
ok(game.includes('comicVfx.footstep('), 'footstep dust wired');
ok(game.includes('comicVfx.landingDust('), 'landing dust wired');
ok(game.includes('comicVfx.impactStar('), 'impact star wired');
ok(game.includes('comicVfx.muzzleFlash('), 'muzzle flash wired');
ok(game.includes('comicVfx.hitSparks('), 'hit sparks wired');
ok(game.includes('comicVfx.bloodSplatter('), 'blood splatter wired');
ok(game.includes('comicVfx.fireSmoke(') && game.includes('comicVfx.fireEmbers('), 'campfire smoke and embers wired');
ok(game.includes('comicVfx.raidDust('), 'raid dust wired');
ok(game.includes('comicVfx.rainSplashes(sp, groundHeight)'), 'rain splashes wired to weather_teeth pool');
ok(game.includes('if (comicVfx) comicVfx.update(dt);'), 'pool updates each frame');
ok(game.includes('window.__rsw.comicVfx = () => comicVfx.debug();'), 'debug probe exposed');
// slice 2 vfx hooks stay in place
ok(game.includes('vfx.smoke(') && game.includes('vfx.embers('), 'slice 2 vfx fire emitters kept');
ok(game.includes('vfxBailFx();') && game.includes('vfxLandingFx(fallV);'), 'slice 2 vfx hooks kept');
ok(weapons.includes('opts.onShot(') && weapons.includes('opts.onHit('), 'weapon system exposes onShot/onHit callbacks');
ok(weapons.indexOf('opts.onShot(') < weapons.indexOf('lastHit.hitStop = appliedHitStop;'), 'onShot fires before lastHit closes');
ok(game.includes('onShot: (sx, sy, sz, dx, dy) =>') && game.includes('onHit: (hx, hyUp, hz, hits, kills, impact) =>'), 'game wires weapon callbacks');
ok(!/per-hit|allocate/.test(game.slice(game.indexOf('comicVfx = createComicSprites'), game.indexOf('const vfxPoint'))), 'game comic setup stays small');

if (fails.length) {
  console.error(`\n${fails.length} of ${checks} checks failed`);
  process.exit(1);
}
console.log(`PASS: ${checks} checks (comic sprite vfx)`);

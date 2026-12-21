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
const { createComicSprites, COMIC_SHEET, COMIC_SPRITES, COMIC_SIZES, COMIC_PHONE_SPRITE_BUDGET,
  comicCapsForQuality, comicImpactStarSize, comicLandingRingSize, comicRainSplashSize } = mod;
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

// ---- S6: sizes in metres, per-variant tints, single owner ---------------
ok(COMIC_SIZES.impactStar[0] === 0.9 && COMIC_SIZES.impactStar[1] === 1.3, 'S6 impact star range 0.9-1.3 m');
ok(COMIC_SIZES.landingDustRing[0] === 0.7 && COMIC_SIZES.landingDustRing[1] === 1.1, 'S6 landing dust ring range 0.7-1.1 m');
ok(COMIC_SIZES.muzzleFlash === 0.45 && COMIC_SIZES.muzzleSparks === 5, 'S6 muzzle flash 0.45 m + 5 sparks');
ok(COMIC_SIZES.fireSmokePuff[0] === 1.2 && COMIC_SIZES.fireSmokePuff[1] === 1.8, 'S6 smoke puff 1.2-1.8 m');
ok(COMIC_SIZES.fireSmokeRateMax <= 6, 'S6 smoke rate cap <= 6 per second');
ok(COMIC_SIZES.rainSplash[0] === 0.12 && COMIC_SIZES.rainSplash[1] === 0.22, 'S6 rain splash range 0.12-0.22 m');
for (const s of [0.4, 0.95, 1.0, 1.1, 1.3, 2.4]) {
  const v = comicImpactStarSize(s);
  ok(v >= 0.9 && v <= 1.3, 'S6 star mapper stays in 0.9-1.3 for ' + s + ' (' + v.toFixed(3) + ')');
}
for (const p of [0.3, 0.65, 1, 1.4, 1.75, 2.2]) {
  const v = comicLandingRingSize(p);
  ok(v >= 0.7 && v <= 1.1, 'S6 landing ring mapper stays in 0.7-1.1 for ' + p + ' (' + v.toFixed(3) + ')');
}
for (const r of [0.04, 0.08, 0.12, 0.16, 0.18, 0.26, 0.36, 0.6]) {
  const v = comicRainSplashSize(r);
  ok(v >= 0.12 && v <= 0.22, 'S6 rain splash mapper stays in 0.12-0.22 for ' + r + ' (' + v.toFixed(3) + ')');
}

const s6scene = new THREE.Scene();
const s6 = createComicSprites({ scene: s6scene, camera });
const geom = s6.group.children[0].geometry;
const liveSizes = (cell) => {
  const sz = geom.attributes.aSize.array, cl = geom.attributes.aCell.array;
  const out = [];
  for (let i = 0; i < geom.instanceCount; i++) if (cell === undefined || cl[i] === cell) out.push(sz[i]);
  return out;
};
const maxSizeOverLife = (cell, frames = 24, dt = 0.02) => {
  let m = 0;
  for (let f = 0; f < frames; f++) {
    s6.update(dt);
    for (const v of liveSizes(cell)) if (v > m) m = v;
  }
  return m;
};
s6.setQuality(2);
s6.clear();

// impact star quad max size in 0.9-1.3 for hard and soft callers
s6.impactStar(0, 0, 0, 1.3);
const starHard = maxSizeOverLife(COMIC_SPRITES.star);
ok(starHard >= 0.9 && starHard <= 1.3, 'S6 impact star (hard) quad max 0.9-1.3 m: ' + starHard.toFixed(3));
s6.clear();
s6.impactStar(0, 0, 0, 0.95);
const starSoft = maxSizeOverLife(COMIC_SPRITES.star);
ok(starSoft >= 0.9 && starSoft <= 1.3, 'S6 impact star (soft) quad max 0.9-1.3 m: ' + starSoft.toFixed(3));
s6.clear();

// landing dust ring: puff centres inside ring radius, puffs sized from ring
s6.landingDust(0, 0, 0, 1.4);
s6.update(0);
{
  const sizes = liveSizes(COMIC_SPRITES.dust).concat(liveSizes(COMIC_SPRITES.dustB));
  const cen = geom.attributes.aCenter.array;
  let maxR = 0;
  for (let i = 0; i < geom.instanceCount; i++) maxR = Math.max(maxR, Math.hypot(cen[i * 3], cen[i * 3 + 2]));
  ok(sizes.length >= 2, 'S6 landing dust spawns a ring of puffs');
  ok(maxR <= 0.40 && sizes.every(v => v <= 1.1 && v >= 0.1), 'S6 landing dust ring fits 0.7-1.1 m');
  ok(comicLandingRingSize(1.4) >= 0.7 && comicLandingRingSize(1.4) <= 1.1, 'S6 bail landing ring 0.7-1.1 m');
}
s6.clear();

// muzzle: flash quad 0.45 m, exactly 7 sprites = flash + ring + 5 sparks
s6.muzzleFlash(0, 1, 0, 1, 0);
d = s6.debug();
ok(d.live === 7, 'S6 muzzle set is 7 sprites (flash + ring + 5 sparks): ' + d.live);
s6.update(0);
{
  const cl = geom.attributes.aCell.array;
  let sparks = 0;
  for (let i = 0; i < geom.instanceCount; i++) {
    if (cl[i] === COMIC_SPRITES.spark || cl[i] === COMIC_SPRITES.dot) sparks++;
  }
  ok(sparks === COMIC_SIZES.muzzleSparks, 'S6 muzzle spawns exactly 5 sparks: ' + sparks);
}
const muzzleMax = maxSizeOverLife(COMIC_SPRITES.muzzle, 20, 0.004);
ok(muzzleMax > 0.44 && muzzleMax <= 0.45, 'S6 muzzle flash quad reaches 0.45 m: ' + muzzleMax.toFixed(3));
s6.clear();

// fire smoke: rate <= 6/s and puff size 1.2-1.8 m
{
  s6.setQuality(2);
  s6.setPreset('Noon');
  s6.setVariant(null);
  const before = s6.debug().spawned;
  const em = s6.fireSmoke(0, 0.5, 0, 1);
  for (let i = 0; i < 60; i++) { em.update(0.05); s6.update(0.05); }
  em.stop();
  const puffs = s6.debug().spawned - before;
  ok(puffs > 0 && puffs / 3 <= 6, 'S6 smoke rate <= 6 per second: ' + (puffs / 3).toFixed(2));
  s6.clear();
  const one = s6.fireSmoke(0, 0.5, 0, 1);
  for (let i = 0; i < 20 && s6.debug().live === 0; i++) one.update(0.05);
  one.stop();
  ok(s6.debug().live === 1, 'S6 single smoke puff spawned');
  let puffMax = 0;
  for (let f = 0; f < 80 && s6.debug().live > 0; f++) {
    s6.update(0.02);
    for (const v of liveSizes()) if (v > puffMax) puffMax = v;
  }
  ok(puffMax >= 1.15 && puffMax <= 1.8, 'S6 smoke puff grows to 1.2-1.8 m: ' + puffMax.toFixed(3));
  s6.clear();
}

// tints: day dust sand, night smoke slate + warm embers, storm dust dark
const rgbOf = (arr, i) => [arr[i * 3], arr[i * 3 + 1], arr[i * 3 + 2]];
const near = (a, b, eps = 0.012) => a.every((v, k) => Math.abs(v - b[k]) <= eps);
s6.setQuality(2);
s6.setPreset('Noon');
s6.setVariant(null);
d = s6.debug();
ok(d.tints.dust === '#e8d9c3', 'S6 day dust tint is warm sand #E8D9C3: ' + d.tints.dust);
s6.footstep(0, 0, 0, 1);
s6.update(0);
ok(near(rgbOf(geom.attributes.aColor.array, 0), [232 / 255, 217 / 255, 195 / 255]), 'S6 day footstep puff spawns in sand');
s6.clear();
s6.setPreset('Night');
s6.setVariant('moonlitNight');
d = s6.debug();
ok(d.tints.smoke === '#5b6566', 'S6 night smoke tint is slate #5B6566: ' + d.tints.smoke);
ok(d.tints.ember === '#f5d9a0', 'S6 night ember tint is warm #F5D9A0: ' + d.tints.ember);
{
  const em = s6.fireSmoke(0, 0.5, 0, 1);
  for (let i = 0; i < 20 && s6.debug().live === 0; i++) em.update(0.05);
  em.stop();
  s6.update(0);
  ok(near(rgbOf(geom.attributes.aColor.array, 0), [91 / 255, 101 / 255, 102 / 255]), 'S6 night smoke puffs spawn in slate');
  s6.clear();
  const eb = s6.fireEmbers(0, 0.3, 0, 1);
  for (let i = 0; i < 30 && s6.debug().live === 0; i++) eb.update(0.05);
  eb.stop();
  s6.update(0);
  ok(near(rgbOf(geom.attributes.aColor.array, 0), [245 / 255, 217 / 255, 160 / 255]), 'S6 night embers spawn in warm #F5D9A0');
  s6.clear();
}
s6.setPreset('Noon');
s6.setVariant('storm');
d = s6.debug();
ok(d.variant === 'storm' && d.tints.dust === '#3d403c', 'S6 storm dust tint is dark #3D403C: ' + d.tints.dust);
s6.footstep(0, 0, 0, 1);
s6.update(0);
ok(near(rgbOf(geom.attributes.aColor.array, 0), [61 / 255, 64 / 255, 60 / 255]), 'S6 storm dust puffs spawn dark');
s6.clear();
s6.setVariant(null);

// rain ring colour follows the S5 variant rain colour, never saturated cyan
s6.setPreset('Noon');
s6.setVariant('storm');
s6.setRainLook(0xb9c4cc);
d = s6.debug();
ok(d.rainColor === '#b9c4cc' && d.tints.wet === '#b9c4cc', 'S6 storm rain ring colour is S5 #B9C4CC: ' + d.rainColor);
s6.rainSplash(1, 0, -1, 0.18);
s6.update(0);
ok(near(rgbOf(geom.attributes.aColor.array, 0), [185 / 255, 196 / 255, 204 / 255]), 'S6 rain ring spawns in storm rain colour');
s6.clear();
s6.setRainLook(0x7e8fa0);
ok(s6.debug().rainColor === '#7e8fa0', 'S6 moonlit rain ring colour is S5 #7E8FA0');
s6.setRainLook(0x00ffff);
{
  const hex = s6.debug().rainColor;
  const r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
  const sat = (Math.max(r, g, b) - Math.min(r, g, b)) / Math.max(r, g, b);
  ok(hex !== '#00ffff' && sat <= 0.26, 'S6 saturated cyan rain colour is desaturated: ' + hex + ' sat ' + sat.toFixed(2));
}
s6.setRainLook(null);
s6.setPreset('Noon');
ok(s6.debug().tints.wet === '#c7d3d8', 'S6 fallback rain ring colour is calm #C7D3D8');

// every kind still shows at Q0 (caps stay 180 / 420 / 900)
ok(comicCapsForQuality(0).cap === 180 && comicCapsForQuality(1).cap === 420 && comicCapsForQuality(2).cap === 900,
  'S6 pool caps stay 180 / 420 / 900');
s6.setQuality(0);
s6.clear();
s6.footstep(0, 0, 0, 1); ok(s6.debug().live > 0, 'S6 Q0 footstep shows'); s6.clear();
s6.landingDust(0, 0, 0, 1.4); ok(s6.debug().live > 0, 'S6 Q0 landing shows'); s6.clear();
s6.impactStar(0, 0, 0, 1.2); ok(s6.debug().live > 0, 'S6 Q0 impact star shows'); s6.clear();
s6.muzzleFlash(0, 1, 0, 1, 0); ok(s6.debug().live === 7, 'S6 Q0 muzzle shows 5 sparks + flash + ring: ' + s6.debug().live); s6.clear();
s6.hitSparks(0, 1, 0, 8, 1.2); ok(s6.debug().live > 0, 'S6 Q0 hit sparks show'); s6.clear();
s6.bloodSplatter(0, 1, 0, 1.1); ok(s6.debug().live > 0, 'S6 Q0 blood shows'); s6.clear();
s6.raidDust(0, 0, 0, 1.5); ok(s6.debug().live > 0, 'S6 Q0 raid dust shows'); s6.clear();
{
  const sm = s6.fireSmoke(0, 0.5, 0, 1);
  for (let i = 0; i < 25; i++) sm.update(0.05);
  sm.stop();
  ok(s6.debug().live > 0, 'S6 Q0 campfire smoke shows');
  s6.clear();
  const eb = s6.fireEmbers(0, 0.3, 0, 1);
  for (let i = 0; i < 25; i++) eb.update(0.05);
  eb.stop();
  ok(s6.debug().live > 0, 'S6 Q0 campfire embers show');
  s6.clear();
}
s6.rainSplash(1, 0, -1, 0.18); ok(s6.debug().live === 1, 'S6 Q0 rain splash shows'); s6.clear();
ok(s6.group.children.length === 1 && canvases.length === 2, 'S6 still one mesh and one sheet per pool (no new atlas)');
s6.dispose();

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
// S6: one owner per event, comic sprites own bail/landing/footstep/rain splash.
const bailFn = game.slice(game.indexOf('function vfxBailFx()'), game.indexOf('function vfxLandingFx('));
const landFn = game.slice(game.indexOf('function vfxLandingFx('), game.indexOf('function vfxBuildDust('));
ok(bailFn.length > 50 && !bailFn.includes('vfx.dust('), 'S6 bail drops doubled vfx.dust');
ok(bailFn.includes('vfx.gravel(') && bailFn.includes('vfx.ring('), 'S6 bail keeps vfx gravel + ring extras');
ok(bailFn.includes('comicVfx.landingDust(') && bailFn.includes('comicVfx.impactStar('), 'S6 bail comic dust + star kept');
ok(landFn.length > 50 && !landFn.includes('vfx.dust('), 'S6 landing drops doubled vfx.dust');
ok(!landFn.includes('vfx.splash('), 'S6 water landing drops doubled vfx.splash');
ok(landFn.includes('comicVfx.rainSplash('), 'S6 water landing uses the comic rain ring');
ok(landFn.includes('vfx.gravel(') && landFn.includes('vfx.ring('), 'S6 landing keeps vfx gravel + ring extras');
ok(game.includes("const comicOwns = !!comicVfx && (kind === 'land' || kind === 'bail' || kind === 'push' || kind === 'asphalt');"), 'S6 juice dust burst yields to comic sprites');
ok(game.includes('!comicOwns && vfx && typeof vfx.juiceBurst') && game.includes('vfx.juiceBurst(kind, pt'), 'S6 vfx keeps juice kinds with no comic sprite');
ok(game.includes('if (vfx && !comicVfx && vfx.asphaltDust)'), 'S6 landing asphaltDust only without comic sprites');
ok((game.match(/comicVfx\.fireSmoke\(/g) || []).length === 2 && (game.match(/comicVfx\.fireEmbers\(/g) || []).length === 2, 'S6 no new campfire emitters');
ok(game.includes('smoke: comicVfx ? null : vfx.smoke(cp, { rate: 5, life: 3.2 }),') && game.includes('embers: comicVfx ? null : vfx.embers(cep, { rate: 10, life: 1.4 }),'), 'S6 campfire vfx smoke/embers are fallback only');
ok(game.includes('comicVfx.setVariant(g.variant);') && game.includes('comicVfx.setRainLook(atmoRainLook ? atmoRainLook.color : null);'), 'S6 variant tint + S5 rain colour wired');

if (fails.length) {
  console.error(`\n${fails.length} of ${checks} checks failed`);
  process.exit(1);
}
console.log(`PASS: ${checks} checks (comic sprite vfx)`);

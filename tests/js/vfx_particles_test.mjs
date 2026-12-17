// VFX slice 2: wire vfx.js event particles into the game.
// Run: node tests/js/vfx_particles_test.mjs
// vfx.js imports bare 'three' (browser importmap); map it to the vendored
// module so the real createEffects runs headless with a stub canvas.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { register } from 'node:module';

const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));

const grad = { addColorStop() {} };
globalThis.document = {
  createElement: () => ({
    width: 0, height: 0,
    getContext: () => ({
      clearRect() {}, fillRect() {}, beginPath() {}, ellipse() {}, fill() {},
      createRadialGradient: () => grad, createLinearGradient: () => grad,
    }),
  }),
};

const THREE = await import('three');
const { createEffects, vfxCapsForQuality, selectNearestFires,
  VFX_PHONE_PARTICLE_BUDGET } = await import('../../web/vfx.js');

// Phone budget: quality 1 caps at 900 live particles total, quality 0 less.
assert.equal(VFX_PHONE_PARTICLE_BUDGET, 900);
assert.equal(vfxCapsForQuality(1).total, 900);
assert.ok(vfxCapsForQuality(0).total < 900);
assert.ok(vfxCapsForQuality(2).total > 900);
assert.equal(vfxCapsForQuality(99).total, vfxCapsForQuality(2).total);

// Campfires: nearest 2 within range, nearest first; far fires excluded.
const fires = [
  { x: 50, y: 0, key: 'far' }, { x: 3, y: 4, key: 'near' },
  { x: 10, y: 0, key: 'mid' }, { x: 500, y: 0, key: 'out' },
];
assert.deepEqual(selectNearestFires(fires, 0, 0).map(f => f.key), ['near', 'mid']);
assert.deepEqual(selectNearestFires(fires, 0, 0, 2, 6).map(f => f.key), ['near']);
assert.deepEqual(selectNearestFires(null, 0, 0), []);

function makeFx(quality) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, 1, 0.1, 100);
  const vfx = createEffects({ scene, camera, ground: () => 0 });
  vfx.setQuality(quality);
  return vfx;
}
const pt = { x: 0, y: 0.1, z: 0 };
const up = { x: 0, y: 1, z: 0 };

// Every event kind spawns at phone quality 1.
{
  const vfx = makeFx(1);
  vfx.dust(pt, { count: 26 }); assert.ok(vfx.debug().solid > 0, 'dust');
  const solidAfterDust = vfx.debug().solid;
  vfx.gravel(pt, { count: 18 }); assert.ok(vfx.debug().solid > solidAfterDust, 'gravel');
  vfx.splash(pt, { count: 30 }); assert.ok(vfx.debug().solid > solidAfterDust, 'splash');
  vfx.sparks(pt, up, { count: 14 }); assert.ok(vfx.debug().streak > 0, 'grind sparks');
  const fire = vfx.embers(pt, { rate: 10 });
  const smoke = vfx.smoke(pt, { rate: 5 });
  for (let i = 0; i < 60; i++) { fire.update(1 / 60); smoke.update(1 / 60); vfx.update(1 / 60); }
  assert.ok(vfx.debug().glow > 0, 'campfire embers');
  assert.ok(vfx.debug().live <= 900, 'live within phone budget: ' + vfx.debug().live);
  fire.stop(); smoke.stop(); vfx.dispose();
}

// Spam cannot break the cap; a governor drop trims live particles at once.
{
  const vfx = makeFx(2);
  for (let i = 0; i < 200; i++) {
    vfx.dust(pt, { count: 60 }); vfx.sparks(pt, up, { count: 60 });
    vfx.splash(pt, { count: 60 }); vfx.gravel(pt, { count: 60 });
  }
  assert.ok(vfx.debug().live > 900, 'desktop pools fill past phone cap');
  vfx.setQuality(1);
  assert.ok(vfx.debug().live <= 900, 'governor drop trims to 900: ' + vfx.debug().live);
  assert.equal(vfx.debug().caps.total, 900);
  vfx.setQuality(0);
  assert.ok(vfx.debug().live <= vfxCapsForQuality(0).total, 'quality 0 trims further');
  vfx.dispose();
}

// Quality 0 (coarse-pointer start / governor floor) still shows every kind:
// rings and grind streaks are sparser, not switched off.
{
  const vfx = makeFx(0);
  vfx.ring(pt, { radius: 1 });
  vfx.sparks(pt, up, { count: 14 });
  vfx.dust(pt, { count: 26 });
  vfx.update(1 / 60);
  const d = vfx.debug();
  assert.ok(d.streak > 0 && d.solid > 0, 'q0 sparks+dust live');
  const ringMesh = vfx.group.children.find(m => m.renderOrder === 4 && m.visible);
  assert.ok(ringMesh, 'q0 ring visible');
  vfx.setPreset('Night');
  assert.equal(vfx.debug().preset, 'Night');
  vfx.setPreset('Bogus');
  assert.equal(vfx.debug().preset, 'Night', 'bad preset ignored');
  vfx.dispose();
}

// Game wiring: every call site from the slice-2 plan is present in game.js.
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
for (const needle of [
  "import { createEffects, selectNearestFires } from './vfx.js';",
  'ground: (x, z) => groundHeight(x, -z)',   // map-frame flip
  'if (vfx) vfx.setQuality(aq);',              // governor hook
  'tickVfx(dt);',                             // per-frame update
  'vfxBailFx();',                             // bail dust/gravel/ring
  'vfxLandingFx(fallV);',                     // landing dust/gravel/splash
  'vfx.sparks(vfxPoint(player.x, player.y, spot.lift + 0.08)', // grind sparks
  'selectNearestFires(fires, player.x, player.y, 2, 60)',      // nearest 2 fires
  'vfx.smoke(', 'vfx.embers(',                // campfire smoke/embers
  'survival.loot.isSearching()',              // search dust
  'vfxInWater(player.x, player.y)',           // creek/lake splash
  'vfxBuildDust(x, y);',                      // build place dust
  'vfxHitFx(hitX, hitY);',                    // Hollow/raider hit puff+ring
]) assert.ok(game.includes(needle), 'game.js wiring missing: ' + needle);
assert.ok((game.match(/vfx\.setPreset\(name\)/g) || []).length >= 2,
  'preset tints wired in both TOD paths');

console.log('vfx_particles_test: all assertions passed');

// Walking Dead Graphic Black VFX: fog ink, shafts, loot cue, health vignette.
// Run: node tests/js/graphic_black_test.mjs
import assert from 'node:assert/strict';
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

const elements = new Map();
function makeEl(tag) {
  const el = {
    tag, id: '', className: '', textContent: '',
    style: {},
    classList: {
      _s: new Set(),
      add(c) { this._s.add(c); },
      remove(c) { this._s.delete(c); },
      toggle(c, on) { if (on) this._s.add(c); else this._s.delete(c); },
      contains(c) { return this._s.has(c); },
    },
    setAttribute() {},
    appendChild() {},
    parentNode: { removeChild() {} },
  };
  return el;
}
globalThis.document = {
  head: { appendChild(el) { if (el.id) elements.set(el.id, el); } },
  body: { appendChild(el) { if (el.id) elements.set(el.id, el); } },
  getElementById(id) { return elements.get(id) || null; },
  createElement(tag) { return makeEl(tag); },
};

const THREE = await import('three');
const mod = await import(pathToFileURL(process.cwd() + '/web/graphic_black.js').href);
const {
  createGraphicBlack, graphicBlackFogChunk, graphicBlackIntensityFor,
  healthVignetteState, shaftCountForQuality, parseGraphicBlackLevel,
  nextGraphicBlackLevel, SHAFT_CAP, SHAFT_QUALITY_CAPS, GRAPHIC_BLACK_SETTING_KEY,
} = mod;

const src = readFileSync('web/graphic_black.js', 'utf8');
const game = readFileSync('web/game.js', 'utf8');
const sprites = readFileSync('web/comic_sprites.js', 'utf8');
const post = readFileSync('web/visual_post.js', 'utf8');
const three = readFileSync('web/three.module.js', 'utf8');

ok(src.includes('fog_fragment'), 'patches the existing fog chunk');
ok(!src.includes('EffectComposer'), 'no composer / extra post stack');
ok(!src.includes('SSAOPass') && !src.includes('SSRPass') && !src.includes('SAOPass'), 'no SSAO/SSR passes');
ok(src.includes('AdditiveBlending'), 'shafts are additive alpha cards');
ok(src.includes('InstancedMesh'), 'shafts are one instanced mesh');
ok(SHAFT_CAP === 4, 'shaft cap is 4');
ok(SHAFT_QUALITY_CAPS[0] === 2 && SHAFT_QUALITY_CAPS[1] === 3, 'phone shaft caps stay tiny');
ok(shaftCountForQuality(0) === 2 && shaftCountForQuality(2) === 4, 'quality maps to shaft count');

const original = THREE.ShaderChunk.fog_fragment;
ok(original.includes('mix( gl_FragColor.rgb, fogColor, fogFactor )'), 'three fog mix is the patch site');
const patched = graphicBlackFogChunk(original, 1);
ok(patched.includes('rswGb'), 'full intensity injects Graphic Black ink');
ok(patched.includes('fogFactor * 1.000'), 'intensity is baked into the chunk');
ok(graphicBlackFogChunk(original, 0) === original, 'zero intensity leaves fog unchanged');
ok(!/precision |GL_EXT|sampler3D|textureLod/.test(patched), 'patch stays WebGL2/Safari safe');

ok(graphicBlackIntensityFor(0.25, 1) > 0.95, 'noon keeps full Graphic Black');
ok(graphicBlackIntensityFor(1, 1) < graphicBlackIntensityFor(0.25, 1), 'night eases ink for readability');
ok(graphicBlackIntensityFor(0.25, 0) === 0, 'off is zero');

ok(parseGraphicBlackLevel('low') === 'low', 'parse low');
ok(parseGraphicBlackLevel('nope') === 'full', 'unknown defaults to full');
ok(nextGraphicBlackLevel('full') === 'off', 'cycle wraps full -> off');
ok(nextGraphicBlackLevel('off') === 'low', 'cycle off -> low');

const full = healthVignetteState({ health: 100, prevHealth: 100 });
ok(!full.visible && full.ink < 0.12, 'full health hides the vignette');
const hurt = healthVignetteState({ health: 80, prevHealth: 100, damageAge: 0 });
ok(hurt.flash > 0.9 && hurt.visible, 'damage flashes the vignette');
const low = healthVignetteState({ health: 18, prevHealth: 18, pulseT: 0.4 });
ok(low.low > 0.4 && low.red > 0.2 && low.visible, 'low health pulses red ink');
const death = healthVignetteState({ health: 0, prevHealth: 8, dead: true });
ok(death.death === 1 && death.ink > 0.5, 'death closes the ink border');

const store = {
  data: {},
  getItem(k) { return this.data[k] ?? null; },
  setItem(k, v) { this.data[k] = String(v); },
};
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xc8bea8, 105, 700);
const camera = new THREE.PerspectiveCamera(60, 390 / 844, 0.1, 950);
camera.position.set(0, 3, 8);
const gb = createGraphicBlack({ THREE, scene, camera, storage: store, quality: 0, level: 'full' });
ok(scene.children.includes(gb.group), 'group added to scene');
ok(THREE.ShaderChunk.fog_fragment.includes('rswGb'), 'create patches live fog chunk');
ok(gb.debug().shaftCap === 2, 'quality 0 caps shafts at 2');
ok(gb.debug().drawCalls <= 2, 'at most two extra draw calls');

gb.update(0.016, {
  progress: 0.25, health: 100, player: { x: 0, y: 0, z: 0 },
  sunDir: { x: -0.4, y: 0.8, z: 0.3 }, camera,
});
ok(gb.debug().shafts === 2, 'noon draws the Q0 shaft pair');
ok(gb.debug().fogPatched, 'debug reports fog patch');

gb.update(0.016, {
  progress: 0.25, health: 22, player: { x: 0, y: 0, z: 0 },
  loot: { x: 2, y: 1, empty: false, groundY: 0 },
  sunDir: { x: -0.4, y: 0.8, z: 0.3 }, camera,
});
ok(gb.debug().lootCue, 'nearby loot shows the ink cue');
ok(gb.debug().vignette, 'low health shows the DOM vignette');

gb.setLevel('off');
ok(store.getItem(GRAPHIC_BLACK_SETTING_KEY) === 'off', 'level persists');
ok(!THREE.ShaderChunk.fog_fragment.includes('rswGb'), 'off restores original fog');
gb.update(0.016, { progress: 0.25, health: 100, sunDir: { x: 0, y: 1, z: 0 }, camera });
ok(gb.debug().shafts === 0, 'off hides shafts');

gb.setQuality(2);
gb.setLevel('full');
ok(gb.debug().shaftCap === 4, 'quality 2 raises shaft cap');

gb.dispose();
ok(THREE.ShaderChunk.fog_fragment === original, 'dispose restores fog chunk');
ok(!scene.children.includes(gb.group), 'dispose removes the group');

ok(game.includes("from './graphic_black.js'"), 'game imports graphic_black');
ok(game.includes('createGraphicBlack({'), 'game constructs Graphic Black');
ok(game.includes("cornerButton('gb-btn'"), 'Graphic Black toggle exists');
ok(game.includes('tickGraphicBlack(dt)'), 'Graphic Black ticks each frame');
ok(game.includes('comicVfx.bloodSplatter('), 'blood splatter wired');
ok(sprites.includes('function bloodSplatter('), 'comic sprites expose bloodSplatter');
ok((post.match(/renderer\.render\(quadScene, quadCamera\)/g) || []).length === 4,
  'filmic post still has 4 fullscreen draws');
ok(three.includes('var fog_fragment'), 'vendored three still owns fog_fragment');
ok(game.includes('quality: COARSE_POINTER ? 0 : 2'), 'phones boot Graphic Black at Q0');

if (fails.length) {
  console.error(`\n${fails.length} of ${checks} checks failed`);
  process.exit(1);
}
console.log(`graphic_black PASS (${checks} checks)`);

// VFX slice 1: shape-painted ground tint (pure module).
// Run: node tests/js/vfx_ground_tint_test.mjs
import assert from 'node:assert/strict';
import {
  GROUND_TINT_PALETTE, groundTintAt, valueNoise2, fbm2, srgbToLinear,
} from '../../web/vfx_ground_tint.js';

const MIN = -36, MAX = 30.6, SPAN = MAX - MIN;
const flat = 1;
const mid = (MIN + MAX) / 2;
const pal = (name) => {
  const c = GROUND_TINT_PALETTE[name];
  return { r: srgbToLinear(c[0] / 255), g: srgbToLinear(c[1] / 255), b: srgbToLinear(c[2] / 255) };
};
const dist = (a, b) => Math.hypot(a.r - b.r, a.g - b.g, a.b - b.b);
const lin = (s) => s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);

// Palette + colour-space helpers.
assert.deepEqual(Object.keys(GROUND_TINT_PALETTE).sort(),
  ['dry', 'grass', 'rock', 'rockDark', 'sand', 'wet']);
for (const [k, rgb] of Object.entries(GROUND_TINT_PALETTE)) {
  assert.equal(rgb.length, 3, k + ' is RGB');
  for (const c of rgb) assert.ok(c >= 0 && c <= 255, k + ' channel in range');
}
assert.equal(srgbToLinear(0), 0);
assert.ok(Math.abs(srgbToLinear(1) - 1) < 1e-9);
assert.ok(Math.abs(srgbToLinear(0.5) - lin(0.5)) < 1e-9);

// Noise is stable, in range, and actually varies.
for (let i = 0; i < 40; i++) {
  const x = i * 13.7 - 120, z = i * 7.3 + 40;
  assert.equal(valueNoise2(x, z), valueNoise2(x, z));
  const v = valueNoise2(x, z), f = fbm2(x * 0.016, z * 0.016);
  assert.ok(v >= 0 && v <= 1, 'valueNoise in [0,1]');
  assert.ok(f >= 0 && f <= 1, 'fbm in [0,1]');
}
assert.notEqual(fbm2(0.3, 0.7), fbm2(9.4, 2.1));

// Same input -> same colour; every channel finite and in range.
const a = groundTintAt(2279, -3050, 2.0, 0.99, MIN, MAX);
const b = groundTintAt(2279, -3050, 2.0, 0.99, MIN, MAX);
assert.deepEqual(a, b);
for (const k of ['r', 'g', 'b']) {
  assert.ok(Number.isFinite(a[k]) && a[k] >= 0 && a[k] <= 1, k + ' finite 0..1');
}
assert.ok(Math.abs(a.h01 - (2.0 - MIN) / SPAN) < 1e-9);

// Low / wet ground leans green; dry upland leans straw (higher red/green).
{
  const low = groundTintAt(14.5, 22.5, MIN + 0.22 * SPAN, flat, MIN, MAX);
  const high = groundTintAt(14.5, 22.5, MIN + 0.86 * SPAN, flat, MIN, MAX);
  assert.ok(low.g > low.r * 1.15, 'low ground is green');
  assert.ok(high.r / high.g > low.r / low.g, 'upland is drier than low ground');
}

// Shore band (lowest 2%) leans sand: red above green, unlike wet/grass.
{
  const shore = groundTintAt(31, -47, MIN + 0.008 * SPAN, flat, MIN, MAX);
  assert.ok(shore.r > shore.g, 'shore band reads sand (r > g)');
}

// Steep face reads rock: closer to the rock palette and less green than flat.
{
  const x = 105.2, z = -88.4, y = MIN + 0.55 * SPAN;
  const flatTint = groundTintAt(x, z, y, flat, MIN, MAX);
  const steep = groundTintAt(x, z, y, 0.35, MIN, MAX);
  const rockD = Math.min(dist(steep, pal('rock')), dist(steep, pal('rockDark')));
  const flatD = Math.min(dist(flatTint, pal('rock')), dist(flatTint, pal('rockDark')));
  assert.ok(rockD < flatD, 'steep face is closer to rock than flat ground');
  assert.ok(steep.g / steep.r < flatTint.g / flatTint.r, 'steep face is less green');
  assert.ok(steep.slope > 0.6 && flatTint.slope < 0.01);
}

// Shape transitions do not band: stepping height across the shore/wet and
// wet/dry ranges changes colour smoothly (no hard step) at a fixed spot.
{
  const steps = 60;
  let maxStep = 0;
  let prev = null;
  for (let i = 0; i <= steps; i++) {
    const y = MIN + (i / steps) * 0.42 * SPAN;
    const t = groundTintAt(410.3, 155.8, y, 0.96, MIN, MAX);
    if (prev) maxStep = Math.max(maxStep, dist(prev, t));
    prev = t;
  }
  assert.ok(maxStep < 0.08, 'height transitions stay smooth (max step ' + maxStep.toFixed(3) + ')');
  // Slope transition is continuous too.
  let maxSlopeStep = 0;
  let prevS = null;
  for (let i = 0; i <= 40; i++) {
    const t = groundTintAt(410.3, 155.8, MIN + 0.5 * SPAN, 1 - (i / 40) * 0.8, MIN, MAX);
    if (prevS) maxSlopeStep = Math.max(maxSlopeStep, dist(prevS, t));
    prevS = t;
  }
  assert.ok(maxSlopeStep < 0.06, 'slope transitions stay smooth (max step ' + maxSlopeStep.toFixed(3) + ')');
}

// World-space noise drift: two nearby points differ, two far points differ.
{
  const n1 = groundTintAt(1000, 500, 2, flat, MIN, MAX);
  const n2 = groundTintAt(1012, 508, 2, flat, MIN, MAX);
  assert.ok(dist(n1, n2) > 0.002, 'low-frequency colour variation is present');
}

console.log('PASS vfx_ground_tint_test');

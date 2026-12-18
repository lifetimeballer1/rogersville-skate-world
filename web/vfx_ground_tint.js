// Painted ground for Rogersville: terrain colour from its own shape.
//
// Steep ground reads as rock, low/wet ground as deep green, the lowest shore
// band as sand and dry upland as straw; low-frequency world-space noise wobbles
// every threshold so bands never draw a hard line. The result is stored as
// terrain vertex colours (linear RGB) and the old tiled grass map is reduced to
// a faint paper grain in the terrain shader.
//
// Pure JS (no THREE import) so node tests can exercise it directly.

export const GROUND_TINT_PALETTE = {
  grass:    [0x60, 0x79, 0x44],
  wet:      [0x4e, 0x6a, 0x45],
  dry:      [0x8c, 0x8a, 0x5d],
  rock:     [0x90, 0x88, 0x79],
  rockDark: [0x6e, 0x6a, 0x61],
  sand:     [0xb4, 0xa2, 0x7d],
};

export function srgbToLinear(c) {
  const v = Math.min(1, Math.max(0, Number(c) || 0));
  return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
}

const LIN = {};
for (const [name, srgb] of Object.entries(GROUND_TINT_PALETTE)) {
  LIN[name] = srgb.map(v => srgbToLinear(v / 255));
}

const clamp01 = v => (v < 0 ? 0 : (v > 1 ? 1 : v));

function mix3(a, b, t) {
  const k = clamp01(t);
  return [
    a[0] + (b[0] - a[0]) * k,
    a[1] + (b[1] - a[1]) * k,
    a[2] + (b[2] - a[2]) * k,
  ];
}

function smooth(edge0, edge1, x) {
  const t = clamp01((x - edge0) / (edge1 - edge0 || 1e-6));
  return t * t * (3 - 2 * t);
}

function hash2(x, y) {
  const h = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return h - Math.floor(h);
}

export function valueNoise2(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y);
  let fx = x - ix, fy = y - iy;
  fx = fx * fx * (3 - 2 * fx);
  fy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy);
  const b = hash2(ix + 1, iy);
  const c = hash2(ix, iy + 1);
  const d = hash2(ix + 1, iy + 1);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}

export function fbm2(x, y) {
  return valueNoise2(x, y) * 0.60
    + valueNoise2(x * 2.03 + 17.1, y * 2.03 + 5.7) * 0.28
    + valueNoise2(x * 4.11 + 3.3, y * 4.11 + 9.2) * 0.12;
}

// Colour for one terrain vertex.
// x,z,y: world metres; ny: world normal Y (1 flat, 0 vertical);
// minY,maxY: world height range across the terrain tiles.
// Returns linear RGB in 0..1 plus the normalised height/slope used.
export function groundTintAt(x, z, y, ny, minY, maxY) {
  const span = Math.max(1e-3, maxY - minY);
  const h01 = clamp01((y - minY) / span);
  const slope = clamp01(1 - (Number.isFinite(ny) ? ny : 1));
  const nLow = fbm2(x * 0.016 + 5.3, z * 0.016 - 2.1);
  const nMid = valueNoise2(x * 0.052 + 11.7, z * 0.052 + 4.1);
  const nFine = valueNoise2(x * 0.21 - 3.4, z * 0.21 + 8.2);

  // Grass to dry straw on higher ground, wobbled by low-frequency noise.
  let col = mix3(LIN.grass, LIN.dry, clamp01(0.04 + 0.24 * h01 + (nLow - 0.5) * 0.50));

  // Low / wet ground: deep green, softer edge so it never draws a contour.
  const wet = 1 - smooth(0.05 + (nLow - 0.5) * 0.12, 0.28 + (nLow - 0.5) * 0.16, h01);
  col = mix3(col, LIN.wet, wet * (0.55 + 0.45 * nMid));

  // Shore band: sand at the very bottom of the terrain range.
  const shore = 1 - smooth(0.018 + (nLow - 0.5) * 0.026, 0.072 + (nLow - 0.5) * 0.050, h01);
  col = mix3(col, LIN.sand, shore * (0.78 + 0.22 * nMid));

  // Steep faces: rock, threshold softened by mid/low noise.
  const rockLo = 0.17 + (nMid - 0.5) * 0.10;
  const rockHi = 0.36 + (nLow - 0.5) * 0.16;
  const rock = smooth(rockLo, rockHi, slope);
  const rockCol = mix3(LIN.rock, LIN.rockDark, nFine * 0.75 + slope * 0.25);
  col = mix3(col, rockCol, rock);

  // Soft value drift (two octaves) breaks vertex banding without more textures.
  const v = 0.93 + nFine * 0.09 + nMid * 0.06;
  return {
    r: clamp01(col[0] * v),
    g: clamp01(col[1] * v),
    b: clamp01(col[2] * v),
    h01,
    slope,
  };
}

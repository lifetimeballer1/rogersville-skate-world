// Watercolor cloud sky (plan slice S2): atlas layout, per-variant cloud
// layouts, cloudCover mapping and a canvas-2D atlas painter.
//
// Pure module: no THREE, no DOM. `visual_atmosphere.js` builds the one
// CanvasTexture from `paintCloudAtlas(ctx)` and one instanced quad pool from
// `cloudPlan(variant, cover, tier)`. `tests/js/atmosphere_clouds_test.mjs`
// checks the same numbers in Node.
//
// Atlas: 512x512 canvas, 4x2 cells of 128x256 px.
//   row 0: stratocumulus, cumulusHumilis, cumulusCongestus, cumulusNimbus
//   row 1: altostratus, cirrus, virga, wash
// Soft cream tops (#F2EAD8) fall to a wet firm slate underside (#5B6566).
// Every cell keeps its art 8 px inside the cell edge (BLEED), and the UV rect
// handed to the pool is grown by that 8 px bleed ring, so linear filtering
// never reaches a hard cell edge.
//
// One pool, one material, one draw call: 14 cloud quads max on Q2, 8 on Q1,
// 3 on Q0 phone. `cloudCover` (0..1, from variantLook: clock row + weather
// state) fades slots in smoothly through a threshold + ramp per slot; nothing
// pops. Layouts differ per variant: west bank with right side open for
// clearDawn and gathering, full cover for storm, blanket for mistyMorning,
// warm cirrus streaks for goldenDusk, patches around the moon for
// moonlitNight. Virga hangs under the gathering congestus bank only. Birds
// (5 flecks, one Points draw) fly for clearDawn and goldenDusk only, Q1/Q2.

const clamp01 = v => Math.min(1, Math.max(0, Number.isFinite(Number(v)) ? Number(v) : 0));

export const ATLAS_SIZE = 512;
export const COLS = 4;
export const ROWS = 2;
export const CELL_W = ATLAS_SIZE / COLS;   // 128
export const CELL_H = ATLAS_SIZE / ROWS;   // 256
export const BLEED = 8;                    // px of clear margin inside every cell
export const CLOUD_CELL_NAMES = Object.freeze([
  'stratocumulus', 'cumulusHumilis', 'cumulusCongestus', 'cumulusNimbus',
  'altostratus', 'cirrus', 'virga', 'wash',
]);

const cellIndex = (name) => CLOUD_CELL_NAMES.indexOf(name);

// Cell metadata + UV rects. uv is the exact cell in Three UV space (v up,
// canvas row 0 is the top); bleedUv grows that rect by BLEED px on all sides,
// clamped to the atlas.
export const CLOUD_CELLS = Object.freeze(CLOUD_CELL_NAMES.map((name, index) => {
  const col = index % COLS;
  const row = Math.floor(index / COLS);
  const x = col * CELL_W;
  const y = row * CELL_H;
  const u0 = x / ATLAS_SIZE, u1 = (x + CELL_W) / ATLAS_SIZE;
  const v1 = 1 - y / ATLAS_SIZE, v0 = 1 - (y + CELL_H) / ATLAS_SIZE;
  const bx0 = Math.max(0, x - BLEED), bx1 = Math.min(ATLAS_SIZE, x + CELL_W + BLEED);
  const by0 = Math.max(0, y - BLEED), by1 = Math.min(ATLAS_SIZE, y + CELL_H + BLEED);
  return Object.freeze({
    index, name, col, row, x, y, w: CELL_W, h: CELL_H,
    // art box: cell rect inset by BLEED on every side
    art: Object.freeze({ x0: x + BLEED, y0: y + BLEED, x1: x + CELL_W - BLEED, y1: y + CELL_H - BLEED }),
    uv: Object.freeze({ u0, v0, u1, v1 }),
    bleedUv: Object.freeze({
      u0: bx0 / ATLAS_SIZE, v0: 1 - by1 / ATLAS_SIZE,
      u1: bx1 / ATLAS_SIZE, v1: 1 - by0 / ATLAS_SIZE,
      px: BLEED,
    }),
  });
}));

export function cellByName(name) {
  const i = cellIndex(name);
  return i < 0 ? null : CLOUD_CELLS[i];
}

// ------------------------------------------------------------- painter -----
// Deterministic PRNG so the atlas pixels are identical on every load.
function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const CREAM = '242,234,216';   // #F2EAD8 paper highlight
const SAND = '232,217,195';    // #E9D9C3 warm sand mid
const STEEL = '128,138,140';   // wet grey mid
const SLATE = '91,101,102';    // #5B6566 slate underside
const INK = '46,56,66';        // deep wet underside

// One watercolor puff: cream/warm top fading down to the wet underside, laid
// down as nested soft ellipses so the rim feathers out instead of ending on a
// hard elliptical edge (the old stacked-saucer look).
const RINGS = [1.0, 0.84, 0.68, 0.52, 0.36];
function lobe(g, cx, cy, rx, ry, top, bot, alpha) {
  if (alpha <= 0.004) return;
  const grad = g.createLinearGradient(cx, cy - ry, cx, cy + ry);
  grad.addColorStop(0.00, `rgba(${top},${alpha * 0.62})`);
  grad.addColorStop(0.42, `rgba(${top},${alpha})`);
  grad.addColorStop(0.82, `rgba(${bot},${alpha})`);
  grad.addColorStop(1.00, `rgba(${bot},${alpha * 0.94})`);
  g.fillStyle = grad;
  const ringA = 1 - Math.pow(1 - Math.min(1, alpha), 1 / RINGS.length);
  for (let k = 0; k < RINGS.length; k++) {
    const s = RINGS[k];
    const a = k === RINGS.length - 1 ? 0.4 : ringA;
    g.save();
    g.beginPath();
    g.ellipse(cx, cy, rx * s, ry * s, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }
}

// Soft dry base band under a bank (feathered so it never reads as a hard plate).
function base(g, cx, cy, rx, ry, col, alpha) {
  lobe(g, cx, cy, rx, ry, col, INK, alpha * 0.62);
  lobe(g, cx, cy + ry * 0.15, rx * 0.86, ry * 0.62, col, INK, alpha * 0.42);
}

// Firm flat base: a low, wide, dark slab with a soft wet rim. A cumulus base is
// flat, not a row of balls.
function flatBase(g, cx, cy, rx, ry, col, alpha) {
  lobe(g, cx, cy - ry * 0.5, rx * 0.95, ry * 1.15, col, INK, alpha * 0.72);
  lobe(g, cx, cy, rx, ry, col, INK, alpha * 0.92);
}

// Each painter draws inside the cell's art box [x0..x1] x [y0..y1] only
// (112 x 240 px, 8 px clear margin all round). Shapes are sized to fill the
// cell so a stretched quad reads as one painted mass, not a small saucer.
const PAINTERS = {
  stratocumulus(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    // Low wide bank: soft cream crowns over three rows of slate-wet lobes.
    lobe(g, cx - 22, y0 + 60, 26, 30, CREAM, STEEL, 0.72);
    lobe(g, cx + 8, y0 + 52, 30, 32, CREAM, STEEL, 0.74);
    lobe(g, cx + 32, y0 + 70, 22, 26, SAND, STEEL, 0.70);
    for (let i = 0; i < 4; i++) {
      lobe(g, cx - 30 + i * 20 + (rng() - 0.5) * 3, y0 + 112 + (i % 2 ? 6 : 0), 24, 32,
        i % 2 ? CREAM : SAND, SLATE, 0.74);
    }
    for (let i = 0; i < 4; i++) {
      lobe(g, cx - 30 + i * 20 + (rng() - 0.5) * 3, y0 + 168 + (i % 2 ? 5 : 0), 24, 30,
        SAND, SLATE, 0.76);
    }
    base(g, cx, y0 + 210, 54, 26, SLATE, 0.86);
  },
  cumulusHumilis(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    // One small puffy mound, lit crown up top, flat wet base.
    lobe(g, cx - 4 + (rng() - 0.5) * 4, y0 + 76, 24, 28, CREAM, SAND, 0.80);
    lobe(g, cx + 20, y0 + 104, 22, 26, CREAM, STEEL, 0.76);
    lobe(g, cx - 24, y0 + 110, 24, 28, SAND, STEEL, 0.76);
    lobe(g, cx - 4, y0 + 128, 34, 34, CREAM, STEEL, 0.80);
    lobe(g, cx - 28, y0 + 158, 26, 30, SAND, SLATE, 0.78);
    lobe(g, cx + 24, y0 + 156, 28, 30, SAND, SLATE, 0.78);
    lobe(g, cx - 8, y0 + 182, 36, 26, SAND, SLATE, 0.76);
    lobe(g, cx + 16, y0 + 186, 32, 24, SAND, SLATE, 0.74);
    base(g, cx, y0 + 214, 50, 20, SLATE, 0.84);
  },
  cumulusCongestus(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    // One tall tower: a wide shadowed belly, a bulging lit crown, a firm flat
    // base. The right side and the lower third are wet slate; only the left
    // crown takes cream.
    lobe(g, cx + 10, y0 + 186, 44, 34, SLATE, INK, 0.92);     // wet underside right
    lobe(g, cx - 16, y0 + 192, 34, 28, STEEL, SLATE, 0.88);   // underside left
    lobe(g, cx + 6, y0 + 152, 48, 34, STEEL, SLATE, 0.90);    // wide belly
    lobe(g, cx - 14, y0 + 124, 38, 34, SAND, STEEL, 0.90);    // mid pile, lit
    lobe(g, cx + 16, y0 + 112, 32, 32, STEEL, SLATE, 0.84);   // mid right shade
    lobe(g, cx - 10, y0 + 86, 34, 32, CREAM, SAND, 0.90);     // upper pile
    lobe(g, cx + 8, y0 + 60, 30, 28, CREAM, STEEL, 0.90);     // crown
    lobe(g, cx - 18, y0 + 68, 20, 20, CREAM, SAND, 0.84);     // crown left bulge
    lobe(g, cx + 22, y0 + 76, 18, 18, SAND, STEEL, 0.80);     // crown right bulge
    flatBase(g, cx, y0 + 226, 50, 9, SLATE, 0.92);
  },
  cumulusNimbus(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    // A dark wall, not a pile: a full-width slab with a torn top, pale wet top
    // edges, and a near-black flat rain-dark underside.
    lobe(g, cx - 10, y0 + 150, 46, 44, SLATE, INK, 0.94);
    lobe(g, cx + 20, y0 + 156, 34, 40, SLATE, INK, 0.94);
    lobe(g, cx - 30, y0 + 190, 26, 34, STEEL, INK, 0.92);
    lobe(g, cx + 28, y0 + 192, 28, 32, STEEL, INK, 0.92);
    lobe(g, cx - 18, y0 + 74, 34, 34, STEEL, SLATE, 0.90);
    lobe(g, cx + 14, y0 + 66, 34, 32, STEEL, SLATE, 0.90);
    lobe(g, cx + 30, y0 + 86, 24, 26, SLATE, INK, 0.88);
    lobe(g, cx - 32, y0 + 96, 22, 24, SLATE, INK, 0.86);
    lobe(g, cx - 2, y0 + 44, 26, 24, CREAM, STEEL, 0.34);     // pale wet top edge
    lobe(g, cx + 22, y0 + 50, 18, 18, CREAM, STEEL, 0.22);
    flatBase(g, cx, y0 + 222, 52, 11, INK, 0.95);
  },
  altostratus(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    // Overcast sheets: four soft wide daubs that overlap into one veil, no
    // firm base (altostratus is a flat layer, not a puffy cloud).
    const rows = [
      [y0 + 44, 50, 26, CREAM, STEEL, 0.40],
      [y0 + 96, 52, 26, SAND, STEEL, 0.40],
      [y0 + 148, 51, 28, SAND, SLATE, 0.36],
      [y0 + 200, 48, 26, STEEL, SLATE, 0.32],
    ];
    for (const [y, rx, ry, top, bot, a] of rows) {
      lobe(g, cx + (rng() - 0.5) * 2, y, rx, ry, top, bot, a);
      lobe(g, cx - 22 + (rng() - 0.5) * 2, y + 14, rx * 0.50, ry * 0.72, top, bot, a * 0.7);
      lobe(g, cx + 22 + (rng() - 0.5) * 2, y + 16, rx * 0.50, ry * 0.72, top, bot, a * 0.7);
    }
  },
  cirrus(g, c, rng) {
    const { x0, y0 } = c.art;
    // Five thin diagonal wisps across the full cell.
    for (let k = 0; k < 5; k++) {
      const baseY = y0 + 22 + k * 46;
      const len = 10;
      for (let i = 0; i < len; i++) {
        const t = i / (len - 1);
        const taper = Math.sin(Math.PI * t);
        lobe(g, x0 + 8 + t * 96, baseY + t * 18 + (rng() - 0.5) * 3,
          4 + 7 * taper, 3.0 + 4.0 * taper, CREAM, k < 2 ? SAND : SLATE, 0.30 + 0.26 * taper);
      }
    }
  },
  virga(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    // Cap cloud on top, then rain streaks falling and fading down the cell.
    lobe(g, cx - 18, y0 + 36, 22, 24, SAND, SLATE, 0.80);
    lobe(g, cx + 4, y0 + 24, 24, 24, CREAM, STEEL, 0.82);
    lobe(g, cx + 22, y0 + 40, 18, 20, SAND, SLATE, 0.78);
    base(g, cx, y0 + 52, 36, 14, SLATE, 0.80);
    for (let j = 0; j < 7; j++) {
      const xi = cx - 36 + j * 12 + (rng() - 0.5) * 3;
      for (let n = 0; n < 11; n++) {
        const cy = y0 + 74 + n * 14 + (rng() - 0.5) * 3;
        lobe(g, xi, cy, 3.4, 9.0, SLATE, STEEL, 0.64 - n * 0.045);
      }
    }
  },
  wash(g, c, rng) {
    const { x0, y0 } = c.art;
    const cx = x0 + 56;
    const cy = y0 + 120;
    const grad = g.createRadialGradient(cx, cy, 0, cx, cy, 56);
    grad.addColorStop(0.00, `rgba(${CREAM},0.55)`);
    grad.addColorStop(0.55, `rgba(${SAND},0.28)`);
    grad.addColorStop(1.00, `rgba(${SAND},0)`);
    g.fillStyle = grad;
    g.fillRect(x0, y0, 112, 240);
  },
};

// Paint one cell (index 0..7) inside its art box. Exported so the Node test
// can hand it a recording 2D context and check the pixel bounds per cell.
export function paintCloudCell(g, index) {
  const cell = CLOUD_CELLS[index];
  const fn = cell && PAINTERS[cell.name];
  if (!fn) return null;
  g.save();
  fn(g, cell, mulberry32(0xC10D5 + cell.index * 97));
  g.restore();
  return cell;
}

// Paint the whole 512x512 atlas on any canvas-2D context (browser or mock).
// Returns the number of cells painted (8).
export function paintCloudAtlas(g) {
  if (!g) throw new Error('paintCloudAtlas needs a 2D context');
  g.save();
  if (typeof g.clearRect === 'function') g.clearRect(0, 0, ATLAS_SIZE, ATLAS_SIZE);
  for (let i = 0; i < CLOUD_CELLS.length; i++) paintCloudCell(g, i);
  g.restore();
  return CLOUD_CELLS.length;
}

// -------------------------------------------------------------- layouts ----
// Slots are sorted by draw order: the first slots are the variant's signature
// shapes (they are the ones a Q0 phone keeps with its 3-cloud cap).
//
// az: azimuth in degrees, world frame: 0 = +x (east), 90 = +z (south),
//     180 = -x (west), 225 = moon (north-west, 38 deg up).
//     The S1 road view at the photo spot (26.1, -629.6; heading 90) faces
//     az 24 and the portrait frame shows az ~5..43, so the cloud bank sits
//     at ROAD_BANK_AZ az 3..45 (left and centre of the road view) and the
//     right side az 49..150 stays open for clearDawn and gathering. Golden
//     Dusk and Moonlit Night centre their slots on the same road view.
// t, ramp: cloudCover threshold and fade ramp (smoothstep). t < 0 = always on.
export const ROAD_VIEW_AZ = 24;
export const ROAD_BANK_AZ = Object.freeze([3, 45]);
export const OPEN_RIGHT_AZ = Object.freeze([49, 150]);
export const MOON_AZ = 225;

const S = (cell, az, y, dist, w, h, alpha, t, ramp = 0.15) => Object.freeze({
  cell, az, y, dist, w, h, alpha, t, ramp,
});

// 01 Clear Dawn: 4 small cumulus humilis low + 1 high cirrus streak on a road-view
// bank (az 3..45); the right side (az 49..150) stays open. More low clouds
// fade in only as cover rises.
const LAYOUT_CLEAR_DAWN = Object.freeze([
  S('cumulusHumilis', 18, 210, 580, 108, 46, 0.66, -0.5, 0.5),
  S('cumulusHumilis', 27, 221, 620, 118, 52, 0.66, -0.5, 0.5),
  S('cumulusHumilis', 35, 211, 590, 100, 44, 0.62, -0.5, 0.5),
  S('cumulusHumilis', 42, 217, 610, 110, 48, 0.62, -0.5, 0.5),
  S('cirrus', 23, 285, 700, 200, 74, 0.52, -0.5, 0.5),
  S('altostratus', 17, 249, 680, 230, 72, 0.36, 0.30, 0.15),
  S('cumulusHumilis', 9, 205, 570, 96, 42, 0.62, 0.35, 0.15),
  S('altostratus', 39, 253, 690, 240, 76, 0.36, 0.42, 0.15),
  S('cumulusHumilis', 44, 208, 590, 104, 46, 0.60, 0.50, 0.15),
  S('altostratus', 29, 235, 650, 220, 66, 0.38, 0.58, 0.14),
  S('cumulusHumilis', 5, 220, 600, 108, 48, 0.60, 0.66, 0.14),
  S('altostratus', 33, 265, 690, 230, 72, 0.36, 0.74, 0.14),
  S('stratocumulus', 23, 230, 640, 210, 74, 0.50, 0.82, 0.10),
  S('stratocumulus', 11, 235, 660, 220, 78, 0.50, 0.90, 0.08),
]);

// 02 Misty Morning: a flat stratocumulus blanket all round, low and wide, with
// soft alto sheets and two washes. No tall shapes.
const LAYOUT_MISTY_MORNING = Object.freeze([
  S('stratocumulus', 10, 220, 560, 300, 90, 0.50, 0.00, 0.12),
  S('stratocumulus', 24, 210, 540, 320, 92, 0.52, 0.02, 0.12),
  S('stratocumulus', 33, 219, 570, 300, 88, 0.50, 0.05, 0.12),
  S('stratocumulus', 19, 243, 580, 290, 86, 0.46, 0.08, 0.12),
  S('altostratus', 14, 260, 620, 340, 96, 0.40, 0.10, 0.12),
  S('stratocumulus', 359, 225, 560, 300, 88, 0.46, 0.12, 0.12),
  S('stratocumulus', 260, 215, 560, 300, 88, 0.40, 0.15, 0.12),
  S('stratocumulus', 180, 218, 570, 300, 88, 0.40, 0.17, 0.12),
  S('stratocumulus', 280, 219, 565, 300, 86, 0.40, 0.20, 0.12),
  S('altostratus', 28, 266, 640, 340, 96, 0.38, 0.22, 0.12),
  S('altostratus', 4, 255, 630, 330, 92, 0.36, 0.25, 0.12),
  S('stratocumulus', 220, 222, 560, 300, 86, 0.40, 0.28, 0.12),
  S('wash', 16, 245, 700, 360, 200, 0.24, 0.31, 0.12),
  S('wash', 140, 235, 700, 360, 200, 0.24, 0.34, 0.12),
]);

// 03 Gathering Rain Clouds: a tall cumulus congestus bank in the road view (az 3..45)
// with the right side open; alto sheets fill in as cover rises, nimbus only
// near full cover.
const LAYOUT_GATHERING = Object.freeze([
  S('cumulusCongestus', 21, 244, 590, 120, 170, 0.80, -0.5, 0.5),
  S('cumulusCongestus', 31, 240, 580, 112, 160, 0.76, 0.35, 0.18),
  S('cumulusCongestus', 41, 243, 585, 115, 162, 0.76, 0.45, 0.18),
  S('altostratus', 13, 253, 680, 250, 84, 0.40, 0.55, 0.16),
  S('altostratus', 37, 258, 680, 250, 84, 0.40, 0.62, 0.16),
  S('altostratus', 9, 240, 670, 230, 78, 0.36, 0.70, 0.14),
  S('altostratus', 43, 243, 660, 230, 78, 0.36, 0.76, 0.14),
  S('cumulusHumilis', 25, 205, 580, 110, 48, 0.60, 0.80, 0.14),
  S('cumulusHumilis', 17, 200, 560, 100, 44, 0.60, 0.84, 0.14),
  S('altostratus', 5, 235, 650, 220, 74, 0.36, 0.88, 0.12),
  S('cumulusNimbus', 23, 240, 610, 300, 150, 0.64, 0.90, 0.10),
  S('cumulusNimbus', 37, 237, 620, 290, 146, 0.64, 0.93, 0.07),
  S('stratocumulus', 11, 225, 600, 220, 80, 0.46, 0.90, 0.10),
  S('wash', 29, 265, 700, 340, 190, 0.24, 0.95, 0.05),
]);

// 04 Storm: full cover all the way round. The 5 nimbus slots overlap edge to
// edge across the road view (az 355..44) so they read as one closed dark bank,
// low enough to leave daylight only near the horizon. Then alto, strato, wash.
const LAYOUT_STORM = Object.freeze([
  S('cumulusNimbus', 355, 228, 550, 300, 150, 0.78, 0.020, 0.12),
  S('cumulusNimbus', 8, 224, 545, 310, 154, 0.80, 0.088, 0.12),
  S('cumulusNimbus', 20, 221, 540, 310, 156, 0.80, 0.156, 0.12),
  S('altostratus', 32, 266, 660, 300, 96, 0.50, 0.224, 0.12),
  S('cumulusNimbus', 32, 223, 545, 310, 154, 0.80, 0.292, 0.12),
  S('altostratus', 4, 268, 660, 300, 96, 0.50, 0.360, 0.12),
  S('cumulusNimbus', 44, 227, 548, 300, 150, 0.78, 0.428, 0.12),
  S('altostratus', 160, 271, 690, 300, 96, 0.42, 0.496, 0.12),
  S('stratocumulus', 280, 220, 590, 270, 98, 0.54, 0.564, 0.11),
  S('altostratus', 220, 265, 680, 300, 96, 0.42, 0.624, 0.11),
  S('stratocumulus', 100, 225, 580, 280, 120, 0.60, 0.684, 0.10),
  S('stratocumulus', 190, 218, 590, 270, 96, 0.54, 0.736, 0.10),
  S('wash', 24, 255, 700, 360, 200, 0.26, 0.788, 0.08),
  S('stratocumulus', 130, 215, 585, 260, 92, 0.54, 0.832, 0.08),
]);

// 05 Golden Dusk: warm high cirrus streaks and alto sheets over the low west
// sun; only a few low humilis at high cover. No nimbus.
const LAYOUT_GOLDEN_DUSK = Object.freeze([
  S('cirrus', 37, 290, 700, 200, 74, 0.72, -0.5, 0.5),
  S('cirrus', 51, 283, 710, 210, 78, 0.70, -0.5, 0.5),
  S('altostratus', 41, 254, 680, 250, 84, 0.46, 0.05, 0.15),
  S('cirrus', 25, 285, 700, 190, 70, 0.66, 0.15, 0.20),
  S('altostratus', 55, 263, 680, 240, 82, 0.44, 0.24, 0.20),
  S('altostratus', 29, 241, 670, 240, 80, 0.42, 0.45, 0.15),
  S('altostratus', 59, 248, 670, 230, 78, 0.42, 0.53, 0.15),
  S('cirrus', 15, 278, 705, 190, 70, 0.62, 0.60, 0.15),
  S('altostratus', 21, 260, 665, 230, 76, 0.40, 0.66, 0.14),
  S('altostratus', 63, 255, 680, 230, 76, 0.40, 0.72, 0.14),
  S('cumulusHumilis', 45, 210, 600, 110, 48, 0.60, 0.78, 0.14),
  S('cumulusHumilis', 33, 207, 610, 110, 48, 0.60, 0.84, 0.14),
  S('cumulusHumilis', 55, 214, 590, 100, 44, 0.56, 0.90, 0.10),
  S('wash', 43, 245, 700, 340, 190, 0.24, 0.95, 0.05),
]);

// 06 Moonlit Night: pale lit stratocumulus patches gathered toward the moon
// direction (az 225, elevation ~18-24 deg, in the upper chase frame band;
// the moon sits higher at 38 deg el), with thin alto, wash and one wisp. No nimbus.
const LAYOUT_MOONLIT_NIGHT = Object.freeze([
  S('stratocumulus', 35, 246, 660, 200, 78, 0.62, 0.020, 0.12),
  S('stratocumulus', 26, 230, 640, 185, 72, 0.58, 0.082, 0.12),
  S('stratocumulus', 44, 232, 640, 185, 72, 0.58, 0.144, 0.12),
  S('altostratus', 30, 268, 690, 230, 80, 0.42, 0.206, 0.12),
  S('stratocumulus', 39, 254, 670, 190, 74, 0.56, 0.268, 0.12),
  S('wash', 35, 250, 700, 300, 170, 0.24, 0.330, 0.12),
  S('stratocumulus', 21, 250, 670, 180, 70, 0.50, 0.392, 0.12),
  S('stratocumulus', 49, 248, 665, 180, 70, 0.50, 0.454, 0.12),
  S('altostratus', 42, 262, 640, 220, 76, 0.40, 0.516, 0.12),
  S('stratocumulus', 46, 216, 630, 170, 66, 0.48, 0.578, 0.12),
  S('stratocumulus', 22, 218, 630, 170, 66, 0.48, 0.640, 0.12),
  S('wash', 28, 272, 710, 300, 170, 0.22, 0.702, 0.12),
  S('altostratus', 46, 276, 700, 220, 76, 0.36, 0.764, 0.12),
  S('cirrus', 35, 284, 720, 190, 68, 0.42, 0.826, 0.12),
]);

export const CLOUD_LAYOUTS = Object.freeze({
  clearDawn: LAYOUT_CLEAR_DAWN,
  mistyMorning: LAYOUT_MISTY_MORNING,
  gathering: LAYOUT_GATHERING,
  storm: LAYOUT_STORM,
  goldenDusk: LAYOUT_GOLDEN_DUSK,
  moonlitNight: LAYOUT_MOONLIT_NIGHT,
});

// The cloudCover each variant row carries (variantLook output when forced).
export const VARIANT_COVER = Object.freeze({
  clearDawn: 0.25, mistyMorning: 0.45, gathering: 0.75,
  storm: 1.0, goldenDusk: 0.30, moonlitNight: 0.35,
});

export const CLOUD_SLOTS = 14;
export const CLOUD_TIER_CAP = Object.freeze({ 0: 3, 1: 8, 2: 14 });
export const Q0_ALPHA_CAP = 0.55;
export const PRESENCE_MIN = 0.02;

// Virga card: under the gathering congestus bank, gathering only, cover >= 0.35,
// Q1/Q2 only (the Q0 phone keeps its 3-cloud cap).
export const VIRGA = Object.freeze({
  cell: 'virga', az: 21, y: 66, dist: 595, w: 62, h: 130,
  alpha: 0.62, minCover: 0.35, minTier: 1,
});

// Birds: one Points draw of 5 flecks on a slow circle; clearDawn + goldenDusk
// only, Q1/Q2 only, and they fade out when cover goes overcast.
export const BIRDS = Object.freeze({
  count: 5, variants: Object.freeze(['clearDawn', 'goldenDusk']),
  minTier: 1, radius: 90, height: 70, speed: 0.035, alpha: 0.62,
  fadeFrom: 0.35, fadeSpan: 0.25,
});

export function smoothstep(a, b, x) {
  const t = clamp01((x - a) / ((b - a) || 1e-6));
  return t * t * (3 - 2 * t);
}

// Smooth 0..1 presence of one slot at a cloudCover value.
export function slotPresence(slot, cover) {
  const c = clamp01(cover);
  const t = Number.isFinite(slot.t) ? slot.t : 0;
  const r = Math.max(1e-4, Number.isFinite(slot.ramp) ? slot.ramp : 0.15);
  return smoothstep(t, t + r, c);
}

// Full cloud picture for one frame. Reuses `out` when given (no allocation in
// the frame loop). Returns:
//   { variant, cover, tier, cap, slots[14] {.., presence, visible, opacity},
//     count, nimbus, virga {visible, opacity, ...}, birds {visible, opacity} }
export function cloudPlan(variantId, cover, tier, out = {}) {
  const id = CLOUD_LAYOUTS[variantId] ? variantId : 'clearDawn';
  const layout = CLOUD_LAYOUTS[id];
  const tierRaw = Math.round(Number(tier));
  const tierN = Number.isFinite(tierRaw) ? Math.max(0, Math.min(2, tierRaw)) : 2;
  const cap = CLOUD_TIER_CAP[tierN];
  const c = clamp01(cover);
  out.variant = id;
  out.cover = c;
  out.tier = tierN;
  out.cap = cap;
  if (!Array.isArray(out.slots)) out.slots = [];
  let count = 0, nimbus = 0, visible = 0;
  for (let i = 0; i < CLOUD_SLOTS; i++) {
    const s = layout[i];
    const presence = slotPresence(s, c);
    const slot = out.slots[i] || (out.slots[i] = {});
    slot.index = i;
    slot.cell = s.cell;
    slot.az = s.az;
    slot.y = s.y;
    slot.dist = s.dist;
    slot.w = s.w;
    slot.h = s.h;
    slot.alpha = s.alpha;
    slot.t = s.t;
    slot.presence = presence;
    // Visible while there is any presence and the tier cap is not reached.
    slot.visible = presence > PRESENCE_MIN && visible < cap;
    if (slot.visible) {
      visible += 1;
      count += 1;
      if (s.cell === 'cumulusNimbus') nimbus += 1;
    }
    let opacity = s.alpha * presence;
    if (tierN === 0) opacity = Math.min(opacity, Q0_ALPHA_CAP);
    slot.opacity = slot.visible ? clamp01(opacity) : 0;
  }
  out.slots.length = CLOUD_SLOTS;
  out.count = count;
  out.nimbus = nimbus;

  // Virga: gathering only, Q1/Q2, once the congestus bank is in.
  if (!out.virga) out.virga = {};
  const v = out.virga;
  const vOn = id === 'gathering' && tierN >= VIRGA.minTier && c >= VIRGA.minCover;
  v.cell = VIRGA.cell;
  v.az = VIRGA.az; v.y = VIRGA.y; v.dist = VIRGA.dist; v.w = VIRGA.w; v.h = VIRGA.h;
  v.visible = vOn;
  v.opacity = vOn ? clamp01(VIRGA.alpha * smoothstep(VIRGA.minCover, VIRGA.minCover + 0.15, c)) : 0;

  // Birds: clearDawn + goldenDusk, Q1/Q2, fading out as cover goes overcast.
  if (!out.birds) out.birds = {};
  const b = out.birds;
  b.count = BIRDS.count;
  b.radius = BIRDS.radius;
  b.height = BIRDS.height;
  const bAllowed = tierN >= BIRDS.minTier && BIRDS.variants.includes(id);
  const bOpacity = bAllowed ? clamp01((1 - (c - BIRDS.fadeFrom) / BIRDS.fadeSpan) * BIRDS.alpha) : 0;
  b.opacity = bOpacity;
  b.visible = bOpacity > 0.01;
  return out;
}

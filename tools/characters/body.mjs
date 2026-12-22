// Assembles one character (in the shared pack's 1.0-scale rest pose) from a spec.
import { THREE, V, clamp, lerp, smooth, profile, part, loft, sheet, ellipsoid, softbox, cylinder, tube, torus } from './mesh.mjs';

const TAU = Math.PI * 2;
export const HEAD_JOINT = [0, 1.52, 0];

// ---------------------------------------------------------------- skin weights
const one = (bone) => () => [[bone, 1]];
const mix = (a, b, t) => (t <= 0 ? [[a, 1]] : t >= 1 ? [[b, 1]] : [[a, 1 - t], [b, t]]);
const sideName = (name, side) => `${name}.${side > 0 ? 'L' : 'R'}`;

function torsoW(p) {
  if (p.y < 1.08) return mix('hips', 'spine', smooth(0.96, 1.06, p.y));
  const w = mix('spine', 'chest', smooth(1.1, 1.22, p.y));
  const s = smooth(0.12, 0.2, Math.abs(p.x)) * smooth(1.27, 1.37, p.y) * 0.45;
  if (s > 0) return [['chest', 1 - s], [sideName('shoulder', p.x), s]];
  return w;
}
function armW(side) {
  return (p) => {
    const x = Math.abs(p.x);
    if (x < 0.3) return mix('chest', sideName('upper_arm', side), smooth(0.155, 0.27, x));
    if (x < 0.66) return mix(sideName('upper_arm', side), sideName('lower_arm', side), smooth(0.47, 0.57, x));
    return mix(sideName('lower_arm', side), sideName('hand', side), smooth(0.73, 0.79, x));
  };
}
function legW(side) {
  return (p) => {
    if (p.y > 0.72) return mix('hips', sideName('upper_leg', side), smooth(0.98, 0.84, p.y) || smooth(-0.98, -0.84, -p.y));
    if (p.y > 0.3) return mix(sideName('lower_leg', side), sideName('upper_leg', side), smooth(0.46, 0.58, p.y));
    return mix(sideName('foot', side), sideName('lower_leg', side), smooth(0.11, 0.19, p.y));
  };
}
// Hanging cloth (coat tails, aprons, skirts) follows the thigh it sits over.
function clothW(p) {
  const t = smooth(1.0, 0.55, 0) || clamp((0.96 - p.y) / 0.4, 0, 1) * 0.85;
  if (t <= 0) return torsoW(p);
  const left = smooth(-0.07, 0.07, p.x);
  return [['hips', 1 - t], ['upper_leg.L', t * left], ['upper_leg.R', t * (1 - left)]].filter((e) => e[1] > 0.001);
}
const headW = one('head');

// ---------------------------------------------------------------- the builder
export function buildCharacter(spec) {
  const parts = [];
  const add = (...p) => parts.push(...p.flat(Infinity).filter(Boolean));
  const f = !!spec.female;
  const g = spec.girth || 1;
  const sw = spec.shoulders || 1;
  const belly = spec.belly || 0;
  const q = spec.lod || 1;                       // <1 = lighter mesh
  const seg = (n) => Math.max(6, Math.round(n * q));
  const skin = spec.skin;
  const top = spec.top;
  const pants = spec.pants;
  const jacket = spec.jacket;

  // Torso profile: [y, halfWidth, halfDepth, zCentre]
  const torsoRows = f ? [
    [0.87, 0.085, 0.062, 0], [0.92, 0.152, 0.108, -0.004], [1.0, 0.145, 0.098, 0], [1.08, 0.118, 0.085, 0.002],
    [1.18, 0.134, 0.102, 0.008], [1.27, 0.156, 0.115, 0.012], [1.35, 0.170, 0.096, 0], [1.405, 0.138, 0.075, -0.004],
    [1.45, 0.058, 0.055, -0.006],
  ] : [
    [0.87, 0.085, 0.062, 0], [0.92, 0.142, 0.103, -0.003], [1.0, 0.14, 0.096, 0], [1.08, 0.134, 0.094, 0.002],
    [1.18, 0.156, 0.108, 0.005], [1.28, 0.182, 0.118, 0.006], [1.36, 0.19, 0.104, 0], [1.405, 0.154, 0.084, -0.004],
    [1.455, 0.062, 0.06, -0.006],
  ];
  const torsoAt = (y) => {
    const [rx, rz, zc] = profile(torsoRows, y);
    const gut = belly * Math.exp(-(((y - 1.06) / 0.11) ** 2));
    const wide = y > 1.2 ? sw : 1;
    return [rx * g * wide + gut * 0.35, rz * g + gut * 0.75, zc + gut * 0.55];
  };
  // Point on the torso surface; th = 0 is the front, +th goes to the left side.
  const onTorso = (th, y, off = 0) => {
    const [rx, rz, zc] = torsoAt(y);
    const e = 2 / 2.4;
    const s = Math.sin(th), c = Math.cos(th);
    return V((rx + off) * Math.sign(s) * Math.abs(s) ** e, y, zc + (rz + off) * Math.sign(c) * Math.abs(c) ** e);
  };
  const axisOf = (p) => V(0, p.y, 0);
  const shell = (th0, th1, y0, y1, off, color, opts = {}, nu = 10, nv = 5) => sheet(
    (u, v) => {
      const y = lerp(typeof y0 === 'function' ? y0(u) : y0, typeof y1 === 'function' ? y1(u) : y1, v);
      return onTorso(lerp(th0, th1, u), y, typeof off === 'function' ? off(u, v) : off);
    }, seg(nu), seg(nv), axisOf, color, opts.weight || torsoW, opts);
  const front = (y, off = 0, x = 0) => {
    const [rx, rz, zc] = torsoAt(y);
    const nx = clamp(Math.abs(x) / (rx + off), 0, 0.98);
    return [x, y, zc + (rz + off) * (1 - nx ** 2.4) ** (1 / 2.4)];
  };
  const back = (y, off = 0) => { const [, rz, zc] = torsoAt(y); return zc - rz - off; };

  // ---- base torso: shirt above the belt, trousers below it
  const ringsFor = (lo, hi, n) => {
    const out = [];
    for (let i = 0; i <= n; i++) {
      const y = lerp(lo, hi, i / n);
      const [rx, rz, zc] = torsoAt(y);
      out.push({ at: y, c: [0, zc], r: [rx, rz], e: 2.4 });
    }
    return out;
  };
  add(loft('y', ringsFor(0.87, 0.99, 4), seg(18), pants.color, torsoW));
  add(loft('y', ringsFor(0.985, 1.455, 11), seg(18), top.color, torsoW));
  add(loft('y', [
    { at: 1.415, c: [0, -0.006], r: [0.052 * g, 0.05 * g] },
    { at: 1.5, c: [0, -0.002], r: [0.043 * Math.sqrt(g), 0.043] },
    { at: 1.57, c: [0, 0.0], r: [0.046, 0.046] },
  ], seg(10), skin, (p) => mix('neck', 'head', smooth(1.49, 1.56, p.y))));

  // ---- arms
  const sleeves = top.sleeves || 'long';
  const outer = jacket && !jacket.sleeveless ? jacket : null;
  const armRows = [[0.19, 0.052, 1.365], [0.23, 0.057, 1.368], [0.3, 0.053, 1.376], [0.45, 0.047, 1.38],
    [0.52, 0.044, 1.38], [0.6, 0.043, 1.38], [0.7, 0.034, 1.38], [0.78, 0.027, 1.378]];
  const armRing = (side, x, extra) => {
    const [r, y] = profile(armRows, x);
    return { at: x * side, c: [y, 0], r: [r * Math.sqrt(g) * (f ? 0.88 : 1) + extra, r * Math.sqrt(g) * (f ? 0.88 : 1) + extra] };
  };
  const armLoft = (side, xs, extra, color, opts) => loft('x', (side > 0 ? xs : xs.slice().reverse()).map((x) => armRing(side, x, extra)),
    seg(10), color, armW(side), opts);
  for (const side of [1, -1]) {
    const cloth = outer ? outer.color : top.color;
    const extra = outer ? 0.011 : 0.003;
    const len = outer ? (outer.rolled ? 'rolled' : 'long') : sleeves;
    const end = len === 'long' ? 0.745 : len === 'rolled' ? 0.53 : len === 'short' ? 0.36 : 0.2;
    const xs = [0.19, 0.23, 0.27, 0.32, 0.4, 0.47, 0.52, 0.57, 0.65, 0.72, 0.745].filter((x) => x < end);
    xs.push(end);
    if (len === 'none') add(armLoft(side, [0.19, 0.23, 0.3, 0.45, 0.52, 0.6, 0.7, 0.78], 0, skin));
    else {
      add(armLoft(side, xs, extra, cloth));
      if (end < 0.74) add(armLoft(side, [end - 0.02, 0.47, 0.52, 0.57, 0.65, 0.72, 0.78].filter((x, i) => i === 0 || x > end), 0, skin));
      // cuff / rolled band
      add(armLoft(side, [end - 0.035, end + 0.006], extra + 0.007, outer && outer.cuff ? outer.cuff : (top.cuff || cloth), { hull: false }));
    }
    if (outer && outer.elbow) add(ellipsoid([0.5 * side, 1.38, -0.052], [0.055, 0.036, 0.016], outer.elbow, armW(side), { hull: false }));
    if (spec.armband && side > 0) add(armLoft(side, [0.29, 0.36], 0.019, spec.armband, { hull: false }));
    // shoulder ball sits on the joint, so it keeps its shape as the arm swings
    const ball = (outer ? 0.055 : 0.049) * Math.sqrt(g) * (f ? 0.88 : 1);
    add(ellipsoid([0.19 * side * Math.min(sw * g, 1.04), 1.355, 0], [ball * 1.05, ball, ball], len === 'none' ? skin : cloth,
      () => [['chest', 0.4], [sideName('upper_arm', side), 0.6]], { hull: false }, 12, 9));
    addHand(side);
  }

  function addHand(side) {
    const col = spec.gloves || skin;
    const w = armW(side);
    const k = f ? 0.9 : 1;
    add(softbox([0.808 * side, 1.376, 0], [0.085, 0.033 * k, 0.07 * k], col, w, { hull: true, ink: 0.006 }, 0.6, 8, 6));
    const tips = spec.gloves && spec.fingerless ? skin : col;
    for (let i = 0; i < 4; i++) {
      const z = (i - 1.5) * 0.0172 * k;
      const L = [0.05, 0.06, 0.058, 0.045][i] * k;
      add(tube([[0.84 * side, 1.377, z], [(0.84 + L * 0.6) * side, 1.373, z * 1.05], [(0.84 + L) * side, 1.361, z * 1.08]],
        0.0088 * k, tips, w, { hull: false }, 3, 5));
      add(ellipsoid([(0.84 + L) * side, 1.361, z * 1.08], [0.0088 * k, 0.0088 * k, 0.0088 * k], tips, w, { hull: false }, 5, 4));
    }
    add(tube([[0.79 * side, 1.372, 0.026], [0.825 * side, 1.364, 0.052], [0.853 * side, 1.357, 0.062]], 0.0115 * k, col, w, { hull: false }, 3, 5));
    add(ellipsoid([0.853 * side, 1.357, 0.062], [0.0115, 0.0115, 0.0115], tips, w, { hull: false }, 5, 4));
    if (spec.gloves) add(loft('x', [{ at: 0.735 * side, c: [1.378, 0], r: [0.036, 0.036] }, { at: 0.775 * side, c: [1.378, 0], r: [0.031, 0.037] }], seg(8), col, w, { hull: false }));
  }

  // ---- legs and footwear
  const legRows = [[0.1, 0.042], [0.2, 0.046], [0.36, 0.055], [0.47, 0.054], [0.53, 0.056], [0.68, 0.067], [0.84, 0.079], [0.95, 0.082]];
  const loose = pants.loose ? 0.014 : 0;
  const legRad = (y) => profile(legRows, y)[0] * Math.sqrt(g) * (f ? 0.95 : 1);
  const legX = (y) => lerp(0.096, 0.082, smooth(0.5, 0.95, y)) * (g > 1 ? Math.sqrt(g) : 1);
  const legLoft = (side, ys, extra, color, opts) => loft('y', ys.map((y) => ({ at: y, c: [legX(y) * side, 0], r: [legRad(y) + extra, legRad(y) + extra] })),
    seg(10), color, legW(side), opts);
  const shoes = spec.shoes;
  const bootTop = { boot: 0.21, wader: 0.44, sneaker: 0.125, shoe: 0.12, bare: 0.1, wrap: 0.19 }[shoes.type];
  for (const side of [1, -1]) {
    const hem = pants.style === 'shorts' ? 0.56 : pants.style === 'capri' ? 0.3 : Math.max(0.14, bootTop - 0.04);
    const ys = [hem, 0.2, 0.3, 0.4, 0.47, 0.53, 0.6, 0.7, 0.84, 0.95].filter((y) => y >= hem);
    add(legLoft(side, ys, loose + 0.002, pants.color));
    if (pants.style === 'shorts' || pants.style === 'capri') {
      add(legLoft(side, [bootTop - 0.04, 0.24, 0.36, 0.47, 0.53, hem + 0.03].filter((y) => y <= hem + 0.03), -0.002, pants.under || skin));
      add(legLoft(side, [hem - 0.004, hem + 0.035], loose + 0.009, pants.color, { hull: false }));
    }
    if (pants.rolled) add(legLoft(side, [Math.max(hem, 0.19), Math.max(hem, 0.19) + 0.045], loose + 0.012, pants.cuff || pants.color, { hull: false }));
    if (pants.gathered) add(legLoft(side, [hem, hem + 0.04], loose + 0.008, pants.color, { hull: false }));
    if (pants.cargo) add(softbox([(legX(0.66) + legRad(0.66) + 0.004) * side, 0.66, 0.004], [0.03, 0.13, 0.085], pants.pocket || pants.color, legW(side), { hull: true, ink: 0.006 }, 0.3, 8, 6));
    const kneeSide = pants.patch === 'both' || (side > 0 ? pants.patch === 'left' : pants.patch === 'right');
    if (pants.patchColor && kneeSide) {
      add(sheet((u, v) => {
        const a = lerp(-0.75, 0.75, u), y = lerp(0.45, 0.58, v), r = legRad(y) + loose + 0.007;
        return V(legX(y) * side + Math.sin(a) * r, y, Math.cos(a) * r);
      }, 5, 3, (p) => V(legX(p.y) * side, p.y, 0), pants.patchColor, legW(side), { hull: false }));
    }
    addShoe(side);
  }

  function addShoe(side) {
    const x = 0.096 * side * (g > 1 ? Math.sqrt(g) : 1);
    const t = shoes.type;
    const foot = one(sideName('foot', side));
    if (t === 'bare') {
      add(softbox([x, 0.04, 0.04], [0.085, 0.065, 0.2], skin, foot, {}, 0.7, 10, 6));
      add(loft('y', [{ at: 0.05, c: [x, -0.01], r: [0.036, 0.04] }, { at: 0.15, c: [x, 0], r: [0.04, 0.04] }], seg(8), skin, legW(side), { hull: false }));
      return;
    }
    const big = t === 'sneaker' || t === 'shoe' ? 1 : 1.07;
    add(loft('z', [
      { at: -0.075, c: [x, 0.058], r: [0.036 * big, 0.04] },
      { at: -0.045, c: [x, 0.072], r: [0.054 * big, 0.056] },
      { at: 0.03, c: [x, 0.07], r: [0.055 * big, 0.052] },
      { at: 0.1, c: [x, 0.056], r: [0.055 * big, 0.038] },
      { at: 0.15, c: [x, 0.048], r: [0.043 * big, 0.028] },
      { at: 0.168, c: [x, 0.043], r: [0.022, 0.016] },
    ], seg(10), shoes.color, foot));
    add(softbox([x, 0.019, 0.045], [0.122 * big, 0.038, 0.262], shoes.sole, foot, { ink: 0.008 }, 0.22, 10, 6));
    if (shoes.toe) add(ellipsoid([x, 0.05, 0.142], [0.043, 0.03, 0.036], shoes.toe, foot, { hull: false }));
    const height = t === 'sneaker' || t === 'shoe' ? 0.13 : bootTop;
    add(loft('y', [
      { at: 0.07, c: [x, -0.012], r: [0.052 * big, 0.058] },
      { at: height, c: [x, -0.004], r: [0.049 * big + (t === 'wader' ? 0.016 : 0), 0.051 + (t === 'wader' ? 0.016 : 0)] },
    ], seg(10), shoes.color, legW(side)));
    add(loft('y', [{ at: height - 0.012, c: [x, -0.004], r: [0.058 * big + (t === 'wader' ? 0.012 : 0), 0.06 + (t === 'wader' ? 0.012 : 0)] },
      { at: height + 0.008, c: [x, -0.004], r: [0.058 * big + (t === 'wader' ? 0.012 : 0), 0.06 + (t === 'wader' ? 0.012 : 0)] }], seg(10), shoes.trim || shoes.sole, legW(side), { hull: false }));
    if (t === 'sneaker' || t === 'boot') {
      for (let i = 0; i < 3; i++) add(cylinder([x - 0.026, 0.118 - i * 0.004, 0.045 + i * 0.027], [x + 0.026, 0.118 - i * 0.004, 0.045 + i * 0.027], 0.005, 0.005, shoes.lace || shoes.sole, foot, { hull: false }, 4));
    }
    if (t === 'wrap') for (let i = 0; i < 3; i++) add(torus([x, 0.09 + i * 0.035, -0.006], 0.056, 0.008, shoes.trim, legW(side), { rot: [Math.PI / 2, 0, 0], hull: false }, 10, 4));
  }

  // ---- neckline details
  if (top.henley) {
    add(shell(-0.1, 0.1, 1.27, 1.43, 0.004, top.placket || top.color, { hull: false }, 2, 5));
    for (const y of [1.3, 1.345, 1.39]) add(ellipsoid(front(y, 0.008), [0.007, 0.007, 0.004], spec.ink, torsoW, { hull: false }, 5, 4));
  }
  if (!top.hoodie) add(torus([0, 1.45, -0.002], 0.058 * g, 0.011, top.collar || top.color, torsoW, { rot: [Math.PI / 2 + 0.16, 0, 0], hull: false }, 12, 4));
  if (top.hoodie) {
    add(ellipsoid([0, 1.425, -0.095], [0.125, 0.085, 0.07], top.color, torsoW, { rot: [-0.35, 0, 0] }));
    add(torus([0, 1.445, 0.002], 0.068, 0.022, top.color, torsoW, { rot: [Math.PI / 2 + 0.22, 0, 0], hull: false }, 12, 5));
    for (const s of [1, -1]) add(cylinder(front(1.41, 0.012, 0.035 * s), front(1.27, 0.016, 0.042 * s), 0.0045, 0.0045, top.string || spec.ink, torsoW, { hull: false }, 4));
    add(shell(-0.75, 0.75, 1.02, 1.13, 0.012, top.pocket || top.color, { hull: false }, 8, 2));
  }
  if (top.pockets) for (const s of [1, -1]) add(shell(0.3 * s, 0.85 * s, 1.24, 1.31, 0.008, top.pockets, { hull: false }, 3, 2));
  if (top.stripe) add(shell(0, TAU, 1.22, 1.275, 0.003, top.stripe, { hull: false }, 18, 1));
  if (top.patch) add(shell(-0.85, -0.45, 1.12, 1.2, 0.006, top.patch, { hull: false }, 3, 2));
  if (top.sigil) add(shell(0.28, 0.62, 1.24, 1.32, 0.007, top.sigil, { hull: false }, 3, 2));

  // ---- jacket / coat / vest
  if (jacket) {
    const gap = jacket.closed ? 0.015 : (jacket.gap || 0.42);
    const off = jacket.thick || 0.017;
    const lining = jacket.lining || jacket.color;
    const hem = jacket.hem || 0.96;
    add(shell(gap, TAU - gap, hem, 1.405, off, jacket.color, { double: true, lining }, 18, 8));
    // shoulder roof closes the top of the jacket
    add(sheet((u, v) => {
      const th = lerp(gap, TAU - gap, u);
      const a = onTorso(th, 1.405, off), b = onTorso(th, 1.458, 0.012);
      return a.lerp(b, v);
    }, seg(18), 2, (p) => V(0, 1.2, 0), jacket.yoke || jacket.color, torsoW));
    if (jacket.yoke) {
      add(shell(gap, 1.5, (u) => 1.31, 1.406, off + 0.003, jacket.yoke, { hull: false }, 6, 2));
      add(shell(TAU - 1.5, TAU - gap, 1.31, 1.406, off + 0.003, jacket.yoke, { hull: false }, 6, 2));
      add(shell(1.5, TAU - 1.5, 1.32, 1.406, off + 0.003, jacket.yoke, { hull: false }, 10, 2));
    }
    if (hem > 0.9) add(shell(gap, TAU - gap, hem - 0.004, hem + 0.035, off + 0.005, jacket.trim || jacket.color, { hull: false }, 18, 1));
    if (!jacket.closed) for (const s of [1, -1]) {
      add(shell(gap * s, (gap + 0.13) * s, hem, 1.405, off + 0.006, jacket.trim || jacket.color, { hull: false }, 2, 8));
    }
    if (jacket.collar !== false) for (const s of [1, -1]) {
      add(sheet((u, v) => {
        const a = V(0.055 * s, 1.47, 0.04).lerp(V(0.09 * s, 1.445, -0.045), u);
        const b = V(...front(1.36, off + 0.02, 0.095 * s)).lerp(V(0.15 * s, 1.425, 0.01), u);
        return a.lerp(b, v);
      }, 3, 2, () => V(0, 1.3, -0.1), jacket.collarColor || jacket.trim || jacket.color, torsoW, { double: true }));
    }
    if (jacket.pockets) for (const s of [1, -1]) {
      add(shell((gap + 0.18) * s, (gap + 0.72) * s, 1.22, 1.3, off + 0.012, jacket.pockets, { hull: false }, 4, 2));
      add(shell((gap + 0.2) * s, (gap + 0.85) * s, 1.01, 1.1, off + 0.012, jacket.pockets, { hull: false }, 4, 2));
    }
    if (jacket.patch) {
      add(shell(-1.35, -0.95, 1.14, 1.23, off + 0.008, jacket.patch, { hull: false }, 3, 2));
      add(shell(2.5, 2.95, 1.05, 1.14, off + 0.008, jacket.patch, { hull: false }, 3, 2));
    }
    if (jacket.stripes) for (const s of [1, -1]) add(shell((gap + 0.14) * s, (gap + 0.3) * s, hem, 1.4, off + 0.009, jacket.stripes, { hull: false }, 2, 8));
    if (jacket.tails) {
      const low = jacket.tails;
      add(sheet((u, v) => {
        const th = lerp(gap, TAU - gap, u), y = lerp(low, 0.975, v);
        const p = onTorso(th, Math.max(y, 0.93), off + (1 - v) * 0.035);
        p.y = y - (jacket.ragged && v === 0 ? (Math.round(u * 18) % 2) * 0.045 : 0);
        return p;
      }, seg(18), 5, axisOf, jacket.color, clothW, { double: true, lining }));
    }
  }

  // ---- belt
  if (spec.belt) {
    add(shell(0, TAU, 0.968, 1.005, jacket && !jacket.closed ? 0.006 : 0.008, spec.belt, { hull: false }, 18, 1));
    add(softbox(front(0.987, 0.016), [0.045, 0.034, 0.012], spec.buckle || '#b08d4f', torsoW, { hull: false }, 0.3, 8, 6));
  }
  if (spec.pouches) for (const th of [1.15, -1.25, 2.3].slice(0, spec.pouches)) {
    const p = onTorso(th, 0.945, 0.035);
    add(softbox([p.x, p.y, p.z], [0.075, 0.095, 0.055], spec.pouchColor || '#6b4630', torsoW, { rot: [0, th, 0], ink: 0.006 }, 0.34, 8, 6));
    const f2 = onTorso(th, 0.978, 0.046);
    add(softbox([f2.x, f2.y, f2.z], [0.08, 0.035, 0.05], spec.pouchFlap || spec.belt || '#3e281b', torsoW, { rot: [0, th, 0], hull: false }, 0.3, 8, 6));
  }

  // ---- overalls, apron, skirt
  if (spec.overalls) {
    const o = spec.overalls;
    add(shell(0, TAU, 0.93, 1.07, 0.006, o, { hull: false }, 18, 3));
    add(shell(-0.78, 0.78, 1.06, 1.27, 0.011, o, {}, 8, 4));
    add(shell(-0.34, 0.34, 1.13, 1.21, 0.018, spec.overallPocket || o, { hull: false }, 4, 2));
    for (const s of [1, -1]) {
      add(tube([front(1.265, 0.017, 0.085 * s), front(1.36, 0.02, 0.095 * s), [0.098 * s, 1.445, 0.02], [0.09 * s, 1.425, -0.075],
        [0.04 * s, 1.25, back(1.25, 0.012)], [-0.06 * s, 1.07, back(1.07, 0.012)]], 0.014, o, torsoW, { hull: false }, 14, 4));
      add(ellipsoid(front(1.262, 0.028, 0.085 * s), [0.012, 0.012, 0.007], '#b08d4f', torsoW, { hull: false }, 6, 4));
    }
  }
  if (spec.apron) {
    const a = spec.apron;
    const low = a.low || 0.6;
    const off = jacket ? 0.032 : 0.016;
    if (a.bib !== false) {
      add(shell(-0.68, 0.68, 0.98, 1.29, off, a.color, { double: true }, 8, 5));
      for (const s of [1, -1]) add(tube([front(1.285, off, 0.082 * s), front(1.38, off, 0.085 * s), [0.075 * s, 1.462, 0.0], [0.03 * s, 1.44, -0.085]], 0.008, a.strap || a.color, torsoW, { hull: false }, 10, 4));
    }
    add(sheet((u, v) => {
      const th = lerp(-1.05, 1.05, u), y = lerp(low, 1.0, v);
      const p = onTorso(th, Math.max(y, 0.93), off + (1 - v) * 0.04);
      p.y = y;
      return p;
    }, seg(10), 5, axisOf, a.color, clothW, { double: true }));
    add(shell(-1.6, 1.6, 0.975, 1.012, off + 0.004, a.strap || a.color, { hull: false }, 12, 1));
    add(sheet((u, v) => {
      const th = lerp(-0.6, 0.6, u), y = lerp(0.82, 0.93, v);
      const p = onTorso(th, 0.93, off + 0.012 + (1 - (y - low) / (1 - low)) * 0.04);
      p.y = y;
      return p;
    }, 8, 2, axisOf, a.pocket || a.color, clothW, { hull: false }));
  }
  if (spec.skirt) {
    add(sheet((u, v) => {
      const th = u * TAU, y = lerp(spec.skirt.low, 0.99, v);
      const p = onTorso(th, Math.max(y, 0.92), 0.008 + (1 - v) * 0.09);
      p.y = y;
      return p;
    }, seg(20), 6, axisOf, spec.skirt.color, clothW, { double: true }));
  }
  if (spec.poncho) {
    const c = spec.poncho;
    const rows = [[0.8, 0.27, 0.2], [1.0, 0.245, 0.18], [1.2, 0.235, 0.165], [1.36, 0.225, 0.13], [1.43, 0.16, 0.1], [1.475, 0.062, 0.06]];
    add(sheet((u, v) => {
      const th = u * TAU, y = lerp(0.82, 1.475, v), [rx, rz] = profile(rows, y);
      const zig = v === 0 ? (Math.round(u * 20) % 2) * 0.04 : 0;
      return V(Math.sin(th) * rx, y - zig, Math.cos(th) * rz);
    }, seg(20), 8, axisOf, c, (p) => {
      const side = smooth(0.14, 0.24, Math.abs(p.x)) * 0.55 * smooth(1.2, 1.35, p.y);
      if (side > 0) return [['chest', 1 - side], [sideName('upper_arm', p.x), side]];
      return p.y < 0.96 ? clothW(p) : torsoW(p);
    }, { double: true }));
    add(ellipsoid([0, 1.43, -0.11], [0.13, 0.09, 0.07], c, torsoW, { rot: [-0.3, 0, 0] }));
  }
  if (spec.stole) for (const s of [1, -1]) {
    add(shell(0.2 * s, 0.46 * s, 0.93, 1.42, 0.028, spec.stole, { double: true }, 3, 8));
    add(softbox(front(1.22, 0.034, 0.064 * s), [0.04, 0.008, 0.004], '#e8dfc8', torsoW, { hull: false }, 0.3, 6, 4));
    add(softbox(front(1.22, 0.034, 0.064 * s), [0.008, 0.052, 0.004], '#e8dfc8', torsoW, { hull: false }, 0.3, 6, 4));
  }
  if (spec.scarf) {
    add(torus([0, 1.452, 0], 0.064, 0.027, spec.scarf, torsoW, { rot: [Math.PI / 2 + 0.18, 0, 0], scale: [1.08, 1.05, 1] }, 14, 6));
    add(sheet((u, v) => {
      const w = lerp(0.008, 0.085, v);
      const y = lerp(1.29, 1.44, v);
      const x = lerp(-w, w, u);
      return V(...front(y, (jacket ? 0.03 : 0.012) + (1 - Math.abs(u - 0.5) * 2) * 0.012, x));
    }, 4, 4, axisOf, spec.scarf, torsoW, { hull: false }));
  }
  if (spec.neckChain) {
    add(tube([[0.05, 1.45, 0.045], front(1.33, 0.03, 0.028), front(1.27, 0.032), front(1.33, 0.03, -0.028), [-0.05, 1.45, 0.045]], 0.0035, spec.neckChain, torsoW, { hull: false }, 16, 4));
    add(softbox(front(1.245, 0.036), [0.012, 0.052, 0.008], spec.neckChain, torsoW, { hull: false }, 0.3, 6, 4));
    add(softbox(front(1.255, 0.037), [0.034, 0.012, 0.008], spec.neckChain, torsoW, { hull: false }, 0.3, 6, 4));
  }
  if (spec.chestPatch) {
    add(softbox(front(1.29, 0.026, 0.09), [0.07, 0.07, 0.006], '#e8dfc8', torsoW, { hull: false }, 0.3, 8, 6));
    add(softbox(front(1.29, 0.031, 0.09), [0.048, 0.016, 0.004], spec.chestPatch, torsoW, { hull: false }, 0.3, 6, 4));
    add(softbox(front(1.29, 0.031, 0.09), [0.016, 0.048, 0.004], spec.chestPatch, torsoW, { hull: false }, 0.3, 6, 4));
  }

  // ---- carried gear
  const packZ = () => back(1.2, jacket ? 0.02 : 0.004);
  if (spec.backpack) {
    const b = spec.backpack;
    const k = b.size || 1;
    const z = packZ() - 0.065 * k;
    add(softbox([0, 1.2, z], [0.27 * k, 0.33 * k, 0.15 * k], b.color, torsoW));
    add(softbox([0, 1.2 + 0.11 * k, z - 0.012], [0.285 * k, 0.14 * k, 0.165 * k], b.flap || b.color, torsoW));
    add(softbox([0, 1.2 - 0.075 * k, z - 0.078 * k], [0.19 * k, 0.14 * k, 0.055], b.pocket || b.color, torsoW, { ink: 0.007 }));
    for (const s of [1, -1]) {
      add(softbox([0.152 * k * s, 1.14, z], [0.055, 0.14 * k, 0.09 * k], b.pocket || b.color, torsoW, { ink: 0.007 }));
      add(tube([[0.07 * s * k, 1.3 + 0.07 * k, z - 0.085 * k], [0.07 * s * k, 1.13, z - 0.092 * k]], 0.009, b.strap || '#6b4630', torsoW, { hull: false }, 4, 4));
      const off = jacket ? 0.036 : 0.014;
      add(tube([[0.09 * s, 1.36, z + 0.05], [0.105 * s, 1.468, -0.03], [0.108 * s, 1.43, 0.07], front(1.3, off, 0.11 * s),
        front(1.16, off, 0.112 * s), onTorso(1.1 * s, 1.11, off).toArray(), onTorso(1.85 * s, 1.09, off).toArray(), [0.11 * s, 1.08, z + 0.05]], 0.013, b.strap || '#6b4630', torsoW, { hull: false }, 22, 4));
    }
    if (b.bedroll) add(cylinder([-0.17 * k, 1.2 - 0.2 * k, z - 0.01], [0.17 * k, 1.2 - 0.2 * k, z - 0.01], 0.055, 0.055, b.bedroll, torsoW, {}, 10));
    if (b.toproll) add(cylinder([-0.16 * k, 1.2 + 0.215 * k, z], [0.16 * k, 1.2 + 0.215 * k, z], 0.052, 0.052, b.toproll, torsoW, {}, 10));
    if (b.antenna) add(cylinder([-0.11, 1.34, z - 0.02], [-0.13, 1.72, z - 0.05], 0.007, 0.003, '#2b2a28', torsoW, { hull: false }, 5));
    if (b.coil) add(tube([[0.13, 1.3, z - 0.02], [0.2, 1.16, z], [0.15, 1.02, z - 0.05], [0.07, 0.98, z - 0.02]], 0.007, '#2b2a28', torsoW, { hull: false }, 16, 4));
  }
  if (spec.radio) {
    const off = jacket ? 0.062 : 0.04;
    const [x, y, z] = front(1.34, off, 0.108);
    add(softbox([x, y, z], [0.055, 0.105, 0.035], '#2b2a28', torsoW, { ink: 0.006 }, 0.25, 8, 6));
    add(cylinder([x + 0.012, y + 0.05, z - 0.005], [x + 0.028, y + 0.19, z - 0.012], 0.0065, 0.004, '#2b2a28', torsoW, { hull: false }, 5));
    add(softbox([x, y - 0.008, z + 0.019], [0.036, 0.045, 0.004], '#56606a', torsoW, { hull: false }, 0.2, 6, 4));
    add(tube([[x + 0.015, y - 0.05, z], [x + 0.055, y - 0.14, z - 0.03], [x + 0.07, y - 0.26, z - 0.09]], 0.006, '#2b2a28', torsoW, { hull: false }, 10, 4));
  }
  if (spec.bag) {
    const s = spec.bag.side || 1;
    const x = (torsoAt(0.93)[0] + (jacket && jacket.tails ? 0.085 : 0.055)) * s;
    add(softbox([x, 0.93, -0.01], [0.085, 0.175, 0.2], spec.bag.color, torsoW, {}, 0.3));
    add(softbox([x + 0.008 * s, 0.975, -0.01], [0.09, 0.08, 0.21], spec.bag.flap || spec.bag.color, torsoW, { hull: false }, 0.3));
    const off = jacket ? 0.034 : 0.016;
    add(tube([[x, 1.01, 0.02], front(1.1, off, 0.085 * s), front(1.24, off, -0.02 * s), front(1.36, off, -0.11 * s), [-0.11 * s, 1.462, -0.01],
      [-0.07 * s, 1.34, back(1.34, off)], [0.08 * s, 1.1, back(1.1, off)], [x, 1.01, -0.06]], 0.012, spec.bag.strap || spec.bag.color, torsoW, { hull: false }, 28, 4));
    if (spec.bag.cross) {
      add(softbox([x + 0.052 * s, 0.945, -0.01], [0.004, 0.02, 0.07], spec.bag.cross, torsoW, { hull: false }, 0.3, 6, 4));
      add(softbox([x + 0.052 * s, 0.945, -0.01], [0.004, 0.07, 0.02], spec.bag.cross, torsoW, { hull: false }, 0.3, 6, 4));
    }
  }
  if (spec.stethoscope) {
    add(tube([front(1.2, 0.04, 0.08), front(1.34, 0.045, 0.085), [0.07, 1.47, -0.02], [0, 1.47, -0.075], [-0.07, 1.47, -0.02], front(1.34, 0.045, -0.07)], 0.007, '#3a465e', torsoW, { hull: false }, 20, 4));
    add(ellipsoid(front(1.19, 0.048, 0.08), [0.022, 0.022, 0.01], '#b4b2a6', torsoW, { hull: false }, 8, 5));
  }
  if (spec.keys) {
    const [x, y, z] = front(1.0, 0.045, 0.1);
    add(torus([x, y, z], 0.022, 0.004, '#c9aa56', torsoW, { hull: false }, 10, 4));
    for (let i = -1; i <= 1; i++) add(cylinder([x + i * 0.012, y - 0.02, z], [x + i * 0.024, y - 0.085, z + 0.005], 0.0055, 0.0045, '#c9aa56', torsoW, { hull: false }, 4));
  }
  if (spec.badge) add(ellipsoid(front(1.3, jacket ? 0.034 : 0.012, -0.09), [0.018, 0.022, 0.006], spec.badge, torsoW, { hull: false }, 6, 4));
  if (spec.wrench) wrench([-(torsoAt(0.95)[0] + 0.05), 0.9, 0.02], 0.3);
  if (spec.backWrench) wrench([0.04, 1.3, packZ() - 0.05], 0.52, 0.85);
  function wrench([x, y, z], len, tilt = 0) {
    const dx = Math.sin(tilt) * len / 2, dy = Math.cos(tilt) * len / 2;
    const w = torsoW;
    add(cylinder([x - dx, y - dy, z], [x + dx, y + dy, z], 0.014, 0.012, '#8b939c', w, { ink: 0.005 }, 6));
    add(torus([x + dx * 1.18, y + dy * 1.18, z], 0.03, 0.011, '#8b939c', w, { rot: [0, 0, -tilt + 2.3], hull: false }, 10, 4, Math.PI * 1.45));
    add(torus([x - dx * 1.12, y - dy * 1.12, z], 0.022, 0.009, '#8b939c', w, { hull: false }, 10, 4));
  }
  if (spec.hook) {
    add(tube([[-0.2 * g, 0.98, 0.03], [-0.23 * g, 0.72, 0.05], [-0.23 * g, 0.66, 0.07], [-0.21 * g, 0.66, 0.11], [-0.2 * g, 0.72, 0.12]], 0.009, '#56606a', (p) => (p.y > 0.9 ? [['hips', 1]] : mix('hips', 'upper_leg.R', smooth(0.9, 0.75, 1.65 - p.y))), {}, 16, 5));
  }
  if (spec.rope) for (let i = 0; i < 4; i++) add(torus([0.135, 1.27 - i * 0.008, 0.0], 0.165 + i * 0.006, 0.011, spec.rope, torsoW, { rot: [0.0, Math.PI / 2 - 0.08 + i * 0.05, -0.62], hull: false }, 22, 4));
  if (spec.lantern) {
    const x = torsoAt(0.93)[0] + 0.085;
    const w = one('hips');
    add(cylinder([x, 0.8, 0.02], [x, 0.89, 0.02], 0.038, 0.038, '#f2c15a', w, { ink: 0.006 }, 8));
    add(cylinder([x, 0.775, 0.02], [x, 0.8, 0.02], 0.05, 0.046, '#3b3a36', w, {}, 8));
    add(cylinder([x, 0.89, 0.02], [x, 0.925, 0.02], 0.048, 0.022, '#3b3a36', w, {}, 8));
    add(torus([x, 0.935, 0.02], 0.028, 0.004, '#3b3a36', w, { hull: false }, 10, 4));
    for (const a of [0.8, 2.4, 3.9, 5.5]) add(cylinder([x + Math.sin(a) * 0.04, 0.8, 0.02 + Math.cos(a) * 0.04], [x + Math.sin(a) * 0.04, 0.89, 0.02 + Math.cos(a) * 0.04], 0.004, 0.004, '#3b3a36', w, { hull: false }, 4));
  }
  if (spec.book) {
    const [x, y, z] = front(1.12, 0.075, -0.075);
    add(softbox([x, y, z], [0.135, 0.175, 0.05], spec.book, torsoW, { rot: [0, -0.25, 0.14] }, 0.2));
    add(softbox([x + 0.006, y, z + 0.004], [0.125, 0.162, 0.052], '#e8dfc8', torsoW, { rot: [0, -0.25, 0.14], hull: false }, 0.16));
    add(softbox([x, y, z + 0.027], [0.136, 0.176, 0.006], spec.book, torsoW, { rot: [0, -0.25, 0.14], hull: false }, 0.16));
  }
  if (spec.trowel) {
    add(cylinder([0.19 * g, 0.96, 0.06], [0.2 * g, 0.88, 0.07], 0.016, 0.014, '#6a5040', one('hips'), {}, 6));
    add(ellipsoid([0.21 * g, 0.83, 0.075], [0.025, 0.065, 0.01], '#8b939c', one('hips'), {}, 8, 5));
  }
  // long guns ride on the back so no clip can swing them through the body
  if (spec.rifle) {
    const z = back(1.2, spec.backpack ? 0.18 : 0.055);
    add(cylinder([-0.2, 0.95, z], [-0.08, 1.14, z], 0.038, 0.022, '#6a5040', torsoW, { ink: 0.006 }, 8));
    add(softbox([-0.05, 1.19, z], [0.048, 0.15, 0.04], '#3b3a36', torsoW, { rot: [0, 0, -0.56] }, 0.3, 8, 6));
    add(cylinder([-0.02, 1.24, z], [0.21, 1.6, z], 0.013, 0.011, '#56606a', torsoW, { ink: 0.005 }, 6));
    add(cylinder([-0.035, 1.25, z - 0.035], [0.035, 1.36, z - 0.035], 0.017, 0.017, '#2b2a28', torsoW, {}, 8));
    add(tube([[-0.15, 1.02, z], front(1.18, jacket ? 0.045 : 0.03, -0.03), [0.12, 1.455, 0], [0.06, 1.34, z + 0.06]], 0.01, '#3e281b', torsoW, { hull: false }, 16, 4));
  }
  // the bat is held: it points forward when the arm hangs at rest
  if (spec.bat) {
    const w = one('hand.R');
    add(cylinder([-0.835, 1.352, -0.07], [-0.835, 1.352, 0.2], 0.016, 0.019, '#43332a', w, { ink: 0.006 }, 8));
    add(cylinder([-0.835, 1.352, 0.2], [-0.835, 1.352, 0.5], 0.019, 0.04, '#907060', w, {}, 10));
    add(ellipsoid([-0.835, 1.352, 0.5], [0.04, 0.04, 0.025], '#907060', w, { hull: false }, 10, 5));
    for (let i = 0; i < 4; i++) add(cylinder([-0.835, 1.352, 0.37 + i * 0.028], [-0.835 + (i % 2 ? 0.065 : -0.065), 1.36, 0.375 + i * 0.028], 0.007, 0.001, '#8b939c', w, { hull: false }, 4));
  }
  if (spec.tag) {
    add(softbox(front(1.2, jacket ? 0.04 : 0.02, -0.06), [0.055, 0.075, 0.006], spec.tag, torsoW, { hull: false }, 0.2, 6, 4));
  }
  if (spec.seal) {
    add(ellipsoid(front(1.27, jacket ? 0.036 : 0.014, 0.085), [0.036, 0.036, 0.006], '#c9aa56', torsoW, { hull: false }, 10, 4));
    add(torus(front(1.27, jacket ? 0.043 : 0.021, 0.085), 0.018, 0.005, spec.ink, torsoW, { hull: false }, 8, 3));
  }
  if (spec.kneepads) for (const s of [1, -1]) add(ellipsoid([legX(0.51) * s, 0.52, legRad(0.52) + 0.012], [0.05, 0.07, 0.03], spec.kneepads, legW(s), { ink: 0.006 }));

  buildHead(spec, add, seg);
  return parts;
}

// ---------------------------------------------------------------- head
function buildHead(spec, add, seg) {
  const C = [0, 1.645, 0.006];
  const R = [0.104 * (spec.faceW || 1), 0.128, 0.112];
  const skin = spec.skin;
  const H = { head: true };
  const taper = (ny) => (ny < 0 ? 1 - (spec.female ? 0.36 : spec.child ? 0.26 : 0.27) * Math.pow(-ny, 1.7) : 1);
  // unit direction -> point on the head, grown by k
  const headPoint = (n, k = 1) => V(C[0] + n.x * R[0] * k * taper(n.y), C[1] + n.y * R[1] * k, C[2] + n.z * R[2] * k * (n.z < 0 ? 1.04 : 1 - 0.05 * Math.max(0, n.z) ** 3));
  const surfZ = (x, y, k = 1) => {
    const ny = clamp((y - C[1]) / (R[1] * k), -0.98, 0.98);
    const nx = clamp(x / (R[0] * k * taper(ny)), -0.98, 0.98);
    const nz = Math.sqrt(Math.max(0.02, 1 - nx * nx - ny * ny));
    return C[2] + nz * R[2] * k * (1 - 0.05 * nz ** 3);
  };
  const face = (x, y, off = 0) => [x, y, surfZ(x, y) + off];
  const centre = () => V(...C);

  const sphere = new THREE.SphereGeometry(1, seg(20), seg(16));
  const sp = sphere.attributes.position;
  for (let i = 0; i < sp.count; i++) {
    const p = headPoint(V(sp.getX(i), sp.getY(i), sp.getZ(i)));
    sp.setXYZ(i, p.x, p.y, p.z);
  }
  const pts = [], map = new Map(), remap = [];
  for (let i = 0; i < sp.count; i++) {
    const v = V(sp.getX(i), sp.getY(i), sp.getZ(i));
    const key = v.toArray().map((n) => n.toFixed(5)).join();
    if (!map.has(key)) { map.set(key, pts.length); pts.push(v); }
    remap.push(map.get(key));
  }
  const idx = [];
  const si = sphere.index.array;
  for (let i = 0; i < si.length; i += 3) {
    const t = [remap[si[i]], remap[si[i + 1]], remap[si[i + 2]]];
    if (new Set(t).size === 3) idx.push(...t);
  }
  add(part(pts, idx, skin, headW, { head: true }));

  for (const s of [1, -1]) {
    add(ellipsoid([0.103 * s * (spec.faceW || 1), 1.632, -0.002], [0.014, 0.028, 0.02], skin, headW, { ...H, ink: 0.005 }, 8, 6));
  }

  // ---- face: big warm eyes, per the reference sheets
  const eyeY = 1.64;
  const ex = 0.0385;
  const big = spec.child ? 1.16 : 1;
  const open = spec.hollow ? 1.1 : (spec.squint ? 0.7 : 1);
  for (const s of [1, -1]) {
    const x = ex * s;
    add(ellipsoid(face(x, eyeY, -0.001), [0.0185 * big, 0.0118 * big * open, 0.006], spec.hollow ? '#cfc8ae' : '#ede4d0', headW, { ...H, hull: false }, 10, 6));
    add(ellipsoid(face(x * 0.98, eyeY - 0.0008, 0.0042), [0.0094 * big, 0.0108 * big * open, 0.0035], spec.eyes, headW, { ...H, hull: false }, 8, 6));
    if (!spec.hollow) {
      add(ellipsoid(face(x * 0.98, eyeY - 0.001, 0.0068), [0.0048 * big, 0.0056 * big * open, 0.0022], spec.ink, headW, { ...H, hull: false }, 6, 4));
      add(ellipsoid(face(x * 0.98 + 0.0042, eyeY + 0.0042, 0.0092), [0.0024, 0.0024, 0.0015], '#f6efdd', headW, { ...H, hull: false }, 5, 4));
    }
    const lid = eyeY + 0.0125 * big * open;
    add(tube([face(x - 0.019 * big, eyeY + 0.003, 0.004), face(x, lid, 0.0085), face(x + 0.019 * big, eyeY + 0.003, 0.004)], 0.0028, spec.ink, headW, { ...H, hull: false }, 8, 4));
    const brow = spec.brow || 'calm';
    const inner = brow === 'stern' ? -0.008 : brow === 'worried' ? 0.008 : 0;
    add(tube([face(0.016 * s, 1.668 + inner, 0.005), face(0.04 * s, 1.674, 0.006), face(0.064 * s, 1.668, 0.004)], spec.female ? 0.0033 : 0.0046,
      spec.browColor || spec.hair.color, headW, { ...H, hull: false }, 8, 4));
    if (spec.hollow) add(ellipsoid(face(x, eyeY - 0.022, -0.002), [0.022, 0.007, 0.004], '#6e4a48', headW, { ...H, hull: false }, 8, 5));
  }
  const nose = spec.female || spec.child ? 0.8 : 1;
  add(tube([face(0, 1.644, -0.002), face(0, 1.618, 0.012 * nose), face(0, 1.603, 0.017 * nose)], 0.0075 * nose, skin, headW, { ...H, hull: false }, 6, 6));
  add(ellipsoid(face(0, 1.601, 0.01 * nose), [0.016 * nose, 0.01 * nose, 0.012 * nose], skin, headW, { ...H, hull: false }, 8, 6));
  const mood = spec.mouth || 'soft';
  const lift = mood === 'smile' ? 0.01 : mood === 'frown' ? -0.008 : mood === 'soft' ? 0.003 : 0;
  const mw = spec.child ? 0.022 : 0.027;
  add(tube([face(-mw, 1.569 + lift, 0.0025), face(0, 1.569, 0.004), face(mw, 1.569 + lift, 0.0025)], 0.0034, spec.lips || '#7a3b30', headW, { ...H, hull: false }, 8, 4));
  if (mood === 'open') add(ellipsoid(face(0, 1.562, 0.001), [0.018, 0.011, 0.004], '#3a2019', headW, { ...H, hull: false }, 8, 5));
  if (spec.freckles) for (const [x, y] of [[0.045, 1.608], [0.058, 1.615], [0.052, 1.598], [0.068, 1.603]]) {
    for (const s of [1, -1]) add(ellipsoid(face(x * s, y, 0.001), [0.0032, 0.0032, 0.0015], '#8a5436', headW, { ...H, hull: false }, 5, 3));
  }
  if (spec.scar) add(tube([face(0.066, 1.63, 0.003), face(0.052, 1.605, 0.004), face(0.042, 1.578, 0.003)], 0.0026, '#8f4a3e', headW, { ...H, hull: false }, 6, 4));
  if (spec.wrinkles) {
    for (const y of [1.69, 1.704]) add(tube([face(-0.04, y, 0.001), face(0, y + 0.004, 0.0015), face(0.04, y, 0.001)], 0.0017, spec.wrinkles, headW, { ...H, hull: false }, 6, 3));
    for (const s of [1, -1]) add(tube([face(0.025 * s, 1.602, 0.001), face(0.04 * s, 1.578, 0.002), face(0.042 * s, 1.558, 0.001)], 0.0018, spec.wrinkles, headW, { ...H, hull: false }, 5, 3));
  }
  if (spec.smudge) for (const [x, y] of [[0.055, 1.6], [-0.03, 1.69], [-0.062, 1.585]]) add(ellipsoid(face(x, y, -0.001), [0.018, 0.012, 0.0035], spec.smudge, headW, { ...H, hull: false }, 7, 4));

  // ---- facial hair
  const patch = (phi0, phi1, lo, hi, k, color, opts = {}, nu = 12, nv = 5) => sheet((u, v) => {
    const phi = lerp(phi0, phi1, u);
    const a = typeof lo === 'function' ? lo(phi) : lo;
    const b = typeof hi === 'function' ? hi(phi) : hi;
    const ny = lerp(a, b, v), r = Math.sqrt(Math.max(0, 1 - ny * ny));
    return headPoint(V(Math.sin(phi) * r, ny, Math.cos(phi) * r), k);
  }, seg(nu), seg(nv), centre, color, headW, { head: true, ...opts });

  if (spec.beard) {
    const b = spec.beard;
    const col = b.color || spec.hair.color;
    if (b.style === 'stubble') {
      add(patch(-1.5, 1.5, -0.97, (p) => -0.66 + 0.36 * smooth(0.35, 1.2, Math.abs(p)), 1.012, col, { hull: false }, 14, 4));
    } else {
      const long = b.style === 'long';
      add(patch(-1.6, 1.6, -0.985, (p) => -0.64 + 0.5 * smooth(0.3, 1.3, Math.abs(p)), long ? 1.11 : 1.065, col, {}, 16, 5));
      add(ellipsoid([0, long ? 1.497 : 1.523, long ? 0.052 : 0.04], [0.056, long ? 0.068 : 0.025, long ? 0.038 : 0.036], col, headW, { ...H, ...(long ? { ink: 0.005 } : { hull: false }) }));
    }
    if (b.style !== 'stubble') for (const s of [1, -1]) add(tube([face(0, 1.587, 0.012), face(0.022 * s, 1.583, 0.012), face(0.042 * s, 1.566, 0.006)], 0.0068, col, headW, { ...H, hull: false }, 6, 5));
  }
  if (spec.moustache) for (const s of [1, -1]) add(tube([face(0, 1.586, 0.01), face(0.024 * s, 1.582, 0.01), face(0.045 * s, 1.57, 0.005)], 0.0062, spec.moustache, headW, { ...H, hull: false }, 6, 5));

  // ---- hair: a cap whose hairline depends on the compass direction
  const h = spec.hair;
  const hairline = (phi, fr, sd, bk) => {
    const a = Math.abs(phi);
    return a < 1.2 ? lerp(fr, sd, smooth(0.55, 1.2, a)) : lerp(sd, bk, smooth(1.6, 2.5, a));
  };
  const domeHair = (k, fr, sd, bk, color = h.color, opts = {}) => patch(-Math.PI, Math.PI, (p) => hairline(p, fr, sd, bk), 1, k, color, opts, 24, 7);
  const tuft = (dirA, dirB, r, color = h.color) => {
    const a = headPoint(V(...dirA).normalize(), 1.04), b = headPoint(V(...dirB).normalize(), 1.2);
    return cylinder(a.toArray(), b.toArray(), r, 0.002, color, headW, { head: true, ink: 0.006 }, 5);
  };
  const lumps = (n, k, size, fr, sd, bk) => {
    const out = [];
    for (let i = 0; i < n; i++) {
      const ny = 1 - (i + 0.5) / n * 1.6, r = Math.sqrt(Math.max(0, 1 - ny * ny)), phi = ((i * 2.39996) % TAU) - Math.PI;
      if (ny < hairline(phi, fr, sd, bk) + 0.06) continue;
      const p = headPoint(V(Math.sin(phi) * r, ny, Math.cos(phi) * r), k);
      out.push(ellipsoid(p.toArray(), [size, size, size], h.color, headW, { head: true, hull: false }, 7, 5));
    }
    return out;
  };
  const chain = (path, r0, color) => {
    const curve = new THREE.CatmullRomCurve3(path.map((p) => V(...p)));
    const out = [];
    const n = 9;
    for (let i = 0; i <= n; i++) {
      const p = curve.getPoint(i / n), r = r0 * (1 - 0.35 * i / n);
      out.push(ellipsoid(p.toArray(), [r, r * 1.25, r], color, (q) => (q.y > 1.5 ? [['head', 1]] : mix('chest', 'head', smooth(1.36, 1.5, q.y))), { head: true, ink: 0.006 }, 6, 5));
    }
    return out;
  };
  const curtain = (lowY, flare, phiGap = 1.15) => sheet((u, v) => {
    const phi = lerp(phiGap, TAU - phiGap, u);
    const y = lerp(lowY, 1.69, v);
    const top = headPoint(V(Math.sin(phi) * 0.9, 0.3, Math.cos(phi) * 0.9).normalize(), 1.1);
    const k = 1 + flare * (1 - v);
    return V(top.x * k * (y < 1.55 ? 0.95 : 1), y, (top.z - C[2]) * k + C[2] - (y < 1.5 ? 0.03 : 0));
  }, seg(16), 6, (p) => V(0, p.y, 0), h.color, (p) => (p.y > 1.52 ? [['head', 1]] : mix('chest', 'head', smooth(1.4, 1.52, p.y))), { head: true, double: true });

  const hatOn = !!spec.hat && spec.hat.type !== 'goggles' && spec.hat.type !== 'headphones';
  const fr = hatOn ? 0.6 : 0.56;
  switch (h.style) {
    case 'bald': break;
    case 'buzz': add(domeHair(1.022, 0.6, -0.02, -0.42, h.color, { hull: false })); break;
    case 'balding': add(patch(1.25, TAU - 1.25, -0.4, 0.42, 1.05, h.color, {}, 18, 4)); break;
    case 'short':
      add(domeHair(1.065, fr, -0.02, -0.52));
      if (!hatOn) for (let i = -2; i <= 2; i++) add(tuft([i * 0.22, 0.8, 0.6], [i * 0.3 + 0.12, 0.72, 0.85], 0.022));
      break;
    case 'messy':
      add(domeHair(1.1, fr, -0.12, -0.66));
      for (let i = -3; i <= 3; i++) add(tuft(hatOn ? [i * 0.26, 0.52, 0.78] : [i * 0.2, 0.68, 0.7], [i * 0.31 - 0.07, hatOn ? 0.34 : 0.55, 0.85], hatOn ? 0.015 : 0.022));
      for (const s of [1, -1]) {
        add(tuft([0.9 * s, 0.25, 0.3], [1.05 * s, -0.25, 0.28], 0.028), tuft([0.92 * s, 0.05, -0.2], [1.1 * s, -0.42, -0.3], 0.028));
      }
      for (let i = -2; i <= 2; i++) add(tuft([i * 0.35, -0.3, -0.9], [i * 0.45, -0.8, -0.95], 0.03));
      break;
    case 'long':
      add(domeHair(1.095, 0.55, -0.1, -0.6));
      add(curtain(h.low || 1.38, 0.18));
      break;
    case 'bob':
      add(domeHair(1.1, 0.5, -0.1, -0.6));
      add(curtain(1.52, 0.2, 1.0));
      break;
    case 'ponytail':
      add(domeHair(1.075, 0.6, -0.08, -0.55));
      add(chain([[0, 1.72, -0.11], [0, 1.68, -0.175], [0, 1.58, -0.17], [0.01, 1.47, -0.14]], 0.043, h.color));
      for (const s of [1, -1]) add(tuft([0.62 * s, 0.55, 0.62], [0.95 * s, -0.1, 0.55], 0.016));
      break;
    case 'bun':
      add(domeHair(1.08, 0.58, -0.08, -0.55));
      add(ellipsoid([0, 1.758, -0.085], [0.06, 0.055, 0.058], h.color, headW, H));
      for (const s of [1, -1]) add(tuft([0.65 * s, 0.5, 0.6], [1.0 * s, -0.2, 0.45], 0.015));
      break;
    case 'braid':
      add(domeHair(1.085, 0.56, -0.08, -0.55));
      add(chain([[0.07, 1.64, -0.1], [0.11, 1.52, -0.05], [0.115, 1.42, 0.07], [0.1, 1.3, 0.15]], 0.032, h.color));
      break;
    case 'braids':
      add(domeHair(1.085, 0.56, -0.08, -0.55));
      for (const s of [1, -1]) add(chain([[0.085 * s, 1.63, -0.04], [0.125 * s, 1.5, 0.0], [0.115 * s, 1.39, 0.1], [0.1 * s, 1.28, 0.15]], 0.03, h.color));
      break;
    case 'locs':
      add(domeHair(1.08, 0.58, -0.1, -0.55));
      for (let i = 0; i < 13; i++) {
        const phi = lerp(1.15, TAU - 1.15, i / 12);
        const a = headPoint(V(Math.sin(phi) * 0.8, 0.55, Math.cos(phi) * 0.8).normalize(), 1.08);
        const b = [a.x * 1.45, 1.55, a.z * 1.35], c = [a.x * 1.5, (h.low || 1.45) - (i % 3) * 0.025, a.z * 1.3 - 0.015];
        add(tube([a.toArray(), b, c], 0.0145, h.color, (p) => (p.y > 1.52 ? [['head', 1]] : mix('chest', 'head', smooth(1.38, 1.52, p.y))), { head: true, ink: 0.006 }, 8, 5));
      }
      break;
    case 'curly':
      add(domeHair(1.12, 0.58, -0.1, -0.55));
      add(lumps(130, 1.11, 0.025, 0.56, -0.18, -0.65));
      break;
    case 'afro':
      add(domeHair(1.08, 0.6, -0.02, -0.45));
      add(lumps(130, 1.07, 0.019, 0.62, 0.02, -0.45));
      break;
    default: add(domeHair(1.065, fr, -0.02, -0.52));
  }

  // ---- hats and headwear
  const hat = spec.hat;
  const glassesFrame = spec.glasses;
  if (glassesFrame) for (const s of [1, -1]) {
    add(torus(face(0.039 * s, eyeY, 0.017), 0.027, 0.0034, glassesFrame, headW, { ...H, hull: false }, 14, 4));
    add(tube([face(0.066 * s, eyeY + 0.004, 0.012), [0.106 * s, 1.645, 0.03], [0.108 * s, 1.635, -0.012]], 0.0028, glassesFrame, headW, { ...H, hull: false }, 8, 4));
    add(tube([face(0.012 * s, eyeY + 0.006, 0.018), face(0, eyeY + 0.008, 0.022)], 0.0028, glassesFrame, headW, { ...H, hull: false }, 3, 4));
  }
  if (spec.mask) {
    add(patch(-1.75, 1.75, -0.985, (p) => -0.14 - 0.1 * smooth(0.4, 1.4, Math.abs(p)), 1.13, spec.mask, {}, 16, 6));
    add(tube([face(-0.05, 1.575, 0.02), face(0, 1.57, 0.028), face(0.05, 1.575, 0.02)], 0.003, spec.maskTrim || spec.ink, headW, { ...H, hull: false }, 6, 4));
  }
  if (!hat) return;
  const brim = (y, z, w, d, color, drop = 0.018) => sheet((u, v) => {
    const a = lerp(-1.25, 1.25, u);
    const inner = V(Math.sin(a) * 0.105, y, z + Math.cos(a) * 0.105);
    const out = V(Math.sin(a) * (0.105 + w * Math.cos(a)), y - drop * v - 0.008 * Math.abs(Math.sin(a)), z + Math.cos(a) * (0.105 + d * Math.cos(a) ** 2));
    return inner.lerp(out, v);
  }, seg(12), 2, (p) => V(p.x, p.y - 1, p.z), color, headW, { head: true, double: true, lining: spec.ink });
  if (hat.type === 'cap') {
    add(domeHair(1.16, 0.56, 0.3, 0.02, hat.color));
    if (hat.front) add(patch(-0.75, 0.75, 0.555, 0.96, 1.175, hat.front, { hull: false }, 8, 4));
    if (hat.emblem) add(softbox([0, 1.745, surfZ(0, 1.745, 1.19) + 0.002], [0.045, 0.034, 0.006], hat.emblem, headW, { ...H, hull: false }, 0.3, 6, 4));
    add(ellipsoid([0, 1.797, C[2]], [0.012, 0.007, 0.012], hat.color, headW, { ...H, hull: false }, 6, 4));
    if (hat.backward) add(sheet((u, v) => {
      const a = lerp(-1.1, 1.1, u) + Math.PI;
      return V(Math.sin(a) * (0.11 + 0.045 * v), 1.66 - 0.02 * v, C[2] + Math.cos(a) * (0.115 + 0.08 * v * Math.abs(Math.cos(a))));
    }, seg(10), 2, (p) => V(p.x, p.y - 1, p.z), hat.color, headW, { head: true, double: true }));
    else add(brim(1.718, 0.016, 0.02, 0.098, hat.brim || hat.color, 0.006));
  } else if (hat.type === 'beanie') {
    add(domeHair(1.17, 0.52, 0.12, -0.22, hat.color));
    add(patch(-Math.PI, Math.PI, (p) => hairline(p, 0.5, 0.1, -0.24), (p) => hairline(p, 0.5, 0.1, -0.24) + 0.18, 1.215, hat.fold || hat.color, { hull: false }, 24, 1));
  } else if (hat.type === 'straw') {
    const rows = [[0.0, 0.232], [0.014, 0.19], [0.018, 0.128], [0.04, 0.122], [0.095, 0.108], [0.128, 0.07], [0.138, 0.001]];
    add(sheet((u, v) => {
      const i = Math.min(rows.length - 2, Math.floor(v * (rows.length - 1))), t = v * (rows.length - 1) - i;
      const y = lerp(rows[i][0], rows[i + 1][0], t), r = lerp(rows[i][1], rows[i + 1][1], t), a = u * TAU;
      return V(Math.sin(a) * r, 1.695 + y, C[2] - 0.006 + Math.cos(a) * r * 1.04);
    }, seg(20), rows.length - 1, () => V(0, 1.6, C[2]), hat.color, headW, { head: true, double: true }));
    add(torus([0, 1.734, C[2] - 0.006], 0.12, 0.012, hat.band || '#6b4630', headW, { ...H, rot: [Math.PI / 2, 0, 0], hull: false }, 20, 4));
  } else if (hat.type === 'hood') {
    add(patch(0.95, TAU - 0.95, -0.75, 0.6, 1.3, hat.color, { double: true, lining: hat.lining || spec.ink }, 18, 7));
    add(patch(-Math.PI, Math.PI, 0.58, 1, 1.3, hat.color, { double: true, lining: hat.lining || spec.ink }, 24, 3));
    add(torus([0, 1.45, -0.01], 0.085, 0.03, hat.color, headW, { ...H, rot: [Math.PI / 2 + 0.2, 0, 0], hull: false }, 14, 5));
  } else if (hat.type === 'bandana') {
    add(domeHair(1.13, 0.6, 0.18, -0.1, hat.color));
    add(cylinder([0.02, 1.66, -0.115], [0.06, 1.57, -0.16], 0.022, 0.004, hat.color, headW, H, 5));
  } else if (hat.type === 'headphones') {
    add(torus([0, 1.642, -0.004], 0.136, 0.011, hat.color, headW, { ...H, hull: false }, 16, 5, Math.PI));
    for (const s of [1, -1]) add(ellipsoid([0.122 * s, 1.632, -0.004], [0.027, 0.046, 0.042], hat.cup || hat.color, headW, { ...H, ink: 0.006 }, 10, 7));
  }
  if (hat.type === 'goggles' || hat.goggles) {
    const y = 1.72;
    for (const s of [1, -1]) {
      const c = [0.038 * s, y, surfZ(0.038 * s, y, 1.2) + 0.004];
      add(torus(c, 0.024, 0.008, '#3b3a36', headW, { ...H, hull: false }, 12, 4));
      add(ellipsoid(c, [0.021, 0.021, 0.006], '#7f9a94', headW, { ...H, hull: false }, 8, 5));
    }
    add(patch(-Math.PI, Math.PI, 0.53, 0.63, 1.17, '#3b3a36', { hull: false }, 24, 1));
  }
}

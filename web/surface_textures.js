// Shared procedural canvas textures for the web town.
//
// A small pool (asphalt, concrete, wood siding, brick, shingles, bark,
// grass) is generated once and reused by every chunk. Maps stay at 128 or
// 256 px so VRAM stays inside the iPhone budget. Each surface also builds
// a matching bump canvas so MeshStandardMaterial can pick up roughness
// and normal-like variation without extra lights or render targets.
//
// No photographic source: every pixel is drawn here.

import * as THREE from './three.module.js';

const POOL = new Map();

function canvas(size) {
  if (typeof document === 'undefined') {
    throw new Error('surface textures need a document canvas');
  }
  const c = document.createElement('canvas');
  c.width = c.height = size;
  return c;
}

function hash(x, y, s) {
  let n = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + (s | 0);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}

function noise(x, y, s) {
  const x0 = Math.floor(x), y0 = Math.floor(y);
  const fx = x - x0, fy = y - y0;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(x0, y0, s), b = hash(x0 + 1, y0, s);
  const c = hash(x0, y0 + 1, s), d = hash(x0 + 1, y0 + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

function fbm(x, y, s) {
  return noise(x, y, s) * 0.55 + noise(x * 2.1, y * 2.1, s + 19) * 0.3
    + noise(x * 4.3, y * 4.3, s + 47) * 0.15;
}

function toTexture(c, repeat = 1) {
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.anisotropy = 2;
  tex.repeat.set(repeat, repeat);
  tex.needsUpdate = true;
  return tex;
}

function bumpTexture(c) {
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = 1;
  tex.needsUpdate = true;
  return tex;
}

function paintAsphalt(size) {
  const c = canvas(size), g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const bump = canvas(size), bg = bump.getContext('2d');
  const bimg = bg.createImageData(size, size);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      // Warm weathered Alabama Ink-and-Watercolor asphalt (neutral-bright so
      // vertexColors tint it cleanly without crushing to pitch black).
      const wash = fbm(x / 28, y / 28, 3);
      const patch = fbm(x / 10, y / 10, 29);
      const grit = hash(x, y, 11);
      // Islands of worn chip seal, with a thin, lighter exposed lip.
      const edge = wash + (patch - .5) * .28 + (grit - .5) * .07;
      let v = 160 + (wash - .5) * 62 + (patch - .5) * 34 + (grit - .5) * 37;
      if (edge < .28) v -= 18;
      else if (edge < .31) v += 8;
      if (grit < .028) v -= 43;
      v = Math.max(36, Math.min(228, v));
      const i = (y * size + x) * 4;
      // Subtle warm southern sun dust shift
      img.data[i] = Math.min(255, v + 3);
      img.data[i + 1] = Math.min(255, v + 1);
      img.data[i + 2] = Math.max(0, v - 3);
      img.data[i + 3] = 255;
      const bv = Math.max(0, Math.min(255, 90 + wash * 64 + grit * 45));
      bimg.data[i] = bimg.data[i + 1] = bimg.data[i + 2] = bv;
      bimg.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  bg.putImageData(bimg, 0, 0);
  // One wandering split with finer offshoots. Wrap the same path onto
  // neighbouring tiles so cuts in the paint and relief meet at the seam.
  let seed = 72;
  const rnd = () => hash(seed++, 1295, 11);
  function fissure(x, y, angle, count, width) {
    const path = new Path2D();
    path.moveTo(x, y);
    for (let j = 0; j < count; j++) {
      const a = angle + (rnd() - .5) * 1.75;
      const step = 1.5 + rnd() * 5;
      x += Math.cos(a) * step;
      y += Math.sin(a) * step;
      path.lineTo(x, y);
      angle += (rnd() - .5) * .32;
      if (width > 1 && j % 8 === 3) {
        fissure(x, y, angle + (rnd() > .5 ? 1 : -1), 4 + rnd() * 13, .72);
      }
    }
    for (const ctx of [g, bg]) {
      ctx.save();
      ctx.scale(size / 256, size / 256);
      for (let dx = -256; dx <= 256; dx += 256) {
        for (let dy = -256; dy <= 256; dy += 256) {
          ctx.save();
          ctx.translate(dx, dy);
          ctx.strokeStyle = 'rgba(243,228,205,.45)';
          ctx.lineWidth = width + 1.4;
          ctx.stroke(path);
          ctx.strokeStyle = '#343633';
          ctx.lineWidth = width;
          ctx.stroke(path);
          ctx.restore();
        }
      }
      ctx.restore();
    }
  }
  fissure(38, 34, 1.04, 63, 1.45);
  fissure(162, 171, -0.41, 34, 1.12);
  return { map: c, bump };
}

function paintConcrete(size) {
  const c = canvas(size), g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const bump = canvas(size), bg = bump.getContext('2d');
  const bimg = bg.createImageData(size, size);
  const slab = Math.max(32, Math.floor(size / 4));
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const n = fbm(x / 18, y / 18, 8);
      const grit = hash(x, y, 23);
      const sx = Math.floor(x / slab), sy = Math.floor(y / slab);
      const slabShift = (hash(sx, sy, 41) - 0.5) * 14;
      const dx = x % slab, dy = y % slab;
      const joint = dx < 2 || dy < 2;
      const bevelHi = (dx === 2 || dy === 2) && !joint;
      // Subtle weathered hairline crack on occasional slabs
      const cVal = Math.abs(Math.sin(x * 0.23 + noise(x / 10, y / 10, 17) * 3.5) + Math.cos(y * 0.19));
      const hairline = cVal > 1.955;
      let v = 196 + n * 24 + grit * 9 + slabShift;
      if (joint) v -= 68;
      else if (bevelHi) v += 12;
      else if (hairline) v -= 34;
      v = Math.max(48, Math.min(246, v));
      const i = (y * size + x) * 4;
      // Warm sandstone-cream Alabama concrete tint
      img.data[i] = Math.min(255, v + 5);
      img.data[i + 1] = Math.min(255, v + 1);
      img.data[i + 2] = Math.max(0, v - 9);
      img.data[i + 3] = 255;
      const bv = joint ? 28 : (hairline ? 64 : Math.min(255, 118 + n * 62 + grit * 26 + (bevelHi ? 28 : 0)));
      bimg.data[i] = bimg.data[i + 1] = bimg.data[i + 2] = bv;
      bimg.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  bg.putImageData(bimg, 0, 0);
  return { map: c, bump };
}

function paintWood(size) {
  const c = canvas(size), g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const bump = canvas(size), bg = bump.getContext('2d');
  const bimg = bg.createImageData(size, size);
  for (let y = 0; y < size; y++) {
    const board = Math.floor(y / 10);
    const shade = 0.86 + hash(board, 2, 4) * 0.22;
    for (let x = 0; x < size; x++) {
      const grain = fbm(x / 28, y / 3.2, 12);
      const seam = y % 10 === 0;
      let r = (118 + grain * 36) * shade;
      let gg = (86 + grain * 24) * shade;
      let b = (52 + grain * 14) * shade;
      if (seam) { r *= 0.62; gg *= 0.62; b *= 0.62; }
      const i = (y * size + x) * 4;
      img.data[i] = r; img.data[i + 1] = gg; img.data[i + 2] = b;
      img.data[i + 3] = 255;
      const bv = seam ? 30 : 90 + grain * 90;
      bimg.data[i] = bimg.data[i + 1] = bimg.data[i + 2] = bv;
      bimg.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  bg.putImageData(bimg, 0, 0);
  return { map: c, bump };
}

function paintBrick(size) {
  const c = canvas(size), g = c.getContext('2d');
  g.fillStyle = '#6a5a52';
  g.fillRect(0, 0, size, size);
  const bw = 16, bh = 8;
  for (let row = 0, y = 0; y < size; row++, y += bh) {
    const ox = (row % 2) * (bw / 2);
    for (let x = -bw; x < size; x += bw) {
      const n = hash(x, y, 21);
      const r = 118 + n * 40, gg = 62 + n * 22, b = 48 + n * 16;
      g.fillStyle = `rgb(${r | 0},${gg | 0},${b | 0})`;
      g.fillRect(x + ox + 1, y + 1, bw - 2, bh - 2);
    }
  }
  const bump = canvas(size), bg = bump.getContext('2d');
  bg.drawImage(c, 0, 0);
  return { map: c, bump };
}

function paintShingle(size) {
  const c = canvas(size), g = c.getContext('2d');
  g.fillStyle = '#3a3d42';
  g.fillRect(0, 0, size, size);
  const tw = 14, th = 8;
  for (let row = 0, y = 0; y < size; row++, y += th) {
    const ox = (row % 2) * (tw / 2);
    for (let x = -tw; x < size; x += tw) {
      const n = hash(x + 3, y, 29);
      const v = 48 + n * 28;
      g.fillStyle = `rgb(${v | 0},${(v + 2) | 0},${(v + 6) | 0})`;
      g.fillRect(x + ox, y, tw - 1, th - 1);
      g.fillStyle = 'rgba(20,20,22,0.35)';
      g.fillRect(x + ox, y + th - 2, tw - 1, 2);
    }
  }
  const bump = canvas(size), bg = bump.getContext('2d');
  bg.drawImage(c, 0, 0);
  return { map: c, bump };
}

function paintBark(size) {
  const c = canvas(size), g = c.getContext('2d');
  const img = g.createImageData(size, size);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const n = fbm(x / 6, y / 22, 33);
      const ridge = Math.abs(Math.sin(x * 0.4 + n * 3));
      const r = 78 + n * 40 - ridge * 18;
      const gg = 54 + n * 24 - ridge * 12;
      const b = 34 + n * 14;
      const i = (y * size + x) * 4;
      img.data[i] = r; img.data[i + 1] = gg; img.data[i + 2] = b;
      img.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  return { map: c, bump: c };
}

function paintGrass(size) {
  // Wave E: muted sage/olive lawn (sheet sage/moss family) instead of the
  // saturated green that fought the sage grass clumps on the phone pass.
  const c = canvas(size), g = c.getContext('2d');
  g.fillStyle = '#6f7a5a';
  g.fillRect(0, 0, size, size);
  for (let i = 0; i < size * 18; i++) {
    const t = hash(i, 7, 2);
    g.fillStyle = t < 0.4 ? '#5e6a4c' : (t < 0.75 ? '#7c8660' : '#8f9068');
    g.fillRect(hash(i, 1, 9) * size, hash(i, 2, 9) * size, 1.6, 2.4);
  }
  return { map: c, bump: c };
}

const PAINTERS = {
  asphalt: paintAsphalt,
  concrete: paintConcrete,
  wood: paintWood,
  brick: paintBrick,
  shingle: paintShingle,
  bark: paintBark,
  grass: paintGrass,
};

export function surfaceTexture(kind, size = 128, repeat = 1) {
  const rep = Number(repeat);
  const r = Number.isFinite(rep) && rep > 0 ? rep : 1;
  const key = kind + ':' + size + ':' + r;
  if (POOL.has(key)) return POOL.get(key);
  const painter = PAINTERS[kind] || paintConcrete;
  const painted = painter(size);
  const rec = {
    map: toTexture(painted.map, r),
    bump: bumpTexture(painted.bump),
    kind, size, repeat: r,
  };
  POOL.set(key, rec);
  return rec;
}

export function applySurface(material, kind, { repeat = 4, bumpScale = 0.04, size = 128 } = {}) {
  if (!material) return material;
  const rec = surfaceTexture(kind, size, repeat);
  material.map = rec.map;
  if (material.bumpMap !== undefined) {
    material.bumpMap = rec.bump;
    material.bumpScale = bumpScale;
  }
  material.needsUpdate = true;
  return material;
}

export function surfacePoolStats() {
  return { textures: POOL.size, kinds: [...POOL.keys()] };
}

export function disposeSurfacePool() {
  for (const rec of POOL.values()) {
    rec.map.dispose();
    if (rec.bump && rec.bump !== rec.map) rec.bump.dispose();
  }
  POOL.clear();
}

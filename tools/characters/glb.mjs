// Skins the parts onto the shared 19-bone rig, paints the atlas and writes a
// plain GLB (no Draco / meshopt). Clips are copied from models/anim-pack-19.
import { readFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { THREE, V } from './mesh.mjs';
import { HEAD_JOINT } from './body.mjs';
import { BONE_NAMES_19 } from '../../web/anim_manifest.js';

export const INK = '#2a1c14';
const PACK = new URL('../../models/anim-pack-19/anim-pack-19.glb', import.meta.url);

export function readGlb(path) {
  const b = readFileSync(path);
  const n = b.readUInt32LE(12);
  return { json: JSON.parse(b.subarray(20, 20 + n).toString()), bin: b.subarray(28 + n) };
}

const WIDTH = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
function accessorFloats({ json, bin }, i) {
  const a = json.accessors[i], view = json.bufferViews[a.bufferView];
  const n = a.count * WIDTH[a.type];
  const off = (view.byteOffset || 0) + (a.byteOffset || 0);
  const size = a.componentType === 5126 ? 4 : a.componentType === 5122 ? 2 : 1;
  const stride = view.byteStride || size * WIDTH[a.type];
  const out = new Float32Array(n);
  for (let e = 0; e < a.count; e++) {
    for (let k = 0; k < WIDTH[a.type]; k++) {
      const at = off + e * stride + k * size;
      out[e * WIDTH[a.type] + k] = a.componentType === 5126 ? bin.readFloatLE(at)
        : a.componentType === 5122 ? Math.max(-1, bin.readInt16LE(at) / 32767) : Math.max(-1, bin.readInt8(at) / 127);
    }
  }
  return out;
}

let packCache = null;
function loadPack() {
  if (!packCache) packCache = readGlb(PACK);
  return packCache;
}

// ---------------------------------------------------------------- painted atlas
const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
function noise(x, y, seed) {
  const h = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453; return s - Math.floor(s); };
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v;
}

const TILE = 64;
const COLS = 8;
function paintAtlas(keys) {
  const size = TILE * COLS;
  const px = Buffer.alloc(size * size * 3);
  keys.forEach((key, k) => {
    const [color, pattern, second] = key.split('|');
    const base = hex(color), alt = second ? hex(second) : null;
    const ox = (k % COLS) * TILE, oy = Math.floor(k / COLS) * TILE;
    for (let y = 0; y < TILE; y++) {
      for (let x = 0; x < TILE; x++) {
        let c = base, mul = 1;
        if (pattern === 'plaid') {
          const a = x % 16 < 5, b = y % 16 < 5;
          if (a || b) c = alt;
          if (a && b) mul = 0.72;
          if (x % 16 === 10 || y % 16 === 10) mul *= 1.14;
        }
        // watercolor wash: two soft blotch octaves, stepped like brush passes
        const w = noise(x / 17, y / 17, k) * 0.65 + noise(x / 6, y / 6, k + 9) * 0.35;
        mul *= w > 0.66 ? 1.07 : w < 0.34 ? 0.91 : 1;
        // grime pools toward the bottom of each piece (v grows downward)
        mul *= 1 - 0.1 * Math.max(0, (y / TILE - 0.62) / 0.38);
        if (noise(x / 1.5, y / 1.5, k + 31) > 0.86) mul *= 0.93;
        const at = ((oy + y) * size + ox + x) * 3;
        for (let j = 0; j < 3; j++) px[at + j] = Math.max(0, Math.min(255, Math.round((c[j] * mul) / 3) * 3));
      }
    }
  });
  return png(size, size, px);
}

const CRC = new Int32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c; });
function crc32(buf) { let c = -1; for (const b of buf) c = CRC[(c ^ b) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; }
function png(w, h, rgb) {
  const chunk = (type, data) => {
    const out = Buffer.alloc(12 + data.length);
    out.writeUInt32BE(data.length, 0);
    out.write(type, 4);
    data.copy(out, 8);
    out.writeUInt32BE(crc32(out.subarray(4, 8 + data.length)), 8 + data.length);
    return out;
  };
  const head = Buffer.alloc(13);
  head.writeUInt32BE(w, 0); head.writeUInt32BE(h, 4); head[8] = 8; head[9] = 2;
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0; y < h; y++) {
    // "Sub" filter: flat washes compress far better
    raw[y * (w * 3 + 1)] = 1;
    for (let x = 0; x < w * 3; x++) raw[y * (w * 3 + 1) + 1 + x] = (rgb[y * w * 3 + x] - (x >= 3 ? rgb[y * w * 3 + x - 3] : 0)) & 255;
  }
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}

// ---------------------------------------------------------------- GLB writer
class Writer {
  constructor() { this.chunks = []; this.length = 0; this.views = []; this.accessors = []; }
  view(buf, target) {
    const pad = (4 - (this.length % 4)) % 4;
    if (pad) { this.chunks.push(Buffer.alloc(pad)); this.length += pad; }
    this.views.push({ buffer: 0, byteOffset: this.length, byteLength: buf.length, ...(target ? { target } : {}) });
    this.chunks.push(buf); this.length += buf.length;
    return this.views.length - 1;
  }
  accessor(typed, type, componentType, extra = {}, target = 34962) {
    const buf = Buffer.from(typed.buffer, typed.byteOffset, typed.byteLength);
    this.accessors.push({ bufferView: this.view(buf, target), componentType, count: typed.length / WIDTH[type], type, ...extra });
    return this.accessors.length - 1;
  }
}

function bounds(a) {
  const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < a.length; i += 3) for (let j = 0; j < 3; j++) { min[j] = Math.min(min[j], a[i + j]); max[j] = Math.max(max[j], a[i + j]); }
  return { min, max };
}

function normalsOf(points, index) {
  const n = points.map(() => V(0, 0, 0));
  for (let i = 0; i < index.length; i += 3) {
    const [a, b, c] = [index[i], index[i + 1], index[i + 2]];
    const fn = V(0, 0, 0).subVectors(points[c], points[b]).cross(V(0, 0, 0).subVectors(points[a], points[b]));
    n[a].add(fn); n[b].add(fn); n[c].add(fn);
  }
  return n.map((v) => (v.lengthSq() > 1e-18 ? v.normalize() : V(0, 1, 0)));
}

const LIGHT = V(0.4, 0.75, 0.55).normalize();
function shade(n) {
  const d = n.dot(LIGHT);
  const t = THREE.MathUtils.smoothstep(d, -0.34, -0.14), u = THREE.MathUtils.smoothstep(d, 0.1, 0.3);
  const dark = [0.72, 0.65, 0.6], mid = [0.88, 0.85, 0.81], lit = [1, 1, 1];
  return [0, 1, 2].map((i) => THREE.MathUtils.lerp(THREE.MathUtils.lerp(dark[i], mid[i], t), lit[i], u));
}

export function buildGlb(spec, parts, clipNames) {
  const pack = loadPack();
  const nodes = pack.json.nodes;
  // the pack is animation-only (no skin): find its bones by the contract names
  const joints = BONE_NAMES_19.map((n) => {
    const i = nodes.findIndex((node) => node.name === n);
    if (i < 0) throw new Error(`pack has no bone ${n}`);
    return i;
  });
  const names = BONE_NAMES_19;
  const jointOf = new Map(names.map((n, i) => [n, i]));

  const headScale = spec.headScale || 1.09;
  const headJoint = V(...HEAD_JOINT);
  const place = (p, isHead) => (isHead && headScale !== 1 ? p.clone().sub(headJoint).multiplyScalar(headScale).add(headJoint) : p.clone());

  // unscaled height, so a spec can ask for metres
  let top = 0;
  for (const p of parts) for (const pt of p.points) top = Math.max(top, place(pt, p.head).y);
  const s = spec.scale || (spec.height ? spec.height / top : 1);

  const keys = [];
  const keyFor = (color) => {
    let k = color;
    if (spec.plaid && spec.plaid[0] === color) k = `${color}|plaid|${spec.plaid[1]}`;
    let i = keys.indexOf(k);
    if (i < 0) { i = keys.length; keys.push(k); }
    return i;
  };

  const body = { pos: [], nrm: [], uv: [], col: [], joi: [], wei: [], idx: [] };
  const ink = { pos: [], nrm: [], joi: [], wei: [], idx: [] };
  const flipXZ = (v) => [-v.x * s, v.y * s, -v.z * s]; // authoring faces +Z, glTF rigs face -Z
  const skinOf = (part, p) => {
    const w = part.weight(p).filter((e) => e[1] > 0.004).slice(0, 4);
    const total = w.reduce((a, e) => a + e[1], 0);
    const j = [0, 0, 0, 0], v = [0, 0, 0, 0];
    w.forEach((e, i) => {
      if (!jointOf.has(e[0])) throw new Error(`unknown bone ${e[0]}`);
      j[i] = jointOf.get(e[0]); v[i] = Math.round((e[1] / total) * 255);
    });
    v[0] += 255 - v.reduce((a, x) => a + x, 0);
    return [j, v];
  };

  for (const part of parts) {
    if (!part.index.length) continue;
    const pts = part.points.map((p) => place(p, part.head));
    const nrm = normalsOf(pts, part.index);
    const skin = part.points.map((p) => skinOf(part, p));
    const tile = keyFor(part.color);
    if (tile >= COLS * COLS) throw new Error(`${spec.id}: more than ${COLS * COLS} colours`);
    const box = new THREE.Box3().setFromPoints(pts);
    const size = box.getSize(V(0, 0, 0));
    const wide = size.x >= size.z ? 'x' : 'z';
    const base = body.pos.length / 3;
    pts.forEach((p, i) => {
      body.pos.push(...flipXZ(p));
      body.nrm.push(-nrm[i].x, nrm[i].y, -nrm[i].z);
      const u = size[wide] > 1e-6 ? (p[wide] - box.min[wide]) / size[wide] : 0.5;
      const v = size.y > 1e-6 ? (box.max.y - p.y) / size.y : 0.5;
      body.uv.push(((tile % COLS) * TILE + 3 + u * (TILE - 6)) / (TILE * COLS), (Math.floor(tile / COLS) * TILE + 3 + v * (TILE - 6)) / (TILE * COLS));
      body.col.push(...shade(nrm[i]).map((c) => Math.round(c * 255)), 255);
      body.joi.push(...skin[i][0]); body.wei.push(...skin[i][1]);
    });
    for (const i of part.index) body.idx.push(base + i);
    if (part.hull) {
      // inverted hull: same surface pushed out, winding reversed
      const t = (part.ink ?? spec.inkWidth ?? 0.0095) / s;
      const at = ink.pos.length / 3;
      pts.forEach((p, i) => {
        const q = p.clone().addScaledVector(nrm[i], t);
        q.y = Math.max(q.y, -0.008);
        ink.pos.push(...flipXZ(q));
        ink.nrm.push(nrm[i].x, -nrm[i].y, nrm[i].z);
        ink.joi.push(...skin[i][0]); ink.wei.push(...skin[i][1]);
      });
      for (let i = 0; i < part.index.length; i += 3) ink.idx.push(at + part.index[i], at + part.index[i + 2], at + part.index[i + 1]);
    }
  }

  const w = new Writer();
  const prim = (g, material, withPaint) => {
    const P = new Float32Array(g.pos);
    const attributes = {
      POSITION: w.accessor(P, 'VEC3', 5126, bounds(P)),
      NORMAL: w.accessor(new Float32Array(g.nrm), 'VEC3', 5126),
      JOINTS_0: w.accessor(new Uint8Array(g.joi), 'VEC4', 5121),
      WEIGHTS_0: w.accessor(new Uint8Array(g.wei), 'VEC4', 5121, { normalized: true }),
    };
    if (withPaint) {
      attributes.TEXCOORD_0 = w.accessor(new Float32Array(g.uv), 'VEC2', 5126);
      attributes.COLOR_0 = w.accessor(new Uint8Array(g.col), 'VEC4', 5121, { normalized: true });
    }
    const big = P.length / 3 > 65535;
    return { attributes, material, indices: w.accessor(big ? new Uint32Array(g.idx) : new Uint16Array(g.idx), 'SCALAR', big ? 5125 : 5123, {}, 34963) };
  };

  // skeleton: the pack's rest pose, uniformly scaled
  const outNodes = [];
  const nodeFor = new Map();
  const copy = (i) => {
    const src = nodes[i];
    const n = { name: src.name };
    if (src.translation) n.translation = src.translation.map((v) => v * s);
    if (src.rotation) n.rotation = src.rotation;
    if (src.scale) n.scale = src.scale;
    const kids = (src.children || []).filter((c) => joints.includes(c)).map(copy);
    if (kids.length) n.children = kids;
    nodeFor.set(i, outNodes.push(n) - 1);
    return nodeFor.get(i);
  };
  const rootJoint = joints.find((j) => nodes[j].name === 'hips');
  const hips = copy(rootJoint);

  // inverse bind matrices from the scaled rest pose
  const world = new Map();
  const walk = (i, parent) => {
    const n = outNodes[i];
    const m = new THREE.Matrix4().compose(V(...(n.translation || [0, 0, 0])),
      new THREE.Quaternion(...(n.rotation || [0, 0, 0, 1])), V(...(n.scale || [1, 1, 1])));
    const wm = parent ? parent.clone().multiply(m) : m;
    world.set(i, wm);
    for (const c of n.children || []) walk(c, wm);
  };
  walk(hips, null);
  const ibm = new Float32Array(joints.length * 16);
  joints.forEach((j, k) => ibm.set(world.get(nodeFor.get(j)).clone().invert().elements, k * 16));

  const prefix = spec.prefix || spec.id.split('-').map((x) => x[0].toUpperCase() + x.slice(1)).join('');
  const meshes = [
    { name: `${prefix}_Body`, primitives: [prim(body, 0, true)] },
    { name: `${prefix}_ink`, primitives: [prim(ink, 1, false)] },
  ];
  const skin = { joints: joints.map((j) => nodeFor.get(j)), inverseBindMatrices: w.accessor(ibm, 'MAT4', 5126, {}, 0), skeleton: hips };
  const bodyNode = outNodes.push({ name: meshes[0].name, mesh: 0, skin: 0 }) - 1;
  const inkNode = outNodes.push({ name: meshes[1].name, mesh: 1, skin: 0 }) - 1;
  const armature = outNodes.push({ name: `${prefix}_Armature`, children: [bodyNode, inkNode, hips] }) - 1;

  // animations: pack clips retargeted by scaling hip travel
  const cache = new Map();
  const share = (key, make) => { if (!cache.has(key)) cache.set(key, make()); return cache.get(key); };
  const animations = clipNames.map((name) => {
    const src = pack.json.animations.find((a) => a.name === name);
    if (!src) throw new Error(`pack has no clip ${name}`);
    const samplers = [], channels = [];
    for (const ch of src.channels) {
      const sm = src.samplers[ch.sampler];
      const path = ch.target.path;
      const input = share(`t${sm.input}`, () => {
        const t = accessorFloats(pack, sm.input);
        return w.accessor(t, 'SCALAR', 5126, { min: [Math.min(...t)], max: [Math.max(...t)] }, 0);
      });
      const output = share(`${path}${sm.output}`, () => {
        const v = accessorFloats(pack, sm.output);
        if (path === 'translation') for (let i = 0; i < v.length; i++) v[i] *= s;
        return w.accessor(v, path === 'rotation' ? 'VEC4' : 'VEC3', 5126, {}, 0);
      });
      channels.push({ sampler: samplers.push({ input, output, interpolation: sm.interpolation || 'LINEAR' }) - 1, target: { node: nodeFor.get(ch.target.node), path } });
    }
    return { name, samplers, channels };
  });

  const image = w.view(paintAtlas(keys));
  const linear = (h) => hex(h).map((c) => new THREE.Color().setRGB(c / 255, 0, 0, THREE.SRGBColorSpace).r);
  const json = {
    asset: { version: '2.0', generator: 'rogersville tools/characters (three.js)' },
    scene: 0,
    scenes: [{ name: 'Scene', nodes: [armature] }],
    nodes: outNodes,
    meshes,
    skins: [skin],
    animations,
    materials: [
      { name: `mat_${spec.id}`, pbrMetallicRoughness: { baseColorTexture: { index: 0 }, metallicFactor: 0, roughnessFactor: 0.95 } },
      { name: 'ink', pbrMetallicRoughness: { baseColorFactor: [...linear(INK), 1], metallicFactor: 0, roughnessFactor: 1 } },
    ],
    textures: [{ source: 0, sampler: 0 }],
    samplers: [{ magFilter: 9729, minFilter: 9987, wrapS: 33071, wrapT: 33071 }],
    images: [{ bufferView: image, mimeType: 'image/png', name: `${spec.id}-paint` }],
    accessors: w.accessors,
    bufferViews: w.views,
    buffers: [{ byteLength: 0 }],
  };
  const pad = (b, fill) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4, fill)]);
  const bin = pad(Buffer.concat(w.chunks), 0);
  json.buffers[0].byteLength = bin.length;
  const js = pad(Buffer.from(JSON.stringify(json)), 0x20);
  const header = Buffer.alloc(12);
  header.write('glTF', 0); header.writeUInt32LE(2, 4); header.writeUInt32LE(28 + js.length + bin.length, 8);
  const chunkHead = (len, type) => { const b = Buffer.alloc(8); b.writeUInt32LE(len, 0); b.writeUInt32LE(type, 4); return b; };
  return {
    glb: Buffer.concat([header, chunkHead(js.length, 0x4e4f534a), js, chunkHead(bin.length, 0x004e4942), bin]),
    tris: (body.idx.length + ink.idx.length) / 3,
    height: bounds(body.pos).max[1],
    scale: s,
    colours: keys.length,
  };
}

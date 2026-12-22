// Geometry kit for the character builder, on top of three.js (web/three.module.js).
// Authoring space: +Y up, character faces +Z, character's LEFT is +X.
import * as THREE from '../../web/three.module.js';

export { THREE };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const spow = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e);

// Piecewise-linear profile lookup: rows are [key, v1, v2, ...] with rising keys.
export function profile(rows, k) {
  if (k <= rows[0][0]) return rows[0].slice(1);
  for (let i = 1; i < rows.length; i++) {
    if (k <= rows[i][0]) {
      const a = rows[i - 1], b = rows[i], t = (k - a[0]) / (b[0] - a[0]);
      return a.slice(1).map((v, j) => lerp(v, b[j + 1], t));
    }
  }
  return rows[rows.length - 1].slice(1);
}

// A part: indexed triangles + one colour + a skinning function.
export function part(points, index, color, weight, opts = {}) {
  return { points, index, color, weight, hull: opts.hull !== false, ink: opts.ink,
    head: !!opts.head, flat: !!opts.flat };
}

export function fromGeometry(geo, color, weight, opts) {
  const p = geo.attributes.position, pts = [], map = new Map(), remap = [];
  for (let i = 0; i < p.count; i++) {
    const v = V(p.getX(i), p.getY(i), p.getZ(i));
    const key = `${v.x.toFixed(5)},${v.y.toFixed(5)},${v.z.toFixed(5)}`;
    if (!map.has(key)) { map.set(key, pts.length); pts.push(v); }
    remap.push(map.get(key));
  }
  const src = geo.index ? Array.from(geo.index.array) : Array.from({ length: p.count }, (_, i) => i);
  const idx = [];
  for (let i = 0; i < src.length; i += 3) {
    const [a, b, c] = [remap[src[i]], remap[src[i + 1]], remap[src[i + 2]]];
    if (a !== b && b !== c && a !== c) idx.push(a, b, c);
  }
  return part(pts, idx, color, weight, opts);
}

function signedVolume(pts, idx) {
  let v = 0;
  for (let i = 0; i < idx.length; i += 3) v += pts[idx[i]].dot(V(0, 0, 0).crossVectors(pts[idx[i + 1]], pts[idx[i + 2]]));
  return v / 6;
}
function flip(idx) { for (let i = 0; i < idx.length; i += 3) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; } }

// Closed loft through rings. axis: the travel direction ('x' | 'y' | 'z').
// ring: { at, c:[u,v], r:[ru,rv], e } where (u,v) are the two other axes.
export function loft(axis, rings, seg, color, weight, opts) {
  const pts = [], idx = [];
  const put = (at, u, v) => (axis === 'y' ? V(u, at, v) : axis === 'x' ? V(at, u, v) : V(u, v, at));
  for (const ring of rings) {
    const e = 2 / (ring.e || 2);
    for (let i = 0; i < seg; i++) {
      const a = (i / seg) * Math.PI * 2;
      pts.push(put(ring.at, ring.c[0] + ring.r[0] * spow(Math.sin(a), e), ring.c[1] + ring.r[1] * spow(Math.cos(a), e)));
    }
  }
  for (let j = 0; j < rings.length - 1; j++) {
    for (let i = 0; i < seg; i++) {
      const a = j * seg + i, b = j * seg + ((i + 1) % seg), c = a + seg, d = b + seg;
      idx.push(a, b, d, a, d, c);
    }
  }
  for (const [j, rev] of [[0, true], [rings.length - 1, false]]) {
    const ring = rings[j], mid = pts.length;
    pts.push(put(ring.at, ring.c[0], ring.c[1]));
    for (let i = 0; i < seg; i++) {
      const a = j * seg + i, b = j * seg + ((i + 1) % seg);
      if (rev) idx.push(mid, b, a); else idx.push(mid, a, b);
    }
  }
  if (signedVolume(pts, idx) < 0) flip(idx);
  return part(pts, idx, color, weight, opts);
}

// Open parametric sheet: fn(u, v) -> Vector3, out(u, v) -> outward reference.
// Faces are oriented along `out`; `double` adds the inside face.
export function sheet(fn, nu, nv, out, color, weight, opts = {}) {
  const pts = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) pts.push(fn(i / nu, j / nv));
  for (let j = 0; j < nv; j++) {
    for (let i = 0; i < nu; i++) {
      const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1;
      idx.push(a, b, d, a, d, c);
    }
  }
  let score = 0;
  for (let i = 0; i < idx.length; i += 3) {
    const [a, b, c] = [pts[idx[i]], pts[idx[i + 1]], pts[idx[i + 2]]];
    const n = V(0, 0, 0).subVectors(b, a).cross(V(0, 0, 0).subVectors(c, a));
    const mid = V(0, 0, 0).add(a).add(b).add(c).divideScalar(3);
    score += n.dot(mid.sub(out(mid)));
  }
  if (score < 0) flip(idx);
  const front = part(pts, idx, color, weight, opts);
  if (!opts.double) return [front];
  const back = idx.slice(); flip(back);
  return [front, part(pts.map((p) => p.clone()), back, opts.lining || color, weight, { ...opts, hull: false })];
}

export function ellipsoid(c, r, color, weight, opts = {}, ws = 10, hs = 7) {
  const g = new THREE.SphereGeometry(1, ws, hs);
  g.scale(r[0], r[1], r[2]);
  if (opts.rot) { g.rotateX(opts.rot[0]); g.rotateY(opts.rot[1]); g.rotateZ(opts.rot[2]); }
  g.translate(c[0], c[1], c[2]);
  return fromGeometry(g, color, weight, opts);
}

// Rounded box (superellipsoid): packs, pouches, soles.
export function softbox(c, size, color, weight, opts = {}, round = 0.34, ws = 12, hs = 8) {
  const g = new THREE.SphereGeometry(1, ws, hs);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    p.setXYZ(i, spow(p.getX(i), round) * size[0] / 2, spow(p.getY(i), round) * size[1] / 2, spow(p.getZ(i), round) * size[2] / 2);
  }
  if (opts.rot) { g.rotateX(opts.rot[0]); g.rotateY(opts.rot[1]); g.rotateZ(opts.rot[2]); }
  g.translate(c[0], c[1], c[2]);
  return fromGeometry(g, color, weight, opts);
}

export function cylinder(a, b, r0, r1, color, weight, opts, seg = 8) {
  const d = V(...b).sub(V(...a));
  const g = new THREE.CylinderGeometry(r1, r0, d.length(), seg, 1, false);
  g.translate(0, d.length() / 2, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize()));
  g.translate(a[0], a[1], a[2]);
  return fromGeometry(g, color, weight, opts);
}

export function tube(points, radius, color, weight, opts, steps = 12, seg = 5) {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => V(...p)));
  const g = new THREE.TubeGeometry(curve, steps, radius, seg, false);
  return fromGeometry(g, color, weight, opts);
}

export function torus(c, R, r, color, weight, opts = {}, seg = 12, sides = 5, arc = Math.PI * 2) {
  const g = new THREE.TorusGeometry(R, r, sides, seg, arc);
  if (opts.scale) g.scale(...opts.scale);
  if (opts.rot) { g.rotateX(opts.rot[0]); g.rotateY(opts.rot[1]); g.rotateZ(opts.rot[2]); }
  g.translate(c[0], c[1], c[2]);
  return fromGeometry(g, color, weight, opts);
}

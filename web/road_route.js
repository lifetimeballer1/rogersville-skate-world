// Road-first route helper for the guided start.
//
// The town roads are polylines (town.json roads[]). This builds a small
// spatial graph once and answers "which waypoint next, along roads?" for the
// guide arrow. Pure JS, no DOM, no THREE. Fail-soft: a missing or empty road
// list returns a straight-line route so the guide still works.

const DEFAULTS = Object.freeze({
  mergeM: 1.0,
  joinM: 7.0,
  joinCost: 1.35,
  maxJoins: 8,
});

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

function createGraph(roads) {
  const nodes = [];
  const byCell = new Map();
  let cell = DEFAULTS.mergeM;
  const keyOf = (x, y) => Math.round(x / cell) + ',' + Math.round(y / cell);
  const addNode = (x, y) => {
    const k = keyOf(x, y);
    const hit = byCell.get(k);
    if (hit !== undefined) return hit;
    const i = nodes.length;
    nodes.push({ x, y, adj: [] });
    byCell.set(k, i);
    return i;
  };
  const addEdge = (a, b, w) => {
    if (a === b || !(w > 0)) return;
    const adj = nodes[a].adj;
    for (let i = 0; i < adj.length; i++) {
      if (adj[i][0] === b) {
        if (w < adj[i][1]) adj[i][1] = w;
        return;
      }
    }
    adj.push([b, w]);
  };

  for (const road of Array.isArray(roads) ? roads : []) {
    const pts = road && Array.isArray(road.pts) ? road.pts : [];
    let prev = -1;
    for (const p of pts) {
      if (!p || !finite(Number(p[0])) || !finite(Number(p[1]))) { prev = -1; continue; }
      const x = Number(p[0]), y = Number(p[1]);
      const i = addNode(x, y);
      if (prev >= 0 && prev !== i) {
        const d = Math.hypot(nodes[prev].x - x, nodes[prev].y - y);
        addEdge(prev, i, d);
        addEdge(i, prev, d); // roads are two-way for the guide
      }
      prev = i;
    }
  }

  // Join nearby road vertices (intersections, shared ends, close parallel
  // carriageways). A spatial hash keeps this linear; the join penalty keeps
  // the router on the painted road instead of cutting across a corner.
  if (nodes.length) {
    const joinCell = DEFAULTS.joinM;
    const buckets = new Map();
    for (let i = 0; i < nodes.length; i++) {
      const k = Math.floor(nodes[i].x / joinCell) + ',' + Math.floor(nodes[i].y / joinCell);
      let list = buckets.get(k);
      if (!list) buckets.set(k, list = []);
      list.push(i);
    }
    for (let i = 0; i < nodes.length; i++) {
      const a = nodes[i];
      const cx = Math.floor(a.x / joinCell), cy = Math.floor(a.y / joinCell);
      const cands = [];
      for (let dx = -1; dx <= 1; dx++) {
        for (let dy = -1; dy <= 1; dy++) {
          const list = buckets.get((cx + dx) + ',' + (cy + dy));
          if (!list) continue;
          for (const j of list) {
            if (j === i) continue;
            const b = nodes[j];
            const d = Math.hypot(a.x - b.x, a.y - b.y);
            if (d > 0 && d <= DEFAULTS.joinM) cands.push([d, j]);
          }
        }
      }
      if (!cands.length) continue;
      cands.sort((u, v) => u[0] - v[0]);
      const n = Math.min(cands.length, DEFAULTS.maxJoins);
      for (let k = 0; k < n; k++) {
        const [d, j] = cands[k];
        const w = d * DEFAULTS.joinCost;
        addEdge(i, j, w);
        addEdge(j, i, w);
      }
    }
  }
  return nodes;
}

function nearestNode(nodes, x, y) {
  let best = -1, bestD = Infinity;
  for (let i = 0; i < nodes.length; i++) {
    const n = nodes[i];
    const dx = n.x - x, dy = n.y - y;
    const d = dx * dx + dy * dy;
    if (d < bestD) { bestD = d; best = i; }
  }
  return best >= 0 ? { index: best, dist: Math.sqrt(bestD) } : null;
}

function dijkstra(nodes, start, goal) {
  const n = nodes.length;
  const dist = new Float64Array(n);
  dist.fill(Infinity);
  const prev = new Int32Array(n);
  prev.fill(-1);
  const done = new Uint8Array(n);
  dist[start] = 0;
  const heap = [[0, start]];
  const push = (d, i) => {
    heap.push([d, i]);
    let c = heap.length - 1;
    while (c > 0) {
      const p = (c - 1) >> 1;
      if (heap[p][0] <= heap[c][0]) break;
      const t = heap[p]; heap[p] = heap[c]; heap[c] = t;
      c = p;
    }
  };
  const pop = () => {
    const top = heap[0];
    const last = heap.pop();
    if (heap.length) {
      heap[0] = last;
      let p = 0;
      for (;;) {
        const l = p * 2 + 1, r = l + 1;
        let m = p;
        if (l < heap.length && heap[l][0] < heap[m][0]) m = l;
        if (r < heap.length && heap[r][0] < heap[m][0]) m = r;
        if (m === p) break;
        const t = heap[p]; heap[p] = heap[m]; heap[m] = t;
        p = m;
      }
    }
    return top;
  };
  while (heap.length) {
    const [d, u] = pop();
    if (done[u]) continue;
    done[u] = 1;
    if (u === goal) break;
    const adj = nodes[u].adj;
    for (let i = 0; i < adj.length; i++) {
      const v = adj[i][0], w = adj[i][1];
      if (done[v]) continue;
      const nd = d + w;
      if (nd < dist[v]) {
        dist[v] = nd;
        prev[v] = u;
        push(nd, v);
      }
    }
  }
  if (!Number.isFinite(dist[goal])) return null;
  const path = [];
  let cur = goal;
  while (cur >= 0) { path.push(cur); cur = prev[cur]; }
  path.reverse();
  return { dist: dist[goal], path };
}

/**
 * Create a router over town.roads. `route(from, to)` returns:
 *   { ok, distance, next: {x,y}, path: [{x,y}...], onRoad, snapStart, snapEnd }
 * `path` includes the start/target off-road stubs only when they are more than
 * 2 m from the road. The guide arrow should point at `next`.
 */
export function createRoadRouter(roads, opts = {}) {
  const nodes = createGraph(roads);
  const joinM = Number.isFinite(opts.joinM) ? Math.max(1, Number(opts.joinM)) : DEFAULTS.joinM;
  const cache = new Map();

  function straight(from, to) {
    const dx = to.x - from.x, dy = to.y - from.y;
    const d = Math.hypot(dx, dy);
    return {
      ok: true, distance: d, next: { x: to.x, y: to.y },
      path: [{ x: from.x, y: from.y }, { x: to.x, y: to.y }],
      onRoad: false, road: false,
    };
  }

  function route(from, to) {
    if (!from || !to) return null;
    const fx = Number(from.x), fy = Number(from.y);
    const tx = Number(to.x), ty = Number(to.y);
    if (!finite(fx) || !finite(fy) || !finite(tx) || !finite(ty)) return straight({ x: 0, y: 0 }, { x: 0, y: 0 });
    const cacheKey = Math.round(fx * 2) + ',' + Math.round(fy * 2) + '|' + Math.round(tx * 2) + ',' + Math.round(ty * 2);
    const hit = cache.get(cacheKey);
    if (hit && (performance.now ? performance.now() - hit.at < 900 : true)) return hit.value;
    if (nodes.length < 2) return straight({ x: fx, y: fy }, { x: tx, y: ty });
    const s = nearestNode(nodes, fx, fy);
    const g = nearestNode(nodes, tx, ty);
    if (!s || !g) return straight({ x: fx, y: fy }, { x: tx, y: ty });
    const r = dijkstra(nodes, s.index, g.index);
    if (!r) return straight({ x: fx, y: fy }, { x: tx, y: ty });
    const roadPts = r.path.map((i) => ({ x: nodes[i].x, y: nodes[i].y }));
    const path = [];
    const pushPt = (p) => {
      if (!path.length) { path.push(p); return; }
      const last = path[path.length - 1];
      if (Math.hypot(last.x - p.x, last.y - p.y) > 0.05) path.push(p);
    };
    if (s.dist > 2) pushPt({ x: fx, y: fy });
    for (const p of roadPts) pushPt(p);
    if (g.dist > 2) pushPt({ x: tx, y: ty });
    // Sum the real path length (road distance + short off-road stubs).
    let distance = 0;
    for (let i = 1; i < path.length; i++) {
      distance += Math.hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y);
    }
    // Next waypoint: first point far enough ahead that the arrow does not
    // jitter on the spot. Within 3 m of the target, point at the target.
    const targetDist = Math.hypot(tx - fx, ty - fy);
    let next = { x: tx, y: ty };
    if (targetDist > 3) {
      for (let i = 0; i < path.length; i++) {
        const p = path[i];
        if (Math.hypot(p.x - fx, p.y - fy) <= 4.0) continue;
        // On the final off-road approach, do not point back to the last road
        // node when the target is closer than that node is.
        const lastStub = i === path.length - 2
          && Math.hypot(path[path.length - 1].x - tx, path[path.length - 1].y - ty) < 0.05;
        if (!(lastStub && targetDist < Math.hypot(tx - p.x, ty - p.y))) next = p;
        break;
      }
    }
    const value = {
      ok: true, distance, next, path,
      onRoad: s.dist <= Math.max(6, joinM),
      road: true,
      snapStart: { x: nodes[s.index].x, y: nodes[s.index].y, dist: s.dist },
      snapEnd: { x: nodes[g.index].x, y: nodes[g.index].y, dist: g.dist },
    };
    if (cache.size > 24) cache.clear();
    cache.set(cacheKey, { at: performance.now ? performance.now() : 0, value });
    return value;
  }

  return {
    route,
    nodes: () => nodes.length,
    nearest: (x, y) => nearestNode(nodes, x, y),
  };
}

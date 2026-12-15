# SWARM3 2026-12-14 — HOLLOW DEFECT FIXES SPEC (from AIS1 S1 proof)

Input proof: `docs/coverage/SWARM3_20261214_ais1.md` (S1 barrier PASS;
S1d(ii) spawn-inside FAIL, S8 separation FAIL, S10 seed FAIL).
Inventory source: `docs/coverage/SWARM2_20261214_ai_scenarios.md`
(§1.0 H0–H3, §S8, §3 seeded RNG) — every line below re-verified on
current `web/game.js` by targeted grep/read.
**No code edited, no browser run.** All diffs are specs, NOT applied.

Freeze: repo HEAD `80d325f` (docs-only atop `a2ffe75`);
`git diff a2ffe75 HEAD -- web/game.js web/base.js` is empty, so
game-code lines cited here are identical to the AIS1-tested build.

## Verdict summary

| # | Defect (AIS1) | Spec | Headline numbers |
|---|---|---|---|
| 1 | Spawn-inside-perimeter FAIL (S1d(ii), hit @ t5 = 0.083 s) | Spawn rejection (≤12 retries, ring preserved) + runtime ejection to nearest box edge +0.75 m, gated on a *closed-rectangle* perimeter test | Ring 24–38 m (L6758–59) vs site diagonal 20.0 m: ring-inside is **unreachable today** for site-bound fences (latent); reachable via player-outside spawns, gate-close, build-around, teleport |
| 2 | Separation FAIL (`minPair 0.000–0.011 m`, all Hollow coincident) | Positional pairwise clamp to 0.605 m (assert ≥0.60, SWARM2 S8), 2 relaxation iterations between seek and pushOut, index-hash tiebreak for coincident pairs | n≤18 (L6782) → 153 pairs ×≤3 rounds ≈ 460 dist² checks/tick, est. <0.05 ms vs 0.5 ms avoidance budget (SWARM2 §2.4/S9) |
| 3 | S10 seed hooks FAIL (H0/H1 missing) | mulberry32 `aiRnd` + `?aised=` boot parse at L270 block + `setAiSeed`; `stepAi(dt, day01=0.85)` + `aiMs`/`aiSteps` probes | 17 AI `Math.random` rolls swapped (list re-verified §3); 5 cosmetic lines untouched |

Implementation order when approved: **H0/H1 first** (every proof
rerun below needs them), then separation, then perimeter.

---

## 1. Spawn-inside-perimeter — rejection + ejection spec

### 1.1 Evidence on current HEAD

- `spawn()` (`web/game.js:6757–6770`): angle/ring roll, finite-ground
  check (L6763), one `pushOut(x, y, 0.5)` resolve (L6764–65). No
  perimeter test of any kind.
- `pushOut` (L3801–3829) resolves overlap with individual rects
  only. The *interior* of a fence loop is not a collider, so an
  inside Hollow simply seeks the player (`update` L6803–6818) and
  hits at d<1.35 (L6818) — AIS1 measured hit @ t5.
- Base colliders enter `town.buildings` tail via
  `rebuildBaseColliders()` (L4518–4554): walk-through types
  excluded (L4535), hp≤0 excluded (L4536), open gates excluded
  (L4537), called by `setGateOpen` (L4618) on every gate toggle.
  Fence/gate footprints 2.0×0.3 m (`data/game/base_pieces.json:7–8`),
  axis-aligned only (rot swaps w/d, `web/base.js:342–358`).

### 1.2 Where the ring actually intersects a base (numbers)

Spawn point `P` is inside the perimeter iff `24 ≤ |P−player| ≤ 38`
(L6759) and `P` is in the yard interior. That needs interior points
≥24 m from the player:

- **Player inside a site-bound yard: impossible today.** All sites
  in `data/game/base_sites.json` are 12×16 m; max player↔interior
  distance = diagonal √400 = **20.0 m < 24 m**. AIS1's ">~48 m
  perimeter" is the centred-player case (half-extent >24 m).
- **Player outside near a yard: reachable.** Ring points toward
  the yard land inside when player-to-yard distance ≤38 m. The
  Hollow is then trapped inside/threatens nobody, but burns a cap
  slot (cap L6782) pinned on the fence from inside.
- **Non-ring arrivals (the S1d(ii) class): reachable now.**
  Hollow follows player through an open gate, gate closes
  (`setGateOpen` L4610–4622); player builds fence around a Hollow
  (placement only checks player-in-footprint, `web/base.js:405`);
  harness teleport (AIS1 method).

Conclusion: severity is latent for natural ring spawns from inside
a yard, real for the other three paths. Fix covers all four with
one test.

### 1.3 Detection: closed-rectangle perimeter test (recommended)

No general enclosure test exists in code, and a ray-parity test is
wrong for open loops (result depends on ray direction vs the gap).
Minimal exact test for the axis-aligned rectangles players build:

**Precompute in `rebuildBaseColliders()` (L4518), alongside
`baseTailPolys` (reset at L4529):** collect centreline segments
only for `fence`/`gate` pieces that reach L4538 (i.e. already
hp>0 and gate-closed filtered): rot0 → `(cx−hw, cy)–(cx+hw, cy)`,
rot1 → `(cx, cy−hd)–(cx, cy+hd)` from `base.footprint()`
(`web/base.js:345–358`). From the segments compute
`basePerimeterBox = {minx, maxx, miny, maxy, closed}` where
`closed` = all four box edges fully covered by segment intervals
(sorted-merge per edge, gap tolerance 0.01 m; pieces tile on exact
2 m endpoints, L4538/`base.js:337–340`). Open gate (L4537 skip),
destroyed piece (L4536 skip), or any missing side ⇒ coverage gap
⇒ `closed=false`. Store count probe next to L4552:
`__rsw.basePerimeterSegs`, and the test as
`__rsw.insideBasePerimeter(x, y)`.

```js
// NOT APPLIED — sketch inside/near rebuildBaseColliders (L4518–4554)
let basePerimeterBox = null; // reset with baseTailPolys at L4529
// in the L4533 loop, after fp known (only fence/gate reach here when solid):
//   push centreline seg; after loop, per-edge interval coverage -> basePerimeterBox
function insideBasePerimeter(x, y) {
  const b = basePerimeterBox;
  return !!(b && b.closed && x > b.minx && x < b.maxx && y > b.miny && y < b.maxy);
}
```

Test cost O(1); rebuild cost O(pieces log pieces) on layout/gate
changes only (same trigger points as colliders today).

**Known limits (accepted, safe direction):** non-rectangular
rectilinear loops (staircase/L-shaped enclosures), two disjoint
yards (one combined box fails coverage), and perimeters using a
town building as fourth wall all test `closed=false` ⇒ no
rejection/ejection. False negatives only — never a false eject.
Upgrade path if those cases matter: segment-graph cycle detection;
not in this spec.

### 1.4 Spawn rejection (in `spawn()`, L6757–6770)

```js
// NOT APPLIED — replaces the single-roll head of spawn()
function spawn() {
  for (let attempt = 0; attempt < 12; attempt++) {
    const ang = aiRnd() * Math.PI * 2;              // was L6758 Math.random
    const rad = 24 + aiRnd() * 14;                  // was L6759
    let x = player.x + Math.cos(ang) * rad, y = player.y + Math.sin(ang) * rad;
    if (!Number.isFinite(groundHeight(x, y))) continue;
    const push = pushOut(x, y, 0.5);
    if (push[2]) { x += push[0]; y += push[1]; }
    if (insideBasePerimeter(x, y)) continue;        // rejected: reroll, ring preserved
    placeHollow(x, y); return;                      // existing L6766–6769 body
  }
  // fallback: far-edge ray exit along last rolled angle (dist to player stays ≥24)
  // ... ejectRay(x, y) -> pushOut -> insideBasePerimeter retest; if still inside, return
  // without spawning (spawnT stays ≤0, existing L6763 ground-fail pattern; update retries)
}
```

- Attempts: **12**. Today a player inside a yard needs exactly 1
  (20.0 < 24 m, §1.2); a centred player in a hypothetical >48 m
  yard may need all 12, then fallback fires.
- Accepted spawns keep ring distance 24–38 m from the player
  (retries redraw both rolls; consuming extra `aiRnd` rolls only
  on rejection — trace-hash churn noted in §3).
- Fallback ray exit: intersect ray player→candidate with the box,
  place at far edge + **0.75 m** along the ray (0.15 fence
  half-depth + 0.45 push radius + 0.15 slack ⇒ clearance from rect
  surface 0.60 m > 0.45, so retest `pushOut` reports no hit).
  If retest still inside (non-rect loop slipped coverage), skip
  spawn this tick rather than place inside.

### 1.5 Runtime ejection (in `update()`, L6803–6825)

Invariant enforced: **a Hollow is never inside a closed perimeter
at the end of a tick.** Two bounded passes, before seek and once
after pushOut (§2 ordering):

```js
// NOT APPLIED — pass 0, before the L6806 seek integration, per enemy e:
if (insideBasePerimeter(e.x, e.y)) {
  ejectNearestEdge(e);            // nearest of 4 box edges, out by 0.75 m (§1.4 numbers)
  const p = pushOut(e.x, e.y, 0.45); if (p[2]) { e.x += p[0]; e.y += p[1]; }
  if (insideBasePerimeter(e.x, e.y)) despawn(e);  // last resort: splice like kill path L6793–6799
  e.hitCd = Math.max(e.hitCd, 0.5);
}
```

- `ejectNearestEdge`: distances to centreline box edges, exit
  perpendicular through nearest edge at edge ±0.75 m, parallel
  coordinate unchanged (inside-ness guarantees it is within span
  for a rectangle). Worst pop = deep-interior point to nearest
  edge (≤8 m in today's 16 m sites) — visible if watched; accepted
  tradeoff, see Risks. Instant (same-tick, pre-seek, pre-hit) is
  required: AIS1's teleport case hits at t5 (0.083 s) — any
  walk-out grace fails S1d(ii).
- **Open-gate contract preserved:** gate open ⇒ its segment is
  absent (L4537) ⇒ coverage gap ⇒ `closed=false` ⇒ no ejection;
  Hollow entering through the open gate stays (S1c). Gate closing
  on a Hollow inside ⇒ ejection next tick. This is the spec
  decision boss should confirm; alternative (entry-flag grace)
  reopens S1d(ii) and is rejected here.
- Despawn fallback prevents cap-slot waste and infinite
  inside-looping on weird loops; counted via enemy count drop in
  proof runs.

### 1.6 Risks (Defect 1)

1. Visual pop on ejection (≤0.30 m separation pops are §2; this
   can be metres). Mitigation deferred: none in spec — instant
   ejection is what makes S1d(ii) pass.
2. Rect-only coverage: staircase/multi-yard/building-wall
   perimeters unprotected (false negative, §1.3).
3. `rebuildBaseColliders` early-return when base not loaded
   (L4519) leaves box null ⇒ no ejection — same dependency the
   fence barrier itself has (AIS1/SWARM2 caveat).
4. Spawn-skip fallback loops `spawn()` every frame while a
   >76 m perimeter covers the whole ring (existing L6763 pattern,
   12 attempts each — still trivial cost, but note for S9).

---

## 2. Hollow separation — positional clamp spec

### 2.1 Evidence on current HEAD

Per-enemy loop L6803–6825: seek `player` if d>0.9 (L6806–6808),
`pushOut(e.x, e.y, 0.45)` (L6809–6810), render sync (L6812–6816),
hitCd/hit at d<1.35 with **stale d from L6805** (L6817–6824). No
pairwise term anywhere ⇒ all Hollow seek the identical point:
AIS1 finals all `(0, +0.600)` at the fence (S1a/S1b) and stacked
at the player (S1c), `minPair 0.000–0.011 m`.
Pass criterion (SWARM2 §S8): min pairwise centre distance
**≥0.60 m every step after first contact**, 5 Hollow on a 6 m
ring in the open, ≤15 s. Speed 2.72 m/s day1 … 3.8 m/s max
(L6802: `2.6 + min(1.2, day·0.12)`); step ≤0.19 m at dt=0.05 cap
(L6905) — positional clamp is dt-independent, unlike velocity
steering whose equilibrium spacing is weight/dt-sensitive.

### 2.2 Algorithm (inside `createSwarm.update`, L6802–6825)

Restructure the single loop into passes (hit/death semantics
preserved by keeping the L6817–6824 block in the final pass):

```js
// NOT APPLIED — sketch; constants local to createSwarm
const SEP_TGT = 0.605, SEP2 = SEP_TGT * SEP_TGT;   // 5 mm slack over the 0.60 assert
// pass 0: perimeter ejection (§1.5)
// pass 1: existing seek integration L6806–6808 (pushOut L6809–6810 REMOVED from here)
// pass 2: separation relaxation, 2 iterations:
for (let iter = 0; iter < 2; iter++) {
  let moved = false;
  for (let i = 0; i < enemies.length; i++) for (let j = i + 1; j < enemies.length; j++) {
    const a = enemies[i], b = enemies[j];
    let dx = b.x - a.x, dy = b.y - a.y;
    const d2 = dx * dx + dy * dy;
    if (d2 >= SEP2) continue;
    moved = true;
    if (d2 > 1e-12) {
      const d = Math.sqrt(d2), push = (SEP_TGT - d) / 2;
      dx /= d; dy /= d;
      a.x -= dx * push; a.y -= dy * push; b.x += dx * push; b.y += dy * push;
    } else { // exactly coincident: deterministic index-hash axis (AIS1 end state)
      const th = ((i + 1) * 31 + (j + 1) * 17) * 2.399963; // golden-angle hash, NO aiRnd
      a.x -= Math.cos(th) * 0.3025; a.y -= Math.sin(th) * 0.3025;
      b.x += Math.cos(th) * 0.3025; b.y += Math.sin(th) * 0.3025;
    }
  }
  if (!moved) break;
}
// pass 3: pushOut per enemy (existing L6809–6810 code, once, all enemies)
// pass 4: one repair round iff a pair still violates after pushOut
//         (rect-corner cases): repeat pass 2 (1 iter) + pushOut only for moved enemies
// pass 5: render sync + hitCd/hit with d RECOMPUTED here (fixes stale-L6805 d)
```

Design points:

- **Positional, not steering:** guarantees the ≥0.60 invariant at
  every sampled post-update state (harness samples after
  `update` returns), at any dt, with no tuning weights. Approach
  transients are small because convergence is gradual
  (≤0.063 m/tick at 3.8 m/s, dt 1/60); worst pop is the
  exactly-coincident split, ≤0.3025 m/enemy.
- **Order vs fence:** pushOut last (pass 3) means face pins land
  exactly on the stop line y=+0.60 rel (AIS1) and separation
  survives because face pushOut normals are purely vertical
  there — pairs spread horizontally along the face. Expected
  S1a equilibrium: 5 Hollow at x ≈ −1.2…+1.2, spacing 0.605,
  y=+0.60, pen 0. Pass 4 covers corner/joint normals that rotate
  spacing; residual <0.60 at an exact rect corner is a documented
  risk (§2.4), not expected in S8 (open ground, pushOut no-op) or
  S1a (flat face).
- **Coincident tiebreak must not consume `aiRnd`** (§3 churn):
  golden-angle index hash above; deterministic across runs.
- **Cost:** pairs n=5→10, n=18 (cap L6782)→153. Per round:
  dist² early-out first, `sqrt` only on violation. Rounds ≤3
  (2 + pass-4 repair) ⇒ ≤459 checks + ≤36 pushOut calls (pass 3
  replaces, not duplicates, the existing per-enemy pushOut;
  pass 4 only for moved enemies). ≈5k flops + pushOut ⇒ est.
  <0.05 ms/step — inside SWARM2 §2.4 allocation (avoidance
  p95 ≤0.5 ms of the 2 ms total AI budget, S9). No spatial hash,
  no staggering (revisit only if S9 p95 >0.5 ms).
- Gate-gap interplay: two Hollow abreast in the 2 m open gate
  need centres 0.605 apart inside the |x|≤0.55 corridor (AIS1
  S1c) — fits at x=±0.30 but clamp+pushOut may slow crossing.
  S1c rerun criterion unchanged (first hit ≤12 s); record
  all-cross time (was t226 outer pair).

### 2.3 Risks (Defect 2)

1. Corner/joint residuals: AIS1 S1e idx4 stalled at
   (+1.267, +0.600) — a multi-rect pushOut equilibrium. Clamp
   may unstick it or oscillate against it; pass 4 bounds work
   per tick regardless. Isolated diagnosis stays open.
2. Overfull fence line: 18 Hollow need 17×0.605 ≈ 10.3 m of face;
   the 10 m AIS1 bench overflows around corners/into a second
   row — spacing residual possible at cap on short walls. S8
   (5 Hollow) unaffected.
3. Player-ring crowding: seek stops at d≤0.9 (L6806); clamp can
   push an enemy radially out past 0.9 ⇒ next-tick seek jitter
   ≤ push size, decaying. Hit recheck uses recomputed d (pass 5).
4. Identity swap: head-on pairs clamp apart only after closing
   <0.605 post-step; renders happen post-update, so no frame
   shows overlap — but actors effectively pass through each
   other when arriving coincident from opposite sides.

---

## 3. S10 seed hooks H0/H1 — implementation spec

### 3.1 H0 seeded RNG (from SWARM2 §3, re-verified)

Insert at the `window.__rsw` creation block (**L270**) — before
any init can roll: traffic init runs in `loadCars().then`
(L6985–6991), pedestrians in `initPlayerVehicles` (L1147); both
execute after top-level. `setAiSeed` alone is therefore
insufficient (init rolls happen at load); `?aised=` must win at
boot. URLSearchParams precedent exists at L2361 (`?inst=`).

```js
// NOT APPLIED — at L270
function mulberry32(seed) { let a = seed >>> 0; return function () {
  a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const _aised = new URLSearchParams(location.search).get('aised');
let aiRnd = mulberry32(_aised !== null && _aised !== '' && Number.isFinite(+_aised)
  ? (+_aised) >>> 0 : (Math.random() * 4294967296) >>> 0);
window.__rsw.setAiSeed = n => { aiRnd = mulberry32((+n) >>> 0); };
```

Edge rules: `?aised=0` is valid (null/empty check, not falsiness);
non-numeric ⇒ random boot seed; shipped sessions (param absent)
still vary per load via the one boot draw, everything after is
sequence-determined. `setAiSeed` mid-session resets the stream
but does **not** re-roll already-initialised agents — usable for
post-boot rolls (Hollow spawns, junction choice L1836, respawns)
between scenarios in one load only if the harness also re-places
agents (H2: cars `{edge,dir,s,speed,cruise}`, peds
`{path,s,dir,speed}`, Hollow `{x,y}` on `enemies[]` L6899,
player L2419).

**Swap list — 17 AI rolls on current HEAD** (`Math.random` → `aiRnd()`),
verified by grep today (21 `Math.random` lines total):

| System | Lines | Rolls |
|---|---|---|
| Traffic | 1704; 1753; 1762; 1763; 1765 (×2: dir, s); 1836; 1859; 1860 | 9 |
| Peds | 1968; 1970; 1978; 2019; 2020; 2021 | 6 |
| Hollow | 6758; 6759 (spawn angle/ring — retry loop §1.4 keeps these) | 2 |

Leave unseeded (cosmetic): L2005 ped walk phase, L6769 Hollow bob
phase, L2572/L2574 texture speckle, L5595 audio noise — plus the
one new boot draw above. Post-patch `grep Math.random web/game.js`
must return exactly those 6 lines (5 old + boot). `three.module.js`,
`entrance.js` untouched.

Churn caveat (SWARM2 §3): one shared stream ⇒ any inserted roll
shifts downstream rolls. §1.4 retries consume rolls only on
rejection; §2 tiebreak consumes none. Regenerate trace hashes
when rolls change; per-subsystem streams only if that bites.

### 3.2 H1 `stepAi` + H3 timers

Real-loop order to mirror: swarm (only in survival, not buildMode,
L6415–6462; day01 from cycle L6454) → traffic (only non-survival,
L6473–6477) → peds (always, L6478). Insert next to the survival
probe assign at **L6899** (all referenced functions are hoisted
declarations; `survival` is assigned L6896–6899):

```js
// NOT APPLIED — sketch at L6899 block
let aiSteps = 0;
window.__rsw.stepAi = (dt, day01 = 0.85) => {
  if (!(dt > 0)) return;
  const t0 = performance.now();
  if (survival && survival.swarm && !buildMode) survival.swarm.update(dt, day01, dt);
  const t1 = performance.now();
  if (!state.survival) updateTraffic(dt);
  const t2 = performance.now();
  updatePedestrians(dt);
  window.__rsw.aiMs = { swarm: t1 - t0, traffic: t2 - t1, peds: performance.now() - t2 };
  window.__rsw.aiSteps = ++aiSteps;
};
```

Deviations from the SWARM2 sketch, deliberate: `day01` is a
parameter (default 0.85 ≥ `SWARM_NIGHT_AT` L106… swarm early-out
L6772) instead of a hardcode, and `stepAi` never advances
`survival.cycle` — traces must not depend on wall-clock cycle
state. `realDt = dt` (spawn interval 4.5 s then counts sim time,
L6783–6784; harness placement uses H2 teleports, not AIS1's
`realDt=4.5` trick).

Obligations/risks:

- **rAF must be frozen by the harness** (AIS1 pattern: override
  `window.requestAnimationFrame` post-load). `stepAi` does not
  stop the live loop (no `frame()` L6903 change in v1); forgetting
  double-steps silently. Guard: harness asserts `aiSteps`
  increments exactly once per call and freezes rAF, as AIS1 did.
- `input.use` untouched: swarm E-kill reads it (L6785–6800);
  harness sets `__rsw.input.use = false` (input exposed L2419).
- Wall-clock leakage: Hollow bob (L6814) and ped gait mixers use
  `performance.now()` — trace hashes must cover agent fields
  only (`edge/dir/s/speed`, ped `path/s/dir`, enemy `x/y`), never
  render transforms.
- Timer noise: sub-ms subsystems read ~0 at `performance.now()`
  resolution; S9 aggregates p95 over 18 000 steps, discarding
  first 600 (JIT warmup). Report raw `aiMs` series.

---

## 4. Proof steps (rerun criteria)

Common: `?aised=20261214`, dt=1/60 fixed via `stepAi`, player
frozen, health 9999, sample every step, rAF frozen, numbers only
(no screenshots). Bench = AIS1 fixture (site
`us72-strip-placeholder`, row cells [0..4,0], centre
cell (2179,−2657), player rel (0,−3)) unless a case builds its own
perimeter. `aiSteps` asserted = step count in every run.

### 4.1 S1d(ii) rerun — spawn-inside (Defect 1)

Fixture change disclosed: AIS1's single fence row is **not** a
closed perimeter (parity/coverage test correctly says outside —
Hollow there is legitimately inside an open yard). Rerun needs a
full rectangle, e.g. 10×6 m (5 cells × 3 cells of fence+gate,
14 pieces, `grantResources` + `tryPlaceAt` scan as AIS1), player
at rectangle centre, gate closed. Sanity: `baseColliders ≥ 14`
(fence/gate pieces), `insideBasePerimeter(player) === true`,
`pushOut(cx,cy,0.45)[2] === true`.

- **(ii-a) spawn path:** step until cap reached (day1 cap 5,
  L6782; natural 4.5 s spacing via `realDt=dt`, or AIS1's
  `update(1/60, 0.85, 4.5)` placement calls). **PASS:** every
  spawn satisfies `!insideBasePerimeter(x,y)` at creation
  (probe sampled on `enemies.length` change), ring distance
  24–38 m or §1.4 fallback exit recorded; health stays 9999
  for 20 s after cap (Hollow pin at the face like S1a).
- **(ii-b) teleport (AIS1 method, full perimeter):** teleport 1
  Hollow to player+1.5 m toward the north wall. **PASS:**
  relocated outside box+0.75 within **1 tick**, health 9999 at
  t5 (AIS1: hit @ t5, 9979 by t125) and at 20 s; enemy pinned
  north face.
- **Negative control:** same, gate open. **PASS:** no ejection
  (`closed=false`), Hollow reaches player, first hit ≤2 s —
  ejection must not seal open gates (mirrors S1c).

### 4.2 S8 rerun — separation (Defect 2)

SWARM2 S8 fixture: open ground (`pushOut` hit=false at all starts
and player), 5 Hollow on 6 m ring around frozen player,
health 9999, run to first contact +5 s (≤900 steps).
**PASS:** min pairwise distance ≥0.60 m on **every** step after
first contact (record global min + argmin tick); end state:
5 Hollow on the d=0.9 stop ring (L6806) with chord spacing
≥0.60. **Regression:** rerun S1a (fence) and S1e (dt=0.05,
day 8) with separation asserts added — pen 0 ∀ ticks, yMinRel
+0.60 face pins, minPair ≥0.60 after pinning (expected line
x≈−1.2…+1.2); S1c gate-open first hit ≤12 s, all-cross time
recorded vs AIS1 t226. Budget: `aiMs.swarm` p95 (post-warmup)
≤0.5 ms at cap 18 in an S9-style cluster run.

### 4.3 S10 rerun — seed reproducibility (Defect 3)

- Two fresh loads `?aised=20261214`: `trafficStats.speeds`
  (L1770–1772) identical elementwise (AIS1: differed);
  ped init placement hash identical; first Hollow spawn
  (tick 1, spawnT=0 L6779–6784) angle/radius identical.
- Same-load: `setAiSeed(20261214)`, re-place S6 car (H2), 600
  `stepAi` steps, hash `[edge,dir,s,speed]` + ped/enemy fields
  rounded 1e-4 every 30 steps → identical across two repetitions;
  `?aised=20261215` load differs in speeds and junction sequence
  within 120 s (6 junction choices, SWARM2 S6).
- No-param load: speeds differ across loads (shipped variance
  preserved) — assert inequality.
- Static: `grep Math.random web/game.js` = exactly the 6 lines
  in §3.1; `typeof __rsw.setAiSeed/stepAi === 'function'`.

---

## 5. Implementation file list (when approved — nothing applied)

- `web/game.js` only:
  - H0 block at L270; 17 `Math.random`→`aiRnd()` swaps (§3.1 table).
  - `stepAi`/`aiMs`/`aiSteps` at L6899 block (§3.2); H2 needs no API.
  - Perimeter: segment collection + coverage box in
    `rebuildBaseColliders` (L4518–4554), `insideBasePerimeter`
    helper + `__rsw` probes (§1.3).
  - `spawn()` retry/fallback (L6757–6770, §1.4); `update()` pass
    restructure: ejection pass 0, seek, separation, pushOut,
    repair, recomputed-d hit (L6802–6825, §1.5/§2.2).
- No changes: `web/base.js`, `web/three.module.js`,
  `data/game/base_pieces.json`, `data/game/base_sites.json`.
- Tests: rerun harness per §4 in the AIS1 temporary-harness
  pattern (repo has no web test runner today); phone/Safari gate
  unchanged (SWARM2: fpsEma ≥28, Δfps ≤2 AI-on/off) — desktop
  numbers are supporting evidence only.

*Skipped: no code applied, no scenario run (spec-only pass).
Unresolved decisions for boss: (1) gate-close ejection pop (§1.5)
vs entry-flag grace; (2) rect-only perimeter coverage vs general
cycle detection (§1.3); (3) separation corner-residual tolerance
in S1e (§2.3). Risk: all proof numbers above are predictions
derived from the cited code, pending the §4 reruns.*

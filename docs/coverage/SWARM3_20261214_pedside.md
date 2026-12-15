# SWARM3 2026-12-14 — Pedestrian side-choice + bend smoothing: implementation spec

Scope: `web/game.js` pedestrian block only. No code edited, no browser run;
diff snippets below are **not applied**. Companion: `SWARM3_20261214_trafcollide.md`
(lane S defined there; this spec details its ped half). HEAD note: brief pinned
`93fc92e` — verified at session start; the boss committed `726782d` mid-session.
Pedestrian code (`:1906-2051`) is byte-identical between the two (line anchors
re-grepped at `726782d`); citations below are at `726782d` unless marked.

My sweep (this lane, over `town.json` roads + union of 2,557 OSM footprints and
2,439 `web/blender_buildings.json` rects = 4,996 polys, 1 m samples, both offset
sides, signed distance, bad = <0.45 m): 419 eligible paths (≥40 m, current
exclusions), **407 clear on both sides, 10 clear on exactly one side, 2 clear on
neither**. Downtown pool (≤500 m of Town Hall approx): 54 paths, 6 one-side-only,
**0 neither**. Bend lateral jumps: 266 vertex-sides >2 m, max 6.05 m.

## Verdict: FEASIBLE, CHEAP, AND SUFFICIENT ALONE FOR 0 — whole-path side choice at boot kills every measured ped incursion except 2 droppable paths; bend smoothing is an independent visual slice on top

Today a ped's side is its birth parity (`i % 2`, `:2009`) for life, on every
road. Measured reality: **no retained ped path needs segment surgery** — for
417/419 paths one side is entirely clean, and every downtown path (54/54) has a
clean side. So slice S1 (score both sides at boot, store `path.side`, drop the
2 neither-side paths, clearance-check placements) reaches the static-sweep = 0
bar by construction on shipped data, with zero per-frame cost. The 2 drops are
Turner Lane (957 m, centreline through a building — a data defect for
`overrides.json`, not a ped problem) and one 66 m service road at ~(4015,−3169).
Bend teleports (≤6.05 m) are orthogonal: fix in S2 by blending the offset
perpendicular across vertices; S2 must re-run the same scorer on the smoothed
curve (shared single source of truth), because the smoothed chord cuts inside
the raw offset corner.

## Glossary (6)

- **Side choice** — per-path (not per-ped) selection of offset side `+1/-1`,
  made once at boot from building clearance; every ped on that path inherits it.
- **Clearance mask** — the boot-time scoring pass itself: sample both offset
  lines of every eligible path, measure signed distance to building polygons,
  keep only path×side combinations that clear.
- **Bad length** — metres of a path's offset line with signed clearance
  <0.45 m (body radius 0.30 + margin 0.15). The primary score; 0 is required.
- **Lateral jump** — at a polyline vertex the offset point teleports by
  `2·PED_OFFSET·sin(θ/2)` (θ = bend angle; ≤6.4 m theoretical, 6.05 measured)
  because position uses the raw per-segment perpendicular (`:1948-1949`).
- **Bend blend** — precomputed per-vertex perpendicular (bisector of adjacent
  segment perps), interpolated in `s` over a window around the vertex so the
  offset direction rotates continuously instead of snapping.
- **Retained pool** — paths surviving masking with a chosen side; must stay
  ≥8 downtown (current fallback `:1931`) — measured 54 downtown, 417 townwide.

## Current ped-path audit (`web/game.js` @726782d)

| What | Where | Behaviour / defect |
|---|---|---|
| Constants | `:1906` | `PED_N=8, PED_SPEED=1.4, PED_TS=1.77, PED_OFFSET=3.2` (fixed 3.2 m both sides, all road widths) |
| Path build | `buildPedPaths :1912-1932` | Roads ≥40 m (`:1925`), excludes `path/footway/track` (`:1916`); `pedPathsDowntown` = minD ≤500 m (`:1930`), fallback to all if <8 (`:1931`); sorted by `minD` (`:1928`). No clearance, no side stored |
| Point-at | `pedPointAt :1934-1942` | Linear scan over `cum[]` per call; returns centre point + raw segment dir only — no perp continuity |
| Transform | `applyPedTransform :1944-1955` | Offset = centre + canonical-seg-perp × `ped.side` × 3.2 (`:1948-1949`); heading smoothed `exp(−dt·6)` (`:1953`) but **position never smoothed** — lateral jump at every bend; `groundHeight+0.02` (`:1954`) |
| Side assignment | `:2009` | `side: i % 2 === 0 ? 1 : -1` per ped, fixed for life, all paths |
| Placement | `placePedestrian :1958-1962`; init `:2010-2022` | First ped: spawn road +35 m (`:2018`); others random downtown at 15–85% (`:2021`). No clearance test anywhere |
| Relocate | `relocatePedestrian :1964-1980` | ≤80 random tries on **any** path, 200–400 m ahead; uses `ped.side` (`:1972`); no clearance test |
| Update | `updatePedestrians :2033-2051` | Ping-pong clamp at ends (`:2040-2041`, sweep confirms 0 endpoint incursions); freezes gait+position within 2.5 m of player (`:2038`) — can freeze mid-incursion |
| Boot order | `:1148` (call), `:7032` merge, `:7057` `initPlayerVehicles()` | `mergeBlenderCollision` installs the authoritative `town.buildings/buildingBB` **before** ped init (which awaits GLB loads). A boot-time mask inside `buildPedPaths` therefore sees the merged set — pin this order, don't move ped init earlier |
| Collider data | `town.buildings/buildingBB` set `:3401` (buildWorld), replaced by merge (def `:2260`) | Polygons + bboxes available at ped-build time; nothing new needed |
| Existing grids | `Grid :2634`, `bGrid` local to buildWorld `:3419`, `clearOfBuildings :2663` | `bGrid` is **not reachable** from `buildPedPaths` (function-local) and inserts bboxes by centre only — long polygons can be missed by a radius query. `clearOfBuildings` measures bbox distance (≤ true polygon distance): safe for prop guards, wrong for side scoring (over-rejects near L-shaped footprints). Build a dedicated clearance grid (below) |
| Distance primitives | `pointInPoly :3808`, `pushOut :3819` (inner loop `:3828-3836`) | Reuse the pattern as a signed-distance fn; do not call `pushOut` (linear scan, and it displaces) |
| Sidewalk drawing | `offsetRibbon :3487-3488` | Sidewalk ribbons exist **both sides** at `width/2+1.0` only when width ≥9 and downtown. On US-72 (17 m, `roadWidth :2752`) the ribbon is at 9.5 m — peds at 3.2 m walk on asphalt regardless of side. Side choice cannot fix offset magnitude; flagged, out of scope (S3 note) |

## Algorithm spec

### S1 — clearance scoring + per-path side + placement rejection (boot only)

**Where:** inside `buildPedPaths` (`:1912`), after the eligible-path list is
built, before downtown filtering. Runs once, after merge (see boot order above).

**Distance primitive (new, ~15 lines):** `signedDistToBuildings(x, y)` →
minimum over nearby polygons of (min edge distance, negated if
`pointInPoly`). `pushOut`'s inner loop (`:3828-3836`) is the template.

**Index (new, in `buildPedPaths`):** uniform grid over the merged set,
cell 8 m; insert each polygon index into **every cell its bbox expanded by
0.45 m overlaps** (not centre-only — the `bGrid` caveat above). Query returns
≤ a handful of candidates per sample. Discard after scoring; keep it for
placement rejection during the session (8 peds, rare queries — negligible).

**Scoring (per path, per side s ∈ {+1,−1}):** sample the offset line at 1 m
steps (reuse `pedPointAt(path, s)` + the `:1948-1949` offset with candidate
side — after S2, `pedPointAt` returns the smoothed offset directly, see below).
Record: `badLen` (metres <0.45 m), `minD`, `meanD` (capped at 6 m).
Lexicographic choice, deterministic (no RNG — same boot, same town, same sides):

1. `badLen` ascending — hard gate: chosen side must have `badLen == 0`
2. `minD` descending
3. `meanD` descending
4. tie → `+1`

**Retention:** if both sides `badLen > 0` → drop the path (log name/length/
badLens to console + `window.__rsw.pedDropped`). Measured: drops Turner Lane
and 1 service road; downtown pool stays 54. **Asserts:** downtown retained
≥8 (existing fallback `:1931` stays as belt-and-braces), warn if <16; total
retained printed in the existing `[rsw] pedestrians` log line (`:2027-2030`).

**Per-segment masking — deliberately NOT in S1.** Measured data needs none
(417/419 whole-path resolvable). If future data breaks that, the upgrade is
run-splitting (contiguous clear runs ≥40 m become sub-paths), not per-frame
clamping. Note Turner Lane under run-splitting would retain runs either side
of the building — correct ped behaviour, but S1's drop is simpler and the pool
doesn't need it.

**Wiring changes (small):**
- Path records gain `side`, `badLen`, `minD`.
- `applyPedTransform :1948-1949` and `relocatePedestrian :1972` use
  `ped.path.side` instead of `ped.side`; delete the `:2009` parity field.
  Ping-pong semantics unchanged: offset uses canonical perp, `dir` flips only
  travel direction (`:1950`, `:2040-2041`) — endpoint stability preserved by
  construction, and 0 endpoint incursions were already measured.
- **Placement rejection:** init (`:2018`, `:2021-2022`) and relocate
  (`:1971-1979`) accept a sampled point only if `signedDist ≥ 0.45`; ≤20
  re-rolls, then fall back to current behaviour (best-effort `[rsw]` log).
  Since retained path×side lines are pre-cleared, this fires only for S2 bend
  deviation or future data drift.

**Cost:** eligible (≥40 m) paths total ≈200,688 m of road centreline;
sampled at 1 m × 2 sides ≈ 400k samples (matches the
trafcollide sweep's 398,488). Each sample: 1 grid query + ~1–4 polygon
distances (~6 edges avg) ≈ low-millions of ops → est. 20–80 ms desktop,
100–300 ms phone, once during load (ped init already waits on GLB loads).
**Zero per-frame cost.** (2 m builder sampling halves it; proof sweep below
uses 0.5 m independently, so builder aliasing can't hide a violation.)

### S2 — bend smoothing (per-vertex perp blend)

**Precompute per path in `buildPedPaths`** (before scoring, so the scorer
samples the final curve): for each interior vertex v, bend angle θ_v and
blended perp `vertPerp[v] = normalize(perp(seg v−1) + perp(seg v))` (unsigned;
side applied at use). Blend half-window `W_v = clamp(PED_OFFSET·tan(θ_v/2), 1.5, 6)` m.

**Runtime:** `pedPointAt` additionally returns the perp at `s`: segment perp,
lerped toward `vertPerp[v]` by smoothstep across `s ∈ [s_v−W_v, s_v+W_v]`
(renormalized). `applyPedTransform` offsets along that perp × side × 3.2.
Position becomes continuous; worst-case per-frame lateral step at 1.4 m/s,
60 fps ≈ ds·(Δperp/ds)·3.2 ≈ 0.02 m (vs 6.05 m teleport today).
**Heading:** derive from the offset-curve tangent (finite difference of the
smoothed offset at `s±0.3 m`) instead of raw segment dir (`:1950-1951`), so
the body doesn't moonwalk sideways through the blend; keep the existing
`exp(−dt·6)` smoothing on top. Endpoints: no blend beyond first/last vertex —
ping-pong flips at `s=0/total` remain position-continuous as today.

**Interaction with S1 (the reason for ordering):** the smoothed chord cuts
inside the raw offset corner by up to `3.2·(1−cos(θ/2))` (≤0.11 m at θ=30°,
the common case; ~2 m only at >130° hairpins). On the **inside** of a bend
that moves the ped toward inner-side buildings. Therefore the scorer must
sample the smoothed curve — implemented by scoring through the same
`pedPointAt` used at runtime (single source of truth). If smoothing makes a
path's chosen side bad, the scorer flips or drops it automatically. S1 alone
(raw offsets) and S1+S2 (smoothed) must each pass the sweep below.

**Cost:** precompute O(vertices); per frame 8 peds × 1 blend (few flops +
1 normalize). Negligible.

### Data needed

Nothing new: `town.buildings` + `town.buildingBB` (post-merge runtime set),
`town.roads` pts/highway (already read `:1915-1926`), constants above.
Optional debug exposure: `window.__rsw.pedPaths = pedPathsAll` with
side/badLen/minD per path (the proof harness can read retained sides directly).

### Snippets (NOT APPLIED — illustrative shape only)

```js
// in buildPedPaths, after eligibility filter, before downtown split:
const clearGrid = buildClearanceGrid(town.buildings, town.buildingBB, 0.45);
for (const p of all) {
  p.vertPerp = prepBendBlend(p);                 // S2; identity perp if S1-only
  const sc = {};
  for (const s of [1, -1]) sc[s] = scoreSide(p, s, clearGrid); // badLen/minD/meanD via pedPointAt+offset
  p.side = pickSide(sc);                          // lexicographic, deterministic
  if (sc[p.side].badLen > 0) { drop(p); continue; }
  p.badLen = 0; p.minD = sc[p.side].minD;
}
```

## Worked worst clusters (measured, union set, 1 m samples unless noted)

| Cluster | Offending side today | Measured | S1 choice | Result |
|---|---|---|---|---|
| **US-72 strip**, service rd #414 (93 m) at (2078,−2676) | `+1` (even-index ped) | 39/106 local samples bad (36.8%), min −0.95 m (inside) | **−1**: 0 bad, minD 3.02 | Clean; opening-view walk-through fixed |
| US-72 strip, service rd #413 (97 m) at (2142,−2704) | `−1` (odd-index ped) | 8 bad, min −0.38 m | **+1**: 0 bad, minD 5.97 | Clean — note opposite choice to #414 on adjacent parallel roads ⇒ per-path scoring, not per-area heuristics |
| US-72 strip, service rd #410 (128 m) | either | both clean; minD 5.18 (+1) vs 1.73 (−1) | +1 by minD tie-break | Clean |
| **Cedar Street** #175 (344 m) at (2606,−2230), seg 67 | `−1` | 5 bad samples whole path, min −0.49 m at (2608,−2230) | **+1**: 0 bad, minD 5.55 | Clean; shoulders/head no longer clip the wall for ~5 m each pass |
| **Rolling Brook Drive** #285/#286 (64/63 m, same road split in data) at (2241–2244,−2895) | `+1` | 8 bad each, min −0.66 / −1.13 m | **−1** both: 0 bad, minD 5.72 / 5.20 | Clean; both halves agree, as a per-path scorer naturally produces |
| Turner Lane (957 m) | both | 29 bad samples/side, ≥24 m inside a footprint stretch | **dropped** (neither-side) | Pool −1; durable fix is `data/world/overrides.json` (traffic still drives it — cross-lane, not this spec) |
| Bend: Joyce Court (232,−2121); Lamoray Dr (1833,−1993) | both sides equally | θ=139°/138°, jump 5.99/5.98 m = `2·3.2·sin(θ/2)` | n/a (side-independent) | S2 blend: W = clamp(3.2·tan(69.5°),1.5,6) = 6 m; perp rotates over 12 m of walking (~8.6 s at 1.4 m/s) |

Townwide context: 10 one-side-only paths, 6 of them downtown (#175 Cedar,
#285/#286 Rolling Brook, #398, #413, #414 above) — i.e. **every** downtown
incursion cluster is a parity coin-flip today, and every one is resolvable by
choice, not surgery.

## Top risks

1. **Scorer/builder shared blind spot.** If the boot scorer and the proof
   sweep share sampling (1 m, same offset math), a thin incursion between
   samples passes both. Mitigation: proof sweep at 0.5 m with exact
   segment-segment checks on near-miss segments; builder at 1 m is fine
   because the proof — not the builder — is the bar.
2. **S2 smoothing creates new inside-of-bend incursions** if scoring still
   samples raw segment offsets. Mitigation: scorer samples through runtime
   `pedPointAt` (single source of truth); S2 lands only with a fresh sweep = 0
   on the smoothed curve. Hairpins >130° are the exposure (chord cut ~2 m);
   they're mostly service roads — scorer will flip/drop as needed.
3. **Clearance grid false negatives** if polygons are inserted centre-only
   (the existing `bGrid` pattern, `:3419-3438`): a large footprint whose
   centre is >8 m from the sample but whose edge is at the sample would be
   missed. Mitigation: insert expanded bbox into every overlapped cell;
   probe with the Turner Lane building in the proof.
4. **Boot-order regression.** If ped init ever moves before
   `mergeBlenderCollision` (`:7032`), the mask scores the OSM-only set while
   rendering/collision use the merged set — silent drift. Mitigation: score
   inside `buildPedPaths` as called today; log retained/dropped counts so a
   changed order shows up as changed numbers.
5. **Side flip changes verge context.** A flipped ped may walk grass where
   no sidewalk ribbon is drawn (narrow roads draw none either side; downtown
   wide roads draw both — visual only) and `groundHeight` sampling moves to
   the other verge (`:1954`). No gameplay effect; note for visual QA.
6. **US-72 asphalt-walking persists.** At 3.2 m offset peds walk the roadway
   on 17 m US-72 (ribbon at 9.5 m). Out of scope here; the fix (per-path
   offset = `width/2+1.0` where a ribbon exists) changes scoring offsets and
   deserves its own slice + sweep. Don't fold it into S1/S2.

## Slice order

1. **S1 — side choice + drop-neither + placement rejection.** Boot-time only;
   ~80 lines incl. grid + signed-distance fn. Gate: static sweep = 0 (below),
   retained counts printed (downtown 54, townwide 417 expected on shipped data).
2. **S2 — bend blend + tangent heading.** ~40 lines (prep per path, blend in
   `pedPointAt`, heading from offset tangent). Gate: sweep = 0 on smoothed
   curve **and** bend metric below. Independent of S1's proof.
3. **S3 (optional, separate) — per-path offset from road width/sidewalk
   ribbon.** Re-scores with path-specific offset; own sweep. Not required for 0.

Explicitly not recommended: per-frame `pushOut` for peds (trafcollide lane M
rationale — parametric positions overwrite pushes; jitter on overlaps).

## Proof bar (static sweep = 0 target)

1. **Static sweep (binding):** independent script (not the boot scorer) over
   shipped data — sample every **retained** path at its stored side, 0.5 m
   steps, signed distance to the union polygon set (2,557 OSM + 2,439 rects,
   the stricter superset of the runtime merged set): **0 samples <0.45 m**.
   Print retained counts (pedPathsDowntown ≥8 required, 54 expected; townwide
   417 expected) and the dropped list (Turner Lane + service @4015,−3169
   expected) so masking can't silently empty the world. Repeat after S2
   against the smoothed offset curve.
2. **Bend metric (S2):** sample offset curve at 0.1 m `s`-steps townwide on
   retained paths: max lateral step per 0.1 m ≤0.15 m, and count of
   vertex jumps >1 m = **0** (today: 266 vertex-sides >2 m, max 6.05 m).
3. **Runtime probe (supporting):** `window.__rsw` incursion counter —
   ped rendered positions vs `pushOut(x,y,0.35)` hit flag, asserted 0 over a
   10-min downtown soak + scripted passes by Cedar St, the US-72 strip and
   Rolling Brook. Phone spot-check of the US-72 strip opening view is the
   acceptance view (desktop counters are supporting evidence only).
4. **No-regression:** 8 peds active, relocate success within existing 80-try
   budget, ping-pong freeze (`:2038`) unchanged, ped density downtown
   unchanged (pool 54 → 54).

---
Skipped: no browser/device run (lane); runtime merged-set count (~3,665) taken
from trafcollide §1, not re-measured — my sweep used the 4,996-poly union
(stricter); downtown anchor approximated at Town Hall (2317.7,−2553.1) vs
runtime `town.spawn`; extraColliders/fences not in the ped clearance set
(peds pass through entrance set pieces today — same class as Hollow's
`pushOutExtra` gap, trafcollide §Hollow, not this slice).
Risk the user must know: S1's "= 0" holds for shipped data by measurement
(417/419 paths); it is a boot-time mask, so future data regressions are
caught by the proof sweep re-run, not automatically at runtime — re-run the
sweep on every data rebuild.

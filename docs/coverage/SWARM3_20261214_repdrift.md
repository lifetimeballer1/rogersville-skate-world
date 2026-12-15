# SWARM3 — `_sidewalk_pull` replica-drift fix spec (2026-12-14)

Scope: junction `rogersville-world` only. Game HEAD `33ca7a0` verified
(`git log --oneline -1` → `33ca7a0 boss batch2: …`). **Read-only design:**
`verify_rebuild.py` was **not run** (brief); no code edited — diff snippets
below are proposals, NOT APPLIED. One headless numeric probe was run this
lane (throwaway script outside the repo, replicating builder logic from
`data/rogersville_osm.json` inputs — §Probe); it is not a verify run and
does not restamp any bar. Line refs are HEAD `33ca7a0`; re-grep by symbol
before landing.

## Verdict

**The drift is real, live, and two-sided. Fix both replicas in one landing.**

1. **Builder** (`blender_scene.py:2169-2172`): every call site passes
   `bid+osm`, so `_sidewalk_pull` returns the neighbour-capped offset from
   `_pulled_offsets` (`:2247-2294`, audit R1). The raw return (`:2173`) is
   unreachable for the five frontage ids.
2. **Verify replica** (`tools/verify_rebuild.py:163-194`) and **extractor
   replica** (`tools/extract_blender_buildings.py:348-379`) implement the
   raw pull only — neither has the R1 branch, `_pulled_offsets`, or any of
   its helpers. Drift event isolated: replicas landed in `9eaac89` /
   `e8d2552`; cap commit `54c6cd2` ("183: 11.2->6.895m … others unchanged",
   `git show --stat`: `blender_scene.py` + brief doc only) touched builder
   only and updated neither replica.
3. **Consequence is not symmetric.** Verify's raw prediction for 183 is
   4.305 m past the capped mass — absorbed today by the tolerance stack
   (verify14 §; 15 m search `:238`, `pred_in`, front ±1.0 m, ratio ≥0.25
   `:259`) **and** by the extractor seeding/clipping the shipped rect to
   the raw pulled box (`extract:416-426,509-510,560-561`), so the rect's
   measured front is the raw-box front, not the mass front. That rect-side
   half was *inferred* by verify14, not observed; this lane confirms the
   mechanism in code (seed + clip to raw box) but still does not claim a
   measured `d_rect` — proof P1 (§Proof) observes it on the boss box.
4. **Fix shape:** mirror `_pulled_offsets` exactly in both replicas from
   builder-identical inputs (osm-direct, §Fix S1), gate frontage front
   against a per-id *expected front* (`face_d − capped_off`; 183 → 10.855 m,
   others 6.55 m), re-extract rects, add a golden/parity test. No builder
   change in S1. Shared constants move to `geo.py` as a staged follow-on
   (S3, boss slot); full shared-module extraction (verify14 M1) stays S4.
5. **Bar arithmetic:** repdrift adds/removes **no row** — bar stays
   `14 checks: 14 PASS, 0 FAIL, 0 WARN` until check (f) lands, then restamps
   to 15 at the (f) commit (runbars R5). If (f) lands first, repdrift must
   re-run `build_manifest.py --write` after re-extraction (rects sha
   changes) — §Manifest integration.

Probe headline (observed this lane, §Probe): 183 raw 11.199 → capped
**6.895**, `s_cap=0.6156`, binding neighbour **642669182 at its finalised
position**, drift 4.305 m; other four `s_cap=1.0` — reproduces commit
`54c6cd2` to 3 decimals, validating the replication path S1 copies.

## Glossary (6)

- **Replica drift** — verify/extractor copies of builder math diverge from
  the builder after a builder-only change; here the missing R1 cap.
- **R1 cap** — `_pulled_offsets` (`blender_scene.py:2247-2294`): each pulled
  mass keeps the largest pull fraction clearing every drawn neighbour by
  ≥0.3 m; deepest pull finalised first.
- **`s_cap`** — capped fraction of the raw offset (`1.0` = uncapped;
  183 = 0.6156). Replica must reproduce the builder's coarse-scan +
  24× bisection (`:2277-2290`), not an analytic solve.
- **Drawn boxes** — neighbour superset for the cap: every
  `TERRAIN_RECT`-centred OSM building not pano-skipped
  (`_drawn_boxes :2228-2244`); 2,401 of 6,949 osm records (probe).
- **Expected front** — per-id rect-front expectation after capping:
  `face_d − capped_off` (6.55 m uncapped; 10.855 m for 183). Replaces the
  flat 6.55 m target in the front gate.
- **Bar / restamp** — exact summary string (`14 checks: …`, later 15);
  runbars R5 (`SWARM3_20261214_runbars.md:76`) is the single restamp site.

## Replica-vs-builder diff audit (HEAD `33ca7a0`)

| Piece | Builder | Verify replica | Extractor replica | Verdict |
|---|---|---|---|---|
| `_footprint_box_params` | `:2097-2121` | `:140-160` | `:325-345` | Identical (line-for-line; re-read this lane) |
| Raw pull core (`_near`, face branch, `off=max(0,fd−6.55)`) | `:2142-2168` | `:166-194` | `:351-379` | Identical |
| Pull target constant | literal `6.55` `:2168` | `PULL_TARGET_M` `:33` | `PULL_TARGET_M` `:44` | Agree by copy ×3 |
| **R1 branch** `bid+osm → _pulled_offsets` | `:2169-2172`; docstring `:2138-2139` "all builder call sites" | **absent** (no `bid/osm` params; call `:231`) | **absent** (call `:417`) | **DRIFT — the bug** |
| Builder call sites (all capped) | Tier1 `:3097`, Tier2 `:3595`, storefront overlay `:10332`; dressing clamp recomputes offsets `:2330` | — | — | Raw path unreachable in builder for frontage ids |
| `_pulled_offsets` chain: `_PULL_CLEARANCE_M` `:2184`, `_obb_corners :2187-2191`, `_pt_seg_dist :2194-2198`, `_obb_clearance :2201-2225`, `_drawn_boxes :2228-2244`, `_pulled_offsets :2247-2294` | present | **all absent** | **all absent** | **DRIFT** |
| Cap semantics to mirror exactly | deepest-first priority `:2257`; unfinalised pulled neighbours excluded `:2264`; centre-distance prefilter `:2267`; `clears(0)=False → s_cap=0` `:2275-2276`; coarse 0.05 scan + 24× bisect `:2278-2290`; clearance test `>= 0.3 − 1e-9` `:2272` | — | — | Copy, don't re-derive |
| Input universe (boxes) | `data/rogersville_osm.json` `osm["buildings"]` lat/lon (`:684,691,2235`) | `data/world/buildings.json` UTM geom → `geo.utm_to_scene` (`:198,224`) | same as verify (`:411`) | **Universe mismatch**: 6,949 osm recs vs 2,557 world recs |
| Input universe (Co91) | osm way `7783603` coords, **13 pts** (`:3081-3085`) | `roads.json` records concatenated, **66 pts** (`:201-204`) | `_co91_scene_points` roads.json (`:382-391`) | Densified ≠ identical vertices; `_near` deltas sub-gate but break bit-exactness |
| Frame equivalence | `latlon_to_meters(lat,lon,lat0,lon0)`, osm origin `(34.848307,-87.319506)` | `utm_to_scene` via `PROJECT_ORIGIN` (`geo.py:119-120,150-153`) | same | Origins **identical** (`data/rogersville_osm.json` origin == `geo.py:119-120`, probed) → frames coincide; UTM round-trip (Newton, `geo.py:97-110`) is the only residue |
| Neighbour filter | `TERRAIN_RECT` centre (`:256`, `:2239`) + `_pano_in_footprint` pad 12 (`:173-186`, points `:164-166`) | `CHUNK_UNION` (`:35`) equals `TERRAIN_RECT` numerically; **no pano guard** | neither | Pano-skipped boxes (R23 storage/garage) would wrongly constrain a buildings.json-universe replica (R3 rationale, `:2181-2183`) |
| Pulled-box consumers | mass+overlay placed at capped centre (`:3098`, `:3595`, `:10332`) | predicted centre for rect matching (`:230-239`) | seed/clip box for union hull (`:416-426` → seed `:509-510`, clip `:560-561`) | **Extractor rect itself is raw-biased** — fixing verify alone reds 183 correctly |

Constants triplication inventory (all agree today, none by import):
frontage ids `blender:2131` (ints) = `verify:31` = `extract:41` (strs);
`6.55` ×3 (above); `TERRAIN_RECT :256` = `CHUNK_UNION verify:35`.
Builder-only constants replicas must newly copy: `_PULL_CLEARANCE_M=0.3`
`:2184`, `_PANO_KEEPOUT` 7 pts `:164-166`, pano pad `12.0` `:173`.
`blender_scene` cannot be imported headless ( `import bpy` `:18` ) — that
is why replicas exist; `geo.py` already imports cleanly in verify (`:29`)
and extractor (`:32`), which is what makes S3 (constants→`geo.py`) cheap.

### Probe (this lane; builder-logic replication from osm inputs, NOT verify)

Replication of `:2228-2294` + raw pull over `data/rogersville_osm.json`
(3,026,832 B; 6,949 buildings; drawn boxes 2,401; Co91 13 pts), run
headless from a throwaway script outside the repo:

| id | box (cx, cy, sx×sy, ang°) | raw_off | capped_off | s_cap | binding neighbour | face_d | expected front | drift |
|---|---|---|---|---|---|---|---|---|
| 642668949 | (2305.3, −3016.5, 39.6×9.8, 85.5) | 11.743 | 11.743 | 1.0000 | — | 18.293 | 6.550 | 0.000 |
| 642669181 | (2250.2, −3093.2, 25.6×19.0, −0.9) | 7.487 | 7.487 | 1.0000 | — | 14.037 | 6.550 | 0.000 |
| 642669182 | (2220.3, −3049.8, 38.5×4.4, 89.5) | 49.776 | 49.776 | 1.0000 | — | 56.326 | 6.550 | 0.000 |
| **642669183** | (2245.2, −3061.2, 30.4×9.2, −4.2) | **11.199** | **6.895** | **0.6156** | **642669182 (finalised)** | 17.749 | **10.855** | **4.305** |
| 642669189 | (2324.7, −3063.8, 31.8×18.1, 179.2) | 24.137 | 24.137 | 1.0000 | — | 30.687 | 6.550 | 0.000 |

Matches `54c6cd2` ("183: 11.2->6.895m … others unchanged") and the
priority story (`:2179-2180` "182 keeps its full 49.8 m, 183 caps at first
contact 7.28 m minus clearance ~= 7.0 m" — comment rounding; 6.895 is
authoritative). Do not confuse with the `:2127` gap list (12.0/11.5/7.8/
24.4/50.1 m past the 6.25 m sidewalk edge — a different measure).

## Fix spec (proposed; NOT APPLIED)

### S1 — Mirror the R1 cap in both replicas (no builder touch; land atomically)

**Inputs first (exactness precondition).** Both replicas compute drawn
boxes + Co91 from `data/rogersville_osm.json` via
`geo.latlon_to_meters(c, osm_origin)` — byte-identical inputs to the
builder (`_drawn_boxes :2235`, Co91 `:3084`). New flag `--osm` (default
`ROOT/data/rogersville_osm.json`, `verify:323-334` pattern; extractor gets
the same flag). Fail-closed: osm missing/unreadable → one FAIL row
`frontage.osm` replacing the five frontage rows (degenerate total = STOP,
same contract as `frontage.co91 :205-207`; documented in Proof P4).
`--buildings/--roads` flags stay (runbook passes 12 explicit flags) but
frontage geometry no longer reads them; if the boss prefers no new input
dependency, the fallback is buildings.json-universe boxes **plus** a proof
that capped offsets are equal under both universes for all five ids —
empirically exact today (binding neighbour is a frontage id) but fragile
to future data edits; osm-direct is exact by construction. Recommend
osm-direct.

**Verify (`tools/verify_rebuild.py`).** Copy the R1 chain adapted only in
input source: `_obb_corners`, `_pt_seg_dist`, `_obb_clearance`,
`_drawn_boxes(osm)` → `{int(b["id"]): box}` with `TERRAIN_RECT` +
pano-guard filters, `_pulled_offsets(osm, co91_pts)` returning
`{bid: (dx, dy, off, s_cap)}`. Keep the existing raw replica as the inner
`raw[]` computation (builder does the same, `:2255`). Precompute the capped
map **once** in `check_frontage` (builder recomputes per call site
`:2170` — wasteful there, pointless here). New copied constants with a
tripwire comment naming builder lines: `_PULL_CLEARANCE_M = 0.3`,
`_PANO_KEEPOUT` (7 pts), `TERRAIN_RECT` + runtime
`assert TERRAIN_RECT == CHUNK_UNION` (they must never silently part).

Gate changes inside the existing five rows (`:259`) — no count change:

```python
# NOT APPLIED — proposal. expected front per id from the capped face:
exp_front = face_d - capped_off          # 183: 10.855; uncapped: 6.55
ok = abs(d_rect - exp_front) <= 1.0 and pred_in and ratio >= 0.25
# row detail gains: raw_off, capped_off, s_cap, exp_front, dc (centroid dist)
```

`face_d`/`exp_front`: compute exactly as builder does — shifted face point
through the same `_near` (`:2167`), not `fd − off` algebra (equal on a
straight normal, exactness is the point). `pred` = capped centre.
Candidate search stays 15.0 m nearest-centroid (`:238`) as a *matching*
heuristic; `dc` becomes printed, asserted bound restamped from measurement
(P2 rule below) — today `dc` is not even printed, which is why the 4.305 m
drift is invisible in row output.

**Extractor (`tools/extract_blender_buildings.py`).**
`frontage_footprints()` computes the capped pulled box (`:416-426`):
`pcx,pcy` from `_pulled_offsets` instead of raw `_sidewalk_pull`. Everything
downstream (zone seed `:509-510`, polygon clip `:560-561`, cluster logic)
is unchanged — it already parameterises on `pulled_box`. Zone bbox
(unpulled ring ±65 m, `:413`) still covers capped centres (max |offset|
49.8 m for 182 < 65 ✓). Printed `poff` becomes capped off; log readers
be aware. Overlay components in front of the capped face stop seeding —
intended: they inflated the hull front to the raw box (the inferred
absorption mechanism). Risk: a capped mass whose *only* seeded components
were overlay fragments could now seed empty → "no component cluster"
(`:546-548`) — that is a correct, loud failure, not a silent pass.

**Test (new; `tests/` has zero frontage coverage at HEAD — grep-verified).**
`tests/test_frontage_replica.py`, headless:
- Golden vectors from §Probe over the real osm file: 183 raw 11.199±0.01 →
  capped 6.895±0.01, `s_cap=0.6156±0.001`, binding neighbour 182; other
  four `s_cap=1.0±1e-9`. (Mutation drill: expecting 11.199 must FAIL.)
- Synthetic cap case: two boxes on a straight Co91 where the cap binds at
  a hand-computable fraction; assert coarse-scan+bisect result.
- Parity: verify replica vs extractor replica capped offsets equal on real
  inputs (`import extractor` under `pytest.importorskip("numpy")` —
  extractor needs numpy `:28`; verify side needs only `geo`).
- Tripwire assert test: `TERRAIN_RECT == CHUNK_UNION` (see above).

### Tolerance budget re-derivation

| Term | Today | After S1 | Derivation |
|---|---|---|---|
| Search radius | 15.0 m, silent | 15.0 m matching + `dc` printed; asserted bound restamped in P2: `min(15, max(3.0, 2×max_dc))` over the 5 ids, only if that is < 15 | Hull vertex-mean vs box centre has no closed bound (half-diagonal worst case) — measure, then restamp; do not guess 5 m blind |
| Front gate | \|d_rect − 6.55\| ≤ 1.0 (measures raw-seeded union front) | \|d_rect − expected_front\| ≤ 1.0 per id | Residual error budget: extractor rounding 0.1 m (`extract:432`), float32 GLB ~mm at scene magnitudes, clip exact — ±1.0 is ~10× budget, retained deliberately |
| `pred_in` | raw centre in raw rect (drift-absorbed) | capped centre in capped rect | Centre of convex hull of box geometry — robust |
| Area ratio | ≥ 0.25 | unchanged | Anti-strip guard; capped clip keeps hull ≈ box |
| Cap precision | n/a (replica raw) | ~1e-8 × off | 0.05 coarse step + 24 bisections (`blender:2278-2288`) copied verbatim |
| **Absorbed drift** | **4.305 m (183)** across search + front + `pred_in` | **0 m by construction**; residuals ≤0.1 m + measured `dc` | Probe § |

### S2 — Header-only GLB reads (verify14 S3; independent, bundle-safe)

`glb_json` (`verify:46-51`) does whole-file `read_bytes()` to parse a JSON
chunk. Current sizes re-stat'd this lane, byte-identical to verify14:
packed 41,255,320 + plain 268,816,748 + chunked 508,035,360 + merged
688,530,520 + collision 10,685,156 = **1,517,323,104 B ≈ 1.52 GB** read,
~689 MB peak, to parse headers. Replacement (read 12 B header + chunk
header, then `ln` JSON bytes) cuts reads to JSON chunks only; peak → few
MB. Composes with (f)'s streamed trio hash (~53.6 MB streamed, trio spec)
for an end-to-end verify read of ~70 MB class instead of 1.52 GB.
S1's cap cost is negligible beside this: 6,949 osm records (3.03 MB JSON)
+ SAT calls only inside the `:2267` prefilter radius.

```python
# NOT APPLIED — proposal for glb_json (:46-51):
with open(path, "rb") as f:
    head = f.read(20)
    ln = struct.unpack_from("<I", head, 12)[0]
    return json.loads(f.read(ln)), path.stat().st_size
```

Proof = byte-identical stdout vs pre-S2 baseline (P3 output is the oracle).

### S3 — Shared constants via `geo.py` (staged; "(shared constants?)")

**Yes — `geo.py` is the cheap single home**: already imported by verify
(`:29`), extractor (`:32`), and builder (`:21-32`); no bpy. Move
`PULL_TARGET_M` (name already used by both replicas), `_PULL_CLEARANCE_M`
→ `PULL_CLEARANCE_M`, `PULL_TO_SIDEWALK_IDS` (canonical int set; replicas
derive str forms), `TERRAIN_RECT`, `_PANO_KEEPOUT` there; builder replaces
literals with imports (alias only, zero logic move). This is still a
`blender_scene.py` edit → boss slot etiquette + `py_compile` + rebuild
spot-check when the builder is next opened for any reason. Until S3, S1's
copied constants + golden test + tripwire asserts carry the parity.

### S4 — Shared frontage-math module (verify14 M1; boss slot + rebuild)

Extract `_footprint_box_params`, raw pull, `_pulled_offsets` chain into
`src/rogersville_world/frontage_math.py` (pure; `_drawn_boxes` takes a
pre-built `{bid: box}` so builder keeps its osm/latlon adapter). All three
consumers import; replicas deleted. Requires a rebuild to prove identical
pulls (tri delta 0, as `54c6cd2` demonstrated). End state; not on the
critical path.

### Manifest (f) integration — 14 → 15 bar restamp

Check (f) per trio spec (`SWARM3_20261214_trio.md:106-139`) + verify14 S1
(`SWARM3_20261214_verify14.md:225-246`): one row `manifest.trio`
(`--manifest` flag, reuse `build_manifest.py --check`, no duplicated hash
logic), header `(a)–(e)` gains `(f)`. Repdrift interacts in exactly three
ways:

1. **Count:** repdrift changes no rows. Pre-(f) bar remains
   `14 checks: 14 PASS, 0 FAIL, 0 WARN`; (f) landing restamps to 15 at its
   own commit (runbars R5 site). Never land both count changes silently in
   one commit.
2. **Hash churn:** S1 re-extraction changes `web/blender_buildings.json`
   bytes → if (f) has landed, run `build_manifest.py --write` **after**
   re-extraction and **before** the bar run, same landing sequence;
   manifest diff = rects entry + `generated_from_commit` rotation only
   (trio `:125-128`). `derived_from` inputs unchanged (rects ← plain GLB;
   packed GLB untouched — S1 needs no rebuild) ✓.
3. **Failure interplay:** a flipped rects byte must FAIL both
   `frontage.642669183`-adjacent gates and `manifest.trio` (P4 drill) —
   (f) proves *which* rects shipped; repdrift proves the rects *match the
   capped masses*. Neither substitutes for the other.

## Top risks

1. **Plain-GLB generation unknown (sequencing risk, highest).** S1 assumes
   the boss-box plain GLB contains post-cap masses (first rebuild after
   `54c6cd2`). GLBs are gitignored; generation is not provable from the
   repo this lane. If pre-cap, re-extraction clips pre-cap geometry to the
   capped box and can false-pass or false-fail. **P0 gate:** boss confirms
   generation from the rebuild log before re-extracting; if pre-cap, S1's
   code+tests land but re-extraction/bar wait for the next rebuild.
2. **Landing atomicity.** Extractor fix + verify fix + test + re-extract
   (+ manifest `--write` if (f) landed) must land as one sequence.
   Partial landing reds 183 frontage — correct tripwire behaviour, but the
   bar must not be restamped mid-sequence or the red reads as failure of
   the fix rather than of the stale rects.
3. **`dc` restamp may land weak.** If measured hull-centroid distances are
   large (asymmetric hulls), the asserted bound stays 15 m print-only
   (P2 rule). Accepted residual: front + `pred_in` + ratio still gate
   correctness; `dc` is a matching diagnostic.
4. **Constant-copy rot persists until S3/S4.** Golden test pins today's
   five ids; a future clearance/priority change without a test update
   drifts again silently (the `54c6cd2` failure mode). Mitigations in S1:
   tripwire comment citing builder lines + `TERRAIN_RECT==CHUNK_UNION`
   assert + golden test. S3 removes the copy class entirely.
5. **Osm-direct input dependency.** Verify/extractor gain a hard read of
   `data/rogersville_osm.json` (3.03 MB, committed builder input). Fail-
   closed by design (`frontage.osm` FAIL row); boss-box runs always have
   it. If a future pipeline makes osm gitignored/generated, S1 needs a
   `--osm` path restamp in runbook — flagged, not expected.
6. **Overlay seeding regression (extractor).** Capped seed may exclude
   overlay-only components that previously formed 183's hull front; worst
   case is the loud `no component cluster` path (`extract:546-548`), then
   boss adjudicates from extractor logs. No silent wrong rect.

## Slice order

| Slice | Content | Builder touch | Rebuild? | Bar |
|---|---|---|---|---|
| **S1** | Cap mirror in verify + extractor (osm-direct), expected-front gate, golden/parity test; re-extract rects | none | no (existing plain GLB; P0-gated) | stays 14 (or 15 if (f) already landed) |
| **S2** | Header-only GLB reads (`verify:46-51`) | none | no | unchanged; stdout-identical proof |
| **S3** | Constants → `geo.py`, builder imports | literals→imports only | spot-check next build | unchanged |
| **S4** | Shared `frontage_math.py`; delete replicas (verify14 M1) | move functions | **yes** (tri-delta-0 proof) | unchanged |
| (f) | `manifest.trio` row (trio/verify14 S1, parallel track) | none | no | **14 → 15 restamp at its commit** |

## Proof bar (boss runs serially; nothing here was run except §Probe)

**P0 — Preconditions.** (a) `python -m pytest tests/test_frontage_replica.py -q`
green (golden 183: capped 6.895±0.01; others `s_cap=1.0`). (b) Boss confirms
plain-GLB generation ≥ first post-`54c6cd2` rebuild from the rebuild log;
if pre-cap: STOP, land code+test only, re-extract after next rebuild.

**P1 — 183 tripwire drill, then cure.** With S1 code landed but **old**
rects: `frontage.642669183` FAILs on front gate only (d_rect ≈6.55 vs
expected 10.855, Δ≈4.3 > 1.0), other four PASS — proves the gate now sees
the drift it absorbed before. Then re-run extractor (fixed seed/clip) →
new rects → verify: all five frontage PASS; 183 row reads (proposal
format) `raw_off=11.2 capped_off=6.9 s_cap=0.62 … rect front 10.9m
(expected 10.9m, offset +0.0m) pred_in=True ratio≥0.25 dc=<measured>`.
Record `dc` for all five.

**P2 — `dc` restamp decision.** Asserted bound =
`min(15, max(3.0, 2×max_dc_measured))` applied in the same landing if <15;
else print-only with a note in the row detail. No bound is asserted from
theory alone.

**P3 — Full bar (the restamp run).** Explicit paths, all flags
(12 existing + `--osm`; + `--manifest` once (f) exists), on the shipped
tree after re-extraction (+ `build_manifest.py --write` if (f) landed):

- pre-(f): **exactly** `14 checks: 14 PASS, 0 FAIL, 0 WARN`, exit 0
- post-(f): **exactly** `15 checks: 15 PASS, 0 FAIL, 0 WARN`, exit 0

Record stdout verbatim — it is the regression oracle for S2 and future
replica edits. Any other total = STOP (early-return fired; see P4).

**P4 — Degenerate/drill cases (scratch copies).** (a) Rename Co91 in a
roads copy → total 10, exit 1 (unchanged contract). (b) Remove osm file →
`frontage.osm` FAIL replaces 5 frontage rows → total 10 pre-(f), exit 1
(new path, documented). (c) Flip one byte in a *copy* of rects → 183
frontage FAIL; with (f) landed also `manifest.trio` FAIL naming
`web/blender_buildings.json`. (d) Golden-test mutation (expect 11.199) →
test FAILs. (e) `--write` twice → byte-identical manifest (trio proof 0).

**P5 — S2 equivalence (if bundled).** Post-change stdout diff vs P3
output: empty. Note peak memory/time (expect ≪689 MB, reads ~70 MB class
with (f) streaming).

**P6 — Static re-grep at land commit.** Every `file:line` above re-greps
at the landing HEAD (`blender_scene` anchors `:2131,2168-2172,2184,
2228-2294,3097,3595,10332`); zero drift tolerated without re-anchoring.

## Limits of this audit

Read-only lane: `verify_rebuild.py` not executed; shipped-rect `d_rect`/
`dc` behaviour after the extractor fix is specified as proof P1, not
claimed observed. §Probe replicates builder logic from builder inputs and
validates against commit `54c6cd2`'s published numbers — strong evidence
the S1 copy is faithful, but it is not an import-level parity proof (S4
closes that class). Plain-GLB generation (Risk 1) and boss-box rects were
not inspected for generation identity. (f)/manifest internals are
summarised from trio+verify14 specs, not re-audited here.

# SWARM3 2026-12-14 — `mergeBlenderCollision` GHOST-DROP AUDIT

Scope: junction `rogersville-world` only. HEAD `52dbde2` (probe commit,
verified `git rev-parse --short HEAD`). Cloud/light: read/grep only, no
code/browser edits. Counts below are an **offline Python replica of the
two folds run this pass** over shipped `town.json` (2557 buildings) +
`web/blender_buildings.json` (2439 rects) — not a runtime claim. Line
numbers are HEAD `52dbde2` (prior lanes' `:3434/:3384/:2320` shifted:
bGrid fold is now `:3441-3443`, wholesale sites `:2325-2326`/`:3408`).
Parents: `SWARM3_20261214_rectcounts.md` (two-fold trap, ≤7),
`SWARM3_20261214_rebuildtrig.md` §4-R2 (tail orphaning),
`SWARM3_20261214_spatialindex.md:56-75`, `docs/PULL_OVERLAP_AUDIT.md`.

## Verdict

**The 6 effective extra ghost drops are intentional and safe at HEAD
data — no walk-through pulled building: frontage OSM rings are dropped
but their pulled Blender rects are appended unconditionally, and the
2 parcels have no GLB mass. The fragility is all in regeneration
drift, not in today's set.** `bGrid` (`:3441`) and the collision fold
(`:2315`) differ by exactly those 6 polygons — 4 frontage rings that
pass the overlap keep + 2 undrawn parcels — because `bGrid` is built
inside `buildWorld` before `mergeBlenderCollision` runs and never
sees the ghost rules. Effect today: placement guards/census treat 6
ghost areas as blocked (conservative, `:3521/:3746/:3807`) while
runtime `pushOut` does not — correct direction, wrong-count probe
(`fcMeta.bGridN=3665` vs 3659 static colliders). The real
walk-through exposure is elsewhere: the 1331 unrecorded base drops
(terrain ∧ no-overlapping-rect) are unconditional on GLB success, and
the fold is **not idempotent** — a second `mergeBlenderCollision`
re-appends all 2439 rects and wholesale-replaces `town.buildings`
(`:2325`), orphaning the base tail. Both are latent today (single
boot call `:7053`, tail rebuilt async after), neither is guarded.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Ghost drop | A terrain OSM footprint dropped by `mergeBlenderCollision` beyond the base keep rule, recorded in `window.__rsw.collisionDropped` (`:2315-2324`): 5 frontage sigs + 2 parcels by design, 7 records expected. |
| Frontage ghost | OSM ring whose drawn mass was pulled ≤~50 m to the sidewalk (`PULL_TO_SIDEWALK_IDS`, `blender_scene.py:2131`); old ring would wall off grass behind the pulled building (`game.js:2240-2248`). |
| Undrawn parcel | Site-scale OSM polygon (Mini Storage 3594 m², North Lake 8892 m²) with no GLB mass (pano-skip, `PULL_OVERLAP_AUDIT.md:97-99`); only neighbours' rects overlap it (`:2249-2259`). |
| Base drop (unrecorded) | Terrain footprint failing `overlaps \|\| !terrain` (`:2319`): silently excluded, never pushed to `dropped` — 1331 at HEAD data, invisible in any probe. |
| Dedup discriminator | There is none between kept OSM and rects: all 2439 rects append unconditionally (`:2327-2330`), so one building can carry OSM+rect colliders. The only "dedup-like" logic is the ghost rules + the +3 m overlap test (`:2300-2301`). |
| Tail orphaning | Wholesale `town.buildings =` (`:2325`, `:3408`) discards base-tail pts appended by `rebuildBaseColliders` (`:4580-4582`); refs in `baseTailPolys` go stale until the next identity-strip rebuild self-heals (`:4559-4567`; rebuildtrig R2). |

## Rule-by-rule audit (`web/game.js`, HEAD `52dbde2`)

| # | Rule | Site | Verdict |
|---|---|---|---|
| 1 | `bbOf` bbox | merge `:2261-2270`, duplicated bGrid `:3429-3438` | Identical code, two copies. Edit-one drift risk; no shared helper. |
| 2 | `inTerrain` rect (−712, 6100, −3512, 4500) | merge `:2272`, duplicated `:3440` | Identical literals today (probe commit touched both). `bGrid` comment (`:3421-3425`) claims the filter "mirrors that function" — true for rules 1–3, false for 5–6. |
| 3 | Overlap = rect bbox ∩ footprint bbox inflated 3 m | merge `:2300-2301`, bGrid `:3441-3442` | Identical. This is the sole OSM↔rect matching primitive: many-to-many, no 1:1 assignment, one rect can "save" many footprints. |
| 4 | Base keep: `overlaps \|\| !terrain` | merge `:2319`, bGrid `:3441` (`!terrain \|\| overlaps`) | Logically identical. 1226/2557 OSM kept by bGrid fold; 1331 terrain∧no-overlap dropped unrecorded (merge never logs these — `dropped` only gets rule 5–6 hits, `:2316`). |
| 5 | Frontage-ghost drop: `terrain ∧ nearRect ∧ FRONTAGE_SIGS match` | `:2308-2311`, gate `:2315`; sigs `:2283-2289` | See below. |
| 6 | Parcel drop: `terrain ∧ overlaps ∧ fpArea≥3000 ∧ fpArea>4·ΣrectArea ∧ nearestCen>15` | `:2312-2313`, gate `:2315` | See below. |
| 7 | Record + wholesale replace + append all rects | `:2316-2330` | `collisionDropped` exposed (`:2324`); `town.buildings=keptPts`, `buildingBB=keptBB` (`:2325-2326`), then every rect pushed (`:2327-2330`) — no terrain/frontage filter on rects, no dedup vs kept OSM. **Not idempotent**: re-run re-folds rects-as-footprints and re-appends 2439 rects. |
| 8 | bGrid assembly (pre-merge) | `:3426-3445`, `fcMeta` `:3446` | `gridBBs = kept1226.concat(rectBBs)` → 3665. Local to `buildWorld`, discarded after; consumers are placement-only: grind props `:3521`, trees `:3746`, `clearDist` census `:3807`, `findDowntown` `:3457`. Never rebuilt post-merge (spatialindex §1). |
| 9 | Boot order | `buildWorld :7041` → `initBase :7051` → `mergeBlenderCollision :7053` → GLB async `:7077` | Merge is unconditional on rects-loaded only; GLB success is later/async. Base tail appends in `initBase.ready.then` (`:5315,5330`) — after merge today, so tail orphaning is title-screen-only at HEAD. |

### Rule 5 — frontage (`:2308-2311`)

`nearRect` = any rect **centre** within 60 m (both-axis ≤60 ∧ hypot ≤60,
`:2296-2298` — the axis test is redundant given hypot). Sig match:
centre ≤2 m ∧ width,height ≤2 m vs 5 hardcoded town.json bboxes
(`:2283-2289`). No `overlaps` requirement — so `642669182`
(rectAreaSum 0, nearest ∞ in replica) is recorded as frontage here
though the base rule would have dropped it silently anyway; comment
`:2248` acknowledges this. Positional fingerprint because runtime
records strip OSM ids (`town.buildings = pts`, `:3408`; `:2243-2245`).
Replica confirms all 5 sigs match exactly one building each at HEAD.

### Rule 6 — parcel (`:2312-2313`)

Generic discriminator, no id list. Replica measurements match the
comment (`:2255-2259`): parcels ratio 7.8/8.0, nearest 18.1/19.7 m;
the 3 legit ratio->4 large footprints (`647454366` ratio 76,
`647456491` 24, `646202434` 11) are saved by nearestCen 2.5–3.6 m.
Margin on the saving gate is 15 m between 3.6 (legit max) and 18.1
(parcel min) — ~3 m of slack on the parcel side only. Requires
`overlaps ∧ rectAreaSum>0`, so a parcel with zero overlapping rects
falls to the unrecorded base drop instead (same outcome, no record).

## Count reconciliation (offline replica, HEAD data)

| Set | OSM kept | + rects | Total | Note |
|---|---|---|---|---|
| Raw OSM (`town.buildingBB`, `:3408-3418`) | 2557 | — | 2557 | `osmN` in `fcMeta` (`:3446`) |
| bGrid fold (`:3441-3443`) | 1226 | 2439 | **3665** | 1331 terrain∧no-overlap dropped; ghosts **included** |
| Collision fold (`:2315-2330`) | 1220 | 2439 | **3659** | 6 effective ghost drops vs bGrid (4 frontage with overlap + 2 parcels) |
| Ghost records (`collisionDropped`, `:2324`) | 7 records | — | 7 | 5 frontage (incl `642669182`, already base-dropped) + 2 parcels — records ≠ effective delta (7≠6) |
| + base tail (runtime, ≤64) | — | — | ≤3723 | Appended later by `rebuildBaseColliders :4580`; outside both folds |

Ghost records at HEAD (replica; ids from town.json, runtime records
carry only cx/cy/w/h/fpArea/rectAreaSum/nearestCen/reason, `:2316-2318`):

| id | rule | centre | fpArea | ΣrectArea | nearestCen |
|---|---|---|---|---|---|
| 642668949 | frontage | 2305.3,−3016.5 | 385 | 388 | 11.7 m |
| 642669181 | frontage | 2250.3,−3093.2 | 388 | 486 | 7.5 m |
| 642669182 | frontage (already base-dropped) | 2220.3,−3049.8 | 169 | 0 | ∞ |
| 642669183 | frontage | 2245.1,−3061.2 | 280 | 280 | 11.2 m |
| 642669189 | frontage | 2324.7,−3063.9 | 462 | 576 | 24.2 m |
| 646455951 North Lake | parcel | 2340.0,−2994.4 | 8892 | 1146 | 18.1 m |
| 727843895 Mini Storage | parcel | 2246.5,−3045.0 | 3594 | 450 | 19.7 m |

## Who loses a collider but keeps a visual? (walk-through check)

| Class | Visual after drop | Collider after drop | Walk-through? |
|---|---|---|---|
| 4 effective frontage rings | Pulled GLB mass (drawn ≤24 m away, `PULL_OVERLAP:65-69`) | Its pulled rect, appended unconditionally (`:2327`) | **No** — collider follows the visual; only the stale ring position opens up (intended: grass behind building). Fails only if the extractor misses the pulled mass on a regenerated GLB. |
| 642669182 ring | Pulled mass at +49.8 m (`PULL_OVERLAP:69`) | Same rect-append path | No, same reasoning; the OSM ring was already base-dropped. |
| 2 parcels | None (pano-skip, no mass); small drawn units inside the extent keep their own rects | Neighbours' rects only | No — open ground by design. |
| 1331 base drops | Procedural OSM mesh **until GLB loads**, then hidden (`:2401`); GLB mass iff extractor emitted a rect | None (no overlapping rect) | **Yes, conditionally**: on GLB load failure (`:2407-2409` procedural fallback stays visible) or slow load, visible procedural buildings in terrain are walk-through because merge already ran (`:7053` precedes async `:7077`). Also any GLB mass the extractor skipped (area/height gates) whose OSM twin has no other overlapping rect. This class, not the 6 ghosts, is the walk-through surface. |
| Base tail after a post-placement re-merge | Base meshes rebuilt by `base.js` independently | Tail pts dropped by wholesale replace (`:2325`) or by terrain∧no-overlap fold if iterated | **Yes, until next rebuild** (rebuildtrig R2) — walls/gates walk-through mid-play. Latent: no second merge call exists at HEAD. |

## Top 5 risks

| # | Risk | Evidence / trigger |
|---|---|---|
| G1 | **Frontage sigs silently disable or mis-fire on regeneration.** ±2 m centre/w/h fingerprint (`:2308-2311`) vs re-exported town.json: a >2 m shift (rounding, UTM→scene reconversion per AGENTS frame rules) re-arms the invisible ring wall with zero signal — `collisionDropped` just shrinks. Conversely a different footprint drifting into a sig box gets dropped (its rect still appends, so damage is limited to the OSM-shaped collider). | `:2283-2289`, `:2244-2246` comment admits "exact in the shipped data" |
| G2 | **Parcel gate margin is one-sided and thin.** Nearest gate 15 m sits 3.1 m below the nearer parcel (18.1); rect re-extraction that re-centres/splits a neighbour rect to ≤15 m from a parcel centre re-arms a 3594–8892 m² invisible wall. Mirror: a legit composite footprint whose own rect centre lands >15 m from its bbox centre (oversized/L-shaped, cf. `647454366` saved at 2.5 m by luck of geometry) drops → walk-through drawn mass. | `:2312-2313`, replica table above |
| G3 | **Merge is not idempotent; re-run duplicates + orphans tail.** Second call folds the 2439 appended rects as "OSM footprints", re-keeps most, appends 2439 again → ~6100 colliders, unbounded per re-run; wholesale replace also strands `baseTailPolys` (rebuildtrig R2 becomes permanent mid-play if a future feature re-merges). No epoch/guard/`collVersion` exists (rebuildtrig §2). | `:2291,2325-2330` |
| G4 | **1331 base drops are unrecorded and GLB-independent.** Nothing logs which footprints lost colliders, so extractor misses and GLB-fallback walk-throughs (above) are undetectable from probes; `fcMeta` gives counts only (`:3446`). A truncated rects file moves kept 1226→lower with no per-building trace. | `:2319-2322` (else-branch has no record) |
| G5 | **Duplicated fold primitives drift.** `bbOf`/`inTerrain`/overlap+3 exist twice (`:2261-2272` vs `:3429-3442`) and the folds already differ by design (rules 5–6). Any single-copy edit (e.g. probe commit's `inTerrain` change discipline) silently splits guard semantics from collision semantics; rectcounts Stage-2 audit is designed for exactly this but is not shipped. | `:3421-3425` comment claims mirroring |

## Slices (design only, nothing applied)

### S — probe + assert the delta (½ day)
After `:7053`, publish `collisionDropped` ids/reasons (add `id` is
impossible — records are stripped; publish cx/cy/reason which exist,
`:2316-2318`) + assert `bGridN − buildings.length === effectiveGhostN`
with `effectiveGhostN` = records minus no-overlap frontage (182-class).
Test-side pin at HEAD data: records 7, effective 6, static 3659.
No behaviour change; turns G1/G2 drift into a loud test failure.

### M — one fold, idempotent merge (1–2 days)
Hoist `bbOf`/`inTerrain`/overlap to module scope; extract a pure
`foldCollision(osmPts, rects) → {kept, dropped}` used by **both**
`buildWorld` (bGrid) and `mergeBlenderCollision`, so guards and
colliders can never diverge again (kills G5, closes the 3665-vs-3659
count split). Make merge idempotent: tag appended rect pts by
identity (same strip pattern as `baseTailPolys :4560-4563`) or refuse
a second run; record base-drop **count** (not identities) in the
probe. Gate bGrid `fcMeta` on the collision-fold count.

### L — identity-based ghosts + extractor coverage (separate lane)
Carry OSM `id` through `buildWorld` records (keep `rec.id` beside
`pts` at `:3408`) and match frontage by id, deleting `FRONTAGE_SIGS`
positional fingerprint (kills G1). Add an extractor↔GLB coverage
report: every GLB building component either emits a rect or is on an
explicit skip list — closing the G4 walk-through class at the source.
Optionally defer the base drop until GLB load settles (keep OSM
colliders while procedural fallback is visible).

## Proof bar (done = all of)

1. **Counts (HEAD data, offline replica = runtime probe):**
   `osmN=2557`, bGrid kept 1226 / `bGridN=3665`, static colliders
   3659 post-merge, `collisionDropped.length=7` with reasons
   5×frontage + 2×parcel and the 7 centres in the table above.
2. **Walk-through points:** `pushOut` hit at each pulled frontage
   rect centre, no hit at the 5 old ring centres (grass behind) and
   at both parcel centres except where a neighbour rect covers;
   camera clamp (`:6674`) agrees (same `buildingBB` set).
3. **Guard divergence pinned:** `bGrid` still contains the 6 ghost
   polygons (placement rejection inside them) — or, post-M, bGrid
   count equals static collider count and placements there succeed.
4. **Idempotence (post-M):** second `mergeBlenderCollision(rects)`
   leaves `town.buildings.length` unchanged and base tail intact
   (`baseColliders` probe matches); at HEAD this is a documented
   known-fail fixture, not a silent pass.
5. **Regeneration fixtures:** town.json shifted >2 m at the 5 sig
   centres → S-probe flags frontage records 5→<5 (G1 visible);
   rects re-centred to ≤15 m of a parcel centre → parcel record
   disappears loudly (G2). GLB-load-failure boot: walk-through in
   terrain documented/accepted or fixed per L.
6. Phone Safari is the acceptance device (per repo rules); desktop
   headless counts are supporting evidence only.

---
Skipped: browser/device run, code edits, Blender (cloud/light lane).
Offline replica script was throwaway scratch, not committed. Risk the
owner must know: **today's 6-drop delta is correct, but it is held
together by a ±2 m positional fingerprint and a 3.1 m parcel margin —
the next consistent regeneration of town.json/rects can silently
re-arm invisible walls (G1/G2) or drop a real collider (G4), and no
shipped probe will notice beyond a count change.**

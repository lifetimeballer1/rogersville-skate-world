# SWARM3 — Capture Surface-Identity Logging Spec (st8fork lane)

Date: 2026-12-14 · Aspect: per-shot surface-identity logging so Fork
A/B/C evidence at station #8 is only signable from the surface the
player actually sees. Design only (CLOUD/LIGHT: no code/browser
edits). Evidence base read at junction `rogersville-world` HEAD
`52dbde2` ("guard census probe (inert)", verified
`git rev-parse --short HEAD` this lane). Companion protocol:
`SWARM3_20261214_st8fork.md` (capture shots, V1–V5 checklist, fork
decision matrix) — this spec adds the machine-checkable identity
layer st8fork :131-132 already demands ("A capture without
surface-identity logging is invalid for the A/B distinction").

## Verdict: FEASIBLE TODAY, ZERO CODE CHANGE FOR THE FIRST SET

- Every field in §Logging spec is derivable **now** from the
  existing `window.__rsw` probe (`web/game.js:271, 2358, 2436-2439,
  3814, 5401`) plus the `#cmp-info` DOM (`:2842-2846`) — the same
  probe surface the station-baseline lane already used
  (`SWARM3_20261214_stationbase.md:29-32, 45-49`). The heavy
  (st8fork capture) lane can execute the three yaw shots under
  this spec with no preceding code slice.
- The surface discriminator is a **both-halves proof**, not a
  single flag: GLB loaded (`__rsw.blenderMap != null`, `:2358`)
  **and** procedural town hidden (`__rsw.townMeshes` all
  `visible == false`, hide loop `:2401`; array exposed at `:7052`).
  Either half alone is insufficient (§Risks R2).
- Two small probe additions are recommended before any
  *automated/multi-session* capture programme, neither blocking
  the first manual set: **P1** a surface-state enum (closes the
  pending-vs-error ambiguity that today needs HUD-text scraping,
  §Audit row 3) and **P2** exposing the `compare` object (closes
  station-id / scratch-yaw logging, §Audit row 5). Both must
  follow the inert-instrument pattern of HEAD `52dbde2` (zero
  behaviour change, zero extra `rnd()` draws).
- Validity is mechanical: §Validity rules V-S1…V-S9 reject a shot
  (→ retake, never reinterpret) on wrong surface, unsettled load,
  off-yaw camera, non-compare pose, or missing sidecar. A
  polygon-surface shot is **diagnostic only** — it can never sign
  a fork (st8fork tie-break :144-148).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Shipped surface | What renders at the station in that capture: **GLB** (Blender map) or **polygon fallback** (procedural `town.json` meshes). The fork only exists on the GLB surface (st8fork glossary :56). |
| Settle | `loadBlenderMap` has resolved — onLoad ran (map added, town hidden) or onError ran (polygon stays). Before settle the surface is `poly-pending`: playable, but not evidence. |
| Both-halves proof | `blenderMapLoaded == true` AND `townMeshesVisible == 0`, read in-session at screenshot time. The only accepted GLB test. |
| Sign-off capture | A shot passing V-S1…V-S9 on the expected surface; eligible as fork evidence. |
| Diagnostic capture | A validly-logged shot on the wrong (polygon) surface, or a deliberate rejected exemplar. Kept, labelled, never fork evidence. |
| Sidecar | Per-shot JSON log (same stem as the PNG). Governs over the filename if they disagree; filenames are labels, sidecars are evidence. |

## Surface-switch audit (file:line, at `52dbde2`)

| # | Point | Finding |
|---|---|---|
| 1 | The switch | `loadBlenderMap` (`web/game.js:2344`): loads `assets/imported/rogersville_blender.glb` (:2347, meshopt via `:2346`). On load: `scene.add(map)` (:2356) → `blenderMap = map` (:2357) + `window.__rsw.blenderMap = map` (:2358) → instancing pass (:2366-2400) → hide loop `townMeshes` (:2401), `parkedCarsGroup` (:2402), `parkedPadsMesh` (:2403). Header comment :2340-2343 states the contract: GLB hides procedural town + web parked fleet; on error the procedural town stays. |
| 2 | Error path | onError (:2407-2409) writes only `hudSpeed.textContent = 'Blender map: ' + err.message`. **No state flag is set** — `blenderMap` stays `null`, identical to still-loading. Progress handler (:2404-2406) writes `'Blender map N%'` to the same HUD line. → pending-vs-error is indistinguishable from probe state alone today (P1 gap); the HUD text, logged verbatim, is the only post-hoc discriminator and it can be overwritten by later HUD writes (:2392, :2397, :7075). |
| 3 | Boot ordering / race window | `loadBlenderMap()` is called at :7077, after town build (:7041) and after `state.mode = 'title'` (:7064); `requestAnimationFrame(frame)` starts at :7079 regardless. So the game is fully playable — including compare stations — on the polygon surface while the GLB is still in flight. **Any capture taken before onLoad is a polygon capture**, however normal it looks. Heavy lane must poll for settle before sign-off shots (§Logging spec, settle rule). |
| 4 | Town hide set | `townMeshes` snapshot at :7046-7049 (scene children added by `buildWorld`, minus survival/base groups), exposed as `window.__rsw.townMeshes` at :7052 — *before* `loadBlenderMap()` at :7077, so the array is always probeable. `parkedCarsGroup`/`parkedPadsMesh` are **not** exposed on `__rsw` (grep: no `__rsw.parked*`) — parked-fleet visibility is not directly probeable today (P3, low priority; it follows the same hide at :2402-2403 and the race-cover at :7069-7072). |
| 5 | Compare pose | `compareSpot` (:2805-2849): no-op while `state.mode === 'loading'` (:2806); forces `paused` (:2816-2822); sets `camera.fov = 75` (:2838), `player.h = spot.yaw` (:2835), writes `#cmp-info` with station n/name/yaw (:2842-2845). `updateCamera` compare branch (:6640-6651) parks the camera deterministically every frame at `(spot.x, groundHeight + EYE_HEIGHT_M, -spot.y)` (eye height 1.65 m, `web/photo_spots.js:115`) looking along `spot.yaw` — **no lerp/convergence in this branch**, so bearing is exact once compare is active. The `compare` object itself is **not** on `__rsw` (stationbase :29-32) — station id today comes from `#cmp-info` DOM text; a scratch yaw override must mutate closure state or a scratch record (P2 gap). Outside compare, chase FOV lerps with speed (:6737-6743) — `fov != 75` is a tripwire for a non-compared pose. |
| 6 | Census / rects meta | `window.__rsw.guardCensus = { complete: true, meta: fcMeta, … }` at :3814 (end of `buildWorld`); `fcMeta` at :3446 = `{ rectsLoaded, rectsN, rectsSource, osmN, bGridN, cell: 28 }`. `rectsSource` is set by the :7035-7037 race (`'loaded'` / `'fetch-error'` / 4 s `'timeout'` / `'unknown'`) over the `web/blender_buildings.json` fetch (:7014-7016) and is final before `buildWorld` runs (:7038-7041). Rects feed collision/grid seeding (:3441-3443, merge :7053) — **they are not pixels**: rects state cannot identify the drawn surface (st8fork audit row 4; the two files are unrelated: `blender_buildings.json` ≠ `rogersville_blender.glb`). Logged for session reproducibility; non-gating on GLB shots (V-S7). |
| 7 | Instancing probe | `window.__rsw.instancing` set at :2391/:2396/:2399 = stats (`instanced/before/after`) merged with `{ requested, source, fallback, parseError, appliedOpts, enabled, passError? }` (:2369). Instancing changes draw structure, not surface identity; a `passError` still leaves a valid GLB surface (:2394-2397 caught). Log it; don't gate on it. |
| 8 | In-game capture | `saveShot` (:5377-5389) renders then downloads `rogersville-<timeOfDay>.png` (:5382) — **no identity metadata at all**. This is why the sidecar must be written by the capture harness in the same tick, not reconstructed later. Headless station captures (`station08.png`, stationbase :58) likewise carried no sidecar — baseline `station08.png` @108° therefore has **unknown surface** and cannot retroactively become GLB evidence (recapture condition in st8fork proof bar 2 applies). |

Station #8 record for cross-checks: `web/photo_spots.js:81-91` —
n=8, eye (2081.0, −2598.0), record yaw **108**, eye height 1.65 m.
Fork target yaws (st8fork :102-106): 37° / 26° / 7° — all scratch
overrides, never committed record changes.

## Logging spec

### When to sample

Read all probe fields **in the same tick as the screenshot**,
after at least one rendered frame in compare pose (compare pose
is deterministic per frame, :6640-6651, so no settle-convergence
wait beyond GLB settle). Before the shot sequence, **poll for
surface settle**: wait until both-halves GLB proof holds (or the
error HUD text appears), logging `settleWaitMs`. Never shoot
sign-off captures in the pending window (Audit row 3). Read
bearing from the camera matrix (stationbase method :46-48):
`bearingDeg = atan2(fwd.x, −fwd.z)` in degrees, normalised to
[0, 360) — this matches the `spot.yaw` convention at :6642-6643
and is the authoritative yaw regardless of how the scratch
override was applied.

### Per-shot sidecar schema (JSON, one object per PNG)

```jsonc
{
  "shot": {
    "file": "st8_yaw37__glb.png",
    "stationId": 8,                 // record n (#cmp-info DOM :2842 today; __rsw.compare after P2)
    "stationName": "US-72 strip, 16060 AL-2",
    "recordYawDeg": 108,            // committed record yaw (photo_spots.js:88)
    "targetYawDeg": 37,             // scratch override actually applied
    "forkLabel": "A",               // A|B|C|control|diagnostic
    "capturedAtIso": "2026-12-14T…Z"
  },
  "surface": {
    "state": "glb",                 // glb|poly-error|poly-pending|mixed|unknown  (derived, rules below)
    "expectedState": "glb",
    "blenderMapLoaded": true,       // __rsw.blenderMap != null  (:2358)
    "blenderMapInScene": true,      // blenderMap.parent === __rsw.scene
    "townMeshesTotal": 0,           // __rsw.townMeshes.length  (:7052)
    "townMeshesVisible": 0,         // townMeshes.filter(m => m.visible).length — must be 0 for glb
    "hudSpeedText": "…",            // verbatim, disambiguates poly-error vs poly-pending pre-P1 (:2405-2409)
    "surfaceError": null,           // P1: __rsw.surface.error; pre-P1: hudSpeedText if /^Blender map: /
    "settleWaitMs": 0,
    "glbFile": { "path": "assets/imported/rogersville_blender.glb", "sizeBytes": null, "sha256": null }
                                    // harness-side (fs) identity of the file on disk; sha256 optional
  },
  "census": {                       // __rsw.guardCensus (:3814), meta built :3446
    "complete": true,
    "rectsLoaded": true, "rectsN": 0,
    "rectsSource": "loaded",        // loaded|fetch-error|timeout|unknown (:7036-7037)
    "osmN": 0, "bGridN": 0, "cell": 28
  },
  "instancing": {                   // __rsw.instancing (:2391)
    "requested": null, "source": "default", "enabled": true,
    "appliedOpts": { "cellSize": 150, "denseCellSize": 100, "denseMinCount": 300 },
    "passError": null
  },
  "camera": {
    "eyeScene": { "x": 2081.0, "y": -2598.0 },   // (camera.position.x, −camera.position.z)
    "eyeY": 0.0,                                  // camera.position.y (three.js up)
    "eyeAboveGroundM": 1.65,                      // eyeY − __rsw.ground(player.x, player.y) (:2438)
    "bearingDeg": 37.0,                           // measured, atan2 convention above
    "yawDeltaDeg": 0.0,                           // wrapped(bearingDeg − targetYawDeg)
    "fovDeg": 75, "aspect": 0.4621                 // camera.fov (:2838 in compare); 390/844
  },
  "session": {
    "mode": "paused",                             // __rsw.state.mode (:5401) — compare forces paused (:2816-2822)
    "compareInfoText": "Photo spot 8 · …",        // #cmp-info DOM verbatim (:2842-2846)
    "timeOfDay": "Noon",                          // __rsw.timeOfDay (:5354)
    "viewport": { "w": 390, "h": 844, "dpr": 1 },
    "consoleErrors": 0, "pageErrors": 0,
    "gameJsSha256": "…", "photoSpotsSha256": "…", // freeze-proof style (stationbase §Freeze proof)
    "head": "52dbde2"
  }
}
```

Surface derivation (apply in order; first match wins):

1. `blenderMapLoaded && townMeshesVisible == 0` → **`glb`**
2. `blenderMapLoaded && townMeshesVisible > 0` → **`mixed`** (invalid)
3. `!blenderMapLoaded && hudSpeedText` matches `/^Blender map: /` → **`poly-error`**
4. `!blenderMapLoaded` (progress text, instancing probe absent, or
   text overwritten) → **`poly-pending`** if a settle poll is
   still legitimately in flight, else **`unknown`** (invalid)

Plus a session **manifest** (one JSON object per shot, appended in
shoot order) so the yaw37/26/7 set is auditable as a set (V-S9).

### Naming convention

PNG names fixed by st8fork (`st8_yaw37.png` etc.) stay — evidence
already referenced by that protocol must not be renamed. For new
shots, append the surface infix (lowercase, from the derived
state): `st8_yaw37__glb.png`, `st8_yaw26__glb.png`,
`st8_yaw7__glb.png`; polygon diagnostics: `…__poly.png`
(pending shots are retakes, never named into evidence). Sidecar =
same stem, `.json`. The infix is a label only: **if filename and
sidecar disagree, the sidecar governs** and the file is renamed
or retaken — the sidecar is never edited to match the filename
(V-S8). Baseline files (`station08.png`) keep their names and
gain no retroactive sidecar; their surface stays `unknown`.

### Validity rules (reject → retake; never reinterpret)

| Rule | Condition for a sign-off shot |
|---|---|
| V-S1 surface | `surface.state == expectedState`. Fork sign-off shots expect `glb`; any `poly-*`/`mixed`/`unknown` shot is diagnostic-only or invalid and cannot sign Fork A/B/C (st8fork :144-148). |
| V-S2 both-halves | `blenderMapLoaded == true` **and** `blenderMapInScene == true` **and** `townMeshesVisible == 0` **and** `townMeshesTotal > 0`. One half alone never suffices. |
| V-S3 pose | `|yawDeltaDeg| ≤ 0.5°`; plan eye within 0.5 m of record (2081.0, −2598.0); `eyeAboveGroundM` = 1.65 ± 0.05. |
| V-S4 optics/mode | `fovDeg` = 75 ± 0.1; viewport 390×844; `session.mode == 'paused'` with compare active (non-empty `#cmp-info`). A `play`/`title`/`loading` shot is a chase/other pose, not station evidence. |
| V-S5 census ready | `census.complete == true` at capture (else `townMeshes` snapshot/probe may be stale, Audit rows 4/6). |
| V-S6 clean session | `consoleErrors == 0 && pageErrors == 0` (st8fork :97-98). |
| V-S7 rects (non-gating) | On `glb` shots, rects fields are logged but never gate — rects ≠ pixels (Audit row 6). On `poly` *diagnostic* shots require `rectsSource == 'loaded'` for comparability, else label `poly-osm-only` and exclude from any comparison. Never read `rectsLoaded` as evidence the GLB surface loaded. |
| V-S8 sidecar/filename | Sidecar exists, parses, and its `surface.state` matches any filename infix; mismatch → sidecar governs, rename or retake. |
| V-S9 set consistency | All shots in one fork set (37/26/7) share one derived surface state. A flip inside a set means two sessions were merged — retake the odd shot; GLB settles once per page load (:7077 called once), so a legitimate in-session flip cannot occur. |

### Probe additions (spec only — heavy-lane slice, separate approval)

| # | Addition | Why | Shape (inert, HEAD-`52dbde2` pattern) |
|---|---|---|---|
| P1 | Surface-state enum | Closes Audit row 2/3 ambiguity without HUD scraping; makes `poly-error` vs `poly-pending` a probe fact | `window.__rsw.surface = { state: 'pending'|'glb'|'error', url, error }` — set `pending` at `loadBlenderMap` entry (:2344), `glb` after the hide loop (:2403), `error` in onError (:2407). ~3 lines, no behaviour change. |
| P2 | Expose `compare` | First-class `stationId` + legal scratch-yaw target for st8 variants (closure state today, Audit row 5) | Add `compare` to the existing `Object.assign(window.__rsw, …)` at :2436-2439 or :5401 (live object — mutations visible both ways). Heavy lane sets `compare.spot.yaw` per shot and logs it as `targetYawDeg`. |
| P3 | Parked-fleet visibility + GLB byte size (optional) | Completeness only; fleet follows the same hide (:2402, :7069-7072) | Expose `parkedCarsGroup`/`parkedPadsMesh` getters, or record GLB size harness-side in the sidecar (already in schema). Not required for V-S2. |

Zero-probe fallback (today, no P1/P2): everything above is still
derivable — `blenderMap` (:2358), `townMeshes` (:7052),
`guardCensus.meta` (:3814), `instancing` (:2391), `camera`/
`scene` (:271), `state`/`player`/`ground` (:2437-2438, :5401),
`#cmp-info` DOM (:2842). The only degraded field is
`surface.state` derivation step 3/4, which is why `hudSpeedText`
is logged verbatim: classification stays auditable post-hoc even
when the HUD line has been overwritten by capture time.

## Top risks

- **R1 — Pending-window capture (highest).** The polygon town is
  fully compare-capable from :7079 while the GLB is still loading
  (Audit row 3); slowest on headless SwiftShader (2–3 fps,
  stationbase :40-41). A fast harness shoots a plausible-looking
  polygon frame and labels it Fork A. Mitigated by the settle
  poll + V-S1/V-S2; the settle wait must log, not guess.
- **R2 — Single-flag trust.** `blenderMap != null` is set at
  :2357, *before* instancing (:2366-2400) and the hide (:2401).
  Single-threaded JS means no screenshot can land mid-callback,
  but a probe read racing a reload, or a future refactor moving
  the hide, breaks the inference. Both-halves (V-S2) is cheap
  insurance; keep it mandatory.
- **R3 — HUD-text classification fragility (pre-P1).** The only
  pending/error discriminator is `hudSpeed.textContent`, also
  written by instancing (:2392/:2397) and car-load errors
  (:7075). If overwritten before capture, an error surface
  classifies as `poly-pending`/`unknown`. Impact is bounded
  (both reject for sign-off), but diagnostics blur — P1 removes
  the class of failure.
- **R4 — Merged sessions.** Yaw37 from a GLB session + yaw26 from
  a polygon session reads as a fork comparison but is two
  different towns. V-S9 makes the set itself invalid; harness
  must not "complete the set" from a stale session.
- **R5 — Rects misread as surface.** `rectsSource == 'loaded'`
  (from `web/blender_buildings.json`, :7014) says nothing about
  `rogersville_blender.glb` having loaded — and vice versa. The
  4 s timeout (:7037) makes rects the *flakier* of the two on
  slow headless runs. V-S7 keeps them in separate schema blocks
  deliberately.
- **R6 — Scratch-yaw leakage.** Mutating the shared
  `PHOTO_SPOTS` record or `compare.spot` in a reused page can
  contaminate later stations. Fresh context per session
  (stationbase method) + separate `recordYawDeg`/`targetYawDeg`
  fields; a shot whose target ≠ intended target fails V-S3.
- **R7 — GLB-on-disk drift.** The sidecar GLB size/sha256 field
  exists because `assets/imported/rogersville_blender.glb` can
  be re-exported between baseline and fork captures (st8fork
  proof bar 2 recapture condition). Without it, "GLB surface"
  silently changes meaning between sets.

## Slice order vs the st8 capture lane

1. **This spec** (now, docs only). No lane is blocked on it.
2. **st8fork captures (heavy lane, boss-executed)** — the three
   yaw shots 37°/26°/7° at 390×844 under st8fork §Capture
   protocol, now with per-shot sidecars per this spec, shot
   **after settle** on the GLB surface, V1–V5 scored by boss.
   Zero-probe fallback is sufficient; do not gate captures on
   P1/P2.
3. **Fork sign-off** (boss): letter + filenames + sidecar
   surface states recorded before any landing slice (st8fork
   §Decision matrix). A set failing V-S1/V-S9 goes back to
   step 2, not to the matrix.
4. **Probe hardening slice (optional, separate approval)**:
   P1+P2 (~4 lines, inert-instrument pattern of `52dbde2`),
   only if/when capture becomes automated or multi-session.
   May land before or after step 2; evidence validity does not
   depend on it (verbatim HUD text preserves auditability).
5. **Landing slice per fork** — unchanged from st8fork
   §Landing slice (data yaw + test target, `web/game.js`
   untouched). This spec adds no landing work; it only changes
   what counts as admissible evidence entering step 3.

## Proof bar

1. **Audit (this doc):** every file:line above read at HEAD
   `52dbde2` this lane; `git rev-parse --short HEAD` = `52dbde2`.
   Any line drift at execution time → re-verify the row before
   trusting the derivation.
2. **Positives (heavy lane):** `st8_yaw37/26/7__glb.png` +
   sidecars: `surface.state = glb` by both-halves proof
   (`townMeshesVisible == 0 < townMeshesTotal`),
   `census.complete`, `|yawDeltaDeg| ≤ 0.5°`, `fovDeg` 75 ± 0.1,
   `mode = paused`, 0 console/page errors, one surface state
   across the set (V-S1…V-S9 all green).
3. **Negative exemplar (once):** one deliberate capture inside
   the pending window (before settle) must derive
   `poly-pending`/`unknown`, fail V-S1, and be filed labelled
   diagnostic — proving the reject path fires on real output,
   not just on paper. Kept out of the fork set.
4. **Cross-checks:** sidecar `stationId`/eye match
   `photo_spots.js:81-91` record; `eyeAboveGroundM` ≈ 1.65
   (= `EYE_HEIGHT_M`, `photo_spots.js:115`); GLB file size in
   sidecar matches the file served that session.
5. **Hygiene:** no committed yaw changes, no `web/game.js`
   edits under this spec (P1/P2 are a separate approved slice);
   baseline `station08.png` untouched and still labelled
   surface-unknown.

Skipped (CLOUD/LIGHT): no browser/phone captures, no code/data
edits, no Blender/web runs — protocol design only; all line
references read at HEAD `52dbde2`.
Not checked: whether the GLB on disk currently matches
`blender_scene.py` at this HEAD (sidecar GLB identity field
covers it at capture time), parked-fleet visibility (P3,
unprobeable today), and headless-vs-phone settle timings
(measure in step 2; phone behaviour is boss-verified).

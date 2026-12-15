# SWARM3 2026-12-14 — P1 surface-state enum probe (implementation spec, NOT applied)

Date: 2026-12-14 · Aspect: diff-ready spec for the optional **P1**
slice of `SWARM3_20261214_surfacelog.md` (:189) — a
`__rsw.surfaceState` enum so the shipped surface at capture time is a
probe fact, not a HUD-text inference. **Spec only: no code edits,
no browser runs (CLOUD/LIGHT). Snippets below are NOT applied.**

Evidence base: junction `rogersville-world`, `git rev-parse --short
HEAD` = `52dbde2` at audit start (verified this lane). **Line-number
caveat (already live):** sibling-lane changes to `web/game.js`
landed mid-lane — HEAD advanced to `33ca7a0` ("boss batch2") during
this audit, shifting anchors again (e.g. `__rsw` init 271→286,
`loadBlenderMap` 2344→2359, call site WT:7104→7121). Audit cites
`52dbde2` lines with audit-time working-tree (WT) lines where
drifted; the *code text* at every anchor is unchanged across both
commits. Snippets anchor on code text — re-grep at apply time.

## Verdict: FEASIBLE, 4 WRITES, ZERO COST / ZERO BEHAVIOUR CHANGE

- The switch today writes **no state at all**: onLoad sets
  `blenderMap` (:2357-2358) and hides town (:2401-2403); onError
  (:2407-2409) writes only `hudSpeed.textContent`, which
  `updateHud` overwrites every frame (:5541-5544 WT) — so even the
  HUD discriminator survives <1 frame after settle. Pending and
  error are probe-identical (`blenderMap == null`) today.
- P1 = one assignment at each of 4 existing points (init, entry,
  post-hide, onError) plus one optional error-string assignment.
  All run once per page load, inside already-executed callbacks;
  no per-frame work, no timers, no `rnd()` draws, no control-flow
  change (the WP2 ternary only *selects the string written*).
  Same inert-instrument pattern as HEAD `52dbde2` itself.
- `surfaceState` is a **claim, not proof**: capture validity still
  requires the surfacelog both-halves proof (V-S2). The enum's job
  is to make the *pending window* and *error settle* observable
  without scraping a HUD line that no longer shows them.
- Naming: adopts the surfacelog sidecar enum verbatim
  (`glb|poly-error|poly-pending|mixed|unknown`, surfacelog :102)
  instead of that doc's P1 sketch names (`pending|glb|error`,
  :189) — one vocabulary end-to-end, no harness translation.

## Glossary (5)

| Term | Meaning here |
|---|---|
| `surfaceState` | `window.__rsw.surfaceState`: string enum (below), written only by `loadBlenderMap` pass-through points. Read-only by convention for harnesses. |
| Settle | The single terminal callback has run: onLoad (post-hide write) or onError. Before it, state is `poly-pending` — playable polygon, not evidence. |
| Mixed | GLB present but procedural town (partly) still visible — hide incomplete. Invalid for sign-off; see detection § below. |
| Both-halves proof | `blenderMap != null` AND `townMeshesVisible == 0 < townMeshesTotal`, same tick as the shot (surfacelog V-S2). Still mandatory with P1. |
| Diagnostic capture | Validly-logged shot on a non-`glb` state (incl. the deliberate pending-window exemplar). Kept, labelled, never fork evidence. |

## Switch audit (file:line @ `52dbde2`, WT where drifted)

| # | Point | Finding |
|---|---|---|
| 1 | Probe birth | `window.__rsw = { renderer, scene, camera }` (`web/game.js:271`). Long before any town/GLB load — the natural `unknown` init point (WP0). Zero `surfaceState` occurrences in repo today (grep: none). |
| 2 | Switch entry | `loadBlenderMap()` (:2344-2347): `GLTFLoader` + meshopt decoder, loads `assets/imported/rogersville_blender.glb`. **No state written at entry** — pending is indistinguishable from not-yet-called (WP1 gap). Contract comment :2340-2343: GLB hides procedural town + parked fleet; on error polygon stays. |
| 3 | onLoad sequence | `scene.add(map)` (:2356) → `blenderMap`/`__rsw.blenderMap` set (:2357-2358) → instancing pass (:2366-2400, caught :2394-2397) → hide `townMeshes` (:2401), `parkedCarsGroup` (:2402), `parkedPadsMesh` (:2403). Note `blenderMap != null` precedes the hide by ~45 lines — single-flag trust is unsafe mid-callback **by construction**, which is why WP2 sits *after* :2403, not at :2358. |
| 4 | onError / progress | Progress (:2404-2406) and error (:2407-2409) write only `hudSpeed.textContent` (`'Blender map N%'` / `'Blender map: ' + err.message`). **onError sets no flag**; `blenderMap` stays `null`, identical to still-loading. Worse, `updateHud` (:5541-5544 WT) rewrites that line every frame — post-hoc HUD scraping races the frame loop (WP3 gap). |
| 5 | Single call site + race | `loadBlenderMap()` called once, HEAD:7077 (WT:7104), after town build, `state.mode = 'title'` (HEAD:7064/WT:7091) and `__rsw.townMeshes` exposure (HEAD:7052/WT:7079); `requestAnimationFrame(frame)` follows immediately (HEAD:7079/WT:7106). `compareSpot` (WT:2809/HEAD:2805) guards only `mode === 'loading'` (:2810) — so photo-station compare is **fully usable on the polygon surface while the GLB is in flight**. Any st8 capture before the post-hide write is a polygon capture unless proven otherwise. |
| 6 | Race-cover already present | `loadCars().then` (:7094-7099 WT) re-hides the parked fleet if `blenderMap` landed meanwhile — precedent that settle is asynchronous to every other loader. No code path re-shows `townMeshes` after :2401 (grep `\.visible =`: only hide writes touch them). |
| 7 | Never-called path | If the `town.json` fetch fails, the catch (WT:7109-7111) shows the error and `loadBlenderMap()` is never reached — state must read `unknown`, not `poly-pending`. This is what makes `unknown` a real state, not a placeholder. |

## Enum spec

| State | Meaning | Written by |
|---|---|---|
| `unknown` | `loadBlenderMap` never entered (early poll, or town fetch failed). Pre-P1 builds: `__rsw.surfaceState === undefined` maps here. | WP0 (:271) |
| `poly-pending` | GLB request in flight; polygon town visible and compare-capable. Playable, **not evidence**. | WP1 (entry, :2344) |
| `glb` | onLoad complete **and** hide loop ran with no town mesh left visible. Terminal for this page load. | WP2 (post-hide, after :2403) |
| `poly-error` | GLTFLoader onError ran; polygon town remains as fallback. Terminal. Diagnostic only. | WP3 (onError, :2407) |
| `mixed` | onLoad ran but hide incomplete (snapshot member still visible), or harness-side contradiction (below). Terminal, invalid. | WP2 ternary; harness override |

### Transitions (one page load, one call site)

```
__rsw created (:271)          loadBlenderMap entry (:2344)     callbacks (once)
unknown ────────────────────► poly-pending ── onLoad+hide ok ──► glb        (terminal)
                                    │       └─ onLoad, still-visible ─► mixed     (terminal)
                                    └────────── onError ───────► poly-error (terminal)
unknown ── town fetch fails (:7109 WT catch) ──► stays unknown (loadBlenderMap never called)
```

No other transitions exist: nothing re-shows town meshes, nothing
reloads the map, callbacks fire once. A page reload restarts at
`unknown`. A synchronous throw before `loader.load` would strand
the state at `poly-pending` — harness settle-polls must time out
to `unknown`/invalid rather than wait forever (surfacelog §When to
sample already requires a logged wait).

### Write points — diff-ready snippets, NOT APPLIED

```diff
# WP0 — init (:271): state exists before any loader runs
- window.__rsw = { renderer, scene, camera };
+ window.__rsw = { renderer, scene, camera, surfaceState: 'unknown' };

# WP1 — entry (:2344, first line of loadBlenderMap): window opens
  function loadBlenderMap() {
+   window.__rsw.surfaceState = 'poly-pending';
    const loader = new GLTFLoader();
    // … loader.load('assets/imported/rogersville_blender.glb', …) unchanged (:2347)

# WP2 — post-hide (:2401-2403 tail, still inside onLoad): settle
      for (const m of townMeshes) m.visible = false;
      if (parkedCarsGroup) parkedCarsGroup.visible = false;
      if (parkedPadsMesh) parkedPadsMesh.visible = false;
+     window.__rsw.surfaceState = townMeshes.some(m => m.visible) ? 'mixed' : 'glb';

# WP3 — onError (:2407-2409): error settle (surfaceError optional but recommended:
#       the HUD line it duplicates is overwritten next frame by updateHud :5543)
    }, err => {
+     window.__rsw.surfaceState = 'poly-error';
+     window.__rsw.surfaceError = err.message;
      hudSpeed.textContent = 'Blender map: ' + err.message;
    });
```

Placement rationale: WP2 after the hide loop (not at :2356-2358)
so `glb` never claims a surface still showing polygon; WP1 before
`loader.load` so the pending window is covered from the first
frame the race (audit #5) makes playable; WP3 alongside the HUD
write so the enum survives the HUD overwrite. `some()` reuses the
array just hidden — O(townMeshes) once per page load.

### Mixed detection (two layers, neither trusted alone)

1. **Game-side (WP2 ternary):** catches a hide-loop miss on the
   snapshot array at settle time.
2. **Harness-side override (sidecar derivation, surfacelog :145-152
   unchanged):** sidecar `state = mixed` if `surfaceState == 'glb'`
   but both-halves fails (`blenderMap == null`, or
   `townMeshesVisible > 0`, or `townMeshesTotal == 0`); also
   `mixed` if `surfaceState` is `poly-*` but `blenderMap != null`.
   The enum is the harness's *expectation*; the counts are the
   *evidence* — contradiction is `mixed`/invalid, never silently
   resolved in the enum's favour.
3. **Known blind spot (accepted):** meshes added to the scene
   *after* the `townMeshes` snapshot (HEAD:7046-7049/WT:7073) are
   in neither the hide loop nor WP2's `some()`. By design that
   snapshot already excludes survival/base groups (F1 comment,
   WT:7069-7076); a future town mesh added post-snapshot would
   mislabel as `glb` under both layers. Flagged, not fixed here —
   fixing the snapshot is out of P1 scope.

### Exposure contract for the capture harness

- Read `window.__rsw.surfaceState` in the same tick as the
  screenshot; log verbatim into sidecar `surface.state`
  (surfacelog :102 — values now identical, no mapping table).
  `undefined` (pre-P1 build / early poll) ⇒ log `unknown`.
- Settle poll becomes: wait for `surfaceState` ∈ {`glb`,
  `poly-error`, `mixed`} (timeout ⇒ `unknown`, retake/diagnostic).
  Pre-P1 fallback remains the both-halves + HUD derivation
  (surfacelog §Zero-probe fallback) — P1 Landing does not
  invalidate captures taken without it, it removes their ambiguity.
- `surfaceError` (WP3, optional): log into sidecar
  `surface.surfaceError` (surfacelog :109) when present; harmless
  when absent. GLB URL is a constant (:2347) — harness hardcodes
  it in the sidecar as today; no exposure needed.

## Top risks

- **R1 — Stuck-pending false wait.** Sync throw in loader setup,
  or a loader that never calls back, strands `poly-pending`
  forever. Harness must poll with timeout → `unknown`/invalid
  (proof bar #4 covers the never-called case; stuck-pending is
  the same handling).
- **R2 — Enum over-trust.** `glb` is written by the same code that
  hid the meshes; a future refactor moving the hide after WP2 (or
  a post-snapshot mesh, blind spot above) makes the enum lie
  while both-halves still catches it. Keep V-S2 mandatory —
  P1 simplifies the poll, it does not replace the proof.
- **R3 — Anchor drift (live now).** `game.js` moved +27 lines
  (sibling WT) then HEAD advanced `52dbde2 → 33ca7a0` mid-lane
  (+15 more). The
  snippets anchor on unique code text (:271 literal, :2401-2403
  hide block, :2407 onError), but the applier must re-grep each
  anchor and re-verify HEAD at landing time; surfacelog's
  boot-tail refs (e.g. exposure :7052) are HEAD-only already.
- **R4 — Two vocabularies in flight.** Surfacelog P1 sketch says
  `pending|glb|error`; this spec supersedes with the 5-value
  sidecar enum. If a harness was built against the sketch names,
  it must be updated with the P1 landing — flagged so the two
  don't ship mismatched.
- **R5 — Substrate confusion at capture.** `surfaceState` says
  nothing about rects/collision (`blender_buildings.json` race,
  WT:7041-7064) or instancing pass errors (caught, :2394-2397 —
  still a valid `glb` surface). Keep logging those separately
  (surfacelog V-S7); never gate or pass on rects state.

## Slice order vs the st8 capture lane

1. **This spec** (now, docs only). Nothing is blocked on it.
2. **P1 landing slice (optional, separate approval, ~5 lines):**
   inert-instrument pattern of `52dbde2`. May land before or after
   step 3; st8 validity does not depend on it (surfacelog
   zero-probe fallback). **Not a gate** for captures — do not
   hold the fork evidence hostage to a probe nicety.
3. **st8fork captures (heavy lane, boss-executed):** three yaw
   shots 37°/26°/7° after settle — poll `surfaceState === 'glb'`
   if P1 landed, else both-halves derivation — each with sidecar
   (surfacelog schema, `state` now read directly when P1 present).
4. **Negative exemplar (with step 3, once):** one deliberate
   pending-window capture (proof bar below) — settles whether the
   harness *rejects* correctly, which positive shots cannot show.
5. **Fork sign-off (boss):** unchanged from st8fork §Decision
   matrix / surfacelog slice order step 3. A set whose sidecars
   disagree on `state` fails V-S9 regardless of enum source.
6. **Fork landing slice:** unchanged (`web/game.js` untouched by
   the fork itself; P1's probe lines are the only game.js change
   in either lane and are behaviour-inert).

## Proof bar

1. **Audit (this doc):** every line above read this lane at HEAD
   `52dbde2` (+WT/`33ca7a0` drift noted — HEAD advanced mid-lane).
   Re-verify anchors by grep at apply time (R3).
2. **Pending-window negative exemplar (once, mandatory):** shoot
   station #8 compare *before* settle (GLB deliberately delayed
   or shot immediately after RAF start). Required artefacts:
   sidecar `state = poly-pending` (enum if P1 landed, derived
   otherwise), `blenderMapLoaded = false`,
   `townMeshesVisible > 0`, shot **fails V-S1**, filed as
   diagnostic (`__poly.png`), excluded from the fork set. This
   proves the reject path fires on real output — without it, the
   whole identity layer is asserted, not demonstrated.
3. **GLB positive:** post-settle shots read `surfaceState = glb`
   **and** pass both-halves (surfacelog V-S1/V-S2/V-S9), one state
   across the 37/26/7 set.
4. **Error settle:** harness-side only — abort/block the GLB
   request in the capture browser (no code edit) → state flips
   `poly-pending → poly-error`, polygon remains, shot classifies
   diagnostic. Also proves WP3; without this leg WP3 is paper.
5. **Unknown:** poll before `loadBlenderMap` entry (page-load
   early read, or town-fetch failure) → `unknown` (post-P1) /
   `undefined ⇒ unknown` (pre-P1). Kill criteria for the slice:
   any per-frame cost, any `rnd()`/timer change, any behaviour
   diff beyond the probe fields — revert, don't tune.

Skipped (CLOUD/LIGHT): snippets NOT applied, no browser/phone
captures, no code/data/test edits — spec only. Not checked:
whether a headless pass stays inert after landing (apply lane
runs `node --check web/game.js` + one headless boot poll of
`surfaceState` per state leg above), parked-fleet visibility
(P3, surfacelog — enum does not cover it; `glb` claim rests on
the town hide only), and phone settle timing (boss-verified).

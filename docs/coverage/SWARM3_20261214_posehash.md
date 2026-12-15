# SWARM3 — Pose-hash invariance test design (`update(0)` lane proof) (2026-12-14)

Scope: junction `rogersville-world/` only, game HEAD `52dbde2` (verified:
`git rev-parse --short=7 HEAD` = `52dbde2` "guard census probe (inert)…").
CLOUD/LIGHT: **no browser run, no code edits** — this is a design doc; every
snippet is a proposal. Builds on `SWARM3_20261214_update0.md` (§5 U-S2 probe
seam, §6 proof rows — the semantics case this test must prove),
`SWARM3_20261214_tickgate.md` (S3 gate spec + §7 bar — **not yet in code**,
grep `update(0)` over `web/` = 0 hits at `52dbde2`, verified this pass),
`SWARM3_20261214_mixerleaks.md` M3 (`rigState()` proposal, also not landed),
`SWARM3_20261214_testpages.md` (runner pattern + why this test does *not*
belong on a synthetic test page, §3).

## Verdict: GO (conditional) — probe seam + manual-lane runner now; gate lane is tickgate-S3's acceptance, red by design until S3 lands

Design the test in two lanes with opposite expected colours today:

- **Manual lane** (runner calls `rig.mixer.update(0)` synchronously in-page,
  1/60/3600×): **green expected at `52dbde2` with zero game-code change
  beyond the inert probe seam.** update0 §2 proved the semantics from
  r169 source; this lane is the empirical confirmation.
- **Gate lane** (real mode transitions via buttons; `frame()`→tick gate
  freezes): **red today, by the live L1 bug** (tick drains behind
  pause/title/over, `tickgate §1`). It turns green exactly when tickgate S3
  lands — that red→green flip *is* the lane proof the brief asks for. Record
  the pre-S3 red as baseline evidence, never as a runner defect.

Two NO-GOs: (1) **not** a `web/*_test.html` synthetic page — those never load
`game.js`/GLB/rigs by definition (`testpages` Glossary), and this test needs
real rider rigs + mode machine; it belongs in the `index.html` lane
(`testpages` slice L) beside the future runner. (2) **not** wall-clock-only:
a paused page with throttled RAF hashes invariant trivially under *any*
freeze (or none) — false-green. The synchronous manual lane is the primary
evidence; wall-clock is secondary and must pass a must-change control (§5).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Pose hash | Digest over one rig's bone `matrixWorld` elements (canonical skeleton order), sampled read-only after a forced `updateMatrixWorld`. Equality = bound pose identical. Spec §3. |
| Manual lane | Runner-driven proof: synchronous in-page loop `mixer.update(0)` ×N between hash samples. RAF-independent. Green today. |
| Gate lane | Mode-driven proof: real button transitions (play→paused/title/over), wall-clock dwells 0.5/4/30 s, hash sampled across. Red until tickgate S3. |
| Tier A / Tier B | Exactness tiers (§3.4): A = bit-exact digest + `maxDelta===0` within one freeze (the invariance assert). B = epsilon equivalence across *different binding paths* (swap-restore vs resume tick), `maxDelta≤1e-6`, cubic-caveat carve-out. |
| Baseline bind | The one `update(0)` (manual) or ≥2 RAFs (gate) allowed to bind a just-mutated pose *before* the baseline hash is taken. Asserts start at sample 2 (§4, trap P4). |
| Cubic census | Runtime enumeration of every rider clip track's interpolation (`getInterpolation()` + GLTF-cubic flag, §6). Settles update0-U3 empirically; GLB bytes are not in this checkout (§2). |

## 1. Current probe audit (HEAD `52dbde2`, `web/game.js` unless noted)

### 1.1 What exists today — more than the brief assumes

| Surface | Evidence | Usable by runner today? |
|---|---|---|
| `__rsw = {renderer, scene, camera}` | `:271` | Yes — scene/canvas reach. |
| `__rsw.rigs`, `.state`, `.player`, `.input` (live object refs) | `:2436-2439` (`Object.assign`), re-asserted `:5401` | **Yes.** Rig mixer/actions/timers and `state.mode` are reachable/mutable from `evaluate` without any new seam. |
| `__rsw.startEmote` | `:1431` ("headless probes force emotes") | Yes — mid-crossfade fixture entry (`startEmote` guards play-only `:1421`, `playClip` `:1422`). |
| `__rsw.setRiderVariant` + `.riderTemplates` + `.riderVariant` | `:1250-1251`, `:1249`, write `:1201` | Yes — swap fixture + cubic census source (§6). |
| `__rsw.pedestrians` | `:1909` (refresh `:2026`) | Yes — ped control row. |
| DOM mode transitions | pause btn `:4112`, resume `:4105`/`#resume-btn`, quit `:4109-4110`, play/free `:4103-4104`; `document.hidden` auto-pause `:4117` | Yes — gate lane drives real paths; no new exposure needed. |
| `pauseGame/resumeGame/quitToTitle/finishRun/startRun/playClip/setVeh` as functions | defs `:6025/:6037/:6057/:6077/:5847/:1154`, `setVeh` internal | **No direct exposure** — reachable only via DOM/keys, or indirectly (`state.mode` is a live ref, but writing it bypasses `pauseGame` side-effects `:6025-6035` — flagged per-scenario, §4). |

### 1.2 What does not exist — the additions this design needs

| Gap | Evidence | Consequence |
|---|---|---|
| No `rigState()`, no pose hash, no bone sampling | grep `rigState\|poseHash\|boneMatrix` over `web/game.js` = 0 (only `getWorldPosition` for wheels `:1057`) | update0 U-S2 / mixerleaks M3 proposals unlanded. Hash must be built (in-page, §3). |
| No `update(0)` gate (tickgate S3) | grep `update(0)` over `web/` = 0; tick body `:1437-1498` unchanged shape, guard `:1439`, update sites `:1448/:1456/:1463/:1497`; sole caller `frame()` `:6994` unconditional after play-gated `update(dt)` `:6993` (gate `:6204-6205`) | Gate lane red today (L1). Manual lane unaffected. |
| Rig object drops `riderClone` | `buildGlbRider` returns it `:985`; `makeGlbRig` keeps only `{rider, mixer, actions}` `:1101-1103`, rig literal `:1108-1109`; swap restore likewise `:1187-1189` | Runner cannot ask a rig for its skeleton directly; must traverse `rig.rider` to first `isSkinnedMesh`. Fragile — motivates the in-page seam (§3.1) caching by rider identity. |
| No frame counter on `__rsw` | `frame()` `:6984-7007` exposes nothing | Gate lane cannot *prove* a frame ran during a dwell → must-change control instead (§5, row 0). |
| Rider GLBs absent from this checkout | `web/` has no `assets/` dir (junction listing; `RIDER_VARIANTS` files `assets/player/player_*.glb` `:926-930` are gitignored/not staged here) | Cubic census **cannot** be settled from repo bytes in this lane — runtime census (§6) in an environment where assets are staged is mandatory. Runner must assert GLB rig present (`rig.glb && rig.mixer`) else lane-invalid red, never skip-green (§5). |

### 1.3 Mode-machine anchors (current lines, for fixture drivers)

`state.mode='loading'` init `:107-108` → `'title'` at boot `:7064` ·
`pauseGame→'paused'` `:6031` · `resumeGame→'play'` `:6052` (compare-origin
return to title/over `:6044-6050`) · `quitToTitle→'title'` `:6068` ·
`finishRun→'over'` `:6080` · compare forces `'paused'` from play/title/over
`:2816-2822` (origin saved `:2814`). Every non-`play` value is gate-lane
territory; compare is `'paused'` + overlay state, not a fifth mode.

## 2. Scoring the brief's axes before the spec

- `1/60/3600 update(0)` calls × `0.5/4/30 s` pauses (from update0 §6): keep
  both axes, **but split by lane** — call-count axis belongs to the manual
  lane (synchronous, RAF-independent); wall-clock axis belongs to the gate
  lane. Conflating them (sleep-then-sample in manual lane) reintroduces the
  RAF false-green.
- "Bone world matrices sampled how?" → §3: canonical `skeleton.bones` order,
  `matrixWorld.elements` after forced `rig.root.updateMatrixWorld(true)`,
  cached bone list per rider identity, layout digest to catch remaps.
- "Where does the test live?" → §7: inert seam in `game.js` + committed
  `tools/run_posehash.py` (new index-lane runner, testpages §3 pattern);
  explicitly *not* a synthetic `*_test.html`, *not* pytest-`tests/`.

## 3. Hash spec (proposal — PH-S1 seam, inert, probe-only)

### 3.1 Seam surface (the only `game.js` addition)

```js
// Probe-only (no gameplay call sites): pose-invariance evidence for tickgate S3.
window.__rsw.rigState = (type) => { /* §3.5 fields, pure read */ };
window.__rsw.poseHash = (type) => { /* §3.2–3.3, pure read */ };
```

~40 lines beside the existing `__rsw.rigState`-adjacent exposures
(`:1250-1251`, `:1431`). No call from `tickPlayerAnimations`/`frame` — the
seam must be incapable of masking the gate it measures (risk P3).

### 3.2 Bone enumeration (canonical, cached)

1. Target rig = `rigs[type || player.vehType || player.type]`; if
   `!rig || !rig.mixer || !rig.rider` → `{error:'no-skeleton-rig'}`.
2. Traverse `rig.rider`; take the **first** `isSkinnedMesh` with
   `skeleton.bones.length>0`; canonical list = that `skeleton.bones`
   (template order preserved by the remap at `:956-958`). Cache in a
   `WeakMap` keyed by `rig.rider` — `swapRiderVariant` replaces
   `rig.rider` (`:1187`), so the cache self-invalidates on swap; never key
   by rig *type* (that would serve a stale skeleton across variants).
3. Record `layout` = FNV-1a over bone names joined `\n` (§3.3). Every sample
   returning a different layout than baseline = FAIL `layout-changed`
   (remap/order drift), distinct from pose drift.
4. Census cross-check (row C2, §6): every other skinned mesh's bone-name
   list must equal canonical; mismatches recorded, not fatal to v1.

Why first-skeleton order, not name-sorted: sorting would hide a remap that
reorders bones (layout digest catches it precisely because order is part of
the sample). Why all bones, not a subset: update0 proposed "fixed subset";
with unknown bone counts (GLB absent here) a subset risks missing the one
bone a clip moves. Full-skeleton cost is trivial at test scale (one rig,
thousands of samples worst-case = bones×16 float reads in-page).

### 3.3 Sampling + digest (pure read — must not bind)

```js
function poseHash(type) {
  const rig = /* §3.2 target */; const bones = /* §3.2 cached */;
  rig.root.updateMatrixWorld(true);          // locals→world recompose; writes NO mixer state
  const dv = new DataView(new ArrayBuffer(8)); let h = 0x811c9dc5;
  const elements = [];
  for (const b of bones) {
    const e = b.matrixWorld.elements;
    for (let i = 0; i < 16; i++) {
      let v = e[i] === 0 ? 0 : e[i];          // normalize −0
      elements.push(v);
      dv.setFloat64(0, v, true);              // little-endian, endian-independent
      const u = dv.getUint32(0, true) ^ dv.getUint32(4, true);
      for (let k = 0; k < 4; k++) { h ^= (u >>> (8*k)) & 0xff; h = Math.imul(h, 0x01000193); }
    }
  }
  return { hash: ('0000000' + (h >>> 0).toString(16)).slice(-8),
           layout, bones: bones.length, elements };
}
```

Rules: (a) `poseHash` **never** calls `mixer.update` — binding is the test's
act (manual loop) or the gate's act (frame), never the sampler's; (b)
`updateMatrixWorld(true)` is safe because it recomposes from locals the
mixer already wrote and `renderer.render` does the same every frame
(`:7001`); (c) digest is FNV-1a-32 over float64 bit patterns — non-adversarial
test evidence, collisions acceptable, `elements` returned alongside so the
runner can compute deltas the digest cannot express.

### 3.4 Tolerance — two tiers, never one epsilon everywhere

| Tier | Comparison | Assert | Justification |
|---|---|---|---|
| **A (invariance)** | Samples within one freeze: manual `update(0)`×1/60/3600, gate dwells 0.5/4/30 s | `hash` equal **and** `maxAbsDelta === 0` (`−0` normalized) vs baseline sample | update0 §2.1: `apply()` change-detection makes calls 2..N no-write when inputs unchanged. Same engine/session ⇒ bit-exact is the honest bar; any nonzero delta is drift with magnitude attached. |
| **B (equivalence)** | Same pose via different binding paths: swap-restore bind vs one resume `dt>0` tick (row 4); crossfade-resume continuity | `maxAbsDelta ≤ 1e-6` → pass; `>1e-6` → fail *unless* cubic caveat (§6) applies → `pass-cubic-caveat` + recorded delta | Different code paths (fresh-action endings, accumulation order) may legitimately differ at float32-source precision. 1e-6 (≪1 mm at metre scale) separates float noise from cubic-endings divergence, which is expected ≫1e-6 in edge segments. |
| — | Across sessions/devices/browsers | **Tier B only, never A** | Digest equality across engines is not a claim this test makes. |

Quantized hashing (round-then-hash) is explicitly rejected for Tier A: it
would mask sub-quantum drift — the exact failure class under test.

### 3.5 `rigState()` fields (extends mixerleaks M3 / update0 U-S2)

Per rig (default current): `{type, mode: state.mode, currentAnim,
mixerTime: rig.mixer?.time, timers:{emoteT,bailT,ollieT,idleT,pendingVictory},
actions:{name:{time, timeScale, paused, enabled,
weight: a.getEffectiveWeight(), loopCount: a._loopCount}}}`. Pure read;
`_loopCount`/`getEffectiveWeight()` are r169 internals already cited by
update0 §2 — acceptable probe-only exposure, vendored three untouched.

## 4. Scenario matrix (per mode transition)

Fixture drivers: modes via DOM buttons (`#pause-btn` `:4112`, `#resume-btn`
`:4105`, `#quit-btn` `:4109`, `#play-btn` `:4103`) — real paths. Direct
`__rsw.state.mode=` writes allowed **only** where flagged `probe-write`
(isolation of the gate from panel side-effects is itself a variable under
test). `state.time` write for the `over` fixture via live `__rsw.state`
ref (`:2437`). Call axes: manual lane `n∈{1,60,3600}` synchronous;
wall axis gate lane `dwell∈{0.5,4,30}s`. Baseline-bind (§Glossary) precedes
every row; asserts compare sample₂..N vs baseline (Tier A) unless noted.

| Row | Transition / fixture | Lane | Asserts (hash primary, `rigState` secondary) |
|---|---|---|---|
| 0a | **Must-change control:** play, `CarDrive`/`SkateGlide` rolling, dwell 0.5 s | Gate | Hash **must differ** from t₀ (Tier A inequality). Unchanged ⇒ RAF never ran ⇒ whole gate-lane run invalid (abort red, not green). |
| 0b | **Sensitivity control:** paused fixture pose, probe-write `action.time += 0.1`, one manual `update(0)` | Manual | Hash must differ (chosen clip/time must be moving; retry at another `time` offset if flat segment). Proves sampler sees bound pose. |
| 1 | **Clean freeze ×3 rigs:** car `CarDrive`; bike `BikePedal` standstill (`timeScale=0` `:1492`) **and** rolling; skate `SkateGlide` + standstill `Idle`/`IdleLook`. play→pause→resume | Manual (pre-S3) + Gate (post-S3) | Tier A at 1/60/3600 and 0.5/4/30 s in `paused`; repeat dwell in `title` (row 5 path) and `over` (row 5). `rigState`: all `time`/timer fields invariant; resume advances `time` within 1 tick. |
| 2 | **Mid-crossfade pause→resume:** `startEmote('EmoteWave')` (`:1431`) from locomotion; pause at measured δ≈0.05/0.075/0.149 (confirm via `getEffectiveWeight()` pair summing ≈1 at frozen weights δ/0.15, 1−δ/0.15); chained A→B→C variant (emote→bail-entry shape) | Manual + Gate | Tier A across all dwells (ghost blend held — update0 U1, recorded screenshot `posehash_xfade_*.png` for boss accept). Resume: weights slide, prev `enabled=false` within `0.15−δ`+1 tick; Tier B continuity vs uninterrupted-crossfade reference (same δ, no pause): `maxDelta≤1e-6` at matching post-resume sample. |
| 3 | **Boundaries (probe-writes only):** `action.time ∈ {duration, duration−0.001, duration+0.5, 0}`; pause at δ=0.15 exactly | Manual | No `loop` event under `update(0)`×60, `time`/`_loopCount` held (update0 §2.3 table); δ=0.15: next weight 1, prev weight 0 but still `enabled` (bookkeeping assert — pose-identical, flag differs). Resume: wrap fires exactly once where applicable. |
| 4 | **Swap-while-paused + endings:** pause → `setRiderVariant` (`:1250`) each variant → sample at restored `time` incl. edge-segment times `{0, ε, mid-first, mid-last, duration−ε}` via probe seeks on new rig; `setVeh` cycle via `[data-v]` clicks while paused | Manual + Gate | First gate/manual frame binds restored pose (hash == Tier-B vs same action/time bound by one `dt>0` tick, subject to §6 caveat). Tier A ×3600 on the swapped rig. Resume: predicate-correct within 1 tick (`BikePedal` TS rewritten `:1492`; `prevTS=0` drop `:1195` may show 1-frame Tier-B delta on exactly the resume frame — record, don't fail: it's mixerleaks L2, owned by resetplay S2). |
| 5 | **Title idle + over:** boot-title dwell (mode `:7064`, hash stable 0.5/4/30 s — title backdrop pose); play→`quitToTitle` mid-emote; `over` via `state.time` shrink → `finishRun` (`:6080`) mid-emote/mid-crossfade. Mid-**bail** over: only if a bail fixture becomes reachable headlessly (bail() not exposed today — mark optional/manual-overlay, do not fake it) | Gate (+manual mirror) | Tier A in `title`/`over` dwells; camera motion (compare orbit row 6) does not move hash. `startRun` after: frame-1 hash equals fresh predicate pose, timers 0 (resetplay S4 — cross-check, not this lane's assert). |
| 6 | **Compare-as-paused:** `compareSpot` entry (`:2816-2822`) from play and from title; orbit/advance stations | Gate | Tier A while camera moves; resume returns to origin mode (`:6044-6050`) with tick gated throughout (hash invariant across the round trip). Ghost-blend capture here is the U1 boss-decision evidence (panel-less context). |
| 7 | **Ped control:** ped ≥2.5 m and <2.5 m from player across pause/resume (`:2038-2042` skip-freeze, caller-gated `:6204-6205`⇒`updatePedestrians`) | Gate | Rider hash invariant (rows 1–2 running concurrently); ped `rigState`-equivalent fields unchanged (`paused===false`, `timeScale===PED_TS`); ped pose hash (same §3 sampler over ped skeleton via `__rsw.pedestrians` `:1909`) Tier-A across pause. No `update(0)` involved — proves S3 doesn't disturb the shipped freeze. |
| 8 | **Loading / no-rig:** sample before GLB rigs land; procedural fallback rig (`mixer=null` `:1096`) | Both | `poseHash` returns `no-skeleton-rig` (never throws, never dereferences null mixer — tickgate §2.1 guard order `:1439`); runner records `skip-no-glb` **only** for this row; rows 0–7 with no GLB rig = lane-invalid red (§5). |

## 5. Proof bar

Seam: PH-S1 (§3.1). Zero console/page errors, clean HUD error line (repo
rule). Runner: `tools/run_posehash.py` (§7), JSON per-row
`{row, lane, status, hash0, hashN, maxDelta, dwell, calls, detail}` + exit
code. **Headless alone ≠ acceptance**: rows 1–2 repeated by touch at
390×844 (pause/resume gestures, 0.5/5/30 s dwells, chase+side captures)
before PH-S4 is called done — inherited repo phone rule, not re-litigated.

1. **Row 0 controls first, always.** 0a must-change and 0b sensitivity must
   pass before any invariance row is read; a run failing either control is
   `invalid`, exit ≠0, no green claims downstream.
2. **Manual lane (pre-S3 bar):** rows 1–4, 7(manual mirror), 8 green at
   1/60/3600 with Tier A; row 3 boundaries per update0 §2.3; census (§6)
   recorded. This bar is achievable at `52dbde2` + PH-S1/PH-S2 only.
3. **Gate lane (S3 acceptance bar):** rows 1, 2, 5, 6, 7 green via real
   button transitions at 0.5/4/30 s **after** tickgate S3; the same run
   recorded **red** against pre-S3 HEAD (baseline capture attached to the
   S3 commit). Row 2 resume-side prev-disable timing + Tier-B continuity
   included. `document.hidden` auto-pause (`:4117`) exercised once in
   row 1 (emulate visibility change) — dwell via API, not OS, noted.
4. **Negative controls (runner must FAIL loud):** (a) scratch-move one bone
   local via probe write → row 1 hash changes (sampler sensitivity in the
   real rig, complements 0b); (b) run gate lane with S3 deliberately
   reverted in scratch → rows 1/5 red, manual lane still green (lane
   independence proof); (c) `poseHash` on procedural/no-GLB rig → row 8
   skip only, rows 0–7 invalid-red.
5. **Determinism:** two consecutive manual-lane runs give identical
   statuses and identical Tier-A deltas (0); wall durations may vary.
   Cross-run/cross-device digest equality is **not** asserted (§3.4).

Skipped/not checked in this design lane: any live run (CLOUD/LIGHT — no
browser opened); whether staged deploy assets include all 5 rider variants'
GLBs (environment prerequisite, §1.2); additive-blend clips (none in audited
paths — update0 §6 note carries over); ped-template cubic census (peds never
swap/fade — census is rider-only, §6).

## 6. Cubic-track empirical row (settles update0-U3 without GLB bytes)

GLB JSON cannot be inspected in this checkout (`web/assets/` absent, §1.2),
so the census runs **in-page at runtime** where templates are loaded:

```js
// runner evaluate (probe-write-free, pure read via __rsw.riderTemplates :1251)
for (const [v, tpl] of Object.entries(__rsw.riderTemplates)) {
  for (const clip of tpl.animations || []) {
    for (const t of clip.tracks) {
      const gltfCubic = !!t.createInterpolant?.isInterpolantFactoryMethodGLTFCubicSpline; // three.module.js:42521
      const interp = t.getInterpolation(); // 2300 discrete / 2301 linear / 2302 smooth (:43199-43217)
      tally(v, clip.name, t.name, interp, gltfCubic);
    }
  }
}
```

Rows: **C1** census table `{variant, clip, track, interp, gltfCubic}` +
aggregate counts — output artifact, not pass/fail. **C2** track-target
coverage: every track's target node name (prefix before `.`) resolves in the
cloned rider and is in the canonical bone set (§3.2); non-bone targets, if
any, are listed — v1 hash covers bones only, so a non-empty C2 list is a
recorded hash-blind-spot requiring a §3.2 extension (sampled-node union)
before gate-lane green is claimed for affected clips (risk P2).
**Decision rule:** C1 cubic count = 0 ⇒ U3 closed trivially, row 4 Tier B
strict. Count > 0 ⇒ row 4 edge-segment samples mandatory and Tier-B
`pass-cubic-caveat` (§3.4) applies only at first/last-segment sample times
on cubic-bearing clips; interior/keyframe samples remain strict.

## 7. Where the test lives + slice order vs tickgate S3

**Home (verdict):** PH-S1 inert seam in `web/game.js` (§3.1) +
**`tools/run_posehash.py`** — a new committed index-lane runner reusing the
proven `testpages` §3.1 pattern (one `ThreadingHTTPServer` on repo root,
ephemeral port, Playwright Chromium/SwiftShader, fresh context, hook polls
not sleeps, JSON + screenshots-as-evidence, browser killed in `finally`).
Explicitly **not** `web/*_test.html` (synthetic pages never load the game —
a pose-hash page would have to load all of `index.html`, i.e. it would stop
being a testpage and start being this runner's lane; `testpages` slice L
already reserves that slot: "separate `index.html` load-gate lane… never
conflated"). If/when `tools/run_testpages.py` lands (slice S, not yet
present — glob verified), `run_posehash` merges as its `--lane posehash`
index list rather than growing a second server/browser stack; until then
standalone is the smaller honest slice. Phone rows (§5) stay manual-overlay
captures, per repo rule.

| Slice | Content | Order / gate |
|---|---|---|
| **PH-S1** | Probe seam only: `__rsw.rigState` + `__rsw.poseHash` (§3). Inert, no gameplay call sites, own commit. | Independent — land anytime; prerequisite for everything below. Revertible alone. |
| **PH-S2** | `tools/run_posehash.py --lane manual` (rows 0b, 1–4 manual, 8) + census C1/C2 + JSON contract. Green expected at HEAD+PH-S1 (§5.2). | After PH-S1. **Before tickgate S3** — de-risks S3 by proving update0 semantics empirically while the gate is still proposal. |
| **PH-S3 (= tickgate S3)** | The one-line gate (`tickgate §2.1`, after resetplay S1/S2 per `tickgate §6` — unchanged at `52dbde2`: `playClip` noop `:1156`, swap truthy `:1195`). | Lands with pre-S3 gate-lane **red baseline** attached (§5.3). Pose-hash does not move; S3 is not re-specified here. |
| **PH-S4** | `tools/run_posehash.py --lane gate` (rows 0a, 1, 2, 5–8) + phone 390×844 rows 1–2. Green = S3 acceptance. | After PH-S3. Downstream clipreuse seek-hold / photpose M6 rows (update0 row 6, paused-flag-under-`update(0)`) append here post-S3, gated on this bar staying green. |

Each slice independently revertible; PH-S1/S2 reverting leaves gameplay and
the S3 line untouched. Do **not** fold PH-S1 into the S3 commit — a probe
that cannot be reverted alone cannot be trusted to have not masked the gate.

## 8. Top risks

| # | Risk | Sev | Mitigation in this design |
|---|---|---|---|
| P1 | **Wall-clock false-green:** RAF throttled headless ⇒ nothing ticks ⇒ hash invariant under any (or no) gate. | **High** | Manual lane primary (§2); row 0a must-change aborts the run `invalid` if frames didn't run; gate lane never standalone evidence. |
| P2 | **Hash blind spot:** animated non-bone nodes (props, morphs) not in `skeleton.bones` move invisibly to the hash. | Medium | C2 coverage census (§6) must be empty-of-non-bone-targets before gate-lane green; else extend §3.2 sampled set (bones ∪ track-target nodes) as PH-S1b. |
| P3 | **Sampler masks the gate:** if `poseHash` ever called `mixer.update` (or development convenience added a bind), gate lane would pass with S3 absent. | Medium | §3.3 pure-read rule + negative control §5.4(b) (reverted-S3 scratch must go red in gate lane, stay green manual). |
| P4 | **Baseline-bind trap:** first sample after mutation is stale (unbound locals); asserting from sample 1 manufactures false drift (or hides the swap-restore bind row 4 exists to prove). | Medium | Baseline-bind protocol (§Glossary, §4 preamble): one bind allowed pre-baseline, asserts from sample 2; row 4 additionally asserts bind *happened* (hash ≠ pre-swap hash at restored time where pose differs). |
| P5 | **δ raciness:** SwiftShader frame dt ≫ real ⇒ crossfade overshoots the 0.15 s window between `startEmote` and pause click; fixture never lands mid-fade. | Medium | Confirm δ by weight readback (`rigState`), accept recorded actual δ in {0.03…0.15} band, retry ≤5×, else `fixture-fail` not pass. Manual lane can set `mixer.time` deterministically via probe-write for exact-δ rows 2–3. |
| P6 | **Asset environment:** runner served from a checkout without `web/assets/player/*.glb` (this junction) silently falls back to procedural rigs → every row vacuous. | **High** (process) | PH-S2 precondition assert: current rig `glb && mixer` + census C1 non-empty, else lane-invalid exit 2 (harness/env), distinct from test-fail exit 1. Stage assets in the run env; record asset presence in JSON header. |
| P7 | **Mid-bail `over` fixture unreachable headlessly** (bail entry not exposed) tempts faking row 5. | Low | Row 5 marks mid-bail `over` optional/manual; emote/crossfade `over` fixtures carry the mode-transition claim. Never probe-write `bailT` to simulate — that tests the write, not the path. |
| P8 | **Line drift** — anchors already moved since tickgate (`frame` caller 6974→6994). | Low | This doc pins `52dbde2`; patcher re-greps `tickPlayerAnimations\|playClip\|__rsw.rigState\|compareSpot` (PH-S1) before applying. |

End: skipped/not checked — no browser run, no code changed, no GLB bytes
available in-junction (census is runtime by necessity, §6); three.js read
only at the interpolation-detection sites cited. Risk to know: PH-S2's
"green today" expectation for the manual lane rests on update0 §2's
source trace, not an executed run — if row 1 manual fails at Tier A, the
delta magnitudes in JSON (not just red/green) are the diagnosis input, and
update0's change-detection model (§2.1) is what gets re-examined first.

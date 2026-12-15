# SWARM3 — POSE-HASH PROBE SEAM (PH-S1) implementation spec (2026-12-14)

Scope: junction `rogersville-world/` only. Game HEAD `52dbde2` + boss batch4
uncommitted in `web/game.js` (verified this pass: `pendingDawn` `:4767`,
`dawnWarned` `:4768`, governor `govLampOff` `:2196` — dawn/lamp only, no rig or
probe lines touched; their insertions above `:864` are why every anchor below
is a *current working-tree* line, drifted from the earlier
`SWARM3_20261214_posehash.md`). CLOUD/LIGHT: **no browser, no code edits** —
all snippets are diff-ready proposals, NOT applied. This spec narrows the
earlier posehash design doc to the one landable seam: PH-S1.

## Verdict: GO — land PH-S1 as an inert, probe-only seam in its own commit

Add exactly two `__rsw` functions (`rigState`, `poseHash`) after
`tickPlayerAnimations` (`web/game.js:1452-1513`), ~60 lines, zero gameplay
call sites. FNV-1a-32 over skeleton-bone `matrixWorld` after a forced
`rig.root.updateMatrixWorld(true)`, bone list cached in a `WeakMap` keyed by
`rig.rider`, layout digest catching remaps. The seam is incapable of masking
the gate it measures: it never calls `mixer.update`. Manual lane (runner calls
`mixer.update(0)` directly on the exposed rig) is **green-expected at
HEAD+batch4+PH-S1 with no other change** — `tickPlayerAnimations`'s own
`dt<=0` guard (`:1454`) is bypassed by the runner, not by game code. Gate lane
stays red until tickgate S3 (PH-S3 here) by design.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Pose hash | FNV-1a-32 digest over every canonical bone's `matrixWorld.elements`, each element canonicalized (§4.3) before hashing. Returned site-side only on probe call. |
| Layout digest | FNV-1a over canonical bone names in skeleton order. Changes ⇒ remap/reorder, distinct from pose drift. |
| WeakMap cache | `rig.rider → {skeleton, bones, layout, skinned, otherDiff}`, built by one traverse per rider identity; self-invalidates on swap (§4.2). |
| Manual lane | Runner-driven proof: synchronous `rig.mixer.update(0)` ×N in-page between `poseHash` samples via the exposed `__rsw.rigs` ref. RAF-independent, green today. |
| Gate lane | Mode-driven proof through real buttons/`frame()`; red until tickgate S3 lands (PH-S3). |
| Tier A / Tier B | A = within one freeze: raw `maxAbsDelta===0` **and** hash equal (rounding can never mask, §4.3). B = across binding paths: `maxAbsDelta≤1e-6`, hash-equal-or-delta-fallback. |

## 1. Rig/probe audit (current working tree, `web/game.js` unless noted)

| Surface | Evidence | Consequence for the seam |
|---|---|---|
| `window.__rsw = {renderer, scene, camera}` | `:286` | Seam attaches here at load; no new namespace. |
| `__rsw.rigs` (live object ref) + `.state/.player/.input` | `:2451-2454` | Runner can drive `rigs[type].mixer.update(0)` directly — required, since the tick guard `:1454` (`dt<=0` returns) makes `tickPlayerAnimations(0)` a no-op by design. |
| `rigs` table, procedural first | `:864-870`, variant fill `:924-926` | Procedural rigs have **no** `mixer`/`actions` (return `:861`); seam must return `{error:'no-skeleton-rig'}`, never throw. |
| `cloneSkinnedScene` remap | `:965-976` (bones repointed by name `:971`, new `Skeleton` `:972-973`) | Canonical bone list = `skeleton.bones` array order; template order preserved. Replaces the whole array → seam's identity check catches any later remap (§4.2). |
| `buildGlbRider` returns `riderClone` | `:988-1000` (`{rider, mixer, actions, riderClone}` `:1000`) | The clone exists at build time only… |
| …but rigs drop it | `makeGlbRig` keeps only `rider/mixer/actions` from `built` `:1115-1118`; rig literal `:1123-1124` has no `riderClone` field (same drop in swap, `:1200-1204`) | **No rig exposes its skeleton.** Seam must traverse `rig.rider` to the first `isSkinnedMesh` and cache — exactly per brief. (Prior doc cited `:1108-1109`; batch4 drift moved it.) |
| `swapRiderVariant` | `:1188-1218`: stops old mixer `:1198`, removes old rider `:1199`, assigns **new** `rig.rider` Group `:1202` + mixer/actions `:1203-1204`, replays clip `:1206-1210` | New rider identity per swap ⇒ WeakMap-by-rider self-invalidates; never key by rig type. |
| `initPlayerVehicles` rig replacement | `rigs[type] = fresh` `:1160` | Same: fresh rider Group ⇒ fresh cache entry, old GC'd. |
| `tickPlayerAnimations` | `:1452-1513`; guard `:1454`; sole caller `frame()` `:7038`, unconditional after play-gated `update(dt)` `:7037` | Gate lane red today (L1, tickgate doc). Seam must not be called from here or `frame()`. |
| `__rsw.startEmote` / rider-variant exposures | `:1446`, `:1264-1266` | Fixture entry points already exist; seam sits beside them in spirit, placed after the tick (§3). |
| `rigState`/`poseHash`/`update(0)` today | grep over `web/game.js` = 0 hits; `tools/` + `tests/` = 0 | Greenfield seam; PH-S2 runner is also new. |
| Rider GLBs in this checkout | `RIDER_VARIANTS` `:940-946` files are gitignored; no `web/assets/` here | Seam must degrade to `no-skeleton-rig`; PH-S2 must treat missing GLB rig as lane-invalid, not skip-green (prior doc P6). |

## 2. What PH-S1 is not

Not the gate (tickgate S3, PH-S3), not a runner (PH-S2), not a synthetic
`*_test.html` page, not a pose-normalization feature. It changes no gameplay
path: if deleted, the game is byte-identical in behavior.

## 3. Seam placement (diff-ready)

Insert **one block immediately after `tickPlayerAnimations`** — after its
closing brace `:1513`, before the Kenney-cars banner `:1515`. Anchor context
at apply time (re-grep `tickPlayerAnimations` first; batch4 may move it):

```diff
   rig.mixer.update(dt);
 }
 
+// …PH-S1 seam (§4, ~60 lines)…
+
 // ------------------------------------------- the Kenney cars (CC0, GLB) ------
```

Why there: `rigs`/`player`/`state` are all in scope, the block is cohesive
with the tick it observes, and it is far from `frame()` (`:7028`) so no
accidental per-frame call site is plausible. Rejected: beside
`__rsw.setRiderVariant` (`:1265`) — also works, but splits probe code from
the animation tick it exists to measure.

## 4. Seam spec

### 4.1 Surface (the entire diff)

```js
window.__rsw.rigState = rigState;   // pure read, §4.4
window.__rsw.poseHash = poseHash;   // pure read, §4.3 — never calls mixer.update
```

### 4.2 Bone enumeration + cache (traverse once per rider)

1. Target = `rigs[type || player.vehType || player.type]`; if
   `!rig || !rig.mixer || !rig.rider || !rig.root` → `no-skeleton-rig`.
2. Cache key = **`rig.rider` identity** in a `WeakMap`. Hit valid only if
   `hit.skeleton.bones === hit.bones` (array identity) — a remap through
   `cloneSkinnedScene`-style replacement (`:972`) swaps the array and forces
   a rebuild. In-place mutation of the same array is not a real path (the
   remap runs once, at build, before first probe).
3. Miss ⇒ traverse `rig.rider`; canonical skeleton = **first**
   `isSkinnedMesh` with `bones.length>0` (rig templates are single-skeleton;
   `skinned` count + `otherDiff` bone-name mismatches recorded on the entry
   for the census, non-fatal in v1). Never sort bones — order is evidence
   (layout digest catches reorders precisely because order is sampled).
4. **Invalidation on swap, by construction:** `swapRiderVariant` assigns a
   new rider Group (`:1202`, built `:982`) and `initPlayerVehicles` a fresh
   rig (`:1160`); both miss the WeakMap, rebuild, and the old entry is
   garbage-collected with the old rider once the runner drops its refs.
   No manual `delete`, no version counters, no type-keyed staleness hazard.
   Explicitly forbidden: keying by rig *type* or variant letter.

### 4.3 Sampling + canonicalization (float rounding)

```js
const _poseCache = new WeakMap();
const _poseDv = new DataView(new ArrayBuffer(8));
function _poseFnvF64(h, v) {
  _poseDv.setFloat64(0, v, true);
  const lo = _poseDv.getUint32(0, true), hi = _poseDv.getUint32(4, true);
  for (let k = 0; k < 4; k++) { h ^= (lo >>> (8 * k)) & 0xff; h = Math.imul(h, 0x01000193); }
  for (let k = 0; k < 4; k++) { h ^= (hi >>> (8 * k)) & 0xff; h = Math.imul(h, 0x01000193); }
  return h;
}
function _poseLayout(bones) {
  let h = 0x811c9dc5;
  for (const b of bones) {
    const n = b.name || '';
    for (let i = 0; i < n.length; i++) {
      const c = n.charCodeAt(i);
      h ^= c & 0xff; h = Math.imul(h, 0x01000193);
      h ^= (c >> 8) & 0xff; h = Math.imul(h, 0x01000193);
    }
    h ^= 0x0a; h = Math.imul(h, 0x01000193);
  }
  return ('0000000' + (h >>> 0).toString(16)).slice(-8);
}
function poseHash(type) {
  const t = _poseTarget(type);
  if (!t) return { error: 'no-skeleton-rig' };
  t.rig.root.updateMatrixWorld(true); // forced recompose; writes no mixer state
  let h = 0x811c9dc5; const elements = [];
  for (const b of t.bones) {
    const e = b.matrixWorld.elements;
    for (let i = 0; i < 16; i++) {
      const raw = e[i];
      if (!Number.isFinite(raw)) return { error: 'nonfinite-bone' };
      elements.push(raw);
      let q = Math.round(raw * 1e6) / 1e6;   // canonical quantum: 1e-6
      if (q === 0) q = 0;                    // −0 → +0
      h = _poseFnvF64(h, q);
    }
  }
  return { hash: ('0000000' + (h >>> 0).toString(16)).slice(-8),
           layout: t.layout, bones: t.bones.length,
           skinned: t.skinned, elements };
}
```

Canonicalization rules (the contract the runner relies on):

- **Quantize to 1e-6 before hashing** (`Math.round(v*1e6)/1e6`, then float64
  little-endian bytes) — cross-binding-path float noise below 1e-6 cannot
  flip Tier-B equality. Absolute quantum ≪1 mm at metre scale.
- **−0 normalized** to `+0`; non-finite ⇒ loud `{error}`, never hashed.
- **Raw `elements` returned alongside**, and Tier A asserts on the *raw*
  delta (`maxAbsDelta===0`), so quantization can never mask sub-quantum
  drift within a freeze — the failure class under test. This resolves the
  prior doc's anti-quantization objection without giving up stability.
- Known edge: a value straddling a `.5e-6` rounding boundary can flip the
  hash at `maxDelta<1e-6` — Tier B therefore passes on *either* hash-equal
  or delta≤1e-6 (§Glossary). Within one freeze raw delta is 0, so Tier A
  never hits the boundary.
- `updateMatrixWorld(true)` on `rig.root` (not just `rig.rider`) so bone
  ancestor chains are fully recomposed; `renderer.render` does the same
  every frame (`:7045`). It writes no mixer/action state — binding remains
  the test's/gate's act, never the sampler's.
- Sample with the rig root transform held: `matrixWorld` includes vehicle
  world pose by design (per brief); within a freeze the root is static.

### 4.4 `rigState()` (pure read)

```js
function rigState(type) {
  const key = type || player.vehType || player.type;
  const rig = rigs[key];
  if (!rig) return { error: 'no-rig', type: key };
  const actions = {};
  for (const [n, a] of Object.entries(rig.actions || {})) actions[n] = {
    time: a.time, timeScale: a.timeScale, paused: a.paused, enabled: a.enabled,
    weight: a.getEffectiveWeight(), loopCount: a._loopCount || 0 };
  return { type: key, mode: state.mode, glb: !!rig.glb,
    currentAnim: rig.currentAnim || null,
    mixerTime: rig.mixer ? rig.mixer.time : null,
    timers: { emoteT: rig.emoteT || 0, bailT: rig.bailT || 0, ollieT: rig.ollieT || 0,
              idleT: rig.idleT || 0, pendingVictory: !!rig.pendingVictory,
              emoteName: rig.emoteName || null },
    actions };
}
```

No `no-skeleton-rig` error here — `rigState` is meaningful on procedural
rigs too (`mixerTime:null`, empty actions). `_loopCount` is a vendored-r169
internal: acceptable probe-only, `|| 0` fallback if absent.

### 4.5 Inert cost (the acceptance argument)

- **Per frame in normal play: exactly zero.** No call site in
  `tickPlayerAnimations`/`frame`/`update`; the only load-time cost is two
  function definitions + one `WeakMap` + one `DataView` allocation.
- **Per probe call:** one `updateMatrixWorld(true)` over the rig subtree +
  `bones×16` reads. First call per rider adds one traverse. Allocations are
  probe-lifetime only (the `elements` array exists for the runner's delta
  computation), never retained by the game.
- **Retained memory:** one cache entry per live rider (≤12 rig types),
  self-evicting via `WeakMap` on swap/replacement. Old riders/mixers are
  already discarded by `:1202`/`:1160`.
- Enforced by grep in PH-S1's own proof: `poseHash|rigState` appears only in
  the seam block + the two `__rsw` assignments.

## 5. Top risks

| # | Risk | Sev | Mitigation |
|---|---|---|---|
| R1 | Sampler masks the gate if a future edit adds `mixer.update` (or a call site in `frame`) | Med | §4.3 pure-read rule; PH-S3 negative control: with tickgate S3 reverted in scratch, gate lane must go red while manual lane stays green. |
| R2 | Rig root moves between samples ⇒ world-matrix hash changes with pose unchanged | Med | Freeze fixtures hold root static; must-change control (row 0a pattern) is the only moving-root row. Documented §4.3. |
| R3 | Rounding-boundary hash flip at delta <1e-6 | Low | Tier B dual condition (hash-equal OR delta≤1e-6); Tier A raw-delta assert unaffected. |
| R4 | Animated non-bone nodes (props/morphs) invisible to a bones-only hash | Med | `skinned`/`otherDiff` recorded at cache build; PH-S2 census lists non-bone track targets — non-empty ⇒ v1 hash blind spot must be closed before gate-lane green is claimed. |
| R5 | GLB rider assets absent in run env ⇒ procedural fallback, vacuous green | High (process) | PH-S2 precondition: current rig `glb && mixer` else lane-invalid exit, distinct from test-fail. |
| R6 | Baseline-bind trap: sample 1 after mutation is stale | Med | One bind (`update(0)` or ≥2 RAFs) allowed before baseline; asserts from sample 2 (prior doc protocol, unchanged). |
| R7 | Line drift at apply time (batch4 already moved anchors once; more slices landing) | Low | Re-grep `tickPlayerAnimations\|swapRiderVariant\|riderClone` before applying; anchor on the tick's closing brace, not absolute numbers. |
| R8 | `_loopCount` private-API drift across three upgrades | Low | Vendored r169 pinned; `|| 0` fallback; `rigState` remains useful without it. |

## 6. Slice order PH-S1 → S2 → S3

| Slice | Content | Gate |
|---|---|---|
| **PH-S1** | This seam only: §4 block in `web/game.js`, own commit, revertible alone. Proof: grep zero call sites; `rigState`/`poseHash` respond headlessly (`no-skeleton-rig` on procedural, real hash on GLB rig). | Land anytime, independent of tickgate. Do **not** fold into the S3 commit. |
| **PH-S2** | `tools/run_posehash.py --lane manual`: controls (must-change + sensitivity), rows 1–4 manual from the prior posehash doc (clean freeze ×3 rigs at 1/60/3600, mid-crossfade δ reads via `rigState` weights, boundaries, swap-while-paused), cubic/track census C1/C2, JSON `{row, lane, status, hash0, hashN, maxDelta, layout, detail}` + exit codes (0 pass / 1 fail / 2 lane-invalid). | **Green expected at HEAD+batch4+PH-S1** — manual lane bypasses the `:1454` guard via `__rsw.rigs`, no game change beyond PH-S1. Two consecutive runs identical Tier-A deltas (0). |
| **PH-S3** | Gate-lane acceptance, attached to tickgate S3 landing (one-line freeze in tick/`frame`, not re-specified here): `--lane gate` rows via real buttons at 0.5/4/30 s in paused/title/over/compare, pre-S3 red baseline recorded first, PH-S1 negative control (R1), phone 390×844 rows 1–2 per repo rule. | Done only when gate lane green post-S3 **and** the same lane was recorded red pre-S3. |

Each slice independently revertible; reverting S1/S2 leaves gameplay and the
S3 line untouched.

## 7. Proof bar

1. **PH-S1:** static grep (seam-only occurrences); headless smoke —
   `poseHash()` on a procedural rig returns `no-skeleton-rig` (never throws),
   `rigState()` returns the §4.4 shape; zero console errors.
2. **PH-S2 (manual lane green at HEAD+batch4+PH-S1 — the expected headline):**
   controls pass first (a run failing either is `invalid`, no downstream
   green claimed); Tier A at 1/60/3600 on car/bike/skate fixtures; layout
   stable across reads, changes only on variant swap (where pose-hash
   equality is Tier B at restored clip time); census artifact recorded.
   Determinism: two runs, identical statuses and Tier-A deltas.
3. **PH-S3:** gate lane red pre-S3 (baseline attached to the S3 commit) →
   green post-S3, including the reverted-S3 negative control going red again;
   phone 390×844 touch rows before S3 is called done.

Skipped/not checked: no live run (CLOUD/LIGHT); staged-asset presence in the
deploy environment; ped-skeleton hashing (v1 is rider-only — peds never
swap/fade); additive-blend clips (none in audited paths).

End: skipped — browser run, any code application. Risk to know: PH-S2's
"green today" rests on the prior doc's r169 source trace of `update(0)`
change-detection, not an executed run; if manual Tier A fails, the JSON
delta magnitudes are the diagnosis input and that source model is
re-examined first.

# SWARM3 2026-12-14 — Objective distance display: implementation spec

> Design only (cloud/light): no browser, no code edits, **diff snippets NOT
> applied**. Verified at junction HEAD `93fc92e` (`93fc92e5…`): `web/game.js`,
> `web/objectives.js`, `web/survival_hud.js`, `web/entrance.js:16-23`.
> Companions: `SWARM3_20261214_objhook.md` §3.2–3.3 (first both-sites pass —
> this spec supersedes its probe name/cache/raw-round details, §5), 
> `SWARM3_20261214_navigation.md` S1, `SWARM3_20261214_onboarding.md` M1.
> Brief refs shifted at HEAD: `:5556/:5557` = refresh site `:5556-5561`
> (hold branch `:5559`); `:6886` is exact.

## Verdict

**GO as one atomic slice — both HUD sites together, never one alone.**
`objectives.js` already computes distance and emits it 5 m-bucketed
(`web/objectives.js:38-46,84-89`); the shell discards it at the `onUpdate`
site (`web/game.js:6886` keeps only `{step,index}`, writes plain `step.text`
at `:6895`) and then overwrites the line every 200 ms at the refresh site
(`:5559-5561` re-reads `objectives.current()` and writes plain `step.text`).
Fixing only `onUpdate` therefore flashes `… · NNN m` for ≤200 ms, then the
plain text wins until the next bucket emit — sustained distance display
requires the same formatted line at **both** writers, from one shared
formatter, with raid-hold suppression at both. Ship format (navigation S1):
`<step.text> · <bucketed distance> m`; suffix on the step branch only.
New probe `__rsw.survivalObjDistance` (bucketed integer m, or `null`)
mirrors the displayed bucket at both sites so headless proof needs no DOM
scrape. Estimated diff: ~25 lines, `web/game.js` only, no `objectives.js`
or `survival_hud.js` change.

## Glossary (6)

- **Emit bucket** — `objectives.js` fires `onUpdate` only on target change
  or when `Math.floor(distance/5)` moves (`web/objectives.js:13,84-89`);
  there is no per-frame distance payload.
- **Flash** — a correct-looking line overwritten within ≤200 ms by the
  other writer (the refresh gate at `web/game.js:5546`). Any proof
  sampled <200 ms after an emit cannot distinguish flash from sustained.
- **Raid hold** — `raidObjectiveHold` (`web/game.js:4709`), set by the
  Golden/Dusk telegraphs (`:4924,4941`); while non-empty it owns the
  objective line until dawn/start clears it (`:5927,6447`).
- **Probe** — `__rsw.survivalObjDistance`: bucketed distance to the
  current step, `null` when no step/no finite distance. Display lag is
  impossible to hide from it; it is **not** suppressed by raid hold
  (display is, computation is not — §3).
- **Line budget** — chars the objective line may spend at 390 px before
  the 2-line clamp (`web/survival_hud.js:94`) eats the suffix (§4).
- **Refinement** — where this spec intentionally differs from objhook
  §3.2–3.3 (probe location/name, floor-bucketed display, recompute at the
  refresh site, hold guard at `onUpdate` too). Objhook's both-sites
  verdict stands; its `survival.objDistance` raw cache does not.

## 1. Both-sites audit (HEAD `93fc92e`)

Distance source is ready: `distanceTo` hypot (`web/objectives.js:48-50`),
emitted raw with a 5 m **floor-bucket emit gate** (`:44,85-89`); the
synthetic page already renders it (`web/objectives_test.html:119`).

| Writer | file:line | Writes today | In diff? |
|---|---|---|---|
| `onUpdate(step)` | `web/game.js:6886,6894-6896` | destructures distance away; `setObjective(step.text)` | **Yes — Site 1** |
| `updateSurvivalHud()` 200 ms refresh | `web/game.js:5543-5562` (gate `:5546`) | `setObjective(raidObjectiveHold \|\| step.text \|\| generic)` | **Yes — Site 2** |
| Golden telegraph hold | `web/game.js:4922-4925` | hold text, plain | No — correct as-is |
| Dusk telegraph hold | `web/game.js:4934-4942` | hold text (may be long, already clamped) | No — correct as-is |
| `onComplete()` | `web/game.js:6898-6903` | generic line; objectives then emits `null` step (`objectives.js:73`) which nulls the probe in Site 1 | No |
| `startSurvivalMode()` | `web/game.js:5936-5937` | `setObjective(first.text)` plain | No (transient ≤1 frame/≤200 ms — §2.3); probe reset only |

Why Site 2 must **recompute**, not only reuse Site 1's emitted value
(cache-only was objhook §3.3): after muted replay-restore
(`web/game.js:5886-5889`) `objectives.js` internal `lastBucket` holds the
replay leg's bucket (`objectives.js:79`), so the first live emit can be
bucket-suppressed and a cache can stay `null`/stale indefinitely at spawn.
One `Math.hypot(player.x-step.x, player.y-step.y)` per 200 ms tick
(player is the same object passed to `objectives.update` at `:6428`) is
the self-healing source; Site 1's emitted distance serves the immediate
write between ticks. Both bucket identically (floor), so the two writers
can never disagree in format (§2).

## 2. Spec per site (snippets NOT applied)

Shared decisions, both sites:

- **Format:** `step.text + ' · ' + bucket + ' m'`, exactly one space
  around `·`. No suffix when: no current step, non-finite distance, or
  raid hold active. Generic/night lines (`:5560-5561,6894,6900`) unchanged.
- **Bucket:** `Math.floor(distance / 5) * 5` — the same floor bucket as
  the emit gate (`objectives.js:85`). Displayed value therefore changes
  exactly when an emit fires (Site 1) and is stable under sub-5 m jitter
  at Site 2; error vs true distance is 0…−4.9 m (understates). Do not
  touch `objectives.js` bucketing in this slice.
- **Probe:** `window.__rsw.survivalObjDistance` = bucket (`number`,
  multiple of 5) or `null`. Set by the shared formatter at both sites;
  under raid hold the formatter still runs (probe-only, return discarded)
  so the probe stays live while the text stays clean.
- **Precedence unchanged:** hold > step > night/generic (`:5559-5561`).
  Step advance during hold still banks + toasts (`:6889-6896` logic) —
  only the line write is suppressed. Existing 200 ms cadence/gate and
  every-200 ms `setObjective` write pattern are otherwise untouched.

### 2.0 Shared formatter — insert before `updateSurvivalHud` (`web/game.js:5541`)

```js
// Objective line: step text + 5 m-bucketed distance (objectives.js emit
// bucket). Also publishes __rsw.survivalObjDistance (bucket or null) so
// headless proof reads the probe, not the DOM. Callers own raid-hold
// suppression: under hold, call for the probe and discard the text.
function survivalObjectiveLine(step, distance) {
  const bucket = step && Number.isFinite(distance) ? Math.floor(distance / 5) * 5 : null;
  if (window.__rsw) window.__rsw.survivalObjDistance = bucket;
  if (!step) return '';
  return bucket === null ? step.text : step.text + ' · ' + bucket + ' m';
}
```

### 2.1 Site 1 — `onUpdate` (`web/game.js:6886-6897`)

Destructure `distance`; probe assignment happens inside the formatter,
**after** the `objMuted` guard (muted replay emits step-centre distances
that must never reach the probe/display — refinement of objhook §3.2):

```js
onUpdate: ({ step, index, distance }) => {
  if (!survival || survival.objMuted) return; // muted during replay-restore
  const advanced = index !== survival.lastObjective;
  if (advanced) {
    survival.lastObjective = index;
    saveSurvivalStore({ objIndex: index }); // bank progress (incl. completion)
    syncVehButtons(); // chain completion may early-unlock the bike
  }
  if (!step) { survival.hud.setObjective('Survive the swarm — build and hold'); return; }
  if (raidObjectiveHold) {
    survivalObjectiveLine(step, distance); // probe-only under raid hold
  } else {
    survival.hud.setObjective(survivalObjectiveLine(step, distance));
  }
  if (advanced && step.hint) survival.hud.toast(step.hint, 3.6);
},
```

`!step` also covers completion: the formatter is not called, but the
trailing `emit(0)` (`objectives.js:73`) reaches this branch — probe must
be nulled here (one line before the `setObjective` above):
`if (window.__rsw) window.__rsw.survivalObjDistance = null;`
(`onComplete` at `:6900` needs no touch; it runs first, same stack.)

### 2.2 Site 2 — 200 ms refresh (`web/game.js:5556-5561`)

Replace only the final `setObjective` block; recompute from the live
player so spawn/restore/suppressed-emit cases are correct within one
tick of entering survival:

```js
const step = survival.objectives.current();
const swarm = survival.swarm;
const night = swarm && swarm.active;
if (raidObjectiveHold) {
  if (step) survivalObjectiveLine(step, Math.hypot(player.x - step.x, player.y - step.y)); // probe-only
  hud.setObjective(raidObjectiveHold);
} else if (step) {
  hud.setObjective(survivalObjectiveLine(step, Math.hypot(player.x - step.x, player.y - step.y)));
} else {
  if (window.__rsw) window.__rsw.survivalObjDistance = null;
  hud.setObjective(night ? 'Survive the night — ' + swarm.enemies.length + ' Hollow'
                         : 'Survive the swarm — build and hold');
}
```

### 2.3 Probe hygiene (not HUD formatting)

- `web/game.js:6909` beside `window.__rsw.survival = survival;`:
  `window.__rsw.survivalObjDistance = null;` (defined before any run).
- `web/game.js:5937` start site: leave `first.text` plain (distance is
  first known at the first live update, <1 frame later, or ≤200 ms via
  Site 2 — a ≤200 ms transient, not sustained), but add the same
  `…survivalObjDistance = null;` beside it so a re-entry never exposes
  the previous run's bucket between start and first tick.

## 3. Raid-hold suppression (both directions)

1. **Refresh site:** hold branch writes hold text verbatim — never
   `hold + ' · NNN m'` (the `:5559` precedence is the trap: appending
   inside the `:5559` expression suffixes the hold).
2. **`onUpdate` site:** today a bucket-cross/advance during hold
   overwrites the hold with plain step text for ≤200 ms (pre-existing
   reverse flash, `raidTelegraphTick` comment `:4916`). The guard in
   §2.1 removes it: bank/toast still happen, line write does not.
3. **Probe is deliberately not suppressed:** under hold, probe = live
   bucketed step distance. Proof §6-P3 asserts text-clean **and**
   probe-live, distinguishing "suffix appended" (fail) from "distance
   stopped" (also fail, different bug).

## 4. Survival HUD line budget at 390 px

CSS facts: `.sh-objective` width `min(68vw,520px)` desktop, `78vw` /
11.5 px at ≤520 px (`web/survival_hud.js:88,166`); 2-line clamp with
overflow hidden (`:94`); padding 6×12 (`:89`); top 92 px at ≤520 px
(`:166`, below clock panel — no new overlap).

At 390 px: content width = 0.78·390 − 24 ≈ **280 px**. Formatted lines
for the shipped steps (`web/game.js:6855-6863`), distances at leg start:

| Step | Text chars | Formatted | Chars | Bucket example |
|---|---|---|---|---|
| sign | 30 | `Pass the Rogersville town sign · 40 m` | 37 | spawn→sign 43.8 m → 40 |
| strip | 21 | `Reach the US-72 strip · 750 m` | 29 | sign→strip 753.4 m → 750 |
| hall | 34 | `Find a place to hole up: Town Hall · 105 m` | 42 | strip→hall 107.4 m → 105 |

Budget rule: **formatted line ≤44 chars target, hard-fail if the suffix
is clamped out at 390×844 regardless of estimate** (≤2 lines and suffix
fully visible is acceptable; suffix on line 2 inside the clamp is fine,
suffix clipped is not). Headroom today: worst step 42 chars +4-digit
distance case (restored low index, player far east: sign+` · 1234 m` =
39) leaves ~2 chars under target — future step texts (onboarding L1
micro-chain) must re-check this budget per step. Raid-hold texts are
already at/past budget (dusk damaged-list join, `:4934`) — unchanged by
this spec precisely because no suffix is ever appended to them.

## 5. Top risks

1. **One-site fix ships a flash.** Site 1 alone reverts ≤200 ms later;
   Site 2 alone lags bucket emits by ≤200 ms and fights Site 1's plain
   write on advance frames. Mitigation: atomic slice (§7), proof P1.
2. **Cache-only at Site 2 goes stale after replay/restore** (same-bucket
   suppression, §1). Mitigation: recompute in §2.2; proof P4 (expected
   795/830 m at spawn — values a replay-distance cache cannot produce).
3. **Hold mangling / hold erasure:** suffixing the hold at Site 2, or
   Site 1 overwriting it on bucket-cross. Mitigation: §3 both guards;
   proof P3 (golden + dusk).
4. **Suffix clamped at 390 px** for future longer step texts (§4).
   Mitigation: budget rule + P6 captures; no CSS change in this slice.
5. **Probe semantics misread:** probe-live-under-hold looks like
   "distance shown during raid" in a text scrape; muted-replay probe
   pollution looks like "distance stuck at 105". Both are spec'd
   behaviour (§2–3) — proof asserts probe and text separately.
6. **Floor understates by <5 m** near completion (e.g. `20 m` shown at
   true 24.5 m, radius 24). Accepted: matches the emit bucket, steps
   still complete by radius not display. Do not "fix" by rounding one
   site only — that reintroduces site disagreement.

## 6. Proof bar (implementing slice; not run in this lane)

Headless via `__rsw` (`player` exposed `:2420`, `survival` `:6909`,
`forceRaidNight` `:5249`, `setSurvivalDay` `:5250`); phone capture per
repo rules — desktop/headless is supporting, not acceptance.

- **P1 Sustained >200 ms:** enter survival, stand still. Sample
  `#sh-objective` text + `__rsw.survivalObjDistance` at t, t+300 ms,
  t+1000 ms: all match `/· \d+ m$/`, identical bucket, probe === parsed
  suffix, `probe % 5 === 0`. A Site-1-only build fails at t+300 ms.
- **P2 Bucket movement:** teleport `__rsw.player` to step centre +
  (100, 0) (outside every radius): text `… · 100 m`, probe 100. Move
  3 m within bucket: unchanged. Cross to 94 m: `… · 90 m`, probe 90.
- **P3 Raid-hold cases (golden + dusk):** raid night
  (`forceRaidNight`, day≥4), drive progress ≥0.5 then ≥0.75 holders
  (`:4919-4942`): at each, sampled >200 ms later, text === hold text
  exactly (no `/· \d+ m$/`), probe is the live bucket for the current
  step; a bucket-cross/advance during hold does not replace the text.
  After hold clears (dawn `:6447` / survival re-entry `:5927`), suffix
  is back within ≤200 ms.
- **P4 Replay/restore:** seed store `objIndex` 1 → spawn shows strip
  `· 795 m` (spawn→strip 795.3); `objIndex` 2 → hall `· 830 m`
  (spawn→hall 834.1). Muted-cache values (750 / 105) fail this proof.
- **P5 Completion:** teleport to hall centre → generic line, no suffix,
  probe `null`. No-step night variant: probe `null`, night text intact.
- **P6 390×844:** captures of all 3 steps mid-leg: suffix fully visible,
  ≤2 lines, no overlap with clock/toast, readable at 100%.
- **P7 Negative control (scratch only):** revert Site 2 in a scratch
  copy → P1 fails within 300 ms. Proves the proof can see the flash.

## 7. Slice order

| Slice | Content | Gate |
|---|---|---|
| **1 — distance display (S, atomic)** | Formatter (§2.0) + Site 1 (§2.1) + Site 2 (§2.2) + probe init/reset (§2.3). `web/game.js` only; **do not ship Site 1 or Site 2 alone.** | P1–P5, P7 |
| **2 — phone evidence (S)** | 390×844 captures per §4/P6 in the implementing session (browser/device lane, not this spec lane). | P6 |

Deliberately out: `objectives.js` emit/bucket changes, `survival_hud.js`
CSS/APIs, arrow/minimap guidance (navigation M-slices), post-chain
micro-objectives (objhook §7), deduping the 200 ms `setObjective` write
(pre-existing cadence, unchanged cost: one hypot per tick).

## 8. Relationship to prior lanes (refinements, not contradictions)

- objhook §3.3: `Math.round(distance)` raw + `survival.objDistance`
  cache → here: floor-5 display bucket + `__rsw.survivalObjDistance` +
  Site-2 recompute + hold guards. Its P4 (`>200 ms` assertion) is
  generalised into P1/P3/P4 above. Its known artefact ("text-only until
  first bucket change", §3.2) is closed by §2.2.
- navigation S1 named start site `:5933` (now `:5937`) as a write site
  → here audited and demoted to probe-reset-only (§2.3): converting it
  would duplicate the hypot §2.2 already does ≤200 ms later.
- onboarding M1 format `· NNN m` kept verbatim.

Skipped / not checked: no page/game executed (design lane); iOS Safari
font metrics assumed ≈ system-ui estimates — P6 is the arbiter;
`player.x/y` at the refresh site assumed map-frame (same object/fields
as `:6428`, verified by read, not execution).

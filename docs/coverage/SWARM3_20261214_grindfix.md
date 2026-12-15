# SWARM3 20261214 — Grind system unification: implementation spec (grindfix)

Sources: `web/game.js` at HEAD `93fc92e` (via junction `rogersville-world`),
`index.html:198,202`. Supersedes the fix half of
`docs/coverage/SWARM3_20261214_grind.md` (audit at `80d325f`, still accurate on
defects). **Diffs below are spec only — NOT applied. No browser run, no code
edited (cloud/light).** Line numbers re-verified by symbol at `93fc92e`;
batch1 shifted lines after `:4240` (old audit `:6365` is now `:6375`, old
`:6389` lump is now `:6399`), pre-`:4240` lines are unchanged.

## Verdict

**FAIL today; spec-ready.** The grind core works (skate-category lock-on at
`update()` `:6375-6421`), but four defects make it one system on paper and four
systems in code: Extras-off hides only the mesh (ghost grind stays fully live),
the exit lump bypasses the combo multiplier and the trick log that the tick
uses, rails are ground at ledge height because kind is never recorded, and
eligibility contradicts its own comment (skate-only in code, "board or bike"
in `setVeh` `:3939`, dots-for-everyone on the minimap). The five changes below
unify it behind one gate (`extrasOn` + `canGrind()`), one pricing rule
(per-metre × combo, no raw lump), one kind table, and one exit path
(`endGrind(reason)`). No new assets, no placement changes, no new spots.

## Glossary (6)

- **Grind spot:** record in `grindSpots` (`game.js:2426`, pushed `:3498,3664`):
  `{x,y,ang,dx,dy,len,lift}` today; gains `kind` + `cooldownUntil` (D2/D5).
- **Extras gate:** new module flag `extrasOn` (default `true`) next to
  `extrasMesh` (`:2743`); `extrasMesh.visible` becomes a mirror of it, never
  the state itself. Detection, minimap, guidance and scoring all read the flag.
- **Kind/lift:** per-kind geometry constants — ledge top 0.46 m → lift 0.47,
  across-tolerance 0.45 m; rail bar top 0.78 m → lift 0.79, across 0.30 m (D2).
- **Per-metre tick:** replaces the 16 pts/s tick + raw lump. Every metre
  travelled on a spot pays `GRIND_PER_M × comboMult()` through `scoreTick()`
  (`:5381`); the word "lump" is deleted from the codebase.
- **Completion bonus:** replaces the lump. Clean run-off-the-end exit with
  ≥2.5 m ground pays `GRIND_COMPLETE_BONUS` (15 base pts) through the same
  `scoreTick()` path, *before* the +1 combo it earns. All other exits pay 0 extra.
- **Cooldown:** per-spot `cooldownUntil` on the play-time clock `grindClock`;
  8 s after any exit the spot cannot re-lock (D5). Kills micro-pass farming.

## Defect register (verified at 93fc92e)

| # | Defect | Evidence (current lines) |
|---|---|---|
| D1 | Extras-off = ghost grind: toggle flips `extrasMesh.visible` only; detection, hold, minimap dots, guidance, challenge metres, scoring, survival drain all stay live; mid-grind toggle keeps the lock | toggle `:4052-4058`; entry `:6375-6392`; hold `:6394-6420`; minimap `:2121-2127`; guidance `:5520-5526`; `chalAdd` `:6416`; drain `:6183` |
| D2 | Exit lump raw/unmultiplied/unlogged vs tick 16/s×combo; combo granted after the lump it should multiply; slow passes out-earn fast ones (payout ∝ time, not distance); micro-pass pays ~10 raw pts for ~0.01 s | lump `:6399-6404`; combo-after `:6405-6408`; tick `:6417` → `scoreTick` `:5381-5388`, `comboMult` `:5377-5379`; `award()` (the logged path) `:5390-5399` is never used |
| D3 | Rail/ledge lift mismatch: both push sites hardcode `lift:0.47`, no `kind`; rail bar top is 0.78 (`handrailProp` `:3003-3007`) so the board rides ~0.31 m below the bar; entry tolerance 0.9 m is kind-blind (ledge is 0.84 wide, bar 0.06) | pushes `:3498-3502`, `:3664-3668`; `ledgeProp` `:2998-3000` (top 0.46 ✓ 0.47); tolerance `:6381`; snap `:6412-6415` |
| D4 | Skate-only despite comment: code grinds only category `skate` (`:6375`), comment says "board or a bike" (`:3939`), minimap dots draw for all vehicles (`:2122`), 50 m challenge (`:1261`) is silently skate-only | `VEH_CAT`/`rigCat` `:229-233`; `canOllie` (skate‖bike) `:6299` shows bike was deliberately given ollie+wheelie, not grind |
| D5 | No reuse defence: spots are immutable records, `state.spots` (`:6388`, reset `:5813`) is a display counter never read by scoring; same spot pays full freight forever, within and across runs | grep: no cooldown/decay/lastHit anywhere in `game.js` |

## D1 — Extras gate (detection + minimap + guidance + scoring)

Add the flag beside `extrasMesh` (`:2743`) and make it the single source of
truth. `setExtras()` is the only writer; the `[data-extra]` click (`:4052`)
becomes a one-liner.

```js
// game.js:2743 area (after `let extrasMesh = null;`)
let extrasOn = true; // gameplay truth; extrasMesh.visible mirrors this
function setExtras(on) {
  extrasOn = !!on;
  if (extrasMesh) extrasMesh.visible = extrasOn;
  document.querySelectorAll('[data-extra]').forEach(b =>
    b.classList.toggle('on', extrasOn));
  if (!extrasOn) endGrind('extras-off'); // void: no completion bonus (D4)
}
```

Call sites, exactly:

1. **Toggle** `:4052-4058` → body becomes `setExtras(!extrasOn);`
   Mid-grind toggle-off therefore ends the grind *this click*, even while
   paused (update is frozen, `endGrind` is not frame-driven — see D4).
   Ticks already paid stay paid (no clawback); completion is void.
2. **Rebuild** `:3779-3780` → add `extrasMesh.visible = extrasOn;` so a
   rebuild keeps the player's choice instead of resurrecting the mesh.
   (`grindSpots.length = 0` at `:3340` already resets spot records.)
3. **Detection** `:6375` → prepend `extrasOn && canGrind() &&` (D3 helper).
4. **Hold guard** top of `if (grind)` `:6394` → `if (!extrasOn || !canGrind())
   endGrind('void');` — belt-and-braces: even a direct `visible` flip by a
   probe or future code cannot score, because scoring below (D4) sits in the
   gated branch. Survival stamina drain (`:6183`) needs no change: it keys
   off `grind`, which `endGrind` nulls.
5. **Minimap** `:2121-2127` → wrap the dot loop:
   `if (extrasOn && canGrind()) { for (const s of grindSpots) { … } }`
   (also skips cooling spots, D5). Dots currently draw for every vehicle.
6. **Guidance arrow** `:5520` → condition becomes
   `state.mode === 'play' && canGrind() && extrasOn` (today: `player.type ===
   'skate'` only), and the loop skips cooling spots (D5).

`scoreTick()` itself (`:5381`) is **not** gated — manuals share it. The gate
is structural: grind points are only reachable through the gated hold branch
and `endGrind('end')`, and `endGrind` is called with a paying reason only from
that branch. No localStorage persistence (session-only, like today); the
button's `on` class in `index.html:198` already matches the default `true`.

## D2 — Kind/lift table

One constants block next to `grindSpots` (`:2426`), used by both push sites,
the entry tolerance (`:6381`) and the snap (`:6415`, unchanged code — it reads
`spot.lift`, which is now correct per kind):

| Kind | Mesh (top) | `lift` | `across` max | Bucket label |
|---|---|---|---|---|
| `ledge` | box 0–0.43 + coping 0.43–0.46 (`:2999-3000`) | **0.47** (unchanged) | **0.45** (half-width 0.42 + slack; was 0.9) | `Ledge grind` |
| `rail` | posts 0–0.72, bar 0.72–0.78 (`:3005,3007`) | **0.79** (bar top 0.78 + same +0.01 clearance the ledge uses) | **0.30** (bar is 0.06 wide; board/trucks ~0.2+ — was 0.9, a 0.9 m sideways teleport) | `Rail grind` |

```js
// game.js:2426 area
const GRIND_KINDS = {
  ledge: { lift: 0.47, across: 0.45, label: 'Ledge grind' },
  rail:  { lift: 0.79, across: 0.30, label: 'Rail grind' },
};
const GRIND_PER_M = 6;            // base pts per metre ground (D4)
const GRIND_COMPLETE_DIST = 2.5;  // m on spot for the completion bonus
const GRIND_COMPLETE_BONUS = 15;  // base pts, via scoreTick (D4)
const GRIND_COOLDOWN_S = 8;       // play-time seconds a spot stays locked out (D5)
let grindClock = 0;               // advances only in update() play branch
function canGrind() { return player.type === 'skate'; } // D3
```

Push sites — extract `kind` first, keep the exact `rnd()` call count/order so
the deterministic scatter set is byte-identical:

```js
// spawn cluster :3496-3502
const kind = placed === 1 ? 'rail' : 'ledge';
if (kind === 'rail') handrailProp(extras, x, y, anchor.h, 4.0);
else ledgeProp(extras, x, y, anchor.h, 4.0);
grindSpots.push({ x, y, ang: anchor.h,
  dx: Math.cos(anchor.h), dy: Math.sin(anchor.h),
  len: 4.0, kind, lift: GRIND_KINDS[kind].lift, cooldownUntil: 0 });

// storefront scatter :3662-3668 (same 0.5 roll, same position in the sequence)
const kind = rnd() < 0.5 ? 'rail' : 'ledge';
if (kind === 'rail') handrailProp(extras, sx, sy, ang, 4.0);
else ledgeProp(extras, sx, sy, ang, 4.0);
grindSpots.push({ x: sx, y: sy, ang,
  dx: Math.cos(ang), dy: Math.sin(ang),
  len: 4.0, kind, lift: GRIND_KINDS[kind].lift, cooldownUntil: 0 });
```

Entry (`:6381`): `Math.abs(across) > GRIND_KINDS[spot.kind].across`.
Lock (`:6385-6389`): store `label: GRIND_KINDS[spot.kind].label` and
`dist: 0` on the grind object; `trickBucketStart(label)`; toast `label + '!'`.
The `:6415` snap and `:6493` rig placement (`z + lift + air`) need no change.
Spawn-cluster axis note from the audit (`dx,dy` at `:3500` vs road frame
`:3487`) is *not* touched — verify live bearing before any angle change.

## D3 — Per-vehicle eligibility decision

**Decision: skate category only is canonical. Bikes do not grind in this pass.**
Rationale: `canOllie` (`:6299`) already gives bike/ebike their verb pair
(ollie + wheelie manual `:6203,6266`); a bike on a 0.47/0.79 m lift has no peg
geometry, no grind pose in the rigs, and maxV 11–12 m/s halves every pass
timer — enabling it is art+physics work (the audit's L1), not a gate flip.
The comment was the bug; the code was the intent. Matrix (categories via
`VEH_CAT` `:229-232`, gate `:6375`):

| vehType | Category | Grinds? |
|---|---|---|
| skate, longboard | `skate` | **Yes** (identical path) |
| bike, ebike | `bike` | No — ollie + wheelie only |
| car, police, taxi, atv | `car` | No |
| pickup, farm | `pickup` | No |
| suv, trail | `suv` | No |

Changes: entry/minimap/guidance all call `canGrind()` (D1/D2) instead of
three divergent checks; comment `:3939` becomes
`// Only the skate category (skate/longboard) grinds; bikes ollie + wheelie but never grind.`
Challenge label `:1261` → `'Grind 50 m total (skate/longboard)'` so the
skate-only scope is stated where it's earned. Vehicle-switch semantics:
skate↔longboard keeps a live grind (category unchanged — pinned by proof P7);
leaving `skate` routes through `endGrind('vehicle')` (D4) instead of the
silent `grind = null` at `:3940`.

## D4 — Unified pricing: per-metre tick, completion bonus, one exit path

Replace time-based tick+lump with distance-based tick+completion. Calibration
(the boss can retune the two constants; the proof is written against them):
a full pass grounds ≈3.45 m (entry window `|along| ≤ 1.7` at `:6382` to exit
`> 1.75` at `:6398`). Today at v=5, combo ×1 that pays tick ≈11.0 + lump 24 =
**35**. New rule at any speed, combo ×1: `3.45 × 6 + 15 = 35.7` — same total,
but speed-invariant, and at combo ×8 it pays 286 (vs a 0.5 s ollie awarding
≈65×8) because it now honestly uses the shared multiplier. A slow 2.2 m/s drag
today pays ≈66 (time-inflated lump) → 35.7 after; a fast 7 m/s pass today
≈28 → 35.7 after. Micro-pass (enter `along`=1.6, out at 1.75): today ~10 raw
pts → after: `0.15 × 6 ≈ 0.9` pts, no completion (dist < 2.5), plus cooldown.

New exit path, defined after `trickBucketStart()` (`:5401-5405`, before
`bail()` `:5407`; function declaration, so the `:4052` toggle can call it):

```js
function endGrind(reason) {
  if (!grind) return;
  const g = grind; grind = null; player.lift = 0;
  g.spot.cooldownUntil = grindClock + GRIND_COOLDOWN_S; // every exit cools (D5)
  if (reason === 'end' && g.dist >= GRIND_COMPLETE_DIST) {
    const mult = comboMult();              // pay at the multiplier earned on the spot…
    scoreTick(GRIND_COMPLETE_BONUS, g.label); // …through the same path as the tick…
    state.combo += 1; state.comboTimer = 3.0; // …then grant the combo it earned
    toast(g.label + ' complete +' + Math.round(GRIND_COMPLETE_BONUS * mult), 1.1);
  } // 'slow' | 'void' | 'vehicle' | 'bail' | 'mode' | 'extras-off': metres already paid via tick, nothing more
}
```

Hold block (`:6394-6423`) replacement — credit the frame's metres *before*
the exit test (today the exit frame pays the lump but loses its tick/metres):

```js
if (grind) {
  grind.timer += dt;
  const step = grind.alongV * player.v * dt;
  grind.along += step;
  grind.dist += Math.abs(step);
  const spot = grind.spot;
  if (!extrasOn || !canGrind()) {
    endGrind('void');
  } else {
    chalAdd('grind', Math.abs(step));
    scoreTick(GRIND_PER_M * Math.abs(step), grind.label); // replaces 16*dt at :6417
    if (Math.abs(grind.along) > spot.len / 2 - 0.25 || player.v < 1.4) {
      endGrind(Math.abs(grind.along) > spot.len / 2 - 0.25 ? 'end' : 'slow');
    } else {
      player.x = spot.x + spot.dx * grind.along;          // :6412-6415 unchanged
      player.y = spot.y + spot.dy * grind.along;
      player.h = Math.atan2(spot.dx * grind.alongV, spot.dy * grind.alongV);
      player.lift = spot.lift;
      state.comboTimer = Math.max(state.comboTimer, 1.2); // :6418-6419 unchanged
      if (grind.timer > 1.2 && grind.timer % 1.2 < dt) state.combo += 1;
    }
  }
}
```

Every `grind = null` site routes through `endGrind` (uniform void semantics;
ticks paid are never clawed back, completion is never paid on a void exit):

| Site | Today | Becomes |
|---|---|---|
| `setVeh` `:3940` | `grind = null` (lump silently lost) | `if (player.type !== 'skate') endGrind('vehicle');` |
| `bail()` `:5416` | `grind = null` | `endGrind('bail');` (bail's own −25/combo-zero at `:5409-5411` unchanged; run it after `endGrind` or before — void pays nothing either way) |
| `startRun` `:5821` | `grind = null` after score reset `:5810` | `endGrind('mode');` (void → cannot credit the fresh run) |
| `quitToTitle` `:6011` | `grind = null` | `endGrind('mode');` |
| `finishRun` `:6032` | `grind = null` before score rounding `:6041` | `endGrind('mode');` |

Logging: bucket label per kind (D2) via `trickBucketStart(label)` at lock +
`scoreTick(…, label)` for every metre and the completion — bucket `pts` and
count now describe exactly the score delta, and the results-panel aggregation
(`:71-72`) shows `Ledge grind ×N` / `Rail grind ×N` in sync. No `award()` call
(its per-trick combo+1/toast would double-grant alongside the periodic +1).

## D5 — Reuse cooldown (8 s play-time, per spot)

`grindClock` (D2 block) advances one line in `update()` after the play-mode
early return (`:6156-6160`): `grindClock += dt;` — frozen while paused/title/
over, monotonic across runs in a session (deliberately *not* reset in
`startRun`, so quit/restart cannot launder a hot spot). `endGrind` sets
`spot.cooldownUntil = grindClock + GRIND_COOLDOWN_S` on **every** exit reason
(structural pickup and plunge alike — simplest rule, hardest to farm).
Entry (`:6376` loop): `if (grindClock < spot.cooldownUntil) continue;` —
`continue`, not `break`, so a cooling spot never shadows a grindable one.
Minimap (D1) and guidance (D1) skip cooling spots: never point the player at
a spot that cannot lock. Re-lock after expiry pays full price — the defence
is time (≥8 s + repositioning per repeat ≈ 35.7 base pts / ~10 s ceiling per
spot, vs manual's open-ended 25 pts/s), not a hidden decay multiplier, so the
proof decomposition in P2 stays exact. Cooldowns live on the spot records,
so a `buildWorld` rebuild (`:3340`) resets them with the spots themselves.

## Migration order (land & verify each step before the next)

1. **Kind/lift table** (D2 push sites + tolerances + labels; scoring
   untouched). *Gate:* P2 lift sub-asserts (ledge 0.47 / rail 0.79 mid-pass).
2. **`endGrind` extraction, behaviour-preserving** (D4 exit function with
   today's raw lump moved inside for reasons `end`/`slow`; all five
   `grind = null` sites rerouted; void reasons pay no lump — which already
   matches bail/vehicle/mode exits today). *Gate:* P2 score decomposition
   still matches today's tick+lump numbers; P7 switch behaviour unchanged.
3. **Extras gate** (D1: flag, `setExtras`, toggle, rebuild sync, entry/
   minimap/guidance gates; mid-grind toggle → `endGrind('extras-off')`).
   *Gate:* P5 ghost test (off-pass scores 0; mid-grind toggle voids in ≤1 frame).
4. **Pricing rewrite** (D4: delete lump, per-metre tick, completion bonus,
   kind bucket labels, `canGrind()` in entry, comment `:3939`, challenge
   label `:1261`). *Gate:* P2 exact decomposition `6·chal + 15`, P3 speed
   invariance, P4 micro-pass ≈0.9 pts.
5. **Cooldown** (D5: `grindClock`, `cooldownUntil` init at both push sites,
   entry `continue`, minimap/guidance skip). *Gate:* P6 (immediate re-pass
   blocked, other spot free, re-lock at full price after 8 s play-time).

Steps 1–2 are pure refactors with today's numbers preserved, so a regression
at step 3+ is attributable. No step touches placement, counts, colliders, or
the spawn-cluster axis.

## Proof bar (scripted, per-vehicle — acceptance for steps 1–5)

Harness: headless browser driving the existing probes — `__rsw.player/input/
state/grindSpots` (`:2419-2422,5353`), live `__rsw.grind` getter (`:5355`),
`__rsw.chalRun()` (`:5356`), `__rsw.minimap` canvas (`:2063`). Vehicle switch
via real `[data-v="<type>"]` clicks (`:4036-4037`; `setVeh` `:3931` is not
exposed on `__rsw`). Teleport rider to `spot − dir·1.7` (entry edge), heading
`h = atan2(dx·sign, dy·sign)` (heading frame `:6327`: `fx=sin h, fy=cos h`),
set `v`, step real frames in timed play mode. Frame time varies, so distance/
score asserts carry a one-frame tolerance (`v·dt` metres, `6·v·dt` pts).

- **P1 Eligibility matrix (12 vehTypes).** Aligned ledge pass at v=5:
  `grind` non-null mid-pass **only** for skate + longboard; the other ten show
  `grind === null` on every frame, `chalRun.grind` and score unchanged by the
  pass. Minimap canvas scan: zero `#7ad7ff` dots for bike/cars (today: dots
  for all — fails). Guidance element (`#spot-hint`, `:45`) stays `opacity 0`
  for non-skate.
- **P2 Full passes, decomposition.** Ledge and rail, both directions, v=3 and
  v=7, combo pinned 0 (mult ×1 throughout — a full pass at v≥3 lasts ≤1.15 s,
  under the periodic-combo threshold). Assert: lock; mid-pass `player.lift`
  probe = 0.47 ledge / 0.79 rail (today rail reads 0.47 — fails); score delta
  `= 6·(chalRun.grind delta) + 15 ± 6·v·dt`; bucket (`Ledge grind`/`Rail
  grind`) pts == score delta, count 1; `state.spots.size === 1`; exactly one
  completion toast; `chalRun.grind delta ∈ [3.3, 3.45 + v·dt]`.
- **P3 Speed invariance.** Same ledge pass at v=2.2 vs v=7: score and chal
  deltas equal within one frame. (Today fails: lump pays ~66 slow vs ~28 fast.)
- **P4 Micro-pass.** Enter at `along`=1.6 moving outward, v=5: chal ≈0.15–0.23,
  score ≈ `6·chal ± 1`, **no** +15 completion, combo unchanged. (Today: ~10 raw.)
- **P5 Extras-off ghost test.** (a) Click `[data-extra]` (`:4052`): mesh
  invisible, repeat P2's pass — `grind` null every frame, score/chal deltas 0,
  zero minimap dots, guidance hidden. (b) Mid-grind: start a pass, click
  Extras off mid-spot → `grind === null` and `player.lift === 0` within one
  frame, no completion pts, metres ticked so far retained. (c) Click back on:
  passes lock again (a *different* spot, or the same spot after its 8 s
  cooldown — P6 owns that wait). Repeat (a) in survival: stamina (`:6183`)
  unchanged while passing through the spot line.
- **P6 Cooldown/reuse.** Immediate second pass on the same spot: no lock
  (grind null), score/chal unchanged; a different spot locks normally; after
  8 s of play-time the original spot locks at full P2 price. Micro-pass (P4)
  also sets the cooldown.
- **P7 Vehicle switch mid-grind.** Skate→bike: grind null, lift 0, no
  completion, score delta == `6·chal` credited so far. Skate→longboard: grind
  **preserved** (asserted). Bike→skate mid-line: no lock until a fresh aligned
  entry (no resurrection of the voided grind).
- **P8 Negative approaches.** Perpendicular heading (`|alongV| < 1.4`): no
  lock. v=1.5: no lock (entry needs `v > 2.0`, `:6375`). Airborne ollie over
  the spot: no lock while `trick.air > 0` (`:6375`), lock only on aligned
  touchdown inside the window. Lateral offsets: ledge at 0.5 m across → no
  lock (new 0.45 limit); rail at 0.35 m → no lock (new 0.30); rail at 0.2 m →
  locks. (Today all three lock at 0.9.)
- **P9 Survival pin.** Ledge pass in survival: locks, stamina drains 3/s while
  grinding (`:6183`, checked via probe), score advances via the tick but no
  trick bucket is written (`scoreTick` survival guard `:5384`) — current
  behaviour pinned so step 4 doesn't silently change it.

P1 (minimap sub-assert), P2 (rail lift + decomposition), P3, P4, P5, P6, P8
(offsets) fail on HEAD `93fc92e` today and are the acceptance gate; P1 lock
matrix, P7 preservation half, P9 pin current-correct behaviour.

## Non-goals / known limits

- No colliders for extras, no boardslide/perpendicular entry, no airborne
  drop-in, no jump-off (audit Risk 5 / M1) — untouched; P8 pins today's rules.
- No bike peg grinds (D3 decision; revisit only with rig/pose work).
- Spawn-cluster axis (`:3500` vs `:3487`) and scatter placement/counts
  untouched — challenges/level lanes own those.
- Constants (`6/m, 15, 2.5 m, 8 s, 0.30/0.45 m`) are the spec's numbers, each
  in one `const` for boss retuning; the proof formulas must be updated in the
  same commit if they change.
- No extras persistence across sessions; `extrasOn` resets with the page.

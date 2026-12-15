# SWARM4 night split-brain audit — `night.progress` vs `todIdx` — 2026-12-15

Basis: game code `4b61726` (`git log` verified; `web/game.js` 7200+ lines read at
the cited sites). Batch-3 teardown literals are in place (`:6150-6156`), so this
is a **design** audit, not a leak re-report. No browser run in this lane (no
cloud/browser per brief); every claim below is a code fact with file:line.

## Verdict: CONDITIONAL

- Normal play is **not currently contradictory**: `T` is refused in survival
  (`game.js:4162`) and the preset button is CSS-hidden there
  (`index.html:113`), so only one owner writes the sky per mode in practice.
- It is **not single-owner**: five look surfaces have 3-4 writers, and the
  preset table is a **duplicate of `daynight.js` that already disagrees at
  Golden** (4 fields). One live, phone-reachable clobber exists on the loading
  path (§2, S5).
- Conditional on: no new sky consumer (weather, night tint, streetlight gain)
  landing before the one-owner slice, and Golden being reconciled with visual
  proof.

## Glossary (6)

| Term | Meaning |
|---|---|
| **progress** | `0..1` continuous day position in `daynight.js` (0 dawn, .25 noon, .5 golden, .75 dusk, 1 night). Drives 5 look surfaces. |
| **preset** | One of 4 discrete `TOD_PRESETS` entries (`game.js:4334-4347`) — same names as daynight keys, own numbers. |
| **cursor** | `todIdx` (`game.js:4349`) — which preset the free-skate button/label thinks is showing. |
| **look surface** | sun colour/intensity, hemisphere light, fog colour/near/far, sky tint, tone-map exposure. |
| **writer** | Any code that assigns a look surface. Position (`sun.position`, `sky.position`) is counted separately — it follows the camera, not the time of day. |
| **snap** | Setting `progress` to a preset's exact key (`.25`, `.5`, …) instead of lerping to it. |

## 1. Writer inventory

`P` = position only (camera follow), not a look writer.

| # | Site | Writes | Runs when | Mode |
|---|---|---|---|---|
| 1 | `game.js:299-304` | exposure `0.95` | boot | always |
| 2 | `game.js:307` | fog colour/near/far | boot | always |
| 3 | `game.js:313-333` | sky map (gradient), no tint write | boot | always |
| 4 | `game.js:336` | hemi colour/ground/intensity | boot | always |
| 5 | `game.js:339` | sun colour/intensity | boot | always |
| 6 | `game.js:5474-5484` | **all 5 surfaces** from `TOD_PRESETS` | `T`/button/`stopSurvivalMode` | free skate, quit |
| 7 | `game.js:5476` | `SUN_OFFSET` (preset sun angle) | same | free skate, quit |
| 8 | `game.js:5528` | #6 via `applyTimeOfDay('Noon', true)` | module eval (pre-load) | boot |
| 9 | `daynight.js:93-125` (`write`) | **all 5 surfaces** from `KEYS` | every `setProgress` | both |
| 10 | `daynight.js:158` | #9 at `p=0.25` (constructor) | `initSurvival()` → `game.js:7103`, **after town load** | boot (late) |
| 11 | `game.js:6074` | progress `0` | survival start | survival |
| 12 | `game.js:6154` | progress `0.25` | stop/quit | exit |
| 13 | `game.js:6156` | #6 via `applyTimeOfDay('Noon')` | stop/quit | exit |
| 14 | `game.js:6670` | progress `day01` **every frame** | survival play | survival |
| 15 | `daynight.js:140` via `game.js:6686` | **sun position** (P) | survival play | survival |
| 16 | `game.js:6912` | sun position (P) from `SUN_OFFSET` | `!state.survival` | free skate |
| 17 | `game.js:6811-6813` | sun position (P) from `SUN_OFFSET` | compare mode, **ungated** | any |
| 18 | `game.js:5487` | `__rsw.timeOfDay` (metadata, not a surface) | #6 | free skate, quit |
| 19 | `game.js:5733` | HUD phase text, read from `night.getPhase()` | survival HUD tick | survival |
| 20 | `game.js:5327` | reads `night.getProgress()` — night build gate | survival | survival |

Duplicate table, numerically: Dawn (`game.js:4335-4337` vs `daynight.js:16-21`),
Noon (`4338-4340` vs `22-27`) and Dusk (`4344-4346` vs `34-39`) are **identical**.
**Golden disagrees in 4 fields**: sunPos y `78` vs `42`, sunI `3.1` vs `2.85`,
hemiGround `0x8a7a58` vs `0x77684a`, hemiI `0.72` vs `0.42`
(`game.js:4341-4343` vs `daynight.js:28-33`). So a preset is not idempotent: nouned
"Golden" at `p=0.5` renders differently than pressing `T` to Golden.

## 2. Split-brain by transition

| Transition | What happens | Contradiction? |
|---|---|---|
| **Quit-night** (`quitToTitle:6205` → `stopSurvivalMode:6140`) | `:6154` progress→.25, `:6156` preset→Noon | **No** — two writers, same values, idempotent. Order is the only thing holding it: `startRun` clears `state.survival` *before* the stop (`:5985`), `quitToTitle` *after* (`:6207`). Batch-3 made both literals unconditional, which is why it holds on both paths. |
| **Restart-survival** (`R`, `:4173`) | `startSurvivalMode:6074` progress→0 (sky = Dawn); `todIdx` keeps the last free-skate value (e.g. 3 = Dusk), `__rsw.timeOfDay` still says `Dusk`; `SUN_OFFSET` still Dusk `[130,18,30]` | **Metadata split, not pixels.** Button is hidden (`index.html:113`) and `:6912` is skipped, so no visible fight. But `F` (photo mode) is ungated (`:4161`) and `Save shot` names the file from the stale preset (`:5515`); `C` (compare) is ungated (`:4165`) and drags the sun to the stale preset angle (`:6811`). |
| **Day → night → day** (inside survival) | `:6670` single writer, 1 ms quantised; `:6669` wraps `cycle` and snaps p 1→0 | **No.** Dawn snap is intentional. HUD clock `:5732` and phase `:5733` both read progress, so they agree with the sky. |
| **Timed run at night** | Non-survival frames skip the survival block (`:6617`), so progress is frozen at whatever `stopSurvivalMode` left (0.25). `T` owns the sky. | **No today, by accident.** No invariant states it; if a future "carry the clock across modes" change lands, `T` (one shot) loses to `:6670` (per frame) and the preset sticks for one frame. |
| **Loading tap (S5, live)** | `todBtn` is wired at `:5525`, `T`/click has **no mode guard**, and `createDayNight` is not constructed until the town GLB lands (`initSurvival:7214` → `:7103`). `daynight.js:158` then writes `p=0.25` — **clobbering** the preset chosen while loading, while `:5473/:5487` keep it. | **Yes.** Phone-reachable: the button exists during "Building the town…". Sky = Noon, icon = Golden/Dusk. |
| **Compare at night in survival** | Frame order `update()` (`:7157`) then `updateCamera()` (`:7159`): `:6686` sets sun position, then `:6811` overwrites it from `SUN_OFFSET`; colours stay from progress | **Yes, mild**: night colours lit from a dusk/noon sun angle. Position-only, so shadows/light direction disagree with the palette. |

### What breaks if the survival clock keeps driving the sky while a preset is displayed

1. **Last writer per frame wins, and it is always `:6670`.** `applyTimeOfDay` is a
   one-shot; the survival loop re-writes progress every frame. The displayed
   preset survives at most one frame, so "displayed" is a lie the icon keeps.
2. **The sun angle never follows the preset.** `:6912` is gated on
   `!state.survival`, so a preset's `sunPos` (via `SUN_OFFSET`) is dead during
   survival; only colour/intensity/fog/sky/exposure get stomped, geometry does not.
3. **The domains are not equivalent.** Progress is continuous (a 4-7 min day:
   `6670` feeds HUD clock `:5732`) and presets are 4 discrete keys with a
   different Golden. Mirroring progress→preset quantises the clock
   (HUD says 08:00 but shows Dawn tint until .25); mirroring preset→progress
   teleports the day. Only one can be the state; the other must be a command.
4. **It re-arms the drift batch-3 patched.** The quit path works because two
   literals happen to agree; any third writer (weather, lamp gain, night tint)
   inherits the same "who wrote last" race with no test to catch it.

## 3. Single ownership — decision

**Progress owns the look. Presets are commands that snap progress. `todIdx`
should not exist.**

- `daynight.js` is already built for this: `apply(name)` snaps to a key
  (`:150-155`), `getPhase()` (`:83-91`) and `getIcon()` (`:164`) expose the
  current key. It is the only writer that knows how to lerp.
- `game.js` then owns exactly two things: **`sun.position`** (camera follow,
  `:6912`/`:6686`) and the **input** that calls `night.apply(...)`.

### Minimal diff (net deletion, ~25 lines removed)

1. Hoist one instance to module scope, immediately before `applyTimeOfDay`
   (`~:5469`, after `todBtn` at `:4377`): `const night = createDayNight({ scene, sun, hemi, sky, fog: scene.fog, renderer });`
2. `applyTimeOfDay(name, silent)`: keep the name guard, replace `:5473` with
   nothing and `:5474-5484` with `if (!night.apply(name)) return;`, keep the
   `todBtn`/`__rsw`/toast tail.
3. Delete `TOD_PRESETS`' numbers (`:4335-4347`) — keep only the 4 names/icons, or
   drop the table and use `night.getIcon()`; delete `todIdx` (`:4349`, `:5473`,
   `:5492`); `cycleTimeOfDay` steps from `night.getPhase()`.
4. `initSurvival:7103` → `survival = { ..., night, ... }` (`:7138`), so `:5327`,
   `:6074`, `:6154`, `:6686`, `:5733` are untouched.
5. Delete `:6154` and keep `:6156` (one writer per transition; `night` is a
   module const, so the `if (survival)` guard is no longer needed).
6. Delete `:5528` — the constructor already writes Noon (`daynight.js:71,158`).
   Set the button icon once from `night.getIcon()`.

This also fixes S5 (the constructor can no longer land after a user choice) and
S7 (one table) and removes the double write in the stop path.

## 4. Top risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Golden gets dimmer in free skate** (sun y 78→42 shortens shadows, hemi .72→.42 darkens ambient, sunI 3.1→2.85). The shipped free-skate look changes. | Phone capture before/after at a photo spot. If the user prefers the old Golden, port its 4 numbers into `daynight.js:28-33` and re-check the Dusk lerp (y 78→18 is a steep swing) — never keep both. |
| R2 | `night` now exists before the town loads and writes the sky at module eval. | Same values as today's `:5528` write; no new pixels. A failed GLB load now leaves a Noon sky instead of an unwritten one — strictly better. |
| R3 | Stale `__rsw.timeOfDay` during survival (metadata used by probes + `saveShot:5515`). | M slice: mirror it from `night.getPhase()` in the 200 ms HUD tick (`:5733`). |
| R4 | Deleting `todIdx` / `TOD_PRESETS` numbers touches the `T` path with no JS test coverage (repo `tests/` is Python only). | Probe harness (§5) must assert the `T` path before merge. |
| R5 | Quit still forces Noon, discarding the player's last free-skate preset. | Pre-existing (`:5473` + `:6156`); not a regression. Record as a product choice, not a bug. |
| R6 | `sun.position` still has two writers (compare `:6811` vs survival `:6686`). | Out of scope for look ownership; note it — compare in survival shows night colours from a preset angle. |

## 5. Slices (smallest first)

| Slice | Size | Content |
|---|---|---|
| **S1 — one writer** | S | Diff in §3 items 1-6: hoist `night`, delegate `applyTimeOfDay`, delete `TOD_PRESETS` numbers + `todIdx` + `:5528` + `:6154`. Net −25 lines. |
| **S2 — Golden reconciled** | S | Pick one Golden (daynight wins by default), phone capture free-skate Golden + Night survival, confirm no per-frame flip; record the accepted look delta. |
| **S3 — truthful metadata** | M | `__rsw.timeOfDay = night.getPhase()` in the HUD tick; `cycleTimeOfDay` steps from `getPhase`; assert `saveShot` filename matches the rendered phase. |
| **S4 — guard rail** | L | Probe script in CI: any third writer to the 5 surfaces fails (wrap `applyTimeOfDay`/`setProgress` accounting), plus the loading-tap regression. |

S1 alone closes S5, S7 and the "who writes" question; S2 is required before
calling the look verified.

## 6. Proof bar

Headless probe (same pattern as `SWARM3_20261215_batch3proof.md`), one
390x844 touch session, reading after every transition:
`progress, getPhase(), __rsw.timeOfDay, todBtn icon, toneMappingExposure,
scene.fog.{color,near,far}, sun.intensity, sun.color, hemi.intensity,
sky.material.color, sun.position`.

Must hold:
1. `T` in free skate → all 11 values equal the daynight key for that preset, and
   **still equal after 120 frames** (proves no second writer).
2. Preset chosen while `state.mode==='loading'` → survives `initSurvival`.
3. Survival start → `progress 0`, exposure `0.92`, sunI `2.2`, icon = `getIcon()`.
4. Survival at `p≈1` → exposure `0.84`, sunI `0.7`, fog `110/750`, sky `0x17263a`.
5. Quit at night → `progress 0.25`, exposure `0.95`, sunI `3.1`, `timeOfDay`
   `Noon`, silent (no toast).
6. `R` restart in survival at night → progress `0`, and no value from the
   previous night survives one frame.
7. 0 console/page errors; phone captures: free-skate Golden (before/after) and a
   night survival frame, both at 390x844.

Not proof: `swiftshader` numbers, any headless frame as evidence of phone perf,
and a green probe as evidence that the Golden look is acceptable — that is the
user's call on the phone.

# Photo Challenge mode — spec (post-beta proposal, design only)

Status: proposal, no code. One `web/game.js` slice + one optional title button.
All existing-system claims cite the working copy at spec time.

## 0. Existing systems this builds on (no new infrastructure)

| System | Where | Reuse |
|---|---|---|
| 10 stations | `data/photo_spots.json:6-16` → `web/photo_spots.js`, imported `web/game.js:19` | Source of truth; `n/x/y/yaw/face` per station. Clusters: 1–6 Turner Lindsey (~1.3 km), 7 north terminus, 8–10 US-72/downtown (~3 km from cluster). Full route ≈ 8–10 km. |
| Compare mode | `compareSpot` `game.js:2615`, `leaveCompare` `:2588`, `PHOTO_SPOTS[compare.index++]` `:2642` | Station inspection; `#cmp-info` banner `:2653-2658`; touch button `[data-cmp]` `:3825`. **Teleports the player to the station** (`:2646-2648`) and pauses (`:2629-2636`). |
| Photo mode + save | `setPhotoMode` `:4928`, `saveShot` `:4943` (render-on-demand PNG download, `:4944-4952`) | Optional capture flourish; not required for stamps (below). |
| Session challenges | `CHALLENGES` `:1240-1249`, `chalRun/chalDone/chalBest` `:1251-1253`, `chalSet/chalAdd` `:1274-1294`, pause-menu rows `:1304+` | Per-run progress, once-per-run completion bonus via `award()` `:1283`, Victory emote `:1287-1290`, lifetime best persisted. |
| Persistence pattern | `rsw.challenges` `:1256-1262` (try/catch private mode), `rsw.best` `:106-115`, versioned keys `rsw.inventory.v1` `:4003`, `rsw.base.*.v1` `:4141-4142` | New key follows the versioned pattern. |
| Run lifecycle | `startRun(timed, survival)` `:5393` resets challenges `:5421`, `RUN_SECONDS=120` `:85`, free skate = `timed=false` `:5449`, `quitToTitle` `:5552`, results trick log `:65-76` fed by `award` `:5007` | Tour hooks into existing reset/results at zero new lifecycle code. |
| Guidance arrow | `#spot-arrow/#spot-dist` (`index.html:133`), driven `game.js:5121-5139` | Currently points at nearest grind ledge, skate-only. Repurposed during tour (below). |
| HUD/containers | `#hud` `index.html:128`, `#toast` `:134`, `#cmp-info` `:135`, title buttons `:153-155` | Progress needs no new DOM in v1. |

Name-collision warning: `state.spots` (`:5409`, counted at `:5885`) is the
trick-spot counter on the results screen — unrelated to photo spots. Don't reuse.

## 1. Loop (recommendation)

**Definition.** "Photo Tour": stamp all 10 stations **within one run** for the
run bonus; lifetime stamps persist across runs so partial progress is never
wasted. Tracking is live in every non-survival run (timed or free — no entry
gate, no new button required); completion is realistically a free-skate goal:
at skate speed the 8–10 km route cannot fit the 120 s timed run (`:85`), so
timed runs bank lifetime stamps and partial `chalBest` only.

**Capture rule — physical arrival, proximity stamp.** Each frame in
`mode==='play'` (and `!state.survival`), if the player is within **25 m** of a
station centre (`hypot(player.x-s.x, player.y-s.y)`, same idiom as the ledge
scan `:5126`), stamp it: lifetime set + per-run set + toast
`Photo spot N ✓ (3/10)`. This is deliberately *not* tied to compare or
`saveShot`:

- Compare **teleports** the player to the station (`:2646`) — a compare-based
  stamp could be cheesed by pressing C 10 times (`compare.index++` cycles all
  stations, `:2643`). Proximity-in-play cannot: compare pauses the run
  (`:2629`), so the teleport frame never stamps. Arrival must happen under
  the player's own motion (any vehicle — stamps are vehicle-agnostic).
- `saveShot` is a PNG download (`:4946-4951`); forcing it makes stamps depend
  on phone download behavior. Visit-only v1; photo-required is an owner knob.

**Per-run progress** is one new `CHALLENGES` entry
`{id:'photoTour', label:'Photo Tour — all 10 spots', target:10, bonus:500}`,
driven by `chalSet('photoTour', photoRunVisited.size)` — the pause-menu row,
✓ state, best persistence in `rsw.challenges`, and the once-per-run bonus all
come free (`:1265-1294`). The fieldset bonus (500) is the largest in the table
(largest existing 400, `:1247`) because it is the largest journey.

**Lifetime persistence** — new key **`rsw.photo.v1`** (coexists with
`rsw.best`, `rsw.challenges`, `rsw.inventory.v1`, `rsw.base.*.v1`, `rsw.rider`):

```json
{ "visited": [1,2,5], "tourRuns": 1, "cosmeticUnlocked": false }
```

Saved at stamp time with the established try/catch (`:1260-1262` pattern), so
quitting, crashing, or restarting mid-run never loses a stamp. Per-run state
resets via the existing `resetChallenges()` at `startRun` (`:5421`); lifetime
state never resets.

**Reward (recommendation; owner knob).** (a) Per-run completion: existing
`award(500, …)` path — toast, combo increment, trick-log entry on the results
screen (`:5007`, `:65-76`), Victory emote (`:1287-1290`) — fires once per run
via `chalDone` (`:1281`). (b) Lifetime first-ever 10/10: one-time cosmetic —
lock rider variant **E "Summer"** (`RIDER_VARIANTS` `:908-914`, currently
selectable by key `0`/menu) until `cosmeticUnlocked`; A–D stay free. Flagged
as a knob because it retracts an existing free choice; the zero-risk variant
is a "★ Photo Tourist" marker on the pause row instead.

## 2. UX (phone-first, portrait 390×844, touch targets ≥44 px)

| Moment | Treatment | Site |
|---|---|---|
| En route | `#spot-arrow` retargets from nearest ledge to **nearest station unvisited this run** (any vehicle); `#spot-dist` text becomes `NNN m · Photo spot k · 3/10`. Tour arrow wins over ledge arrow while unvisited stations remain this run; falls back to ledge hint (`:5130-5139`) after per-run completion. | `updateHud` branch `:5121-5139` |
| Stamp | Toast `Photo spot 7 ✓ 4/10 — press C to compare` (existing `toast` `:4984`), 3 s. No sound required (optional reuse `sound('point')` `:5011` pattern — knob). | stamp site |
| At station in compare | `#cmp-info` appends `· ✓ stamped` / `· not stamped — ride here to stamp` when compare is opened at that station. Teaches the anti-cheese rule in situ. | `:2653-2658` |
| Pause menu | Existing challenge row renders `✓ 10/10 · best 10` (`:1270-1271`) — persistent progress at no new DOM cost. | `:1304+` |
| Completion | `award` toast + Victory emote in-world; results screen shows `Challenge ✓ Photo Tour…` in the trick log automatically. | `:1283`, `:5007` |
| Button (optional v1.1) | Title button `#tour-btn` beside Free skate (`index.html:155`) → `startRun(false,false)` + toast of lifetime progress. Pure convenience; tracking works without it. Wiring mirrors `onClick('free-btn',…)` `game.js:3845`. | `index.html`, `game.js:3844+` |

Quit/restart semantics: `quitToTitle` (`:5552`) and R-restart both funnel
through `startRun`, which resets per-run progress (`:5421`) and leaves
`rsw.photo.v1` untouched — stamps banked, run count only increments on
completion. Closing the tab mid-run loses nothing (stamp-time saves).

## 3. Survival interplay

**Recommendation: tour inactive in survival; compare/photo/save remain
available as inspection tools (unchanged).** Justification from the shell:

- Survival scoring already suppresses the challenge surface: `award` skips
  the trick log (`:5007`) and `scoreTick` skips buckets (`:4997`) under
  `state.survival`; the survival economy is haul/inventory
  (`rsw.inventory.v1`, `:4003`), not score. A score-bonus tour would pay into
  a currency survival deliberately ignores.
- Survival is a 240 s wall-clock day (`SURVIVAL_SECONDS` `:90`) with forced
  skate start (`:5440`) — a 10-station, ~9 km stampede conflicts with the
  day/raid loop and is infeasible regardless.
- Implementation is one gate: stamp check requires `!state.survival` (the
  same condition shape as `:5007`). Survival players opening compare still
  get the station banner; the suffix reads as inspection-only.

**Compare-restore behavior today (F3 fix, current working copy)** — tour
design leans on it: `compareSpot` saves the ride pose on first entry only
(`:2620-2621`), records `compare.origin` and stamps `pauseStartedAt` in play
(`:2626-2627`); `resumeGame` restores pose via `leaveCompare` (position/
heading restored, **velocity zeroed** `:2592-2603`), returns to title/over if
entered from there instead of stealth-starting play (`:5530-5546`), and
compensates the survival wall clock (`:5535-5538`); `startRun` calls
`leaveCompare()` before `placePlayer()` (`:5434`) so restart-from-compare
respawns cleanly. Implications: (1) a tour player who rides to a station,
compares, then resumes loses speed but not place — acceptable texture;
(2) stamps keyed to play-mode proximity are immune to all compare paths,
including title-screen compare (mode `title`→`paused`, never `play`).

## 4. Implementation plan (ordered, one slice)

1. `CHALLENGES` += `photoTour` entry after `:1249` (target 10, bonus 500).
2. Lifetime store beside `chalBest` (`:1251-1263` pattern): `loadPhotoTour()/
   savePhotoTour()` for `rsw.photo.v1`; `photoRunVisited = new Set()` reset in
   `resetChallenges` (`:1295-1300`).
3. Stamp check in the per-frame play update, next to the existing frame-level
   challenge sampling (`chalSet('topSpeed',…)` site): gate
   `state.mode==='play' && !state.survival`; on stamp → lifetime save,
   `chalSet('photoTour', photoRunVisited.size)`, toast.
4. Arrow retarget in `updateHud` (`:5121-5139`): if tour active this run and
   unvisited remain, nearest unvisited station replaces ledge target;
   `#spot-dist` shows `… m · Photo spot k · n/10`.
5. `#cmp-info` suffix at `:2655`: `✓ stamped` iff `n ∈ visited` (lifetime),
   else `ride here to stamp`.
6. Lifetime-completion hook in the `chalSet` completion branch (`:1281-1290`)
   or stamp site: if lifetime visited reaches 10 and `!cosmeticUnlocked` →
   set flag, save, toast (cosmetic application per knob decision).
7. Optional: `#tour-btn` in `index.html` after `:155` + one `onClick` line.
8. Probes: extend the `__rsw` challenge block (`:4970-4974` pattern) with
   `__rsw.photoTour = () => ({run:[...photoRunVisited], life: photoLife})`.

No `data/game/` additions: stations already ship via `web/photo_spots.js`
(`game.js:19`); radius/target/bonus are constants beside `CHALLENGES`.

## 5. Headless proof list (Playwright, SwiftShader 390×844)

1. Free skate; probe-teleport player within 25 m of stations 3, 10 (and
   >25 m from others) → stamps fire, `chalRun.photoTour === 2`, pause row
   `2/10`; **reload page** → `rsw.photo.v1.visited` still `[3,10]`.
2. Anti-cheese: from title, press C 10× (compare at all stations) → zero
   stamps, lifetime unchanged. From play at spawn, C-cycle 10× → zero stamps.
3. Completion: stamp remaining 8 (probe teleports, still in `play`) → bonus
   awards **once** (`chalDone` fired, one trick-log entry), Victory/toast
   seen; stamping again same run does not re-pay. Next run: bonus pays again;
   `cosmeticUnlocked` stays set (fires once ever).
4. Survival: `startRun(true,true)` path (survive button) → ride/teleport to a
   station → **no stamp**, no toast; compare still opens and shows banner.
5. Timed run: stamp 1 station <25 m → lifetime banks it, per-run shows 1/10,
   no completion at 2:00; results screen lists no tour row in trick log.
6. Zero console errors throughout; `saveShot` PNG at a stamped station still
   downloads (regression check on `:4943`).

## 6. Risks & owner knobs

| Knob | Options | Recommendation |
|---|---|---|
| Completion scope | per-run 10/10 vs lifetime cumulative | Both layers (per-run bonus + lifetime bank) |
| Entry modes | free-only vs all non-survival | All non-survival tracked; free is where completion lives |
| Capture | visit-only vs photo-required (`saveShot` in compare) | Visit-only (anti-cheese by construction) |
| Radius | 15 / 25 / 40 m | 25 m (≈ station road width; phone GPS not involved — player pos is sim-exact) |
| Bonus | 300 / 500 / 750 | 500 (largest existing is 400) |
| Lifetime reward | lock variant E / star marker only / nothing | Star marker v1; variant-E lock only if owner accepts retracting a free cosmetic |
| Survival | excluded (recommended) vs haul-neutral tracking | Excluded |
| Stamp sound | reuse `sound('point')` vs silent | Owner taste; silent is safer on phone |

Risks: (1) probe-teleport is how headless tests stamp — real players must
actually ride; station 7 (north terminus, `:13`) is the long pole and may
need the arrow to remain legible at 2 km+ (dist text caps fine).
(2) `compare.origin`/F3 behavior is in-flight in another lane's working copy;
re-verify `:2615-2660/:5527-5550` line refs at implementation time.
(3) Stations have no `radius` in data (`data/photo_spots.json:7-16` schema 1);
25 m is a code constant — if stations ever gain per-station radii, data schema
bumps to 2 via `export_web_town.py`, outside this slice.

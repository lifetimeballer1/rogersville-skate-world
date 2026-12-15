# SWARM3 20261214 — Grind spot ends + approach collision audit (grindends)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified by
`git log` in the junction + grep: no `extrasOn`/`canGrind`/`endGrind` symbol
exists in `web/game.js`). Read-only audit — no browser run, no code edited
(cloud/light). Line refs are `web/game.js` at `93fc92e`. This doc covers only
what the earlier grind docs did not quantify: end geometry, entry-angle paths,
and the bench-overlap geometry. Cross-refs: `grind.md` (mechanics audit @
`80d325f`), `grindfix.md` (D1–D5 fix spec, **not applied** at HEAD — verified
above), `grindplace.md` (placement). Confidence tags: [seen] = read in code,
[estimated] = computed from code constants, [unknown] = needs a runtime run.

## Verdict

**FAIL.** Rolling shallow/end-on approaches mount and grind correctly, but
every approach that *fails* the mount gates ghosts straight through the solid-
looking ledge box / rail posts — grind spots have no colliders at all. The
ends are misaligned with the visuals in both directions: an end-on rider's
board is already ~0.74 m inside the ledge box when the mount pops them up
[made from `len/2` + mount inset, estimated], and every clean exit drops the
lift 0.47→0 in one frame while the board still straddles the last 0.27 m of
the visual end. Mounting from the side teleports the rider up to 0.9 m
laterally × 0.47 m up × up to ~80° of heading in a single frame. With extras
OFF the mesh hides but the spots stay fully live (invisible mounts) — still
unfixed at HEAD, per `grindfix.md` D1.

Checked-safe (no action): no tunnelling at the dt clamp (worst step 0.5 m at
10 m/s × 0.05 s ≪ every window, [estimated]); no re-mount loop on a single
pass (exit 1.75 > mount 1.70, moving outward); a bailing landing cannot mount
(`bail()` zeroes `v` at `:5417` before the move/detect order).

## Glossary (6)

- **Spot:** one `grindSpots` record `{x,y,ang,dx,dy,len,lift}` (`:2426`,
  pushed `:3498-3502` spawn cluster, `:3664-3668` facade scatter). Always
  `len:4.0, lift:0.47`, no `kind` field at HEAD.
- **Corridor:** the mount rectangle about a spot centre: `|along| ≤ 1.7`,
  `|across| ≤ 0.9` (`:6381-6382`) — 3.4 m × 1.8 m, centred on the spot.
- **End face:** the visual end of the prop — ledge box end at `|along|=2.0`
  (coping 2.02, `:2999-3000`), rail bar end at 2.0 with posts at ±1.7
  (`:3004-3007`).
- **Ghost pass-through:** riding through a ledge/rail/bench visual at ground
  level with no push, slow, or bail because nothing registered a collider.
- **Ghost mount:** a grind locking on (toast, sound, lift, snap) to a spot
  whose mesh is hidden (extras OFF) or that the rider never visually touched.
- **Snap:** the one-frame teleport on mount/hold — position rewritten onto
  the spot line (`:6412-6413`), `lift=0.47` (`:6415`), heading rewritten to
  the axis (`:6414`).

## Current geometry (verified)

| Quantity | Ledge | Handrail | Source |
|---|---|---|---|
| Visual along span | ±2.0 (coping ±2.02) | bar ±2.0, posts ±1.7 | `:2999-3007` |
| Visual across span | ±0.40 (coping ±0.42) | bar ±0.03, posts ±0.035 | `:2999-3007` |
| Visual top z | 0.46 | 0.78 (bar base 0.72 + 0.06) | `:3000`, `:3007` |
| Grind `lift` (both kinds) | 0.47 ✓ | 0.47 — board rides 0.31 **below** bar top | `:3501`, `:3667` (grindfix D2) |
| Mount window | `|along|≤1.7`, `|across|≤0.9` | same (kind-blind) | `:6379-6382` |
| Exit trigger | `|along|>1.75` or `v<1.4` | same | `:6398` |

Collision reality [seen]: `pushOut` (`:3802`) tests town building footprints
only; `pushOutExtra` (`:3836`) tests `extraColliders`, which is populated
solely by survival entrance pieces (`:6908`). `ledgeProp`/`handrailProp`
(`:2998-3008`) and `benchProp` (`:2991-2995`) only paint boxes into the
`extras`/`props` Paint buffers — no collider, footprint, or end-stop is ever
registered for any grindable (grep: only call sites `:3496-3497`, `:3657`,
`:3662-3663`). The collision pass (`:6342-6372`) runs *before* detection
(`:6375`), and detection is the only interaction a spot ever has.

## Approach-path audit per entry angle

θ = acute angle between heading and spot axis (0° = end-on, 90° = side-on).
Mount gates [seen, `:6375-6384`]: category `skate`, `trick.air ≤ 0.0001`,
`v > 2.0`, inside corridor, `|alongV| ≥ 1.4` where
`alongV = v·cosθ` (`:6383`). Hence θ_max(v) = acos(1.4/v) [estimated]:

| v (m/s) | 2.1 | 3 | 4 | 5 | 6 | 8 | 10 (clamp `:6220`) |
|---|---|---|---|---|---|---|---|
| θ_max | 48° | 62° | 70° | 74° | 77° | 80° | 82° |

| # | Approach | Behaviour today | Evidence |
|---|---|---|---|
| A | End-on θ≈0, `|across|≤0.9`, from beyond the end face | No collider: board tip enters the ledge box face-first; mount fires only when centre reaches `|along|=1.7`, i.e. centre 0.3 m *inside* the visual footprint (tip ~0.74 m in for the 0.88 m skate deck `:199`), then lift pops 0→0.47. At a rail this is exactly the post plane (±1.7, `:3004`) — mount coincides with clipping a post | `:6382`, `:6415`; [estimated] distances |
| B | Shallow diagonal θ≤θ_max(v) | Enters corridor through its long side (`|across|=0.9`) and mounts *that frame*: lateral snap ≤0.9 m onto the centreline, lift pop, heading snap θ→axis. For a rail (half-width 0.03) that is a mount from up to 0.9 m away in open air beside the bar — a ghost mount with the prop visible | `:6381-6385`, `:6412-6415` |
| C | Steep diagonal 70–82° | Mounts only at v≳4–10 (θ_max above) with the maximum snap: ~80° heading rewrite + ~0.9 m lateral in one frame. Below the speed for that angle it degrades to row D (ghost through) | `:6383-6384` |
| D | Side-on θ≈90° (also any θ>θ_max) | Never mounts at any speed (`alongV<1.4` always). Rider crosses the 0.8 m-deep ledge box, the rail bar and both posts at ground level: no push-out, no slow, no bail — ghost pass-through. Crosses the bench first at coincident spots (§bench) | `:6384`; no colliders (§geometry) |
| E | End-on from the far end (θ≈180°) | Symmetric to A with sign −1: works the same, same 0.3 m clip-in and end drop at the far face. `alongV` sign is stored and drives travel + heading (`:6385`, `:6396`, `:6414`) | `:6383-6396` |
| F | Airborne (ollie onto the spot) | No mid-air mount at all (`trick.air≤0.0001` gate). Touchdown-frame mount only if the post-move sample lands inside the corridor with gates passing (`landTrick` clears air at `:5441`, runs before move `:6328` and detect `:6375`) — so an ollie aimed at the *end* overshoots the ±1.7 window and lands at ground level inside/through the box with no land-on-lift. Safe edge: a bailing landing zeroes `v` (`:5417`) so it cannot mount | `:6375`, `:6320-6325`, `:5441` |
| G | Slow rolling v≤2.0, or `|alongV|<1.4` | No mount; ground-level ghost through whatever remains of the row. Note `v` may already have been halved by a `pushOut` hit this same frame (`:6354-6357`) before detection — a clipped approach can fail the gates *because* it clipped | `:6375`, `:6356` |
| H | Non-skate category (bike/car/pickup/suv + variants) | Never mounts, never blocked: vehicles drive through ledges, rails and posts at any angle/speed. Longboard **does** mount — it maps to category `skate` (`VEH_CAT :231`, `rigCat :233`). Switching vehicle mid-grind clears grind+lift instantly (`:3940-3945`) | `:6375`, `:3940` |
| I | Steering / ollie *during* a grind | Steering is inert: the hold branch overwrites x/y and heading every frame (`:6412-6414`) — carved input only scrubs speed (`:6234`|). Ollie charge and pop are blocked by `!grind` (`:6300`, `:6303`); manual is cleared on mount (`:6387`) and `manualWanted` requires `!grind` (`:6202`). You cannot steer off the side or pop off the end — the only exits are the two end/slow triggers | `:6394-6421` |

Frame-sampling: detection is a point sample after the move (`:6328` →
`:6378`). Minimum corridor traversal is the 1.8 m side-on crossing (row D)
and steps are ≤0.5 m even at the 0.05 s dt clamp (`:6915`), so samples
cannot skip the corridor [estimated] — the failures above are by-design
gates, not tunnelling.

## End behaviour (falling off the ends)

- **Aligned exit (the common case) [seen `:6398-6410`]:** crossing
  `|along|>1.75` pays the lump, maybe +1 combo, sets `grind=null` and
  `player.lift=0` *the same frame*. The visual prop continues to ±2.0/2.02,
  so the board drops 0.47 m while its centre is still 0.25 m inside the
  visual span (rear of the deck straddles the end face for ~0.27 m of centre
  travel) [estimated]. There is no fall: `trick.air` stays 0, no landing
  sound/score, speed preserved. Heading stays axis-aligned from the last
  hold frame (`:6414`), so the roll-off itself reads clean — only the
  one-frame 0.47 m sink through the coping reads wrong. The smooth decay
  branch (`lift -= 4·dt`, `:6422`) that would soften this is bypassed by the
  instant `lift=0` at `:6410`.
- **Slow exit (`v<1.4`) [seen `:6398`]:** same instant drop, but mid-spot —
  e.g. v halved repeatedly by an overlapping `extraColliders` piece (bail is
  exempt while grinding, `:6355`/`:6369`, but the halving is not). The rider
  then rolls the rest of the box length at ground level, inside the solid visual.
- **Mount/exit hysteresis:** mount closes at 1.70, exit opens at 1.75 — a
  rider cannot re-mount on the same outward pass (checked safe), but a
  mount taken *at* the boundary heading outward (row B entry at
  `|along|≈1.7`) exits within ~0.05 m — one frame at 8 m/s — and still
  collects the full exit lump (`10 + timer·20`, `:6399`; pricing is
  grindfix D2/D5 territory, noted here because it is an *end-boundary*
  exploit).
- **Sideways fall-off: impossible by construction** — position is rewritten
  to the centreline every hold frame (`:6412-6413`). Even a building
  push-out earlier in the frame is overwritten by the snap (collision
  `:6346-6372` precedes the hold `:6394`).

## Bench overlap at facade midpoints (quantified)

Facade source [seen `:3655-3669`]: bench roll `rnd()<0.34` places
`benchProp` at `mid + n·2.3`; grind roll `rnd()<0.16` places a ledge/rail at
`mid + n·2.6` — independent rolls, same `mid`, no shared guard, and the
facade grind has **no** `clearOfBuildings` check (the spawn cluster does,
`:3495`). P(both on one eligible facade) ≈ 0.34×0.16 ≈ **5.4%** [estimated,
assuming independent sequential `rnd()` draws]; eligible facades are those
with `street≠null` (`(downtown||retail) && area>70`, `:3601`). Half of those
(≈2.7%) are ledges, half rails (`rnd()<0.5`, `:3662`).

Geometry in wall-distance d from the facade line (bench local frame `:2857-2861`;
backrest `+ly` maps to −n for both windings, derived from `:3597` + `:3656`)
[estimated from `:2991-2995`, `:2998-3007`]:

- **Ledge coincident:** bench seat d 2.05–2.55 (z 0.41–0.45), legs d 2.075–2.525
  at along ±0.7, backrest d 2.045–2.095 (z 0.45–0.81). Ledge spans d 2.2–3.0,
  along ±2.0, z 0–0.46. The seat front (d 2.2–2.55) and both legs are buried
  inside the ledge solid; the backrest clears the ledge's wall face by
  0.105 m and rises 0.35 m above the coping behind it. Reads as one fused
  bench-ledge. The grind line (d 2.6, lift 0.47 vs coping top 0.46) itself
  does not clip the backrest.
- **Rail coincident:** posts at along ±1.7 clear the bench (along ±0.9), but
  the bar (d 2.57–2.63, z 0.72–0.78) passes 0.02 m street-side of the seat
  front edge (d 2.55), and the grind board at lift 0.47 skims 0.02 m above
  the seat top while the bar hangs 0.25–0.31 m above the board — legs cross
  the bar plane for the whole bench-overlap segment.
- **Approach:** a street-side approach meets the grind corridor (d 1.7–3.5)
  before the bench (d 2.05–2.55). Shallow entries snap to d 2.6 and skip the
  bench; steep/side-on entries ghost through bench then prop (row D).
  Benches have no collider either (paint-only, §geometry), so nothing in the
  game ever interacts with the coincidence — it is purely visual, but it is
  on the grind line, i.e. exactly where faces are looking.

## Extras OFF: ghost mounts (still live at HEAD)

The toggle (`:4052-4058`) flips only `extrasMesh.visible` and the button
class — the *only* writes to `visible` in `web/` (grep). `grindSpots` is
untouched, and detection (`:6375`), hold (`:6394`), scoring ticks, challenge
metres (`:6416`) and the survival stamina drain keyed off `grind` (`:6183`)
never consult it [seen]. Consequences for approach/end behaviour:

- Every row A–H above still mounts with extras OFF: invisible toast, sound,
  lift pop and heading snap on empty air at each spot — a ghost mount, not a
  "ghost collision" (nothing pushes; the spots never had colliders).
- Toggling OFF **mid-grind** keeps the lock: the rider finishes the invisible
  spot to its end/slow exit normally.
- Toggling OFF then riding a slow/side-on line (rows D/G) is indistinguishable
  from extras ON — because physically nothing differs; only the mesh changed.
- A world rebuild resurrects the mesh (`extrasMesh = extras.mesh(...)`,
  `:3779-3780`, default visible) regardless of the player's toggle choice,
  while the rebuilt spots (cleared `:3340`, re-pushed) stay live either way.

This is `grindfix.md` D1, still unfixed at `93fc92e` (no `extrasOn` symbol —
grep above). The Blender-map path does not change it: extras are explicitly
excluded from the hide set (`:6974`) and spots persist alongside it.

## Top 5 risks

1. **Ghost pass-through is the default failure path.** Rows D, G, H and the
   `|across|>0.9` slice of A all ride through solid-looking ledge boxes,
   rails and posts with zero response (no colliders exist for spots,
   `:3802`/`:3836` vs `:2998-3008`). Cars and bikes treat every grind spot as
   holograms; skaters learn rails can be ridden through end-first.
2. **Mount snap is a 1-frame teleport of up to 0.9 m lateral + 0.47 m lift +
   ~80° heading** (`:6412-6415`, row B/C). It can snap the rider through an
   adjacent prop/bench edge, and against a facade (spots at d 2.6) the snap
   target sits 0.5 m from the backrest of any coincident bench.
3. **Every exit clips.** Instant lift→0 at |along|=1.75 while the visual
   runs to 2.0–2.02 (`:6410` vs `:3000`): even a perfect end-on grind sinks
   through the coping for the last 0.27 m; a slow exit sinks mid-box and
   ghost-rolls the remainder. Mounts clip symmetrically (row A).
4. **Bench-coincident spots ≈5.4% of eligible facades** [estimated] fuse a
   bench into the ledge (seat/legs inside the solid, backrest behind) or
   run a rail 0.02 m off the seat front with the board skimming the seat —
   independent rolls at `:3655-3669`, no exclusion, no clearance check.
5. **Extras OFF still mounts invisible spots** (`:4052-4058` vs `:6375`):
   the HUD switch lies in both directions (off = invisible-but-live spots,
   rebuild = mesh silently back ON at `:3779`), compounding risks 1–3 for
   anyone who turned extras off to avoid them.

(Honourable mention, already specced as grindfix D2: rails are ground at
ledge lift 0.47, 0.31 m below the bar top — row A/B mounts on rails clip the
posts/bar visually for the whole ride.)

## S / M / L slices (proposed, NOT applied)

### S — small, targeted, no new systems
- **S1 Bench exclusion:** one guard at `:3655-3669` — roll the bench first
  into a flag; skip the grind roll when set (or offset the grind to d 3.2).
  Kills risk 4 outright. (Also record bench positions in a `benchSpots`
  array, mirroring `grindSpots`, purely so the proof bar can assert it.)
- **S2 End-drop softening:** delete the instant `lift=0` on exit (`:6410`)
  and let the existing decay (`:6422`, 4/s ≈ 0.12 s) run; move the exit
  threshold (`:6398`) from `len/2−0.25` to `len/2+0.05` so the sink happens
  past the visual end face instead of inside it. Two-line change; kills the
  aligned-exit clip in risk 3.
- **S3 Kind-aware corridor (subset of grindfix D2):** `|across|` tolerance
  0.45 ledge / 0.30 rail instead of 0.9 (`:6381`) — halves the worst snap.
- **S4 Extras gate, detection-only subset of grindfix D1:** `extrasOn`
  flag beside `extrasMesh` (`:2743`); toggle sets it; detection prepends
  it; toggling off mid-grind nulls `grind`+`lift`. (Full D1 — minimap,
  guidance, rebuild persistence — stays in grindfix.)

### M — medium, one refactor
- **M1 End-stop colliders + mount exception:** register each spot's end
  faces (ledge end boxes; rail post discs + bar-end caps) as push-out
  polygons in a grind-collider list, applied in the collision pass
  (`:6342-6372`) *only when this frame's eligibility test fails* — requires
  hoisting the detection maths (`:6378-6384`) into a pure pre-collision
  query returning `mountSpot|null`, reapplied after movement. Rows A/D/G
  then stop/bounce at ends instead of ghosting, while legal mounts still
  snap. This is the smallest change that gives spots physical ends.
- **M2 Kind/lift table (grindfix D2 whole):** record `kind` at both push
  sites (`:3498`, `:3664`); rail lift 0.79, ledge across 0.45 / rail 0.30.
  Fixes the under-bar ride and the post-plane mount coincidence.
- **M3 Real exit fall:** on end-exit, convert lift to a short `trick.air`
  drop (airV from √(2·9.81·lift) ≈ 3.0 m/s for 0.47) with landing through
  the existing `landTrick` path, instead of the S2 decay. (Needs the
  M1 ordering care: landing inside the corridor must not re-mount same
  frame — the v/air gates already mostly ensure this.)

### L — large, unification (build on grindfix, don't fork it)
- **L1 Swept approach system:** segment-vs-OBB test (previous→current
  position) replacing the point sample; per-angle response table
  (mount / end-stop / side-deflect / slow-ghost→bail) driven by the pure
  eligibility query from M1; airborne mount when falling onto the line
  (row F ollie-on support, landing-grind without the touchdown-frame race);
  always-on per-kind prop colliders with the mount-window exception only.
- **L2 Placement solver:** facade grind spots get centre+ends clearance
  (buildings, benches, doorways) mirroring the spawn cluster's guard
  (`:3495`) — `grindplace.md` proposal; bench registry from S1 becomes an
  input, not just a test hook.
- **L3 Full grindfix land:** extras gate everywhere (D1), per-metre pricing
  with `endGrind(reason)` unifying end/slow/extras-off/vehicle-switch
  exits (D4), per-spot cooldown killing the boundary micro-pass (D5).
  This audit's end thresholds become parameters of `endGrind`, not magic
  numbers at `:6398`.

## Proof bar (scripted approaches at angles/speeds)

No ride-along was run this pass [unknown runtime]; the bars below are the
acceptance gate for whichever slice lands. Harness hooks already exist:
`window.__rsw` exposes `player`, `grindSpots`, a `grind` getter, `pushOut`,
`pushOutExtra` (`:2419-2422`, `:5353-5355`). There are **no** grind tests in
`tests/` at HEAD (grep: no matches) — the harness is new work inside S/M.

**Scripted matrix.** For a chosen ledge spot and a chosen rail spot (one
spawn-cluster, one facade), teleport-spawn the player at spot-relative
poses and step fixed dt = 1/60 and dt = 1/20 (the 0.05 clamp):
θ ∈ {0°, 15°, 30°, 45°, 60°, 75°, 82°, 90°, 180°} ×
v ∈ {1.5, 2.1, 3, 5, 8, 10} m/s × across-offset ∈ {0, 0.45, 0.9, 1.2} m ×
extras ∈ {on, off} × vehicle ∈ {skate, longboard, bike, car} (full grid for
skate; {0°,45°,90°}×{3,8} for the rest). Per frame record
`along, across, grind!=null, player.lift, player.x/y, v` and the board
footprint∩prop OBB overlap.

**Assertions (post-fix contract).**
1. Mount iff θ≤θ_max(v) (recomputed from the *new* gates), within the
   kind corridor, `|along|` inside the mount window — every cell matches
   the table in §approach; rows D/G/H never show `grind!=null`.
2. **Zero clip frames:** no frame where the board footprint intersects the
   prop OBB at z below the prop top while `grind==null` (ghost detector),
   and none while grinding with board z ≠ lift±0.02 (includes rail bar).
3. **Exit continuity:** `|Δlift|` per frame ≤0.1 m during exit, exit
   centre at/past the visual end face −0.05 m, no `trick.air` teleport.
4. **Extras OFF:** `grind` stays null in every cell, lift stays 0 —
   including a mid-grind toggle-off cell (grind ends that click).
5. **Bench invariant:** generated town contains zero grind spots within
   1.0 m of a bench centre (needs the S1 bench registry; today the scan
   would find ≈5.4% collisions [estimated] and fail — that failure *is*
   the regression test for S1/L2).
6. **Frame invariance:** mount/no-mount decisions identical at dt 1/60 and
   1/20 for every cell (guards the point-sample tunnelling question).

**Pass bar:** all six assertions green on the full skate grid + vehicle
subset, both dt values, before any slice is called done; desktop/headless
only — phone-browser feel (snap legibility at 390px) still needs the user's
device per studio rules, and is a [unknown] until then.

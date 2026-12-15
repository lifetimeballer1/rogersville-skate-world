# SWARM2_20261214 — AI scenario specs, minimal avoidance, seeded RNG

Repo: rogersville-world junction only, HEAD `9a35bbd` (read, not run).
Light/cloud pass: targeted reads of `web/game.js` (traffic L1619–1899,
peds L1901–2050, `pushOut` L3801–3871, base colliders L4457–4554, swarm
L6717–6828, frame loop L6902–6909) + `web/base.js` (footprints L342–358)
+ `data/game/base_pieces.json`. Follows `SWARM_20261214_ai.md`; no code
edited, no browser run. All diff snippets below are **specs, NOT applied**.
Labels: `seen` = read at cited line; `predicted` = outcome derived from
that code, to be confirmed by running the scenario.

## 0. Correction to SWARM Issue 3 (Hollow vs base pieces) — `seen`

SWARM said the Hollow "never consults `base.js` footprints". Directly
true, indirectly false: `rebuildBaseColliders()` (L4518) appends every
solid piece's `base.footprint()` rect to the tail of `town.buildings`,
and `pushOut` (L3801) iterates all of `town.buildings`. The Hollow calls
`pushOut(e.x, e.y, 0.45)` (L6809) — so a **closed fence/gate with hp>0
already seals**, by the same path the player uses. Exclusions are
deliberate: open gates (L4537), walk-through types campfire/bedroll/
garden_plot (L4472, D3), destroyed pieces hp≤0 (L4536). Fence/gate
footprints are both 2.0 × 0.3 m (base_pieces.json:7–8) on a 2.0 m grid
(base.js L19), so a row of adjacent fence cells is a gapless wall.

What remains genuinely untested (→ Scenario 1, run FIRST):
spawn-inside-the-perimeter, corner/end slide-around, and the
open-gate-must-pass contract. Tunnelling is arithmetically excluded:
frame dt is capped at 0.05 s (L6905), Hollow speed ≤ 3.8 m/s
(L6802: 2.6 + min(1.2, day·0.12)), max step 0.19 m, vs an effective
barrier of 0.3 + 2·0.45 = 1.2 m. Scenario 1e still asserts it at dt=0.05.

## 1. Deterministic headless scenario specs

### 1.0 Harness contract (prerequisites, all currently missing)

| # | Prereq | Why / where |
|---|---|---|
| H0 | Seeded RNG (§3) with `?aised=` boot param | Without it no placement/route repeats |
| H1 | `__rsw.stepAi(dt)` — fixed-order call of `swarm.update` (L6462 order), `updateTraffic` (L6476), `updatePedestrians` (L6478) with explicit dt, no rAF | Real loop caps dt at 0.05 (L6905) but is wall-clock driven; scripted stepping must bypass `frame(t)` |
| H2 | Direct placement by field mutation (no new API needed) | Cars: `{edge, dir, s, speed, cruise}` — next step recomputes `x,y` from the edge (L1844–1849). Peds: `{path, s, dir, speed}` — `applyPedTransform` overwrites `x,y` (L1947). Hollow: `{x, y}` on `enemies[]` (exposed via `__rsw.survival.swarm.enemies`, L6899). Player: `__rsw.player` fields `{x,y,h,v}` (L2419) |
| H3 | Per-subsystem timers (§2.4) | S9 cannot pass/fail blind |

Common rules for every scenario: seed `20261214` unless stated; fixed
`dt = 1/60`; sample metrics **every step**; player frozen unless the
scenario scripts it; headless Chromium driving the web build via
`__rsw` probes (no screenshot assertions, ever). Traffic does not run
in survival (L6473) — traffic scenarios run in timed/free-skate mode,
Hollow scenarios in survival; `stepAi` must respect that same gate or
the fixture must set mode per scenario.

Proposed (not applied) H1/H3 hook, ~10 lines near L1775:

```js
Object.assign(window.__rsw, { stepAi(dt) {
  const t0 = performance.now();
  if (survival?.swarm) survival.swarm.update(dt, 0.85, dt);
  const t1 = performance.now();
  if (!state.survival) updateTraffic(dt);
  const t2 = performance.now();
  updatePedestrians(dt);
  __rsw.aiMs = { swarm: t1 - t0, traffic: t2 - t1, peds: performance.now() - t2 };
}});
```

### S1 `ai_hollow_fence_gate` — FIRST (barrier contract)

Fixture (deterministic search, setup-only): `__rsw.baseReset()`, grant
resources (`__rsw.grantResources`, L5256), then scan cells of the active
site for the first row of 5 consecutive cells where
`base.validate('fence', …)` passes; place via `base.tryPlaceAt` at each
cell centre + `rebuildBaseColliders()` (L5257). Row = 10 m wall,
footprint union `x∈[cx−5, cx+5], y∈[cy−0.15, cy+0.15]`. Abort fixture
(not pass) unless `__rsw.baseColliders ≥ 5` and probe sanity
`pushOut(cx, cy, 0.45)[2] === true`.

Common: survival day 1 (`__rsw.setSurvivalDay(1)` → speed 2.72 m/s,
cap `min(18, 3+1·2) = 5`, L6782), `day01 = 0.85` (≥ `SWARM_NIGHT_AT`
0.8, L106), `state.health = 9999` (no death-abort at L6823), player
frozen at `(cx, cy−3.0)`. Hollow: let natural spawns occur (seeded ring
24–38 m, L6758–6759; spawn every 4.5 s, L6784), each new enemy
teleported to the north start line `(cx + off, cy + 8)`,
`off ∈ {−4, −2, 0, +2, +4}`. Run 20 s = 1200 steps.

| Sub | Variant | Pass criteria (numbers) | Predicted today |
|---|---|---|---|
| S1a | Fence row, closed | Every step, every Hollow: centre `y > cy − 0.15` (never enters the rect; push radius 0.45 gives 0.40 tolerance) **and** health stays 9999 **and** after 20 s all 5 still north of the line | Barrier **PASS** (tail-collider chain §0); pairwise separation **FAIL** (see S8) — record separately, don't conflate |
| S1b | Centre piece = gate, closed (`gateState` false) | Identical to S1a | **PASS** predicted (L4537 includes closed gates) |
| S1c | Same gate, open (`__rsw.toggleGateAt(cx, cy)`, L5258) | The `off=0` Hollow crosses within `\|x−cx\| ≤ 0.55` and first health drop occurs ≤ 12 s (≈8 m at 2.72 m/s = 2.9 s + obstacle-free approach) | **PASS** predicted (open gate excluded L4537) — guards against a "fix" that seals open gates |
| S1d | Ends + spawn-inside (characterization, not a gate) | (i) Hollow started at `(cx+5.8, cy+8)` may round the end — assert only no tunnelling through `\|x−cx\|<5` at `y=cy`; record time-to-contact. (ii) Hollow teleported inside at `(cx, cy−1.5)` (simulates a ring spawn landing in the yard): record time-to-first-hit | (i) **PASS** no-tunnel; (ii) **FAIL documented**: hits ≤ 2 s — ring spawn (L6758) has no inside-perimeter rejection. Future fix criterion: seeded spawn attempts from a player inside a closed fence rect never place an enemy inside it |
| S1e | S1a at `dt = 0.05`, day 8 (speed 3.56 m/s) | Same barrier assertions, 400 steps | **PASS** predicted (max step 0.19 m ≪ 1.2 m barrier, §0) |

### S2 `ai_traffic_headon` (car–car, post-§2 criteria)

Setup: from `__rsw.trafficGraph`, take the longest edge (record its
length; ≥ 60 m preferred). Car A `{dir:+1, s:10}`, car B on same edge
`{dir:−1, s:10}` (i.e. 10 m from the far end), both
`cruise = speed = 10 m/s`. Player parked 200 m lateral of the edge
midpoint, `v=0` (outside every braking corridor; < 900 m so no far
respawn, L1854). Run ≤ 30 s (1800 steps) or until cars have passed.

Metrics: oriented-box overlap step = `|along| < hlA+hlB && |lat| < 2.0`
(half-width 1.0 ≈ VEH `w/2` 0.93–1.03, L202–206; traffic cars carry only
`halfLen`, L1754). **Pass:** zero overlap steps; lateral centre
separation at crossing ≥ 2.0 m; both cars complete the pass (along-sign
flips) ≤ 20 s; no deadlock > 3 s (fallback variant: if the §2.3 U-turn
resolver fires, pass = one car U-turns ≤ 6 s after first stop **and**
box gap never < 1.2 m). **Predicted today: FAIL** — no car–car code
exists (L1793–1824 projects only the player); cars overlap through
each other on the centreline.

### S3 `ai_traffic_follow` (same-direction car–car)

Same edge/dir: leader `cruise = speed = 6`, follower started 25 m
behind (centre distance) at `cruise = speed = 12`. Player parked as S2.
Run 15 s. **Pass:** min box gap ≥ 1.2 m (same stopGap as vehicle
profile, L1818); follower settles at 6 ± 0.5 m/s with gap 1.2–3.0 m in
the last 2 s; zero overlap steps. **Predicted today: FAIL** (follower
drives through the leader; only the player gets the braking curve).

### S4 `ai_car_ped_crossing`

Fixture search (deterministic, setup-only): sample each ped's path
points (recompute the offset point from `path.pts/cum` + 3.2 m,
L1947–1948) every 2 m; for each candidate find the nearest traffic-edge
point; accept the first pair with crossing angle > 60° and distance
< 4 m. Place the car on that edge 30 m before the crossing point at
`cruise = speed = 10`, ped at crossing −10 m along its path walking
toward it (`speed 1.4`, L1905). Player ≥ 200 m away. Run ≤ 20 s.
**Pass:** zero car-box/ped-circle(r 0.35) overlap steps; min
box-edge↔ped-centre gap ≥ 0.4 m; if the ped enters the car's corridor
the car reaches < 0.5 m/s before any overlap; ped `s` advances ≥ 1 m
within 2 s after the car stops/passes > 10 m away. **Predicted today:
FAIL when paths truly intersect** — cars never check peds, and the ped
freeze (L2037) keys only on the player. Note the trivial-geometry
case: a ped on its own sidewalk passes 3.2 m from a centreline car
(> 1.35 + 0.35 boxes, L1873) — that subcase must keep passing after §2
lateral shifts (see §2.2 arithmetic).

### S5 `ai_traffic_brake_regressions` (pin the tuned player profile)

Static player dead-ahead on the car's edge heading, car `cruise = 12`
approaching from 40 m, 10 s each:
- **Vehicle** (`player.vehType='car'`, v=0): pass = min box gap
  ≥ 1.1 m (coded stopGap 1.2, L1818; supplied measured 1.19 m),
  speed < 0.05 m/s held, gap stable ±0.1 m over final 2 s; then player
  teleports 50 m lateral → car back above 6 m/s within 4 s (accel slew
  2.5 m/s², L1825). **Predicted PASS today.**
- **Rider** (`vehType='skate'`): pass = min gap ≥ 1.8 m (coded 2.0;
  supplied measured 2.01 m). **Predicted PASS today.**
These two are the regression net §2 must not break: apply §2 as
`target = min(target_player, target_agents)`, never replace L1804–1822.

### S6 `ai_junction_determinism`

One car, `cruise = 10`, longest edge into a degree ≥ 3 node; record the
node-id sequence over 6 junction choices or 120 s.
**Pass today (determinism only):** two runs, same seed → identical
sequence and identical positions (rounded 1e-6) at every 10th step.
**Future (post-routing, SWARM fix M-6):** car with a downtown
destination reaches the target node; zero U-turns except at dead ends
(L1832–1834 is the only legal reversal today). **Predicted today:**
determinism FAIL (unseeded, L1836), routing FAIL (uniform random).

### S7 `ai_ped_yield_player`

Ped on its path; player scripted walking head-on toward it at 1.4 m/s
from 10 m (`player.v=1.4`, `h` facing the ped), 10 s.
**Pass:** min player–ped centre distance ≥ 0.8 m; ped lateral offset
changes ≥ 0.6 m within 1 s of the player closing < 4 m; ped `s`
advances again ≤ 1 s after the player is > 3 m away; zero steps with
distance < 0.6 m. **Predicted today: FAIL** — ped freezes in place
inside 2.5 m (L2037–2041, gait frozen too) and the player walks
through it (no ped push-out exists).

### S8 `ai_hollow_separation` (open ground)

Player frozen in the open (fixture check: `pushOut(x,y,0.45)` hit=false
at all starts and at the player). 5 Hollow on a 6 m ring around the
player, health 9999, run until first contact + 5 s (≤ 15 s).
**Pass:** min pairwise Hollow centre distance ≥ 0.60 m on every step
after first contact. **Predicted today: FAIL** — all seek the identical
point (L6807–6808), swarm stacks to ≈ 0 m spacing.

### S9 `ai_tick_budget_stress`

Max load in one cluster ≤ 100 m of the player downtown: 12 cars
(`TRAFFIC_N`, L1626) + 8 peds (`PED_N`, L1905) + 18 Hollow (day 8 cap,
L6782). 5 min sim = 18 000 steps at dt 1/60.
**Pass:** avoidance-block p95 ≤ 0.5 ms/step; total stepped AI
(swarm+traffic+peds incl. mixers) p95 ≤ 2.0 ms/step (studio tick
budget); per-subsystem p95 reported separately (H3); heap growth
informational only (not available on Safari `performance.memory`).
**Predicted today:** timing trivially passes (no pairwise code) but is
currently *unmeasured* — recording the baseline is the point.

### S10 `ai_seed_reproducibility`

Run S6 twice with `?aised=20261214` → trace hashes identical; rerun
with `?aised=20261215` → junction sequence differs within 120 s.
Boot check: two loads with the same `aised` → `trafficStats.speeds`
identical (cruise rolls, L1753). **Predicted today: FAIL** (§3).

Phone gate (unchanged from SWARM): 60 s downtown loop, swarm night —
`fpsEma` ≥ 28, governor never steps down, AI-on vs AI-off Δfps ≤ 2.
Desktop headless numbers are supporting evidence only.

## 2. Minimal avoidance spec (car–car, car–ped; separation steering)

Design rule: stay inside the existing structures — graph `s` advance
(L1826, L1844–1849) and the player-projection profile (L1804–1822).
No spatial hash, no navmesh, no new agent fields beyond `lat`.

### 2.1 Generalise the projection (longitudinal)

Extract L1805–1822 into a helper used for other agents (player path
unchanged, §S5). Other-agent dims: cars `(halfLen, 1.0)`, peds
`(0.35, 0.35)`; `pvAlong = other.speed · dot(otherDir, carDir)` (peds:
`1.4 · dot(ped.dx/dy, carDir)` — ped `dx,dy` already stored, L1949).
Profiles mirror the player ones: car–car stopGap 1.2 m, a=3.2;
car–ped stopGap 2.0 m, a=2.2 (L1818). Per car:
`target = min(target, clamp(pvAlong + sqrt(2·a·max(0, gap−stopGap)), 0, cruise))`,
then the existing slew `±(−4 / +2.5)·dt` (L1825) applies unchanged.

### 2.2 Lateral separation steering (the "steering" half)

New field `car.lat` (init 0 at L1752; reset to 0 in
`placeTrafficCar`, L1683 — respawn teleports must not inherit it).
Frame: left-perp `L = (−dy, dx)`; final position
`car.x += L.x·car.lat; car.y += L.y·car.lat` after L1844–1849.
Both oncoming cars taking the **same signed** local `lat` shifts them
to opposite world sides — separation doubles automatically.

- Oncoming engage: `dot(oDir, carDir) < −0.5`, ahead ∈ (0, 50),
  `|lat_world| < 2.4` → `latTgt = +1.15`. Slew 1.2 m/s → full offset in
  ~0.96 s; worst closing 24 m/s (12+12) gives 50/24 ≈ 2.1 s warning.
  Combined lateral at crossing = 2.30 m vs box need ≥ 2.0 m ✓.
- Otherwise `latTgt = 0`, same slew back (persists across edges —
  field lives on the car, not the edge).
- Longitudinal brake (§2.1) only engages when `|lat_world| < 2.2`, so
  the lane shift, not brake-only deadlock, resolves head-ons.
- Ped interplay: a centreline car shifted 1.15 toward a sidewalk ped
  (offset 3.2) closes to 2.05 m — still > 1.35+0.35 boxes but inside
  the 1.95 m car–ped corridor gate; §2.3 ped step-aside (+0.8) restores
  2.85 m. Both halves are required; neither alone is sufficient.

### 2.3 Deadlock, ped-side, ped–ped

- **Deadlock:** if `target==0 && speed<0.15` accumulate `car.stopT`;
  at > 3 s facing an oncoming car within gap < 3 m, the higher-index
  car (deterministic tiebreak on `trafficCars` order) U-turns in place
  using the dead-end pattern (L1832–1834: `dir *= −1; s = len − s;
  lat = 0`) and holds `latTgt=0` for 5 s. S2 fallback criteria cover it.
- **Ped step-aside:** new `ped.yieldOff` (init 0, L2007), applied in
  `applyPedTransform` as `PED_OFFSET + ped.yieldOff` (L1947–1948).
  Target 0.8 m when a car within 12 m heads toward the ped
  (`dot(carDir, ped−car) > 0.5`) **or** the player is < 4 m away moving
  toward it; slew 1.6 m/s (0.5 s to full). Keep the existing freeze
  only as a hard fallback at < 1.2 m (was 2.5 m, L2037) — S7 asserts
  the stepped-aside path, tuning point flagged.
- **Ped–ped:** pairwise (28 pairs): centre distance < 1.0 m → both
  skip their `s` advance that frame (`hold` flag). No lateral
  ped–ped steering in the minimal version.

Not-applied diff sketch (structure only, in `updateTraffic` after the
player block L1824, and two ped lines):

```js
// per car, after player target computed:
let latTgt = 0;
for (const o of trafficCars) {           // 11 + 8 peds below
  if (o === car) continue;
  const rx = o.x - car.x, ry = o.y - car.y;
  if (rx*rx + ry*ry > 2025) continue;    // 45 m broadphase
  const ahead = rx*pdx + ry*pdy, lat = Math.abs(rx*pdy - ry*pdx);
  const oncoming = (o.dx*pdx + o.dy*pdy) < -0.5;
  if (oncoming && ahead > 0 && ahead < 50 && lat < 2.4) latTgt = 1.15;
  if (ahead > 0 && lat < 2.2) target = Math.min(target,
    clamp(o.speed*(o.dx*pdx+o.dy*pdy) + Math.sqrt(6.4*Math.max(0, ahead-car.halfLen-o.halfLen-1.2)), 0, car.cruise));
}
// peds: same loop over pedestrians[] with (0.35, 0.35, gap 2.0, a 2.2 → sqrt(4.4·…))
car.lat += clamp(latTgt - car.lat, -1.2*dt, 1.2*dt);
// after edge interpolation (L1849-ish):
car.x += -car.dy * car.lat; car.y += car.dx * car.lat;
```

### 2.4 Tick budget at 12 cars / 8 peds (estimates → S9 measures)

| Block | Checks/frame | Notes |
|---|---|---|
| car–car (directed) | 12 × 11 = 132 | broadphase `distSq < 45²` first; `sqrt` only after the lateral gate passes |
| car–ped (directed) | 12 × 8 = 96 | same early-out |
| ped–ped | 8 × 7 / 2 = 28 | one `hypot` each, or squared compare vs 1.0 |
| **Total** | **256** | 15 360/s at 60 Hz; downtown cluster = worst case (all in range) |

≈ 256 × ~40 flops ≈ 10 k ops/frame → **estimated** 0.01–0.05 ms in JS
(not measured — S9 is the measurement). Budget allocation: avoidance
≤ 0.5 ms p95 of the 2 ms total AI budget, leaving the rest to existing
traffic integration, ped mixers (L2041, likely the real cost), and
Hollow `pushOut`. Do **not** stagger or spatial-hash now: revisit only
if S9 p95 > 0.5 ms, then first lever is 1/6-rate updates for cars
> 150 m from the player. Hollow separation (S8) is the same pairwise
pattern at n ≤ 18 (153 pairs) if/when tackled — out of §2 scope.

## 3. Seeded-RNG replacement note

Single mulberry32 stream (Math.imul is spec-exact across engines, so
traces reproduce cross-browser). Not applied:

```js
function mulberry32(seed){ let a = seed >>> 0; return function(){
  a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
let aiRnd = mulberry32(20261214);
window.__rsw.setAiSeed = n => { aiRnd = mulberry32(n >>> 0); };
```

Boot seeding: `?aised=` URL param wins (harness); absent → one
`Math.random()` draw at boot seeds the stream, so shipped sessions
still vary per load while every post-boot roll is sequence-determined.
(`setAiSeed` alone is insufficient for S2/S6 placement rolls, which
happen inside `initTraffic`/`initPedestrians` at load — hence the URL
param. Both hooks are 4 lines total.)

Replace `Math.random()` → `aiRnd()` at exactly these AI-decision
lines (21 `Math.random` lines exist in game.js; 17 are AI):

| System | Lines | Rolled values |
|---|---|---|
| Traffic | L1704 | `randomEdgeNear` edge pick (respawn search) |
| | L1753 | cruise speed 7–12 |
| | L1762, L1763, L1765 (×2) | init edge, dir, s placement |
| | L1836 | junction edge choice |
| | L1859 (×2) | far-respawn dir + s |
| Peds | L1968, L1970, L1978 | relocate path / s / dir |
| | L2019, L2020, L2021 | init path / s / dir |
| Hollow | L6758, L6759 | spawn angle / ring radius 24–38 m |

Leave cosmetic/unseeded (do not touch): L2005 walk-clip phase, L6769
Hollow bob phase, L2572/L2574 texture speckle, L5595 audio noise
buffer. `web/three.module.js` and `web/entrance.js` untouched.
Verification after applying: `grep Math.random web/game.js` returns
only the 5 cosmetic lines; S10 passes; `trafficStats.speeds` identical
across two loads with the same `?aised=`.

Caveat: one shared stream means inserting any new roll shifts every
downstream roll — scenario trace hashes (§S6/S10) must be regenerated
whenever rolls are added. Acceptable at this scale; per-subsystem
streams are the upgrade path only if that churn bites.

## Implementation file list (when approved — nothing applied here)

- `web/game.js` only: H0/H1/H3 hooks (§1.0, §3), `lat`/`yieldOff`/
  `stopT` fields + §2 blocks, 17 RNG line swaps.
- New `tests/` headless scenario runner (tech per existing QA harness;
  repo tests are Python-only today, zero traffic/ped/swarm coverage).

*Skipped/not done (light pass): no scenario run, no gap/timing
re-measured (1.19 m / 2.01 m are as supplied in SWARM), Blender/browser
untouched. Risk: S1 predictions rest on the tail-collider chain being
rebuilt before nightfall in a real session — if `rebuildBaseColliders`
is skipped on some path (e.g. load order), S1a fails loudly, which is
exactly why it runs first.*

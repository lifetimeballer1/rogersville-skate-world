# SWARM3 2026-12-14 — AI tick budget + perf guardrails

Scope: `web/game.js` (+ `web/base.js` ghost) at HEAD `80d325f`, read-only.
Inputs: `SWARM3_20261214_hollowfix.md` (§2 separation cost, §3.2 `aiMs`
spec), `SWARM2_20261214_ai_scenarios.md` (§2.4 budget, §S9),
`SWARM_20261214_ai.md` (Issue 5), `SWARM3_20261214_thermal.md` (S3/M1,
`pushOut` scan). **No code edited, no browser run** — every number below
is code arithmetic or a cited prior estimate, labelled as such.

## Verdict: **CONCERNS — budgets specced, guardrail absent, cost unmeasured**

The arithmetic in the specs is consistent and comfortable: future
avoidance work (traffic 256 checks + Hollow separation ≤459 checks)
estimates at <0.10 ms combined against the 0.5 ms avoidance allocation
inside the 2.0 ms total AI budget. But **none of it is measured**:
`aiMs`/`stepAi`/`aiRnd` do not exist in `game.js` today (grep: zero
hits), S9 was specced and never run, and the one cost that actually
scales — `pushOut`'s linear scan over all buildings, called ≤21×/tick
at night peak — sits *outside* the 459-check headline and outside any
timer. The fps governor (`game.js:2202-2223`) sheds pixels/shadows
when fps < 28; it never sheds AI work, and AI work has no budget to
shed against. Ship the measurement (slice S) before any avoidance
code, or the first pairwise fix lands blind — exactly as
`SWARM_20261214_ai.md:102-105` warned.

## Glossary (6)

- **aiMs** — per-subsystem tick times measured with `performance.now()` around each AI update (`{traffic, peds, swarm, base}`); specced in hollowfix §3.2, not yet in code.
- **Tick budget** — hard ceiling on AI time per tick: total p95 ≤ 2.0 ms, avoidance block p95 ≤ 0.5 ms (SWARM2 §S9/§2.4).
- **Degradation ladder** — ordered list of work-shedding steps (fewer separation iterations → staggered updates → avoidance off) taken when a subsystem sustains over-budget time; never touches player collision.
- **Stagger** — updating different agent subsets on alternating ticks at reduced rate (e.g. half the cars per tick at 2×dt), trading smoothness for halved per-tick cost.
- **Broadphase check count** — cheap squared-distance tests before any `sqrt`/steering math (traffic 256/tick spec, Hollow 459/tick spec); the hardware-independent guardrail beside the ms budgets.
- **Governor** — the existing fps quality stepper (`game.js:2202-2223`: fpsEma < 28 for 4 s → pixelRatio steps `[init,1.5,1.25,1]` → shadows off, one-way until vehicle change). It reacts to frame rate, not to AI cost.

## 1. Current AI cost audit (HEAD `80d325f`, `seen` in code)

Shipped modes never run all three AI systems at once: traffic only
when not survival (`game.js:6473-6477`), Hollow only survival night
and not buildMode (`:6420,6462`), peds always (`:6478`). Real peaks:
**day = 12 cars + 8 peds; night = ≤18 Hollow + 8 peds.** The 38-agent
S9 cluster is a synthetic ceiling reachable only via a forced
`stepAi` (hollowfix §3.2) — budgets below cover both.

| System | Per-tick work today (`seen`) | Checks/tick (arithmetic) | Allocs/tick |
|---|---|---|---|
| Traffic ×12 (`TRAFFIC_N :1626`, `updateTraffic :1786-1899`) | Player-projection braking 1/car (`:1804-1822`, `sqrt` only inside lat gate `:1821`); 2× `trafficEdgeDir` alloc (`:1792,1848` → `:1678-1680`); `groundHeight` 1/car (`:1696`, O(1) grid/DEM `:160-191`); far-respawn `hypot :1853`; junction `.filter` only on edge end (`:1831`, guard ≤8 `:1828`) | 12 player projections; **0 pairwise**. Spec (§2): 132 car–car + 96 car–ped directed broadphase = 228 | 24 arrays (2/car) ≈1,440/s @60 Hz |
| Peds ×8 (`PED_N :1905`, `updatePedestrians :2032-2050`) | `pedPointAt` via `applyPedTransform :1943-1955` — **linear scan from segment 0 every call** (`:1936`), fresh object return (`:1939-1940`); `mixer.update` unless frozen <2.5 m (`:2037-2041`, transform still runs `:2043`); `groundHeight` 1/ped (`:1953`); relocate burst ≤80 tries when far >20 s (`:2045-2048,1967-1972`) | 16 `hypot` (2/ped `:2036,2044`); **0 pairwise**. Spec: +28 ped–ped pairs | 8 objects ≈480/s; relocate spike amortised rare |
| Hollow ≤18 (`createSwarm :6720`, cap `:6782`, `update :6771-6826`) | Seek+`pushOut` only while d>0.9 (`:6806-6810`); `groundHeight :6812`, `atan2 :6816`, `performance.now()+sin` bob `:6814` per enemy every tick; E-kill scan ≤18 `hypot` only on press (`:6789-6791`); spawn tick: `groundHeight+pushOut :6762-6764` + `makeHollow` **8 new `BoxGeometry`** (`:6733`) every 4.5 s (`:6784`) | 18 `hypot`; **0 pairwise**. Spec: 153 pairs ×≤3 rounds = **≤459 dist² checks**, `sqrt` only on violation (hollowfix §2.2) | 18 pushOut arrays (below); 8 geometries/spawn spike |
| Base ghost (buildMode only, `frame :6915` → `base.js:643-646`) | `refreshGhost` **every frame** while active (`base.js:578-580`→`:557-577`): `validate()` runs O(pieces) overlap loop (`base.js:387-391`, cap 64 `:18`) + 5 ground samples (`:395-397`) + footprint alloc (`:345-358`). The sig at `:569-575` dedups only the *emit*, not the validate | ≤64 overlap tests + 5 samples per tick while building | footprint object + corners array per tick |
| `rebuildBaseColliders` (`:4518-4554`, event-driven only: place/gate/load `:4618,4637,4670…`) | Strip old tail by scanning **all** `town.buildings` (`:4520-4527`), append ≤64 base footprints (`:4533-4544`), rebuild gate visuals (`:4553`) | O(B+P) per placement/gate toggle — spike, not per-tick; but each rebuild can grow B by ≤64 forever after | new pts/BB arrays per piece |
| **`pushOut` shared** (`:3801-3829`) | **Linear scan over all `town.buildings` every call** (`:3803`), bbox reject (`:3806`), nearby only: `pointInPoly :3808` + per-edge `hypot :3816`. Fresh `[dx,dy,hit]` return (`:3829`). Build-time `Grid(28)` exists (`:3401,3420`) but is local to `buildWorld`, not retained (thermal M1) | Calls/tick: day 3 player (`:6337`); night ≤3 player + ≤18 Hollow = **≤21** (+3 `pushOutExtra :6352`, which also recomputes collider bboxes per call `:3840-3846`). Bbox tests = calls×B; B is O(thousands) — `town.json` source has 2,557 buildings before runtime merge/filter (`:2319-2324,3383`) + ≤64 base tail (`:4541-4542`), so ~10⁵ cheap tests/tick at night peak, area-dependent polygon work on top | 1 array/call ≈≤1,260/s night peak |

Reading of the table:

1. **The 459 number is not the budget risk.** Hollow separation
   (spec) is 459 dist² checks + ≤36 `pushOut` calls (pass 3 replaces
   today's per-enemy call; pass 4 repair only for moved enemies —
   hollowfix §2.2). Traffic avoidance (spec) is 256 checks ≈10k ops
   (SWARM2 §2.4). Combined predicted <0.10 ms — 20% of the 0.5 ms
   avoidance allocation. These are estimates on unknown hardware,
   not measurements.
2. **`pushOut` is the unbudgeted dominant term.** At night peak it
   runs ≤21×/tick (≤39 with the separation repair pass), each a scan
   of B buildings. No spec budgets its ms; S9 must count calls and
   bbox tests explicitly, or `aiMs.swarm` will absorb a cost owned
   by collision generally. Player `pushOut` (3/tick) is *not* AI and
   must never be shed by an AI ladder — attribute it separately
   (`collisionMs` probe, informational).
3. **Peds may already cost more than future traffic avoidance.**
   8 paths re-scanned from segment 0 + 8 skinning mixers per tick
   (`:1936,2041`) vs 256 spec checks. SWARM2 §2.4 already flags
   "mixers likely the real cost". S9 baseline decides; don't add
   ped–ped/ped avoidance before it.
4. **Bursts hide from p95:** `makeHollow` geometry (spawn tick),
   ped/car relocate ≤80 tries (`:1967,1857`), junction filter,
   `rebuildBaseColliders` on placement. 18,000-step S9 with spawns
   every 270 steps puts spawn ticks at 0.37% — visible at p99/max,
   invisible at p95. Report p50/p95/p99/max per system.

## 2. Budget table (proposed, pending S9 baseline ratification)

Total cap stays SWARM2 §S9: **stepped AI p95 ≤ 2.0 ms/step** over
18,000 steps, first 600 discarded (JIT warmup, hollowfix §3.2),
**avoidance block p95 ≤ 0.5 ms**. Per-system allocations sum to
1.85 ms + 0.15 ms reserve — starting points, rebalanceable by the
technical-director after first S9 run; the 2.0 ms total is binding,
allocations are diagnostic:

| System | p95 budget | Sub-budget | Check-count guardrail (max/tick) |
|---|---|---|---|
| Hollow (`:6771`) | ≤0.70 ms | Separation ≤0.10 ms target (predicted <0.05), hard ≤0.5 ms shared avoidance | ≤459 dist²; ≤36 own `pushOut` calls (18 pass3 + 18 repair) |
| Traffic (`:1786`) | ≤0.45 ms | Avoidance (car–car/car–ped) ≤0.20 ms | ≤228 directed broadphase; `sqrt` only past lat gate |
| Peds (`:2032`) | ≤0.45 ms | Ped–ped ≤0.05 ms (28 pairs) | ≤28 pairs; relocate ≤80 tries counted as burst |
| Base ghost (`base.js:643`, buildMode only) | ≤0.25 ms | — | ≤64 overlap tests; validate cached by cell sig (slice S) |
| Reserve (GC/JIT/noise) | 0.15 ms | — | — |
| **Total** | **≤2.0 ms p95** | **Avoidance total ≤0.5 ms** | Player `pushOut` ≤3 calls/tick tracked separately, never shed |

Notes: (a) In shipped modes only traffic+peds (day) or Hollow+peds
(night) draw simultaneously, so per-mode real peaks sit well under
the synthetic all-38 ceiling — S9 must report all three variants.
(b) Check-count guardrails are the hardware-independent half of the
budget: they fail deterministically on any machine, ms budgets
calibrate them per device. `performance.now()` quantisation
(~0.1–1 ms clamped, Safari) makes single-tick sub-ms reads noisy —
the live degradation signal should be a **windowed mean** (sum
`aiMs` over 60 ticks ÷ 60, updated per second), per-tick series kept
for S9 lab p95 only. Never degrade on one tick.

## 3. Degradation design (`aiMs` → ladder, governor interaction)

**Measurement wiring.** Time at the real call sites, mirroring
hollowfix §3.2's `stepAi` sketch (~10 lines at the `:6899` probe
block): swarm `:6462`, traffic `:6476`, peds `:6478`, base `:6915`
(inside `frame`, outside `update()` — include it or base cost stays
invisible). Expose `__rsw.aiMs` (last tick), `__rsw.aiEma`
(windowed per system), `__rsw.aiLevel`, `__rsw.pushOutCalls`.
`stepAi` gains the same timers so S9 measures the identical code
path; pass a `?aidegrade=1` / probe flag to disable the ladder during
measurement, else S9 measures the ladder instead of the cost.

**Ladder** (enter a level only after the windowed `aiEma` total
exceeds 2.0 ms sustained ~2 s — same accumulated-timer pattern as
`tickGovernor :2206-2208`; exit one level after 10 s below 70% of
budget, thermal S3 hysteresis — one notch per window, no oscillation):

| Level | Sheds (in order) | Invariants kept |
|---|---|---|
| L0 | — (full: separation 2 iter + repair, full pairwise, all mixers) | Everything |
| L1 | Hollow repair pass skipped unless violation persists next tick (−~153 checks); traffic broadphase 45 m→25 m; peds >300 m: mixer frozen (thermal S3) | Separation ≥0.60 still asserted (SWARM2 S8) — L1 must not break it |
| L2 | Stagger: traffic in alternating halves at 2×dt; peds >150 m at ¼ rate (`s`+mixer); Hollow separation every 2nd tick; base ghost validate on cell-change only | Player `pushOut` (`:6337`) every tick; Hollow seek/hit/spawn every tick. **S8 every-step ≥0.60 is waived at L2 by design** — record the minPair curve instead |
| L3 | Separation 0 iterations; traffic avoidance = player-only (today's behaviour); ped mixers off >150 m; ghost validate on-demand | Same as L2 + spawn safety/ejection (hollowfix §1.5 perimeter pass) |

**Governor interaction** (the discriminator is the whole point):
- Ladder keys on `aiEma` only; governor keys on `fpsEma` only
  (`:2206,6909`). If fps < 28 but `aiEma` ≤ budget → GPU/fill-bound:
  governor steps PR/shadows, ladder stays L0 (degrading AI would
  harm gameplay for zero fps). If `aiEma` > budget (with or without
  fps dip) → CPU-bound evidence: ladder steps first, its own 2 s
  timer; governor keeps its 4 s timer independently. Both log to
  console like `:2215-2221` and surface in `__rsw.aiLevel` + the
  settings panel effective-state line (settings lane §2).
- Reset: `resetGovernor()` on vehicle change (`:2192-2200`, called
  `:3933`) also resets the ladder to L0 — but note its early-return
  (`:2193`) skips work when governor never stepped; hook the ladder
  reset *before* that guard.
- Explicit quality presets stand the governor down (settings lane);
  whether they also pin/stand-down the ladder is a boss decision —
  default in this spec: ladder stays active in all presets (it is a
  budget safety, not a quality preference); explicit Low may pin L2.

## 4. Slices

| Slice | Work | Owner |
|---|---|---|
| **S — measure first** | `aiMs`/`aiEma`/`pushOutCalls` probes + `stepAi` timers (hollowfix H1/H3, needs H0 seed); base ghost sig-before-validate cache (`base.js:557` — check cell/rot/pieces-version before `validate`, removes per-frame O(64) when pointer still); run S9 baseline (below) and ratify §2 allocations | engine-programmer |
| **M — guardrails** | Degradation ladder L1–L3 + governor discriminator + recovery/reset wiring + HUD/panel readout; `pushOut` spatial hash retaining `bGrid` (`:3401,3420`, thermal M1) with parity proof (identical push results vs linear scan on a swept fixture) + out-param scratch killing the `:3829` array; ped `pedPointAt` segment cursor (thermal S2) — both only if S9 shows them over budget | engine-programmer (budgets: technical-director) |
| **M — avoidance** | Traffic/ped avoidance spec (SWARM2 §2) + Hollow separation (hollowfix §2), *after* S9 baseline; far-agent stagger exists only as ladder L2, not as default behaviour | gameplay-programmer |
| **L — scale-out** | Unified spatial broadphase for all pairwise systems + distance-based tick LOD framework (SWARM `ai.md` L10: required before >~50 agents) + `aiEma` fed into the thermal 10-min session budget (thermal L1) | engine-programmer + technical-director |

## 5. Proof bar — S9 stress numbers (the run that was specced, not run)

Prereqs: H0 seed + H1 `stepAi` landed (slice S). Common: seed
`20261214`, dt=1/60, rAF frozen, `aiSteps` asserted = step count,
ladder disabled (`?aidegrade=0` default for measurement).

| Run | Fixture | Pass numbers |
|---|---|---|
| **S9-synthetic** (binding) | All ≤100 m of player downtown: 12 cars + 8 peds + 18 Hollow (day-8 cap `:6782`), 18,000 steps, discard first 600, sample `aiMs` every step | Total p95 **≤2.0 ms**; avoidance p95 **≤0.5 ms**; per-system p95 within §2 allocations (or rebalanced with boss sign-off); report p50/p95/p99/max per system; separation checks counter max **≤459/tick**; `pushOut` calls max ≤39/tick night-equivalent; heap growth informational (Chromium only) |
| **S9-day** | Free-skate gates: traffic 12 + peds 8 only | p95 ≤ traffic+ped allocations (0.90 ms) |
| **S9-night** | Survival gates: Hollow 18 + peds 8, `pushOut` active | p95 ≤ Hollow+ped allocations (1.15 ms); spawn-tick p99/max reported separately, not averaged away |
| **Ladder** | Probe budget override forced to 0.05 ms | L1 within ~2 s sustained, L2/L3 stepwise; recovery one notch/10 s window below 70%; player `pushOut` called every tick at every level (counter assert); S8 minPair recorded per level (≥0.60 required L0–L1, curve-only ≥L2) |
| **Governor split** | (a) fps<28 forced with `aiEma` fine; (b) `aiEma` over budget with fps≥28 | (a) governor steps, `aiLevel` stays 0; (b) ladder steps, PR unchanged. Both logs present |
| **Phone gate** (unchanged) | Real phone, Safari portrait, 60 s downtown loop, swarm night | `fpsEma` ≥28, governor never steps, AI-on vs AI-off Δfps ≤2; desktop numbers supporting only. Tie-in: thermal 10-min soak — fps at minute 10 ≥80% of minute 1 at settled settings/ladder level, no perpetual L3 |

*Skipped: no code applied, no S9 run, no phone measurement (spec-only
pass, per lane). Risks: the <0.05 ms separation and 0.01–0.05 ms
traffic-avoidance figures are arithmetic estimates from hollowfix
§2.2 / SWARM2 §2.4, pending the S9 baseline; runtime B (hence true
`pushOut` cost) is unprinted until the slice-S probe runs — budget
its ms only after. Open boss decisions: (1) L2 waiving S8's
every-step spacing invariant vs frame-rate relief; (2) ladder pinned
by explicit quality presets or always-on; (3) whether player
`pushOut` gets its own ms budget now or stays informational until
the spatial-hash slice.*

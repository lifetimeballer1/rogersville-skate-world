# SWARM3 — Substep / swept collision implementation spec

- **Date / scope:** 2026-12-14, spec only. No code applied (diff sketch in §6 is
  illustrative, not landed). No browser run.
- **Tree read:** junction `rogersville-world`, HEAD `80d325f` (docs-only commits
  atop `a2ffe75`; `web/game.js` is byte-identical `a2ffe75..HEAD`, verified by
  `git diff --quiet`). Line numbers below are current `web/game.js` /
  `web/entrance.js`.
- **Verdict: implement movement-core substepping, ≤6 × 8.3 ms. Reject swept
  capsule for this codebase** (numbers in §4). Substepping is the only option
  that closes the tunnel class *and* the fps-dependent integrators with one
  ~15-line change reusing today's collision semantics verbatim.

## 1. Glossary (6)

1. **Variable dt** — step size = real frame time: `dt=min(0.05,rawDt)`
   (`game.js:6905`), one `update(dt,clockDt)` per rAF (`6912`). No accumulator.
2. **Substep** — split that one `dt` into `n` equal slices `h=dt/n`, run the
   movement core per slice. Same destination, sampled `n`× as often.
3. **Tunneling** — endpoint-only tests never sample the mover inside a
   collider, so a step can jump clean over (or clip past a corner of) it.
4. **Dilated thickness** — a circle of radius `r` vs a slab of thickness `T`
   collides over a centre-path width of `T+2r`. Tunneling needs
   `step > T+2r` head-on; at corners the chord through the dilated zone
   shrinks toward 0, so *some* graze lane always exists — its width ∝ step.
5. **Swept / TOI** — test the whole old→new segment and solve the time of
   impact against each collider edge, instead of sampling endpoints.
6. **Slow-motion clamp** — `dt` capped at 0.05 s while real frames are longer:
   below 20 fps sim time runs at `20/fps`× while `clockDt` (6906, cap 0.5 s)
   keeps the run clock real-time (6159, 6424). Substepping does **not** change
   this policy (§5).

## 2. Worst-case table (current code, before the fix)

Effective top speed is `1.25×VEH.maxV` (`game.js:6210` clamp; table 196–223):
car/police/taxi **27.5 m/s**, pickup/farm 26.25, SUV/trail 25, ATV 22.5,
e-bike 15, bike 13.75, skate/longboard 10. Step = `v_eff × dt`:

| Vehicle (v_eff) | 120 fps (.0083) | 60 fps (.0167) | 30 fps (.0333) | ≤20 fps (cap .05) | **Substepped (.0083)** |
|---|---|---|---|---|---|
| Car 27.5 | 0.23 m | 0.46 m | 0.92 m | **1.375 m** | **0.229 m** |
| Pickup 26.25 | 0.22 | 0.44 | 0.88 | 1.31 | 0.219 |
| SUV 25 | 0.21 | 0.42 | 0.83 | 1.25 | 0.208 |
| ATV 22.5 | 0.19 | 0.38 | 0.75 | 1.13 | 0.188 |
| E-bike 15 | 0.13 | 0.25 | 0.50 | 0.75 | 0.125 |
| Bike 13.75 | 0.11 | 0.23 | 0.46 | 0.69 | 0.115 |
| Skate 10 | 0.08 | 0.17 | 0.33 | 0.50 | 0.083 |

Against collider thickness (thin→thick): entrance jersey barriers **0.8 m**
(`entrance.js:212`, half-extents 0.4×1.5), burned car 1.9 m
(`entrance.js:230`), thinnest town building bbox depth 2.7 m (2557 footprints
in `town.json`; §2 of `SWARM3_20261214_physics.md`).

**Barrier tunnel case, stated precisely** (brute-force sweep done for this
spec: circle vs the 0.8×3.0 rect, lateral×phase grid):

- Head-on, the detection width is dilated: `0.8+2r` = **1.4 m skate (r=0.3),
  1.5 bike (0.35), 2.65 car (0.925), 2.82 pickup, 2.85 SUV** (`r=max(0.3,w/2)`,
  `game.js:6333`). Every max step above is *below* its dilated width — a
  straight-on barrier jump is **not reachable today**. The brief's "0.8 m
  barriers tunnelable" holds as a *point-sample* threshold (car step >0.8 m
  below ~34 fps) and as the **tip/corner-graze lane**: paths clipping the
  barrier end through a chord < step register no hit and no bail. That lane's
  width is ∝ step, so today it is 6× wider at the cap than it needs to be,
  and 2× wider at 60 fps. Substepping closes the point-thickness class
  entirely (0.229 ≪ 0.8, 3.5× margin) and shrinks every graze lane 2–6×.
- Buildings: whole-through tunneling is impossible (2.7 > 1.375); corner
  clipping at 0.92–1.38 m steps is the live defect, same ∝-step lane.

Other endpoint-only checks and their step exposure: grind capture
(`game.js:6371`, window ±0.9 m across, inside `len/2−0.3` along) — a short
spot can be jumped at 0.5 m skate steps; traffic hit box (`1873–1883`,
halfLen+0.35 ≈ 2.8 m, half-width 1.35) vs worst closing 39.5 m/s
(27.5 + cruise 12, `1753`): relative step 1.98 m at cap — whole-box jump
impossible (5.6 m long, 2.7 m wide), shallow corner clips skippable; Hollow
(6802: ≤3.8 m/s, r=0.45) steps ≤0.19 m — safe head-on, cosmetic graze only.

## 3. Recommended design

Split `dt` inside `update()` (`game.js:6145`) around the movement core only:

```
n = clamp(ceil(dt / (1/120)), 1, 6)        // 120fps→1, 60→2, 30→4, cap→6
h = dt / n                                  // ≤8.33 ms always
for (sub = 0; sub < n; sub++) { …core with h instead of dt… }
```

Core = lines **6183–6413** (grade sample → grind advance): grade (6186),
accel/brake/drag/gravity-speed (6203–6210), steering + carve scrub (6219–6225),
air spin/flip/shove (6226–6244), manual balance (6253–6283), ollie charge/pop
+ air integrator (6285–6315), translate (6317–6319), town-bounds clamp
(6323–6330), building pushOut (6332–6347), entrance pushOutExtra (6349–6362),
grind capture + advance (6364–6413). Everything else stays 1×/frame with the
full `dt`/`clockDt`: combo timer (6152), timed clock (6156), stamina (6172),
loot/objectives (6416–6418), survival cycle + swarm (6421–6462), traffic
motion (6476), pedestrians (6478), `player.z`/rig/camera/HUD (6480+).

### Which checks substep (per substep unless noted)

| Check | Site | Substep? | Why / caveat |
|---|---|---|---|
| Player translate + bounds | 6317–6330 | **Yes** | The point of the change. Bounds `v*=0.7` latches once/frame (below). |
| `pushOut` buildings (×3 samples) | 6337, def 3801 | **Yes** | Reused verbatim per slice; sequential-accumulator semantics preserved. |
| `pushOutExtra` entrance | 6352, def 3835 | **Yes** | Same loop; barriers are the named tunnel case. |
| Bail / `v*=0.5` penalty | 6344–6347, 6358–6361 | **Latch once/frame** | Unlatched, grinding hits would halve `v` up to 6×/frame. `penaltyDone` flag; `bail()` (5405) already zeroes `v` (5415) so a second bail is impossible via its `v>4.2` guard — latch is belt-and-braces + makes the grind case correct. |
| Grind capture + advance | 6365–6411 | **Yes** | Capture sampled every ≤0.229 m (≤0.083 skate) of travel. Exit lump uses accumulated `timer` (6385) — sums identical. |
| Traffic motion | 1786+, called 6476 | **No** | Already substeps graph edges (`while car.s>=e.len`, guard 8, 1828). Keep 1×/frame with full `dt`. |
| Traffic player-hit / near-miss | 1870–1897 | **Yes, test only** | Extract the hit test as `testTrafficHit()` called per substep against frame-start car poses (cars don't move until 6476). 12 cars × cheap AABB = negligible vs `pushOut` BB scans. Existing post-move test stays as the second net; near-miss keeps its per-car `nearCd` (1887) so it can't multi-count. |
| Hollow move + `pushOut` | 6803–6811 | **No** | Step ≤0.19 m even at cap; dilated thinnest building 3.6 m. 18 enemies × 2557 BB checks already ≈46k/frame (see §5) — substepping multiplies the worst cost in the game for a cosmetic fence-graze. Revisit only with a spatial broadphase. Spawn de-overlap (6764) unchanged. |
| Pedestrians | 2032 | **No** | Path-parameterised (`ped.s += …`, clamped 2039) — no polygon test to tunnel through. |

### Integrator interactions (all inside the core, `dt→h`)

- **Exact:** linear gas/brake/drag/grade (6203–6209), constant-rate spin
  (6231), flip (6236), charge (6291), grind/manual score ticks — sums are
  identical (`Σh=dt`). Combo crossing gates (6280, 6409) fire on crossing
  whichever slice — same count ±0.
- **Improved:** air is explicit Euler (6311–6312: move with old `airV`, then
  gravity). Landing lag ≈1 slice: **50 ms at cap → 8.3 ms**; spin error
  8.3°→1.4°, flip error 27°→4.5° (tolerance at 5450 is 57°, label boundary
  165° at 5463). Grade sample (6186) goes from ≤1.375 m stale to ≤0.229 m.
  Manual pitch (6264–6273) noise phase finer; difficulty converges to the
  120 fps feel on every device. Multiplicative scrub (6224) becomes
  `(1−kh)^n` — closer to `e^(−k·dt)`, differs from today by O((k·dt)²/n),
  sub-perceptible.
- **Edge latching (must not re-fire per slice):** input edges `released`
  (6287) and brake-edge shove start (6239) are sampled once before the loop
  and consumed only on slice 0; `ollieWas`/`brakeWas` update once after the
  loop. `landTrick()` (6314, def 5429) may fire mid-loop: `grounded` (6213)
  is recomputed per slice, so remaining slices run grounded — today the
  landing frame still moves a full `dt`; substepped it moves only the
  remainder. Delta ≤1 slice of travel (≤0.229 m), strictly more correct.
- **Bail mid-loop:** any `bail()` (collision 6345, manual-pitch 6274,
  landing 5456) sets `v=0, manual=null, grind=null` (5406–5416). Spec:
  `bailedThisFrame` breaks the slice loop — otherwise later slices would
  re-accelerate from gas (6203) the same frame, which today cannot happen.
  Death check stays next-frame at 6177, as today.
- **Scope leaks to declare outside the loop:** `grounded`, `steer`, `fx/fy`
  are used after the core (6491, 6487, 6485). Hoist declarations; after the
  loop they hold the last slice's values — identical to today's meaning.
- `update(dt, clockDt)` signature unchanged; `clockDt` consumers (6159,
  6424, swarm spawn 6783) untouched. Pause early-return (6146) untouched.

## 4. Why not swept capsule

| Axis | Substep ≤6×8.3 ms | Swept circle-vs-polygon |
|---|---|---|
| Collision guarantee | ≤0.229 m steps: point-thickness class closed (0.8 m barrier, 3.5× margin); corner graze lanes shrink 2–6×, never mathematically zero | Absolute for segment∩dilated-polygon — the only true zero |
| Colliders reused | `pushOut`/`pushOutExtra` verbatim (3801/3835): BB cull, `pointInPoly`, nearest-edge MTV, inside-case | New segment-vs-edge TOI solver; must replicate concave/`pointInPoly` inside semantics (3819–3827) or behavior forks |
| Rig semantics | 3-sample push-out unchanged per slice | Needs min-TOI across 3 rigid samples, clamp-to-TOI vs today's push-out-and-halve — feel changes at *every* fps, incl. 120 |
| Integrators fixed | Air lag, grade staleness, grind capture, manual phase — all of §2's runners-up | None. Collision-only; air/grade/grind still fps-dependent, each needs its own fix |
| Traffic closing 39.5 m/s | Hit test per slice vs static boxes closes most of it | Still needs segment-in-moving-car-frame math — the hard case, unsolved by either alone |
| Cost at 60 fps | n=2: 6 `pushOut` calls (3 samples×2) ≈15k BB checks — see §5 | ~3 samples along 1.375 m path × candidate edges: cheaper *collision*, but pays a new-code tax on every call forever |
| Diff size | ~15 lines: loop wrap + `dt→h` in core + 3 latches | ~150–300 new lines + TOI/vertex/inside test suite |
| Rollback | Delete the loop | Revert a geometry subsystem |

Swept is the right answer for a physics-engine collision world. This is a
2557-polygon endpoint resolver with positional bail semantics — substepping
is the smallest change that makes every device play the 120 fps game that
already exists. If a future spatial broadphase lands, swept can be revisited
on top of substeps; not before.

## 5. Perf budget (60 fps target)

Frame budget 16.7 ms. No `pushOut` timing exists today (no browser run in
this spec) — budget is therefore a **gate to measure**, not a claim:

- Allocation: movement core incl. collision **≤2.0 ms/frame at 60 fps**
  (n=2, downtown, car: 6 `pushOut` calls = 15,342 BB checks vs 7,671 today).
  Context: Hollow nights already pay 18×2557 ≈ 46k BB checks/frame at 1× —
  the substepped player at the dt cap (18 calls, 46k) merely matches a cost
  the game already survives nightly. At 30 fps n=4 (33 ms frame): 12 calls.
- **Fallback ladder if the gate fails on the phone-class target** (in order):
  1. `h` target 1/120 → 1/90 (n≤5 at cap; worst car step 0.229→0.306 m,
     still ≪0.8 barrier and <1/4 of the 1.375 today).
  2. Distance-gate slices: `n=max(1, ceil(|v|·dt/0.25))` capped 6 — slow
     vehicles at 60 fps drop to n=1 (zero added cost), car keeps ≤0.25 m steps.
  3. Only then, a `buildingBB` spatial grid (separate spec; also unlocks
     Hollow substepping).
- Unchanged, explicitly: below 20 fps the sim still slow-motions (dt cap
  0.05) while the clock runs real-time. Substepping neither fixes nor worsens
  it; deciding that policy is the accumulator/fixed-step spec, not this one.

## 6. Diff sketch (NOT applied)

```diff
 // web/game.js update(), ~6180: wrap core 6183-6413
-  const fx0 = Math.sin(player.h), fy0 = Math.cos(player.h);   // grade…
+  const nSub = Math.min(6, Math.max(1, Math.ceil(dt / (1/120) - 1e-9)));
+  const h = dt / nSub;
+  let penaltyDone = false, bailed = false;
+  const released = !input.ollie && ollieWas, brakeEdge = input.brake && !brakeWas;
+  ollieWas = input.ollie; brakeWas = input.brake;
+  for (let sub = 0; sub < nSub && !bailed; sub++) {
+    const sdt = h;                    // every dt in 6185-6413 becomes sdt
     …grade…accel…steer…air…manual…
-    if (released && grounded …)       // 6293: gate on sub===0 via released latch
+    if (sub === 0 && released && grounded …)
     …translate…bounds (v*=0.7 only if !penaltyDone)…
     …pushOut×3…pushOutExtra…          // hit: if (!penaltyDone) { penaltyDone=true; …bail/halve… }
+    testTrafficHit();                 // static boxes, per slice (optional step 2)
     …grind capture/advance with sdt…
+    if (player.v === 0 && manual === null && grind === null && wasBail) bailed = true;
+  }
```

Bail detection for the break: have the three `bail()` call sites inside the
core set `bailed=true` (collision 6345, pitch 6274, and `landTrick`→5456 via
return value or a module flag) — do not sniff `v===0` (legitimate stops).

## 7. Migration order

1. **Measure first:** time `pushOut` (downtown worst cell, car, n=1 vs n=2/4/6
   simulated) on the phone-class target; record against the §5 gate.
2. **Slice 1 — core substep** (§3/§6) in `update()` only. No signature change,
   no other system touched. Golden check: 120 fps row bit-identical (n=1).
3. **Slice 2 — traffic hit test per slice** (extract `testTrafficHit` from
   1870–1883 subset; keep post-move call). Only after slice 1 passes §8.
4. **Explicitly deferred:** Hollow substepping (needs broadphase), fixed-step
   accumulator + slow-motion policy, terrain-relative landing (6480 vs
   6311). Each is separable; none blocks slices 1–2.

## 8. Proof bar (scripted harness, synthetic dt — no eyeballs)

Harness drives `update()` via the existing `window.__rsw` surface with forced
`dt` sequences (implementer's shim choice). **Oracle:** continuous
segment-vs-dilated-collider intersection computed independently in the test.

1. **Speed × fps matrix:** vehicles {skate 10, bike 13.75, car 27.5,
   pickup 26.25} × dt rows {1/120, 1/60, 1/30, 0.05-cap steady,
   0.1 s/frame (10 fps), 250 ms stall, 2 s stall} × approaches:
   - **Barrier straight-on** (`entrance.js:212`, car + skate): assert hit+bail
     registered, final centre never beyond far face +r, identical verdicts
     across all rows.
   - **Barrier tip-graze (the tunnel case):** approach the barrier end at
     20° and 45°, lateral offset swept 0.02 m from −0.5…+0.5 m around the
     tip, all dt rows. Assert: every trajectory the oracle says intersects
     the dilated rect registers a hit, **except lanes within one substep
     (0.23 m) of the tip**; assert the miss-lane width ≤0.23 m at the cap
     row and ≤ today's lane/2 at 60 fps. (Zero-width is impossible for any
     sampled scheme — this bound is the honest bar; swept would be the spec
     that promises zero, §4.)
   - Burned car (`entrance.js:230`), thinnest-building straight + 45° corner
     (`town.json`), grind spot end-on and across-entry, traffic head-on +
     side-clip at closing 39.5 m/s. Same oracle assertions.
   - Distance travelled in 2 s of sim time within 1% across rows; bail count
     identical across rows (latch check: score −25 exactly once per bail,
     grind-hit halving applied ≤once/frame).
2. **Air matrix:** full-charge ollie (0.4 s) on flat / +10% / −10% grade ×
   dt rows. Assert airtime within 1 substep (≤16.7 ms at 60 fps rows) of the
   120 fps row; spin label (165° boundary, 5463) and flip/shove verdicts
   (5455) identical across rows.
3. **120 fps identity:** n=1 row outcomes (final pos ±1e-6, score, flags)
   equal pre-change 120 fps golden run.
4. **Stall rows:** 250 ms / 2 s injected gaps produce ≤1 capped frame of
   physics (6 slices) and ≤0.5 s clockDt charge — today's guarantees intact.
5. **Perf gate:** worst cell (car, downtown, cap row) core time ≤2 ms at
   60 fps-equivalent on phone-class hardware (desktop = supporting evidence
   only). If failed, apply §5 fallback ladder rung 1 and re-run rows 1–2.

Until rows 1–3 pass, physics claims stay desktop-only.

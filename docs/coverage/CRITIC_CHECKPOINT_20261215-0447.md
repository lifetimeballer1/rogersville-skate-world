# CRITIC CHECKPOINT 2026-12-15 04:47 CT (boss critique; cloud swarm DOWN on quota, heavy max-1)

Method: boss critiqued and did the work directly — **the cloud swarm is dead
for now**: at ~22:00 every in-flight lane returned
`Free usage limit reached` (12+ lanes killed mid-work in one burst, including
the heavy proof lane). That is a provider quota wall, not a code or prompt
failure; no lane respawn is possible until quota returns, so this cycle has one
worker (the boss). HEAD `33ca7a0` == origin (`ls-remote` verified). Tree: game
code clean; 91 untracked files, all `docs/coverage/` swarm payloads + the
census baseline (batch-committed with this report).

## Corrections to the previous checkpoint's carry-overs

- **Rebuild #5 is already published.** Commit `544f7b1` ("rebuild #5 world …
  verify 14/14") is an ancestor of HEAD, `assets/imported/rogersville_blender.glb`
  is clean at 41,255,320 B, and live Pages serves
  `Content-Length: 41255320`, `Last-Modified: Tue, 15 Dec 2026 04:13:47 GMT`.
  The "commit/push rebuild #5" item in the last checkpoint was stale — nothing
  to do. QA4 render review remains advisory-only (likeness gate removed).
- **The heavy slot was not lost.** The batch-2 proof + census S2 run had in fact
  finished (`results2.json`, 22:21) before its lane died; only the report was
  missing. Boss wrote it from the evidence:
  `SWARM3_20261214_batch2proof2.md`.

## HEAD 33ca7a0 proven (25 PASS / 3 FAIL / 2 UNVERIFIED)

- **Census S2 — F1 DONE.** P₅₇₂ = **0 / 0** (baseline was 75/75 placed; the
  `isUS72` predicate removed all 75 phantom road-side plants), US-72 unchanged
  at 421 stations / 416 pass / 5 fail with **per-station flags identical to
  baseline**, canonical payload hash-equal across two full reloads, validity
  gate (2439 rects / 2557 osm / 3665 bGrid) and the LCG assertion both pass.
  The perishable baseline moved exactly as specified with no collateral drift.
- **Dawn order S0 PASS** under an injected storage failure: day not advanced
  (mem+store), cycle rewound below `len`, dawn toast fires exactly once,
  second attempt idempotent.
- **Era e3 split PASS** (legacy key untouched, timed/free isolated, title line
  shows both bests) plus live-verified `#pause-build-hint` (batch-2a's only
  FAIL closed).
- **3 FAILs are all harness expectations, traced line by line:** (1) car plateau
  "27.5 m/s" assumed `maxV 25`; the shipped sedan is `maxV: 22`
  (`web/game.js:217`) so the 1.10 clamp is **24.2 m/s**, and 23.08 m/s measured
  at 2 fps SwiftShader is 95.4% of it — clamp working, harness arithmetic wrong;
  (2)+(3) the era "expected 70000" rows — store, `timed.e3` and the delta label
  agree on 70,300 and the extra 300 is the `topSpeed` challenge bonus
  (`:1280`, paid via `award()` `:5460-5463`), so banking/isolation/label are
  correct and only the *finish-frame award inclusion in a "new best" delta* is a
  cosmetic micro-check.
- **2 UNVERIFIED:** a harness `setItem` restore bug (one argument) blocked the
  sky capture; the bike downhill row was never driven to a verdict. Neither is
  game-code evidence.

## Swarm round 3 delivered before the quota wall (90 docs, committed here)

Highest-value verdicts, boss-critiqued:

1. **stopteardown — FAIL (5 leaks).** `stopSurvivalMode` (`web/game.js:6029-6039`)
   leaves `trafficGroup.visible=false`, the entrance barricade + 4 colliders,
   `campLight.intensity`, `pendingDawn`/`dawnWarned`, and a `night.progress` vs
   `todIdx` split-brain. Keyed trap confirmed: `startRun` clears `state.survival`
   (`:5874`) *before* stop runs (`:5921`), `quitToTitle` after — so every funnel
   fix must be an unconditional literal beside the loot-hide at `:6033`.
2. **chalsync — revive by moving one line.** `chalSyncScore` is live and correct
   at pause/finish; only the `startRun:5895` call is a no-op (`state.score=0`
   set at `:5881` first). Direct `R`-restart loses firstBlood bests; everything
   else is pre-banked.
3. **probecontract / probetier — adopt a 3-tier probe contract additively**
   (OBSERVE copy+frozen / DRIVE narrow verbs / LIVE re-read). LIVE handles are
   load-bearing for ~10 `%TEMP%` harnesses (99 `state` accesses), so demotion to
   `__rsw.live.*` is explicitly last, after harness migration.
4. **generation — one `worldGen` (0/1) bumped only at install (`:3437`), bundled
   with `mergeDone` reset + epoch bump; gen is provenance, `collVersion` stays
   sole cache-validity; probe-only `worldLoadId` for cross-load identity.**
5. **repdrift — real, two-sided.** Both replicas (`verify_rebuild.py:163-194`,
   `extract_blender_buildings.py:348-379`) omit the builder R1 pull cap
   (`blender_scene.py:2169-2172`); rect 183 is 11.199 raw vs 6.895 capped, so
   the shipped rect may sit **4.3 m deeper** than the visual front. Rects-only
   republish is a candidate; needs the post-cap GLB confirmation gate first.
6. **glbfail — every GLB failure falls back silently**; no error flag survives
   the next `updateHud`; a pending **or** post-success retry would double-add the
   map. Retry state machine specced.
7. **weakguard — GO as a PH-S1 amendment** (guard before WeakMap *set*, the real
   throw site); the posehashseam "landable" snippet was actually unlandable
   (undefined `_poseTarget`) — caught, spec corrected.
8. **co572plant — CONDITIONAL GO**, with a new risk: 58/1754 Co.573 endpoints
   and 394/764 US-72 endpoints sit 2.4–3.1 m from a cross-road centreline =
   pavement candidates the census cannot see. Junction guard specced.
9. **b0phone — protocol ready; prerequisites absent** (boot marks + the
   diagnostics button do not exist at HEAD), so the phone session cannot start
   yet. That prerequisite chain is the gate on the only evidence the owner
   actually accepts.

## Boss decisions this cycle

- No new cloud lanes launched (quota wall — spawning would burn the owner's
  remaining budget for guaranteed instant failures). Swarm resumes when quota
  does; the 90 docs land now so nothing is lost.
- Batch-3 code queue (boss, serialized, smallest-diff-first):
  1. `chalSyncScore` move above the score reset (one line).
  2. Teardown funnel literals: traffic visibility, camp light, `pendingDawn`/
     `dawnWarned` reset (skyhoist Hunk E, still missing at HEAD — re-confirmed
     twice today), entrance-gate restore.
  3. Night/TOD single-owner fix only after `nightsplit` is re-specced (its lane
     died; the audit is the one gap the quota wall left).
- Rebuild #5/QA residuals: nothing pending on disk; next world rebuild is the
  R1-mirror work (rects-only republish candidate), not a new build.

## Open evidence gates (unchanged, owner-facing)

- **Phone fps / thermal / real-decode** — only the owner can supply (HUD
  top-left). Every number in this repo is SwiftShader desktop.
- Diagnostics button + boot marks must ship before B0-baseline phone protocol
  can run.
- Camp-light visual needs an unoccluded ≥28 fps capture (governor lamps latch
  off under SwiftShader).

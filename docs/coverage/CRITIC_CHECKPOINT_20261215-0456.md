# CRITIC CHECKPOINT 2026-12-15 04:56 CT (boss; cloud lane re-probe after the quota wall, heavy max-1)

Method: boss did every lane itself this cycle (quota wall at ~22:00 killed the
swarm; see the 04:47 checkpoint). Since then: docs committed, batch-3 code
landed, and the phone-baseline prerequisite shipped. HEAD `4b61726` ==
origin. One cloud lane was just re-probed (`nightsplit`) to test whether the
provider limit has lifted — if it dies again, the swarm stays down and the boss
keeps working the queue alone.

## Landed this cycle (each with its own proof, linked)

| # | What | Proof | Verdict |
|---|---|---|---|
| 1 | `7b9a0de` — 90 swarm docs + batch-2 proof + 04:47 checkpoint + storyboard | evidence doc from `results2.json` | committed/pushed |
| 2 | `e2b0cca` — **boss batch 3**: First Blood banking on `R`-restart **and** on quit-without-pause; unconditional survival teardown (traffic visible, camp light 0, `pendingDawn`/`dawnWarned` cleared, night progress back to Noon); probe handles `traffic` / `camp-light` | `SWARM3_20261215_batch3proof.md` — 11 PASS / 1 harness-drive FAIL / 0 errors | shipped |
| 3 | `4b61726` — **diagnostics button + boot marks**: `__rswBoot.dump()` with `T_title`/`T_peds`/`T_world`, pause-panel `Copy diagnostics` (schema v1 allowlist, clipboard→textarea inside the tap) | `SWARM3_20261215_diagproof.md` — **19 PASS / 0 FAIL / 0 errors**, no network, no store mutation | shipped |

Proof details worth keeping:

- **Teardown**: post-quit probe `{mode:title, survival:false, timeOfDay:Noon,
  traffic:true, camp:0, progress:0.25}` where before the patch the same quit
  left traffic hidden and night progress stale. The one FAIL was the harness's
  own arrival precondition (`setProgress(0.9)` cannot stick — the survival loop
  owns that value each frame at `:6551`), not the fix.
- **Chalsync**: live score 12,645 → `firstBlood:12645` after an `R` restart,
  new run `score:0`. Both lossy paths (`startRun` site was a no-op,
  `quitToTitle` never banked) are closed.
- **Diagnostics**: `T_title 1101 ms, T_peds 3708 ms, T_world 11799 ms` on
  SwiftShader (explicitly **not** phone numbers); paste 2,815 B, parses,
  `rectsLoaded:true rectsSource:'loaded' rectsN:2439`, `build:unknown` honest,
  zero new network requests on tap, `rsw.inventory.v1` byte-identical after.

## Correction carried forward

Rebuild #5 was **already published** before this cycle: commit `544f7b1` is an
ancestor of HEAD and live Pages serves `Content-Length: 41255320`
(`Last-Modified: Tue, 15 Dec 2026 04:13:47 GMT`). The "publish rebuild #5" item
in earlier checkpoints was stale and is now closed as done, not pending.

## Open gates, re-ordered

1. **Owner phone run (B0-baseline)** — prerequisites now met (boot marks +
   diagnostics button deployed). Protocol: `SWARM3_20261214_b0phone.md`;
   one paste per run with the owner header line. This is the only evidence the
   owner accepts; everything else stays desktop.
2. **Night/TOD single owner** — batch 3 killed the leak, not the split design;
   `nightsplit` lane re-probed this cycle.
3. **US-72's five standing plant fails** — unchanged since the baseline
   (P₅₇₂ is now 0 and must stay 0 in every later census run).
4. **R1 pull-cap replica drift** (`repdrift`) — both replicas omit the builder
   cap; rect 183 may sit 4.3 m deep. Rects-only republish candidate; needs the
   post-cap GLB gate first. Boss slot, not a cloud lane.
5. Entrance barricade colliders were re-classified: they match always-visible
   entrance set dressing, so they are **not** a teardown leak — dropped from the
   queue with the reason recorded.

## Boss decisions

- Batch-3 scope stayed minimal: two banking sites + five teardown literals +
  two probe names, no redesign. The night/TOD ownership redesign waits for its
  audit instead of being guessed at.
- Diagnostics shipped at S-slice size: no download fallback, no build stamp,
  three endpoints only (not all 14 marks). The textarea covers the private-mode
  case; add the rest only if the owner's device needs it.
- Heavy slot is free again. Next boss-slot candidates: R1-mirror rects
  republish (needs one Blender/exporter run) or the US-72 plant fails.

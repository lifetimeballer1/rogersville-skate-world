# SWARM3 batch-3 proof — teardown leaks + First Blood banking — 2026-12-15 05:0x

Runner: `%TEMP%\opencode\batch3proof_run.py`; evidence
`%TEMP%\opencode\batch3proof\` (`results.json`, `00_title.png`,
`01_night_pre_quit.png`, `02_title_after_quit.png`). One Chromium session
390x844 (touch, iPhone UA, **SwiftShader — not phone numbers**),
`python http.server` on 127.0.0.1:8861. Start HEAD `7b9a0de`; the only repo
change under test is the batch-3 patch to `web/game.js`
(`hash_equal: true`, so the file was not touched during the run).

## Verdict: 11 PASS / 1 FAIL / 0 console+page errors

The single FAIL is the harness's *arrival* precondition, not the fix:
`survival.night.setProgress(0.9)` cannot stick because the survival loop owns
that value every frame (`web/game.js:6551` re-derives it from the day clock), so
the readback was `0.004` (still pre-dawn). The night state it was meant to prove
was nonetheless present and observable: `traffic: false` before the quit.

| Check | Verdict | Evidence |
|---|---|---|
| Title reached | PASS | `mode=title` |
| Survival started | PASS | `mode=play`, `survival:true` |
| Arrival at night-ish progress | **FAIL (harness drive)** | readback `progress=0.004`; loop owns the value at `:6551` |
| Quit to title | PASS | `mode=title` |
| **Traffic group visible after quit** | PASS | `traffic:false` before → **`traffic:true`** after (`getObjectByName('traffic')`) |
| Camp light zeroed after quit | PASS | `camp:0` |
| Night progress back to Noon | PASS | `progress:0.25` (was survival-owned; `applyTimeOfDay('Noon')` alone left it stale) |
| Time of day Noon | PASS | `timeOfDay=Noon` |
| Free run started | PASS | `mode=play`, `survival:false` |
| **R-restart banks First Blood** | PASS | pre-restart score 12,645 → `firstBlood:12645`, new-run `score:0` |
| New run score reset | PASS | `score=0` |
| Console/page errors | PASS | count = 0 |

Post-quit probe, verbatim:
`{"mode":"title","survival":false,"timeOfDay":"Noon","traffic":true,"camp":0,"progress":0.25}`

Before the patch the same quit left `traffic` hidden (sole writer
`:6597` set it false and nothing set it true), `night.progress` at the
survival value while `todIdx` said Noon, and `pendingDawn`/`dawnWarned`
carried into the title screen.

`port_free_after` reported `false`, but the port shows **TIME_WAIT only, no
LISTEN and no owning process** — the harness's own bind probe lacks
`SO_REUSEADDR` on Windows. No orphan listener.

## The patch under test (`web/game.js`, 4 hunks)

1. `startRun`: `chalSyncScore()` moved **above** `state.score = 0`
   (`:5879-5882`) — the old site was a guaranteed no-op.
2. `quitToTitle`: `chalSyncScore()` added beside `rememberBest()`, so quitting
   without pausing no longer loses the First Blood best.
3. `stopSurvivalMode`: unconditional literals beside the loot-hide —
   `trafficGroup.visible = true`, `campLight.intensity = 0`,
   `pendingDawn = null`, `dawnWarned = false`,
   `survival.night.setProgress(0.25)`. Conditional on nothing: `startRun`
   clears `state.survival` *before* the stop runs on one path, and
   `quitToTitle` clears it *after* on another.
4. Probe handles only: `trafficGroup.name = 'traffic'`,
   `campLight.name = 'camp-light'` (no behaviour change).

Not in this patch, and still open: the entrance barricade colliders (they match
always-visible set dressing, so they are not a leak), the `night.progress` /
`todIdx` single-owner redesign (needs the nightsplit audit), and the
finish-frame challenge award inside a "new best" delta (cosmetic, see
`SWARM3_20261214_batch2proof2.md`).

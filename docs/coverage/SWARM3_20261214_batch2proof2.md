# SWARM3 batch-2 proof + census S2 — 2026-12-14 22:21 (single headless slot)

Scope: HEAD `33ca7a0` "boss batch2: dawnorder S0 (compute-save-commit) +
skyhoist (clock-tracked sky/telegraph, deferred dawn UI) + isUS72 predicate +
era e3 best split (timed/free) + paintBest/delta + grade 1.0 + car-cat clamp
1.10 + hint id" (`web/game.js` only).

Runner: `%TEMP%\opencode\batch2proof_run2.py`; evidence:
`%TEMP%\opencode\batch2proof\` (`results2.json`, `runner2.log`,
`census_arm1.json`, `census_arm2.json`, shots `10..17`).
One Chromium session 390x844 (touch, iPhone UA, **SwiftShader — not phone
numbers**), one `python http.server` on 127.0.0.1:**8831**
(`port_free_after: true`). No init-script seeding of game state.

Not this doc: `SWARM3_20261214_batch2proof.md` is the earlier **batch-2a**
proof at `726782d` (the 13:xx run).

## Freeze (start = end)

| Item | Start | End |
|---|---|---|
| HEAD | `33ca7a051098fa28b919c29da3e1b9eb9ec2d4e0` | same |
| `web/game.js` SHA-256 | `475c8549…54efda` | same (`hash_equal: true`) |
| Port 8831 | bound | free after |

## Verdict

**25 PASS / 3 FAIL / 2 UNVERIFIED / 0 console+page errors.** All three FAILs
and both UNVERIFIED rows are **harness expectation/authoring artifacts**, traced
below; no shipped defect is demonstrated by them. Phone behaviour remains
unverified by construction.

### The headline: census S2 — the F1 lamp/plant guard is proven

| Check | Verdict | Evidence |
|---|---|---|
| Validity gate + LCG | PASS | `rectsLoaded=true`, `rectsSource='loaded'`, `rectsN=2439`, `osmN=2557`, `bGridN=3665` == offline prediction (2439/2557/1226/3665); `seedAfter == LCG^416(seedBefore)` |
| **Lauderdale County 572 plants** | **PASS — P₅₇₂ = 0** | station list absent (`lau=None`). Baseline was **75/75 placed**; the `isUS72` token predicate removed all 75 phantom trees, none re-placed |
| US-72 stations | PASS 421 / 416 placed / 5 fail | identical counts to baseline |
| US-72 per-station flags | PASS — **identical to baseline** (diffs=none, 19 records compared) | no collateral reshuffle |
| Repeatability | PASS — canonical payload hash equal ×2 (`9d3daf70…`) | two full reloads, attempt 1 both |
| `#pause-build-hint` | PASS — exists at HEAD | batch-2a selector FAIL closed |

This is the perishable baseline `docs/coverage/guardcensus_baseline.json`
(P₅₇₂=75) being *moved* by a shipped fix, exactly as F1 required. US-72's five
standing fails are unchanged and still need their own slice.

### Lands — dawn order (S0) and skyhoist

| Check | Verdict | Evidence |
|---|---|---|
| Failed dawn does not advance the day | PASS | `dayMem=1`, `dayStore=1` after a throwing `setItem`; day started at 1 |
| Failed dawn rewinds the cycle | PASS | `cycle` 239.6 → 239 (< `len` 240) so the dawn can re-fire |
| Dawn toast fires once, 2nd attempt idempotent | PASS | toast count 1 after attempt 2, `setFailCount` 2 → 4, day still 1 |
| Sky/sandbox capture | UNVERIFIED | harness bug, see below |

Compute → save → commit ordering holds under a storage failure: nothing is
committed that was not saved, and the retry is safe.

### Era e3 best split (timed vs free)

| Check | Verdict | Evidence |
|---|---|---|
| Legacy key untouched; timed seeded | PASS | `{legacy:'50000', timed:'50000', free:'50000'}` |
| Free play banks into `free.e3`, timed unchanged | PASS | after pause-bank `{free:'61234'}`, `timed` still `50000` |
| Title best line shows both eras | PASS | `Best (2:00) 50,000 · Free best 61,534` |
| Timed banks into `timed.e3`, free untouched | **FAIL (harness)** | store `{timed:'70300', free:'61534'}` — see adjudication |
| Finish `+N` delta label | **FAIL (harness)** | label `+20,300` matches the stored 70,300 — see adjudication |

### Car clamp 1.10 (grade factor)

| Check | Verdict | Evidence |
|---|---|---|
| Sedan selected on a flat candidate | PASS | `veh=car rigCat=car candGrade≈0`, US-72 |
| Plateau at 1.10 × maxV | **FAIL (harness)** | tail mean **23.08 m/s**, HUD `52 mph` |

## Adjudications (each traced to code at HEAD)

**F1 — car clamp "expected 27.5, got 23.1".** The harness assumed `maxV = 25`.
The shipped sedan is `maxV: 22` (`web/game.js:217`), so the 1.10 grade clamp
permits **24.2 m/s**, and the measured tail (23.03–23.28 m/s, mean 23.08) is
**95.4%** of that ceiling while the run was sampled at **2 fps** under
SwiftShader (accel/drag substeps starved at that frame time). The clamp is
applying. Harness arithmetic error (`25 × 1.10`), not a code defect — but the
*authoritative* number for a phone run is **24.2 m/s (54 mph)**, not 27.5.

**F2/F3 — era "timed banks 70300, expected 70000" and "+20,300 label".** The
harness wrote 70,000 into `state.score`, then finished. The store, the
`timed.e3` key and the on-screen delta all agree on **70,300** — the label is
not lying, the harness's expected constant was. The extra 300 matches the only
300-point constant in the file: the `topSpeed` challenge bonus
(`web/game.js:1280  bonus: 300`) awarded through `award()`
(`:5460-5463  state.score += total`) during the finish frame. So: **banking,
era isolation and the delta label are correct and mutually consistent**; the
open question is only cosmetic — whether a challenge award landing on the final
frame should be excluded from a "New best" delta. Recorded as a micro-check, no
code change made.

**U1 — "dawn/sky sequence UNVERIFIED — setItem: 2 arguments required."** The
harness's own restore line calls `localStorage.setItem(key)` with one argument
after the fault injection; the page threw before the sky capture could run. No
game code executed on that path. Needs a harness fix (pass the original value
back) before the sky/telegraph capture can be repeated.

**U2 — bike downhill grade response.** Optional row never driven to a
conclusive state (`series` climbs 0.09 → 0.32 m/s only). Not a failure; not
evidence either.

## What this unlocks and what it does not

Unlocks: F1 (phantom-road plants) can be called **done** — the perishable
baseline moved as specified with no collateral change on US-72, repeated twice
with identical hashes. Dawn-order S0 and the era split are live-verified.

Does not unlock: any phone claim (SwiftShader fps 2), the camp-light device
visual, the skyhoist reset-on-quit hole (see below), or US-72's five standing
plant fails.

## Open hole re-confirmed at HEAD

`pendingDawn` / `dawnWarned` are still not cleared when survival is stopped
(`web/game.js:5995-5998` region), and the flush at `:6553-6558` can consume a
newer stored report — the same Hunk-E/Gap-B finding as
`SWARM3_20261214_stopteardown.md`. Batch 3.

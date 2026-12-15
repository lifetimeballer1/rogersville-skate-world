# SWARM3 guardrun — GUARD CENSUS ×2 executed (2026-12-14)

Scope: junction `rogersville-world` only. Protocol:
`SWARM3_20261214_guardcensus.md` §3.2/§3.3/§3.4 (read first, executed
exactly). No code edits. HEAD
`52dbde2e157957ff08851b45701740ca68a660ce` ("guard census probe (inert)").

## Verdict

**S0c PASS ×2, hash-identical.** Perishable headline:
**P₅₇₂ = 75 / 75 placed** (Lauderdale County 572 — every frontage station
guard-passes pre-fix, 0 fails) and **P₇₂ = 416 / 421 placed**
(United States Highway 72, 5 fails). Both runs valid on attempt 1
(no discards, no retries, nothing averaged), seed/LCG assertion holds,
zero console errors. Baseline archived at
`docs/coverage/guardcensus_baseline.json` (run#1 payload + driver block;
canonical payload SHA-256 below). F1 must not land before this baseline
— P₅₇₂=75 is the number it will move.

## Freeze (single heavy slot)

| Item | Start | End | Verdict |
|---|---|---|---|
| `web/game.js` SHA-256 | `62dd508878076d21a0f5c89da0a6ad1f3b2d8b012908882b3ae977dc19d5a0a3` | same | frozen, equal |
| HEAD | `52dbde2e157957ff08851b45701740ca68a660ce` | unchanged (docs-only writes) | — |
| HTTP server (repo root, `127.0.0.1:63769`) | pid 14016 | terminated in `finally`; port verified free after | PASS |

## Offline prediction (BEFORE any browser run, recomputed)

Replicated the `bGrid` fold at HEAD (`web/game.js:3440-3443`, spec's
`:3434` pre-probe numbering) in Python over committed data:
`town.json` building footprints → `buildingBB` by min/max fold;
`web/blender_buildings.json` `.rects` → `rectBBs` by same fold;
kept OSM = `!inTerrain(bb) || overlaps(rectBB, bb expanded 3 m)`;
merged = kept + all rectBBs. Terrain box:
`bb[1] > -712 && bb[0] < 6100 && bb[3] > -3512 && bb[2] < 4500`.

| Quantity | Predicted (offline) | Spec expectation |
|---|---|---|
| osmN (town.json buildings) | 2557 | 2557 |
| rectsN (blender_buildings rects) | 2439 | 2439 |
| kept OSM | 1226 | 1226 |
| **bGridN merged** | **3665** | 3665 |
| stations `72`-names (22+34k < road length) | US-72 421, Co. 572 75 | 421 / 75 |

## Run protocol (§3.2 as executed)

- Served junction repo root over http (`python -m http.server`,
  `http://127.0.0.1:63769/index.html`); never `file://`.
- Fresh page per run (new Playwright page, closed after extraction);
  polled `window.__rsw?.guardCensus?.complete` every 250 ms, ≤60 s.
- Validity gate per run: `meta.rectsLoaded && rectsN == predicted &&
  bGridN == predicted` (also checked `osmN`). Rule for
  `complete && !rectsLoaded`: discard, reload, ≤3 retries, log attempts,
  never average mixed runs — **not triggered** (both runs loaded rects
  on attempt 1).
- Attempts log: run#1 attempt 1 valid; run#2 attempt 1 valid. No other
  attempts, no discarded runs.

| Run | attempts | fetchedAt (UTC) | rectsLoaded / source | rectsN | osmN | bGridN | cell | valid |
|---|---|---|---|---|---|---|---|---|
| #1 | 1 | 2026-12-15T04:10:16.113781+00:00 | true / loaded | 2439 | 2557 | 3665 | 28 | YES |
| #2 | 1 | 2026-12-15T04:10:23.330044+00:00 | true / loaded | 2439 | 2557 | 3665 | 28 | YES |

## Determinism (§3.4)

- Canonical JSON: payload only (driver block excluded), sorted keys,
  `separators=(",",":")`, UTF-8; SHA-256 of that string.
  - run#1 `78bffe556435b5289eb899f6c3861ba6454df92ad964801158bdc8d228d6ac3d`
  - run#2 `78bffe556435b5289eb899f6c3861ba6454df92ad964801158bdc8d228d6ac3d`
  - **EQUAL** (also re-verified: archived baseline payload, driver
    stripped, re-hashes to the same value).
- Seed assertion: `seedBeforeFrontage = 687374899`,
  `seedAfterFrontage = 630765287`, total pass = 491 (416 + 75).
  LCG `s = s*16807 % 2147483647` advanced 491 times from
  seedBefore == seedAfter in both runs → probe consumed zero extra
  draws. PASS.

## Results (stations / pass / fail per name)

| Name | stations | pass (placed) | fail | records |
|---|---|---|---|---|
| United States Highway 72 | 421 | **416 (P₇₂)** | 5 | 19 |
| Lauderdale County 572 | 75 | **75 (P₅₇₂)** | 0 | 2 |
| All other names | 0 | 0 | 0 | — |
| **Total** | **496** | **491** | **5** | 21 |

Per-record (index, highway, stations, pass, fail, fails):

| Name | idx | highway | stations | pass | fail |
|---|---|---|---|---|---|
| US-72 | 105 | trunk | 25 | 25 | 0 |
| US-72 | 106 | trunk | 101 | 99 | 2 |
| US-72 | 228 | trunk | 3 | 2 | 1 |
| US-72 | 244 | trunk | 71 | 71 | 0 |
| US-72 | 262 | trunk | 11 | 11 | 0 |
| US-72 | 263 | trunk | 21 | 20 | 1 |
| US-72 | 264 | trunk | 4 | 4 | 0 |
| US-72 | 265 | trunk | 3 | 3 | 0 |
| US-72 | 383 | trunk | 8 | 8 | 0 |
| US-72 | 384 | trunk | 8 | 8 | 0 |
| US-72 | 463 | trunk | 6 | 6 | 0 |
| US-72 | 464 | trunk | 7 | 7 | 0 |
| US-72 | 466 | trunk | 12 | 12 | 0 |
| US-72 | 467 | trunk | 38 | 38 | 0 |
| US-72 | 469 | trunk | 34 | 34 | 0 |
| US-72 | 470 | trunk | 1 | 1 | 0 |
| US-72 | 472 | trunk | 36 | 36 | 0 |
| US-72 | 473 | trunk | 28 | 28 | 0 |
| US-72 | 478 | trunk | 4 | 3 | 1 |
| Co. 572 | 58 | residential | 52 | 52 | 0 |
| Co. 572 | 394 | residential | 23 | 23 | 0 |

US-72 fails (all 5; full `passFlags` vectors and fail rows in baseline):

| record idx | along | side | x | y | minDist |
|---|---|---|---|---|---|
| 106 | 294 | -1 | 5302.5 | -3598.6 | 2.11 |
| 106 | 3252 | +1 | 2476.3 | -2725.9 | 7.07 |
| 228 | 90 | -1 | 71.3 | -1831.0 | 8.03 |
| 263 | 226 | -1 | 368.6 | -2066.4 | 8.74 |
| 478 | 22 | -1 | 50.0 | -1816.9 | 3.79 |

## Proof bar (§6)

1. Validity: both runs rectsLoaded (source `loaded`), rectsN/bGridN/osmN
   == offline predictions; attempts logged (1 each), no mixed runs. PASS
2. Repeatability: canonical SHA-256 run#1 == run#2
   (`78bffe55…ac3d`). PASS
3. Stations: 421 / 75 / 0, per-record sums = per-name totals. PASS
4. Determinism: LCG assertion (§3.4) both runs. PASS
5. Baseline recorded: P₅₇₂=75, P₇₂=416 with full passFlags in
   `guardcensus_baseline.json`, HEAD `52dbde2…` in driver block. PASS
6. Clean run: **0 console errors** (console `error` + `pageerror`
   captured across both pages). PASS

## Archive

`docs/coverage/guardcensus_baseline.json` = run#1 payload
(`complete`, `meta`, `byName`) + top-level `driver` block
`{head: 52dbde2e157957ff08851b45701740ca68a660ce,
url: http://127.0.0.1:63769/index.html (ephemeral port, now closed),
attempts: 1, fetchedAt: 2026-12-15T04:10:16.113781+00:00}`.
Driver block excluded from the canonical hash above.

> Skipped: F1/S1 fix and S2 rerun (out of scope, gated on this
> baseline); no GLB-visibility claim — census is capture-time inside
> `buildWorld` (placed ≠ visible in GLB mode, per spec §1/§3.1d).
> Risk the reader must know: guard pass means ≥9 m clear of the
> *scanned* bGrid cells only (centre-cell false-pass limit, spec R4);
> P₅₇₂=75 is a guard-scanned count, not a true-clearance count.

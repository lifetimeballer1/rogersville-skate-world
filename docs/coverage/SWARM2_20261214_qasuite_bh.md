# QA Suite BH — Phase B redo + Phase H D6/cap adjudication (2026-12-14)

Scope: close the two holes left by `SWARM2_20261214_qasuite.md` — **B timed**
(harness CDP abort) and **H raidStrength S-values** (probe-unavailable).
Phase H bands 240/210/120 + cadence already PASS there; not redone.

Runners (outside repo): `%TEMP%\opencode\qasuiteBH_run.py` (run 1),
`%TEMP%\opencode\qasuiteBH_run2.py` (run 2 remediation, below).
Evidence: `%TEMP%\opencode\qasuiteBH\results.json` + `results_run2.json`,
shots in `shots\`. Headless Chromium 390×844 touch / iPhone-Safari UA /
SwiftShader (HUD 3–5 fps here — software render, **not a phone claim**).
One server per run (127.0.0.1:8813 checked free first, killed and
re-verified free in `finally`). **No init-script storage seeding anywhere**
(verified by grep on both runners); no repo code edits.

## Frozen tree (discrepancy noted)

- Task brief said HEAD `9a35bbd`; actual start HEAD was
  `85415a49f37293825fb2927d94120e3cb627d4de` — a docs-only successor
  ("swarm round2: QA suite A-K (M1+M2 closed) + 7 patch-ready specs").
  `9a35bbd` verified ancestor; all five web hashes identical to the
  qasuite doc's start values (`game.js 86759ba6c56d581a`,
  `scavenge.js 39285589f52c1885`, `photo_spots.js 6c4773d1629a280a`,
  `base.js e47603f986add05a`, `index.html 3e6c0d385d0d972f`), so the
  game tree under test is byte-identical to the briefed one.
- Both runs: HEAD start = end (`85415a4…`), sha256[:16] start = end for
  all 5 files, `git status --porcelain` empty at both run boundaries.
  (Post-run status shows only other lanes' untracked `SWARM3_*` docs.)
- **Console/pageerror/requestfailed/http≥400 errors: 0 in both runs.**
  Port 8813 free at exit both runs.

## Disclosure: two sessions, not one

Run 1 followed the one-session plan but produced two invalid captures:
(a) manual never observed after the ollie attempts had steered the rider
into an obstacle (see below), and (b) the D16 telegraph poll broke on the
stale D6 banner text (`display:none`) — invalid evidence, discarded, not
reported as a result. Rather than hand back known-invalid evidence, one
minimal **remediation session (run 2)** re-ran only those two captures
(manual-first ordering; D16 poll gated on `display:block`), same
serialized slot, same freeze discipline. Everything else is run 1.

## Phase B — timed run: PASS (all sub-checks)

| Sub-check | Verdict | Evidence |
|---|---|---|
| Timed play entered (`Skate · 2:00`) | PASS | `#play-btn` real click → `mode=play, timed=true` |
| Touch Go moves board | PASS | Real CDP **`Input.dispatchTouchEvent`** hold (`touchStart`/`touchEnd`) on `[data-k=gas]` centre (343,777): v 0.044 → 0.402 (>0.3), attempt 1. (Previous abort was on the nonexistent `Input.touchStart` verb.) |
| W drive | PASS | W held, v forced 0 → 0.624 (>0.5) |
| Charged ollie + steer → kickflip | PASS | Attempt 2: charge 0.40, maxflip 6.60 rad, score 0→317, `trickLog=[{"label":"Kickflip! Ollie","pts":317}]` (attempt 1 maxflip 6.28 landed clean, no kickflip — retry landed it) |
| Tail manual | PASS (run 2) | Manual-first fresh run: grounded roll v=3.04, air=0 → hold Down: `manual={kind:"tail", t=0.55}`, score 0→13.75 at release → 27.5 banked, `trickBuckets={"Tail manual":{pts:27.5,count:1}}`. Live shot `B2_manual.png`: "Tail manual!" toast + MANUAL meter at 11 mph. Run 1's manual FAIL was harness state, not game: after two steered ollies the rider ended stopped at a parked vehicle (shot `B_timed.png`, 0 mph), manual probe never seen in the 60 s window while score rose 317→998 through other buckets. |
| Expiry → results | PASS | Probe `state.time=0.05` (segregated) → Run-over screen: score 998, best 998, spots 0, button **"Skate again"** (shot `B_over.png`) |
| Skate again restarts | PASS | `again-btn` click → play, `state.time=120` |
| Errors through B | PASS | 0 console/page/request errors |

**Phase B verdict: PASS** — the golden path (touch-Go, W, charged
ollie→kickflip, tail manual, expiry→results→restart) is now proven
player-path on this tree. Manual on touch devices still rests on the
Brake-button = Down mapping by code (`game.js:6192-93`), not a held
touch-button manual in this run; keyboard Down + touch Go each proven.

## Phase H adjudication: D6 S and the cap

Method (cheap, player-visible): `setSurvivalDay` + cycle-skip to
day-progress 0.55 on a raid night fires the Golden telegraph
(`game.js:4915-24`): `"Tonight: {S} raiders, strength {30·S}. Repair or run."`
S is `raidStrength()` (`game.js:4714-17`, internal, not on `__rsw`):
`min(7, 3 + max(0, ⌊(d−4)/2⌋))`; damage scales `round(amount·S/3)` (`:4731`).

Runtime captures (both `display:block`, fresh banner text):

| Day | Setup | Banner text | S | Strength |
|---|---|---|---|---|
| 6 | forced raid night (`forceRaidNight` probe; natural D6 is not a raid night — cadence PASS in qasuite doc) | `Tonight: 4 raiders, strength 120. Repair or run.` | **4** | 120 |
| 16 | natural raid night (`isRaidNight()=true`, no force) | `Tonight: 7 raiders, strength 210. Repair or run.` | **7 (cap)** | 210 |

Code-derived S by day: d4=3, d5=3, d6=4, d7=4, d8=5, d9=5, d10=6, d11=6,
d12=7, d13=7, d14+=7 (cap). On shipped raid nights (4,7,10,13,16):
S = 3,4,6,7,7 → closed-gate damage `round(45·S/3)` = 45, 60, 90, 105, 105
(gate hp 120, `data/game/base_pieces.json`).

### Verdict: spec bug (two stale specs), not a code bug

1. **D6 (QA-suite expectation S=3): QA doc bug.** The suite doc
   (`SWARM_20261214_qa.md:155-157`) expects sequence `3,3,4,5,6,7,7` for
   days `4,6,7,8,10,12` — seven values for six days, and position 2
   (day 6) = 3 contradicts every tuning source: Balance §2.2 table lists
   day 6 **S=4, gate 60** (`SURVIVAL_BALANCE.md:107`) under the same
   formula `min(9, 3+⌊(d−4)/2⌋)` (`:100`), and E2 §2.1 adopts that formula
   verbatim (`SURVIVAL_E2_SPEC.md:94`). Runtime confirms the code
   computes 4 at D6 (strength 120). The pacing audit even flags that
   S=5 never occurs on a raid night under the shipped cadence
   (`SURVIVAL_PACING_AUDIT.md:302-303`) — the QA sequence cannot be a
   raid-night sequence under any reading.
2. **Cap 7 vs E2's cap 9: E2 spec superseded, code follows the later
   decision.** E2 §2.1 picked `min(9,…)` — "Cap **9, not 7**",
   S(16)=9, gate 135 ☠ one-shot (`SURVIVAL_E2_SPEC.md:96-109`). The
   pacing audit then modelled it as the curve's only hard insolvency
   (Day-16 gate one-shot from full hp, Day-19 breach bill > faucet;
   audit §3 `:232-268`) and recommended **R2: cap at 7** — max gate
   damage 135→105 < 120 hp (`:327-336`), echoing Balance's owner-knob
   "consider cap 7 so gate never one-shots" (`SURVIVAL_BALANCE.md:227`).
   Commit `ee5a3ee` ("pacing constants … S-cap 7") shipped exactly that;
   the code comment (`game.js:4710-13`) cites audit R2. Runtime D16
   strength **210** (cap 7), not 270 (cap 9), confirms the shipped intent.
3. Residual spec debt (report only, no change made): E2 §2.1 and the
   Balance formula still print `min(9,…)`; if the owner wants E2's
   endless ramp back, it is the known one-constant flip — with the
   Day-16 one-shot returning. The QA-suite H expectation line should be
   corrected to the raid-night sequence 3,4,6,7,7 (cap 7).

**Phase H verdict: adjudicated PASS for mechanism** — bands/cadence
already PASS (prior doc, not redone); S-values now runtime-proven via
telegraph at D6 (4/120) and D16 cap (7/210). Placed-gate damage
cross-check not run: the telegraph embeds S directly, and a closed-gate
raid would only re-derive `15·S` through the same `raidScaled` path.

## Evidence manifest

- `%TEMP%\opencode\qasuiteBH\results.json` (run 1), `results_run2.json`
  (run 2): HEAD/hash start=end, port free, **error_count 0 both**.
- Shots: `B_timed.png` (run-1 end state at vehicle), `B_over.png`
  (Run-over, "Skate again"), `B2_manual.png` (live tail manual),
  `B2_after_manual.png`, `H_d16_telegraph.png` (run-1 stale-banner
  capture — invalid, superseded), `H2_d16_telegraph.png` (valid D16).
- Runners: `qasuiteBH_run.py`, `qasuiteBH_run2.py` (one browser + one
  server each, closed in `finally`, port verified free).

## Bottom line

B is closed player-path on tree `85415a4` (byte-identical game code to
`9a35bbd`): touch-Go via `dispatchTouchEvent`, W drive, charged
ollie→kickflip (317), tail manual (live, 27.5 pts banked), expiry→
results→"Skate again"@2:00. H S-values adjudicated: **D6 = spec bug in
the QA doc** (code S=4/strength 120 matches Balance + E2 formula);
**cap 7 = deliberate pacing-audit R2 shipment superseding E2's cap 9**
(runtime 7/210 at D16; E2/Balance `min(9,…)` text is stale). Console
errors 0. Remaining device-only items unchanged (real phone/Safari
play, held touch-Brake manual, drag-aim discoverability, true fps).

# fun_f1 — first ten minutes evidence

F1 evidence for `docs/design/GAME_FUN_PLAN.md` (§6 F1). The playtest record is
`playtest_f1.md`; the raw state dump and rendered measurements are
`playtest_state.json`.

| File | Wall clock from Begin | What it shows |
|---|---|---|
| `s00_start.png` | — | Title screen at 390×844 (wrapper zoomed 0.85). |
| `s00_arrival.png`, `s00_arrival_844.png` | 0:00 | Fresh profile arrival card; Read / Ride on pinned and visible; clock 06:00. |
| `s01_letter.png` | 0:49–1:10 | Ruth's letter card; panel 123..720, close button visible; clock still 06:00. |
| `s03_t0300.png` | 3:00 | Guide step 1 of 12, board ring ahead. |
| `s04_t0400.png` | 4:05 | Guide step 2 of 12 at the first cache; "Board ready. Go!" toast; TAP USE prompt. |
| `s05_t0450.png` | 4:45 | Step 3 of 12 "Ride to the white house at 1205", 167 m route; two-line "Found …" toast fully inside the paper. |
| `s06_t0620.png` | 6:20 | Riding Turner Lindsey, 122 m to 1205. |
| `s07_t0835.png` | 8:35 | 11 m from the 1205 lot. |
| `s08_t1010_buildpanel.png` | 10:10 | Build panel at 1205 after the claim; `Barricade` button on the front door. |
| `s09_help_chip.png` | after build | Story owns the plate ("Broken “help” — outskirts… — 527 m"); guide is a small hint chip under the rail: "Hint: Stay alive until dawn", no arrow, no step number, no distance. |
| `s10_letter_long_call.png` | — | Longest letter (5 lines + BAG RADIO call block) at 844: body scrolls inside the panel, "Back to the road" pinned visible. |

How the shots were taken: `docs/evidence/fun_audit/phone_wrapper.html` (390×844
iframe on `/index.html`) in the cloud browser, wrapper page zoomed to 0.85 or
0.77 so the full 844 px frame fits the 659–660 px browser window. The iframe
layout is still 390×844 CSS px. Pointer is fine (mouse), so the touch HUD did
not mount.

## What the smoke suite now says (F1)

`node tests/js/fun_smoke_test.mjs` → 5 pass, 1 fail (`late-use-no-choice`,
kept in `tests/js/fun_smoke_known_failures.json` as the only live entry).
`--selftest` → 6/6. The four F1 checks that went green:

- `guide-home-target`: real `createGuidedStart()` with `lee-st-house` as the profile base now targets `turner-1205-white-house` at (154, −683).
- `objective-hidden-by-guide`: the hide rule is gone; the guide's chip rules are the only guide-only CSS.
- `side-buttons-over-cards`: reads the new `#rsw-survival-hud.sh-card-on { z-index: 70 }` rule as the effective HUD z while an arrival/letter card is open (rail z 7/14).
- `pill-over-needs`: `#bb-action` bottom 204 → 252 px (repair-all 272 → 312 px); pill 540..592 vs needs 605..716.
- `toast-clipped`: phone `#toast` max-width 56vw/224 → 76vw/300 px, 18 px side padding, wraps, corner clip ≤ 14 px; the estimate now clears by 42 %, and the rendered box was measured on the real build (297/297 px, two lines, full text visible in `s05_t0450.png`).

## Limits — what still needs a real iPhone

- The cloud browser runs at ~1–2 fps (SwiftShader): the sim ran at ~0.1× real time and each tool call added latency. The barricade was built at 10:30 and the radio call fired at 11:25 wall clock; on the same play the guide route was 167 m at v = 10 m/s (≈20 s sim). The 9:00 mark is the ride 11 m short of 1205. A real iPhone check is: fresh Safari profile → same taps → confirm arrival card, letter scroll, board, cache, ride 140 m, claim pill, barricade, radio call inside 10 minutes, with the touch stick and the touch needs layout (bottom 8 px).
- The wrapper is fine-pointer: touch HUD (stick, Go/Ollie/Use orbs) and safe-area insets were not exercised.
- `late-use-no-choice` (mid/late arcs) is live and not part of F1.

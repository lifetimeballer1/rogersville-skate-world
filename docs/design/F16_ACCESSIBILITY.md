# F16 — accessibility pass

Measured in code from the real CSS colours (WCAG 2.x relative luminance; AA floors: 4.5:1 normal text, 3:1 large text). Translucent surfaces are composited over a white scene (`#ffffff`) as the worst case. The table lives in `CONTRAST_PAIRS` in `web/f16_polish.js`; `tests/js/f16_polish_test.mjs` checks each ratio and that every colour still exists in its style file.

## Contrast on every paper plate and card

| Surface / text | Text colour | Background | Over | Ratio | Min | Result |
|---|---|---|---|---|---|---|
| Dialogue card text / card | `#f2ead8` | `rgba(10,12,16,.94)` | `#ffffff` | **14.41:1** | 4.5 | PASS |
| Dialogue button text / button | `#f2ead8` | `#1c222b` | — | **13.36:1** | 4.5 | PASS |
| Options text / panel | `#f2ead8` | `rgba(16,20,24,.97)` | `#ffffff` | **14.46:1** | 4.5 | PASS |
| Options heading / panel | `#ffe9bd` | `rgba(16,20,24,.97)` | `#ffffff` | **14.54:1** | 3 | PASS |
| Options button text / button | `#f2ead8` | `#1c222b` | — | **13.36:1** | 4.5 | PASS |
| Options pressed button text / button | `#ffe9bd` | `#3a2f1c` | — | **11.00:1** | 4.5 | PASS |
| Guide plate text / plate | `#fff7e6` | `rgba(12,16,20,.82)` | `#ffffff` | **10.57:1** | 4.5 | PASS |
| Guide plate meta / plate | `#ffd88a` | `rgba(12,16,20,.82)` | `#ffffff` | **8.29:1** | 4.5 | PASS |
| HUD objective plate text / plate | `#fff4dc` | `rgba(12,16,20,.76)` | `#ffffff` | **8.29:1** | 4.5 | PASS |
| HUD raid line text / plate | `#ffd7c2` | `rgba(64,12,8,.72)` | `#ffffff` | **5.23:1** | 4.5 | PASS |
| Survival raid plate text / plate | `#ffe9d2` | `#6e2a16` | — | **8.89:1** | 3 | PASS |
| Plate ink / paper (week chip, prompt, toast) | `#2e2419` | `#e7d8b4` | — | **10.76:1** | 4.5 | PASS |
| Week chip label (rust) / paper | `#8c3a22` | `#e7d8b4` | — | **5.42:1** | 4.5 | PASS |
| Radio card label (rust) / paper | `#8c3a22` | `#e7d8b4` | — | **5.42:1** | 4.5 | PASS |
| Radio card body / paper | `#2b2118` | `#e7d8b4` | — | **11.16:1** | 4.5 | PASS |
| Radio card button / action row | `#2b2118` | `#efe2c2` | — | **12.24:1** | 4.5 | PASS |
| Paper card button text / button | `#2b2118` | `#f4ead3` | — | **13.17:1** | 4.5 | PASS |
| Paper card primary button text / button | `#241a0c` | `#ffb13b` | — | **9.45:1** | 4.5 | PASS |
| Journal body text / paper | `#2e2b26` | `#e3d5b8` | — | **9.72:1** | 4.5 | PASS |
| Journal kicker (rust) / paper | `#8c4630` | `#e3d5b8` | — | **4.77:1** | 4.5 | PASS |
| Journal day (sage) / paper | `#4f5e45` | `#e3d5b8` | — | **4.79:1** | 4.5 | PASS |
| Journal reward line (rust) / paper | `#8c4630` | `#e3d5b8` | — | **4.77:1** | 4.5 | PASS |
| Journal italic signal line / paper | `rgba(46,43,38,.78)` | `#e3d5b8` | — | **5.50:1** | 4.5 | PASS |
| Journal empty line / paper | `rgba(46,43,38,.72)` | `#e3d5b8` | — | **4.64:1** | 4.5 | PASS |
| Journal close button text / button | `#f2e9d4` | `#8c4630` | — | **5.73:1** | 4.5 | PASS |

All 25 pairs pass. Lowest pair: journal-empty at 4.64:1.

### Fixed in F16 (were below the floor)
| Pair | Before | After | Change |
|---|---|---|---|
| Journal kicker and section labels (rust) on paper | 3.20:1 (`#B35C3E`) | 4.77:1 | colour `#8C4630` |
| Journal close button text on button | 4.37:1 (`#F2E9D4` on `#B35C3E`) | 5.73:1 | button background `#8C4630` |
| HUD objective plate (non-survival default) on a bright scene | 4.29:1 (`rgba(12,16,20,.58)`) | 8.29:1 | plate background `rgba(12,16,20,.76)` |

## Text size (`opt-text-large`, Options → Text size: Large)

The F12 option now reaches everywhere it should: HUD objective plate, raid line, prompt, week chip, toast, guide plate, dialogue cards, the journal sheet (body, choice rows, ten-day rows, found rows, steps), the options panel rows and buttons, the radio card label / line / objective and the intro panel. In survival mode the F16 rules beat the survival-phone override (live check: the objective plate stayed 15 px before the stronger selector, 17 px after). The long radio card bodies (ending, epilogue, credits, council notice) keep the F10/F13 size so the 309 px card cap and the no-scroll rule at 390×844 still hold.

Selectors added in `f16Css()` (`web/f16_polish.js`): 
- `#rsw-journal .jr-beat-line`
- `#rsw-journal .jr-cons-line`
- `#rsw-journal .jr-choice-text`
- `#rsw-journal .jr-step`
- `#rsw-journal .jr-ask`
- `#rsw-journal .jr-ten-row`
- `#rsw-journal .jr-found-row`
- `#f12-options .f12-opt-row span`
- `#f12-options .f12-opt-row button`
- `#f12-options .f12-opt-done`
- `#rsw-survival-hud .sh-radio-label`
- `#rsw-survival-hud .sh-radio-line`
- `#rsw-survival-hud .sh-radio-objective`
- `#rsw-survival-hud .sh-toast`
- `#rsw-survival-hud .sh-raid`
- `#rsw-survival-hud .sh-goal`
- `#rsw-survival-hud .sh-prompt`
- `#rsw-survival-hud .sh-week`
- `#toast`
- `.sh-intro-panel p`

## Reduced motion (`opt-reduce-motion`)

- Camera shake: `gameJuice.setReducedMotion(true)` already zeroes the shake and hit-stop (F12).
- Screen flashes: F16 adds a guard in `actionFlash()` and `hitEdgeFlash()` (`f16ReducedMotion()` in `web/game.js`) and CSS that kills `#rsw-hit-edge.sh-on` animation and `#rsw-action-flash` transition while `body.opt-reduce-motion` is set. The OS setting `prefers-reduced-motion: reduce` gets the same CSS.
- All HUD/touch/guide/tech animations and transitions are off (F12 CSS).

## Haptics off (`opt-haptics-off`)

`__rswHaptic()` returns false and `haptic()` (`web/f12_tutorial.js`) makes no `navigator.vibrate` call (F14 hit and breach sites read the same option).

## One-handed layout (`opt-left`)

The stick moves to the right thumb; Go, Use, Sneak, Dodge, help and the weapon strip mirror to the left. Geometry checked by the F13 audit at 390×844: no orb under the stick, nothing under a thumb-blocked corner, overlaps [] (default, left-handed, stick normal and large).

## What only a real phone can prove

Vibration hardware, real speaker loudness and contrast in sunlight, iOS safe areas with a notch, frame rate and thermal on a device, backgrounding save. Those are in `F16_DEVICE_TEST_SHEET.md`.

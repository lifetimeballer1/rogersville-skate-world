# touch_hud_v3 — Wave D before/after evidence

Wave D (ROGE-11) touch HUD v3: declutter the survival HUD, contextual slice
orbs, ≥11 px labels, ≥44 px targets, car-family Ollie hidden, arrival card
tap-to-dismiss, optional Cruise latch, and the five `fun_smoke` HUD/UX fixes.

All screenshots are the real game booted in headless Microsoft Edge (Chromium)
with an iPhone Safari 17 UA and touch emulation at 390×844, 360×780 and
430×932. **Not a real iPhone** — frame rate, heat and Safari gestures still
need the owner's device run (`docs/coverage/SWARM3_20261214_b0phone.md`).

## Files

| File | What it shows |
|---|---|
| `before_free_skate_390x844.png` | Before: free-skate HUD, no Cruise orb (390×844, DPR 1) |
| `after_free_skate_390x844.png` | After: Cruise orb above Walk/Ollie/Go, same layout (390×844, DPR 1) |
| `before_car_390x844.png` | Before: car-family HUD still shows the dead Ollie orb (DPR 3) |
| `after_car_390x844.png` | After: car-family hides Ollie; Go/Walk/Cruise remain (DPR 3) |
| `before_survival_arrival_390x844.png` | Before: centered arrival card covers the Go orb (DPR 3) |
| `after_survival_arrival_390x844.png` | After: arrival card is a top sheet clearing Go; tap Go dismisses (DPR 3) |
| `before_survival_hud_390x844.png` | Before: Cycle always shown, Sneak label, storage line, noir/gb buttons (DPR 3) |
| `after_survival_hud_390x844.png` | After: contextual orbs (Radio/Swing/Use, Dodge/Sneak), Cycle/Reload hidden, storage line hidden, noir/gb hidden (DPR 3) |
| `before_survival_gun_390x844.png` | Before: gun out, same static orb set (DPR 3) |
| `after_survival_gun_390x844.png` | After: gun reveals Cycle/Reload and relabels Swing → Fire (DPR 3) |
| `before_survival_360x780.png` | Before: 360×780 survival layout (DPR 3) |
| `after_survival_360x780.png` | After: 360×780 layout, no overlaps (needs box clears Radio) (DPR 3) |
| `before_survival_430x932.png` | Before: 430×932 survival layout (DPR 3) |
| `after_survival_430x932.png` | After: 430×932 layout, no overlaps (DPR 3) |
| `smoke.json` | Headless touch smoke report: 38/38 checks, 0 page/console errors |
| `after.json` | Probe report: rects, overlaps, fonts, hit-tests at 390/360/430 |

## Re-run

```
node tests/js/touch_hud_v3_test.mjs        # static layout boxes at 390/360/430
node tests/js/touch_smoke.mjs              # headless touch smoke (needs Edge/Chrome)
python -m pytest tests/test_touch_hud_v3.py tests/test_touch_smoke.py -q
```

The smoke skips when no Chromium/Edge is installed (or `RSW_SKIP_TOUCH_SMOKE=1`).
Set `RSW_BROWSER` / `CHROME_PATH` to pick a browser binary.

## What changed

See `docs/coverage/PHONE_AUDIT_20261222.md` for the measured layout tables,
the 360 px overlap the probe caught (Radio vs the needs panel, fixed by hiding
the storage line on touch survival), and the list of items still open.

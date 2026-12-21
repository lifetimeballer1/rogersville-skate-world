# Atmosphere S1 evidence

Branch: `feat/atmosphere-s1-variants` (off `958b22b1`, base of `feat/rogersville-skate-world`).

## What these captures are

- Real game build (`web/index.html`) in survival play mode. Not a mock, not a diorama.
- Headless Chromium (Playwright) + SwiftShader WebGL2 in a Linux VM. **Not a real phone.**
- Mobile context: 390x844 CSS px, DPR 1, `isMobile`, `hasTouch`. Phone tier `visualQuality = 0`
  (`COARSE_POINTER` true).
- Rider placed on the Turner Lindsey road at the survival spawn (26.1, -629.6) with
  `__rsw.setPlayerPos`. Camera `__rsw.camLook` yaw 0, pitch 0 (0.0) except Golden Dusk
  (-0.10) and Moonlit Night (-0.12) to raise the frame toward the horizon.
- Photo mode is on (`#photo-btn`) and the floating corner buttons are hidden with one injected
  CSS rule so the frame is only the game scene. No other scene change.
- Each shot is forced with `window.__rsw.atmosphere.force({ variant: '<id>', weather: 'clear', rain: 0 })`,
  then about 2.6 s of real frames. The QA probe pins a clear weather state, pins the rain rate
  to 0 and flushes drops already in the air, so no forced shot has live rain streaks.
- Headings: 90 (east along Turner Lindsey) for clear dawn, misty morning, gathering and storm;
  235 (south-west, toward the golden sun) for golden dusk and moonlit night. Pitch 0 except
  golden dusk (-0.10) and moonlit night (-0.12).

## Files

| File | Variant | fogFar (scene) | exposure | sunPos |
|---|---|---|---|---|
| `clearDawn_390x844.png` | clearDawn | 3200 | 1.000 | [140, 26, 46] |
| `mistyMorning_390x844.png` | mistyMorning | 420 | 0.940 | [98, 59, 51] |
| `gathering_390x844.png` | gathering | 1890 | 0.959 | [-144, 15, 21] |
| `storm_390x844.png` | storm | 320 (floor) | 0.859 | [-126, 13, 23] |
| `goldenDusk_390x844.png` | goldenDusk | 2399 | 0.968 | [-150, 16, 20] |
| `moonlitNight_390x844.png` | moonlitNight | 610 | 0.937 | [-70, 110, -90] |

`s1_report.json`: raw per-variant probe (look + scene fog + render counts + errors).
`drawcalls_before_958b22b1.json` / `drawcalls_after_s1.json`: same spot, same views, one
measured render, base vs S1.

## Notes and limits

- Rain in the shots: none. `report.rain` shows `rate 0, active 0` for all six variants.
  Scene draw calls with dry forced weather: 183 for the four east views; the golden and night
  views are lower only because the rider was teleported and streaming was still filling in.
- Sun disc: visible on the horizon in `clearDawn` (east, heading 90) and in the road-end glow in
  `gathering`. In `goldenDusk` (heading 235) the warm sky glow shows the low sun; the disc sits
  behind the tree line. In `moonlitNight` the sheet moon is high NW (elevation ~43 deg), above
  the top of a portrait frame; the sky, cool light and road show the moon look, the disc itself
  is not in frame.
- Far haze: Clear Dawn, Golden Dusk and Gathering run fogFar 3200 / 2416 / 1891 m with the
  `rswFarHaze` band. Looking down the road, the far ridge is veiled by haze, not a flat cut.
  This was checked in the six stills only. **Pop-in during movement was not tested**; that needs
  a phone or a real moving capture.
- Night scene fogFar varies with the canopy/dread lean (615 here vs 640 sheet row).
- `__rsw.visualError` null, console errors 0, page errors 0 in all runs.

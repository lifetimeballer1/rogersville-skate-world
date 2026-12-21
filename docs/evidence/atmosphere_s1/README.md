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
- Each shot is forced with `window.__rsw.atmosphere.force({ variant: '<id>' })`, then about
  1.5 s of real frames.

## Rain streaks in the shots

The live seeded weather of Day 1 was rain/storm during the capture run, so the particle layer
still shows rain streaks under the forced clear variants. Fog, exposure, sun/moon and sky come
from the forced variant look; particles are live weather and are not part of S1.

## Files

| File | Variant | fogFar (scene) | exposure | sunPos |
|---|---|---|---|---|
| `clearDawn_390x844.png` | clearDawn | 3200 | 0.999 | [140, 26, 46] |
| `mistyMorning_390x844.png` | mistyMorning | 420 | 0.939 | [98, 59, 51] |
| `gathering_390x844.png` | gathering | 1891 | 0.958 | [-144, 15, 21] |
| `storm_390x844.png` | storm | 320 (floor) | 0.861 | [-126, 13, 23] |
| `goldenDusk_390x844.png` | goldenDusk | 2416 | 0.970 | [-150, 16, 20] |
| `moonlitNight_390x844.png` | moonlitNight | 615 | 0.939 | [-70, 110, -90] |

`s1_report.json`: raw per-variant probe (look + scene fog + render counts + errors).
`drawcalls_before_958b22b1.json` / `drawcalls_after_s1.json`: same spot, same views, one
measured render, base vs S1.

## Notes and limits

- Sun disc: visible on the horizon in `clearDawn` (east, heading 90) and in the road-end glow in
  `gathering`. In `goldenDusk` the warm sky and road-end glow show the low west sun; the disc sits
  at the tree line behind the road crest. In `moonlitNight` the sheet moon is high NW
  (elevation ~43 deg), above the top of a portrait frame; the sky, cool light and road show the
  moon look, the disc itself is not in frame.
- Far haze: Clear Dawn, Golden Dusk and Gathering run fogFar 3200 / 2416 / 1891 m with the
  `rswFarHaze` band. Looking down the road, the far ridge is veiled by haze, not a flat cut.
  This was checked in the six stills only. **Pop-in during movement was not tested**; that needs
  a phone or a real moving capture.
- Night scene fogFar varies with the canopy/dread lean (615 here vs 640 sheet row).
- `__rsw.visualError` null, console errors 0, page errors 0 in all runs.

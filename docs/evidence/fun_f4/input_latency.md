# Input latency note — F4a (390×844, Freebuff cloud browser)

What could be measured here, and what a real phone must be checked for.

## What the run showed

- The cloud browser renders the 3D slice at about **2–3 fps** (frame gap ≈ 0.33–0.5 s). Every frame-quantised number in this note is set by that, not by the game.
- **Tap → state**: a tap on the Reload orb applied `reloading: true` and the label `…` on the same frame the handler ran; the poll in the page read it at 0 ms after the click. No extra delay was seen between `pointerdown` and the weapons state.
- **Reload duration**: 1.25 s game time took **2.24 s wall time** on the cloud browser (frame-quantised countdown at 2–3 fps). On a 60 fps phone the same timer is 1.25 s.
- **Screenshot round trip**: `Page.captureScreenshot` took **≈ 1.5–2.5 s** here. This is why the 420 ms edge flash had to be caught by slowing CSS animations (`Animation.setPlaybackRate 0.08`) and why the real 2 s `DOWN` countdown could be read from the DOM but not reliably captured (the saved `f4_down_readout.png` is a staged readout while in play mode).
- A tap during the gun's 0.28 s cooldown or 0.18 s swing is refused by `weapons.attack()` (`attackT >= 0`); in the first reload attempt the tap arrived inside the attack window and the orb did nothing — on a phone that window is 0.46 s, so the same thing can happen if a player taps Reload right after a shot. The orb shows `…` once the reload starts, and a fire tap on an empty gun starts the reload instead of clicking.

## What the game is built to do at 60 fps

| Event | Budget | Frames at 60 fps |
|---|---|---|
| Tap Swing / Fire → swing starts | immediate (`pointerdown`) | next frame |
| Melee hit lands after tap | `hitTime` 0.08–0.20 s (weapon) | 5–12 |
| Gun shot lands after tap | `hitTime` 0.02 s | 1–2 |
| Hit-stop on a landed hit | 0.030–0.110 s (retuned; cap `maxHitStop` 0.11) | 2–7 |
| Shake (trauma add) | 0.16–0.52 per hit | decays over ~0.5 s |
| Swing arc visible | from `hitTime` until `swingDur` (0.26–0.42 s) | ~10–16 |
| Enemy wind-up hold before damage | 0.45 s | 27 |
| Player dodge i-frames | 0.28 s of the 0.36 s dodge, 0.55 s cooldown | 17 |
| Edge flash | 420 ms | 25 |
| Down state before the death card | 2.0 s | 120 |

## What is not measured here

- Real touch-to-photon latency on a phone (tap event → painted frame). The cloud browser cannot measure it.
- Frame pacing on a phone GPU with the F4 HUD elements added (three fixed-position DOM elements and one 3D line; no new material or light).

Check on a real phone: tap `Swing` and confirm the hit frame and the arc line arrive together; tap `Reload` right after a shot and confirm the orb ignores it quietly, then works once the swing ends.

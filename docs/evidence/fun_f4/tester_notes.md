# Tester notes — "did it feel like a hit" (F4a)

Three plain readings, written by Buffy from the 390×844 shots and the state in `playtest_state.json`. These are not quotes from a human panel; nobody outside this run has played the build.

## Note 1 — Melee (1, 2 and 3 Hallows with the skateboard)

**Reads as a hit: mostly yes, on the numbers and the frames.** The swing arc is a single short line that crosses the foreground at the hit frame and is gone before the next swing, so a tap has one clear "sweep" to look at rather than a trail. The HP row loses a pip at the same moment, and the down shot shows the creature on the road.

The weight comes from the pause, not the picture: the hit-stop is 58–66 ms on the skateboard and the shake starts at 0.32–0.36 trauma. That is right for a phone, but a still frame cannot show it — I could not watch it at speed in the cloud browser (2–3 fps) and I could not feel it in my hand. The wind-up ring sits at the creature's feet and is easy to miss behind the player or the hint chip at 3–8 m; the colour tell (muted rust) is there but it is small. **What to check on a phone:** whether the 0.45 s hold is long enough to read the ring and short enough not to feel slow, and whether the downed creature's fade reads before it is removed (0.9 s).

## Note 2 — Gun (pistol: raider at 8.5 m, Shepherd at 9 m)

**Reads as a gun fight: yes, on the screen.** The reticle circle locks onto the target before the shot (state `locked: true`, `angleDeg 0`) and drops off the moment the target is down, so the player can see who the shot will go to. The hit is legible through the HP pips and the lock distance ticking up as the target is pushed back (8.50 → 8.64 m on the raider), but the pistol's hit-stop is only 0.035 s and the shake 0.32 — on the frames it reads lighter than the board. The Shepherd's hit shot shows no visible difference from the wind-up shot; only the HP and the state show it landed. **What to check on a phone:** the reticle ring is thin and sits behind the survival hint chip when the target is centred — confirm it is easy to see against the road and the trees.

## Note 3 — Taking a hit (edge flash, health number, down)

**Reads as damage: yes.** The edge flash is a muted rust wash on the hit side (left edge at 62% opacity fading to nothing by 56% across), not a saturated red, and the health number drops in the same frame (100 → 92). The down state is clear: HUD out, the screen takes the dust-red tint, the player stands held, and the `DOWN 2.0` chip counts down before the card. The one thing to watch: the first death-card frame carried the `DOWN 1.3` chip on top of the card — fixed (the chip is cleared when the card opens); the saved card shot is from the fixed build.

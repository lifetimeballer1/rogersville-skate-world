# iPhone 14+ owner runbook — build proof + 10-minute soak

Short, owner-executable runbook for the phone build under test. It replaces the
Dec 14 B0 protocol: the diagnostics button, build stamp, phone `T_world` mark
and `?qa=1` playtest hook now exist, so one session produces the paste and the
clip that gate the phone work (look, feel, play).

## Before you start

- **Phone:** physical iPhone 14 or newer. iOS 17+ Safari, portrait, other apps
  and tabs closed. Battery **>50% or plugged in**, **Low Power Mode OFF**,
  stable Wi-Fi (note Wi-Fi vs cellular), room temperature.
- **Build:** open the **GitHub Pages URL** for the commit under test in a normal
  Safari tab. Do **not** use localhost or LAN. Do not use the home-screen PWA
  for this run; its storage is a separate partition.
- **Build SHA:** after the run, the diagnostics paste carries
  `"build": {"sha": "...", "built_at": "..."}` from the Pages deploy. If it says
  `"sha": "local"` the stamp did not ship — paste that anyway and note it.
- **Options:** add `?perf=1` to the URL for a tiny perf strip at the bottom of
  the screen (window fps, p50/p95 ms, DPR, governor flags, error count). Add
  `?qa=1` for the **Playtest** row in the pause panel. Both are off by default.
  Example: `https://<pages-url>/?qa=1&perf=1`.

## 1. Warm and cold-private arms (~10 min)

Discard the first smoke load, then capture one diagnostics paste per load:
pause → **Copy diagnostics** → paste into a note. (The textarea fallback also
appears if clipboard copy is blocked — long-press to copy.)

| Arm | How | Runs | What to note |
|---|---|---|---|
| **warm** | Normal Safari tab, reload the Pages URL | 3–5 reloads | Time from tap/Enter to the title, any "Still loading…" stall, any retry screen, whether `T_world` is a number |
| **cold-private** | **New Private tab** each run, same URL | 2–3 runs | Same as warm; label these pastes `cold-private` (iOS private-tab cache eviction is not a full cold purge, so never pool them with warm) |

Wait ~30 s on the title before pausing/copying on the first run so boot marks
settle. Do not toggle airplane mode between runs.

## 2. The ~10-minute in-motion soak (downtown + one raid)

This is the standing goal's frame-rate bar without the 1 km drive to town.

1. Open the Pages URL with `?qa=1` (add `&perf=1` to watch the strip). Start
   **Begin · Survival**. Dismiss the arrival card.
2. Open pause → **Playtest** row.
   - **Day 4** (unlocks the bike/cars for the soak; optional but faster)
   - **Downtown** (teleports you to the downtown strip)
   - Resume, then ride or drive around downtown continuously for **~5–8
     minutes**: loops, turns, brakes, a few ollies/horn, past storefronts and
     the strip. Watch the perf strip for window fps / p50 / p95 and whether the
     governor flags change (`A` atmosphere, `P` post, `L` locked to 30 fps).
3. Pause → **Playtest** → **Night raid**. It sets night, moves you to your base
   (or 1205) and forces a raid wave. Resume and play through the raid for
   **~2–3 minutes** (hold the line, fight, or let it play out).
4. Pause → **Copy diagnostics** right after the downtown segment, label it
   `soak-downtown`, then resume and do the raid. After the raid, pause →
   **Copy diagnostics** again, label it `soak-raid`. Each paste is a rolling window
   of the last ~120 rendered frames (roughly 2–4 s at 30–60 fps), so both
   samples are needed; do not treat one final paste as whole-soak coverage.
   Save the screen recording.

Playtest buttons: **Downtown**, **Night raid**, **Day 1/4**, **Noon/Night**.
They only appear with `?qa=1`. `?perf=1` only adds the strip; diagnostics always
include `fps_window` and `frame_ms {p50, p95, max}` once you have played;
`frame_ms` is a rolling 120-frame window, not a whole-soak aggregate.

## 3. What to record and send back

1. **iOS screen recording** (Control Center) of the 10-minute soak, including
   downtown motion and the raid. A 60 s clip of each is fine if the full file is
   large.
2. **Diagnostics pastes** after each warm/cold-private arm and after each soak
   segment (`soak-downtown`, `soak-raid`). Key fields:
   `build.sha` + `built_at`, `boot.T_title` / `T_peds` / `T_world`,
   `fps_window`, `frame_ms.p50` / `p95` / `max`, `governor` (`atmosphereShed`,
   `postShed`, `locked30`), `pixelRatio`, `diagErrors` / `errors`.
3. **Ratings (1–10, 8/10 is the bar):** look, feel, play — with specific notes
   ("what looks off", "what feels wrong", "what blocks play").
4. **Device/state notes:** iPhone model, iOS version, Wi-Fi or cellular,
   battery % at start/end, whether the phone heated up, throttled, dropped
   frames, or the tab reloaded/crashed, and whether the perf strip was on.
5. **Any `Game error:` text** shown in the HUD, and whether the mode loop worked
   (title → Survival → pause/resume/quit → Free skate → timed 2:00 run → result
   → Skate again; audio sliders/mute; optional Add to Home Screen check).

Send the URL, the pastes, the recording and the ratings together. One session
is enough to unblock the phone look and frame-budget decisions.

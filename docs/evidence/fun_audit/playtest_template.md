# Playtest record — <milestone / fix name>

Copy this file to `docs/evidence/fun_<milestone>/playtest_<what>.md` and fill
every row. A record with a blank row is not finished.

- Date:
- Tester:
- Branch / PR:
- Local HEAD SHA:
- Live Pages URL + SHA (from `docs/evidence/fun_audit/live_pages.json`):
- Device / viewport: 390×844 wrapper `docs/evidence/fun_audit/phone_wrapper.html`
  (or: real iPhone <model>, iOS <version>, Safari)
- Pointer: mouse (wrapper: touch HUD does not mount) / touch
- Start state: fresh profile / existing save / hook state (say which:
  `debugSlice.setStory(…)`, `setMidLate(…)`, `teleport(x, y)`)
- Mode: `[RUN]` natural play / `[RUN·hook]` hooks or teleport used

## Pass conditions (from docs/design/GAME_FUN_PLAN.md §1)

| Condition | Expected | Observed | Pass? |
|---|---|---|---|
| Core loop decision | one real decision with visible trade-off per 90 s | | |
| First 10 minutes | see §1.2 table (or the milestone's own condition) | | |
| First night | one readable threat + one thing that changed it + dawn report | | |
| First weighted choice | player-made, visible within 10 min, pays off later | | |

## Steps

| # | Action (exact tap / key / hook) | Expected | Observed | State read-back | Screenshot |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

State read-back examples: `__rsw.debugSlice.story()` / `midLate()`, held item
and ammo, health, haul and banked totals, guide step + target coordinates and
distance.

## What this record does NOT cover

List every check that was read from source only, every device not used, and
every hook that replaced natural timing. Say it here so the next reader does
not over-trust the record.

## Verdict

- Pass conditions met: <n> of <m>.
- Open issues found (file:line, screenshot):
- Next step:

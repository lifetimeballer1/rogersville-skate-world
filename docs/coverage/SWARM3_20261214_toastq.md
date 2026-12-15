# SWARM3 2026-12-14 — Toast/banner priority queue design

Scope: every transient-text emitter in `web/game.js` + `web/survival_hud.js` +
`index.html` (verified at HEAD `93fc92e` "boss batch1" — the 80d325f tree plus
that commit; `web/game.js` clean at audit time). Inputs: raidflow lane
(`SWARM3_20261214_raidflow.md:94-103,157-159`), copy lane
(`SWARM3_20261214_copy.md:50,83,139-140`), overlays lane
(`SWARM3_20261214_overlays.md:97-109,130-140,175-194`). No code changed.

grep basis (`web/game.js`): `toast(` = 47 hits = 44 external calls + 1 internal
(`raidSay:4754`) + 1 definition (`:5371`) + 1 comment (`:4736`); `.hud.toast(`
= 8 calls; `raidSay(` = 6 hits = 5 external calls + definition (`:4748`).

## Verdict

**Two competing one-shot renderers plus a raid banner, no queue, no priority,
no dedupe — and `raidSay` renders its text twice by construction. At dusk a
raid night can put four different texts on screen at once (raidflow:94-103),
while a pause/result modal can bury the same toast entirely (z-auto under z8)
yet let the raid banner (z30) float over the modal's heading. Fix is a
single-channel queue with four priorities (error > raid > reward > hint),
replace-vs-queue semantics per class, and dwell scaled to text length.**
That is an S/M slice (one `notify()` funnel, one slot element, `raidSay`
loses its internal `toast()`); the full version (tick-driven timers, modal
holding, probe) is M. No new assets, no save change.

## Glossary (6)

| Term | Meaning here |
|---|---|
| **Priority inversion** | A low-value text paints over / outlives a high-value one: reward toast replaces a save-error, or the z30 raid banner covers modal text while a z-auto error toast hides under the modal. |
| **Toast stacking** | Unbounded simultaneous transient texts: `#toast` + survival `sh-toast` + raid banner + objective hold all live at once (dusk: 4). |
| **Preemption** | A higher-priority message immediately replaces the visible one and re-queues the displaced one (or drops it, per class). Today every `toast()` call is an unconditional preemption by *whoever called last*. |
| **Coalescing** | Rapid repeats of one class collapse into one slot update ("Hollow down ×3", trick awards summed while a combo runs) instead of flicker-churning the slot. |
| **Dwell scaling** | Display seconds derived from message length/class instead of caller literals: a 200-char perimeter list and "Grind!" currently get 4.5 s vs 1.1 s by fiat. |
| **Buried toast** | A toast under an open `.overlay` (z8): dimmed/peeking, timer still burning — the player returns to an expired error. Distinct from hidden (survival `#toast` is repositioned, not hidden, `index.html:105-114`). |

## Current channels (the audit in one table)

| Channel | Element / renderer | Z | Timer | Defect |
|---|---|---|---|---|
| Skate/global toast | `#toast` (`index.html:35-38`, top 26%; survival retarget 172px `:114`), `toast()` `game.js:5371-5375` | auto (no z-index) | `state.messageTimer`, cleared in tick (`:5567`) | Buried under every `.overlay` z8 (`index.html:77`); last-writer-wins, no queue |
| Survival HUD toast | `sh-toast` at top 30% (`survival_hud.js:126-132`), `api.toast` `:405-423` | root z7 (`:35`) | `setTimeout`, restarts per call | Second renderer for the same slot concept; can show simultaneously with `#toast` |
| Raid banner | `#raid-banner` inline-styled top ≥210px (`game.js:4739-4746`), `raidSay()` `:4748-4755` | z30 | `setTimeout secs` | **Calls `toast(text, secs)` internally (`:4754`) — every raid line renders twice**; z30 floats over modals (overlays:130-140) |
| Objective hold | `survival.hud.setObjective` + `raidObjectiveHold` (`game.js:4924-4925,4941-4942`) | in HUD root z7 | persistent until dawn | 4th surface at dusk; keeps showing the stale "Repair now" warning after resolution (raidflow:94-103) |

Double-render sites beyond `raidSay`: vehicle refusal fires the same string to
both renderers (`game.js:3913-3914`, copy:83). Wall-clock `setTimeout` timers
(banner, `sh-toast`) keep burning while paused/build-frozen; the `#toast`
timer is tick-driven (`:5567`) — two timer regimes for one concept.

## Call-site inventory (57 external emission sites in `web/game.js`)

Categories assign each site to its *proposed* priority (see rules table).
`5230` is conditional (`m.level === 'error' ? 3 : 1.7`) — counted separately.

| Category | Sites | Lines (current) |
|---|---|---|
| **error** — refusals, save failures, damage taken (30) | standalone `#toast` ×26: mode/block refusals, afford/place/repair/site failures, "not saved" ×4, base-loading; `hud.toast` ×2 (vehicle dup `:3914`, "Hollow hit you." `:6831`); `raidSay` ×2 ("Damage not saved — reverted" `:4790,:4799`) | 2783, 3913-3914, 4398, 4401, 4406, 4435, 4627, 4633, 4658, 4661, 4663, 4669, 4674, 4853, 4953, 4955, 4963, 4968, 4974, 4982, 4988, 5073, 5147, 5149, 5323, 5419 (Bail — see note), 6831, 4790, 4799 |
| **raid** — telegraphs, resolution, dawn/night lines (5) | `raidSay` ×3 (resolution `:4912`, golden `:4923`, dusk `:4940`); `hud.toast` ×2 (dawn `:6462`, night-coming `:6790`) | 4912, 4923, 4940, 6462, 6790 |
| **reward** — points, refunds, repairs, stamps (10) | standalone ×9 (photo ★/spot `:1331,:1333`, refund `:4444`, repaired `:4686`, site restored/claimed `:4964,:4983`, award `:5397`, manual `:6271`, grind `:6389`); `hud.toast` ×1 ("Hollow down." `:6808`) | 1331, 1333, 4444, 4686, 4964, 4983, 5397, 6271, 6389, 6808 |
| **hint** — guidance/info, replaceable (11) | standalone ×8 (photo info `:2824`, gate hint/state `:4142,:4622`, walk-to-claim `:4970`, one-site `:4993`, vehicle name `:5307`, mute `:5636`, run start `:5863`); `hud.toast` ×3 (survival start `:5862`, objective step `:6896`, Town Hall `:6901`) | 2824, 4142, 4622, 4970, 4993, 5307, 5636, 5863, 5862, 6896, 6901 |
| conditional (1) | base-module message `:5230` — error if `level==='error'` else hint | 5230 |

Notes: (1) Bail (`:5419`) is listed error-column but is a skate *interrupt* —
in the queue it behaves as P1-equivalent "interrupt" (below). (2) Durations
today are caller literals, length-blind: explicit values cluster 1.7 s (×15)
and 2.0 s (×12), range 1.1-5.0 s, plus raidSay 4.5 s telegraphs / 6 s
resolution — a 150-250-char dusk perimeter list (copy:90-91) gets the same
4.5 s as "Tonight: 3 raiders…". (3) `award()` (`:5397`) passes no seconds →
default 1.7 s (`:5374`), and fires per trick — the highest-frequency emitter
with zero coalescing.

## Proposed queue rules

One funnel: `notify(text, {p: 'error'|'raid'|'reward'|'hint', key, mode})`.
One visible transient slot per mode (survival: the `sh-toast` slot; skate:
`#toast` slot). `raidSay` becomes `notify(text, {p:'raid'})` rendered by the
survival slot (banner styling kept as the P1 skin, **internal `toast()` call
deleted**); the objective keeps only the *persistent* half of a telegraph
(raidflow S1 flip at resolution), transient shows a short form, not a copy.

| Priority | Preempts | Queues behind | Replace vs queue | Dedupe / coalesce | Dwell (scaled) |
|---|---|---|---|---|---|
| **P0 error** (save-fail, Hollow hit, death-penalty) | everything below | equal P0 (FIFO) | **Replace** current; displaced lower message re-queued once, hints dropped | Identical key ≤4 s → show latest, append `×N` if repeated | `clamp(0.9 + len/16, 2.5, 8)` s |
| **P1 raid** (telegraph/resolution/dawn line) + skate bail-interrupt | reward, hint | P0 | **Replace** lower; queues behind P0 | Key per event (`raid-golden-D4`, `raid-dusk-D4`) — re-fire is a no-op | `clamp(0.9 + len/16, 3, 12)` s; >160 chars → summary transient + full text to objective/intro |
| **P2 reward** (points, refund, kill, stamp) | hint | P0, P1 | **Queue** FIFO, cap 3; overflow drops oldest P3 first, then oldest P2 | Rapid `award()` while combo active → coalesce into running `+N` total; trick labels ≤12 chars exempt from scaling (1.1 s floor kept) | `clamp(0.9 + len/16, 1.1, 3.5)` s |
| **P3 hint** (guidance, mode refusals' info half, mute, run-start) | nothing | everything | **Replaceable & droppable**: shown only when slot free; queued hints expire stale after 8 s | Identical key while visible → restart dwell, no duplicate | `clamp(0.9 + len/16, 1.7, 4)` s |

Cross-cutting rules:

- **Single surface per mode.** Survival emitters never touch `#toast`;
  skate emitters never touch `sh-toast`. Vehicle refusal (`:3913-3914`)
  becomes one `notify(..., {p:'error'})` on the active-mode slot. The
  3913/3914 pair and `raidSay`'s inner `toast()` are the only two deletes
  needed to reach one-surface-per-message.
- **Modal holding (fixes burial + banner-over-modal together).** Slot z-index
  9 (overlay z8 + 1, `pointer-events:none` — overlays lane's cheapest option),
  but only P0/P1 may paint while an overlay is open; P2/P3 hold in queue with
  timers frozen (tick-driven dwell, not `setTimeout`), and the resolved-raid
  banner-over-death-panel exception (overlays:136-137) is dropped — the
  report already persists to the dawn intro. Build-mode freeze likewise
  freezes dwell (same tick source), replacing both `setTimeout` regimes.
- **Length scaling** uses rendered characters: ~16 chars/s glance-reading on
  a phone, 0.9 s orient floor. Bail/trick micro-labels keep today's 1.1-1.8 s
  via the class floors, so skate feel is unchanged.
- **Objective is state, queue is event.** Telegraph writes objective once
  (persistent) and notifies once (short form); at resolution the objective
  flips to the outcome line (raidflow S1) — the queue never re-renders
  objective text verbatim.
- **Overflow safety:** queue cap 6 total; on overflow drop P3 → oldest P2 →
  never drop P0/P1 (evict-to-objective: oldest P1 demotes to objective text).

## Top risks

1. **Skate feel regression** — coalescing `award()` toasts changes the
   per-trick feedback players/qA probes read (`Grind!`, manuals). Mitigation:
   coalesce only the points suffix while a combo is live; keep label toasts.
2. **Timer-regime merge** — `#toast` is tick-driven, banner/`sh-toast` are
   `setTimeout`. Unifying on tick dwell must not break pause (dwell frozen =
   messages survive pause, intended) or the `hidden`-tab case (rAF stops →
   dwell freezes — acceptable, arguably correct).
3. **Modal-hold surprises** — holding P2/P3 under pause means a burst waits
   visibly after resume; risk of "stale hint" confusion, capped by the 8 s
   P3 expiry and by clearing P3 on overlay open.
4. **Probe/test coupling** — existing QA reads `#toast` text (photo-spot,
   bail, manual probes). Keeping `#toast` as the skate slot element and
   `raidBanner` queryable (`__rsw.raidBanner :5246`) preserves those probes;
   survival probes reading `sh-toast` likewise.
5. **Priority misclassification at the margins** — save-errors routed through
   `raidSay` (`:4790,:4799`) must reclassify to P0 or a raid banner will
   outrank the very error it carries.

## Slices

**S (hours) — dedupe + floors, no queue yet.** Delete `toast()` inside
`raidSay` (`:4754`) and the duplicate at `:3914`; reclassify `:4790/:4799` as
error-priority direct slot writes; scale the three raidSay durations by
length (`0.9 + len/16`, capped 12 s); give `#toast` `z-index:9`. Result: no
message renders twice, no toast buried. Proof: dusk screenshot shows banner
text exactly once.

**M (a day) — the queue.** `notify()` funnel + per-mode slot, P0-P3 table
above, tick-driven dwell, modal holding, `award()` coalescing, telegraph
short-form + objective flip (raidflow S1/S2). Migration is mechanical: 57
call sites swap `toast(`/`hud.toast(`/`raidSay(` for `notify(` with a class
literal; the conditional site (`:5230`) maps `level` → P0/P3. Probe:
`window.__rsw.queue()` snapshot for tests.

**L (multi-day) — persistence & richness.** P0/P1 survive reload via the
survival store (dawn report already does, `:4909`); queued-message log in
pause panel ("last 3 messages"); per-class skins/sounds (audio lane's
captions overlap); objective demotion path for >160-char raid lists.

## Proof bar — the dusk-collision scenario

Seed a raid night (Day 4) with 3 damaged perimeter pieces and an open gate;
at p≈0.75 fire, within one second: dusk telegraph (long list), a Hollow hit
(P0), a scavenge hint (P3), and a forced save-failure (P0), then open pause
mid-display. Capture at the collision frame, +2 s, under pause, and after
resume, 390×844. **Pass:** (1) exactly **one** transient text visible in
every frame — never banner+toast, never both toast renderers; (2) order is
P0 save-error → P0 hit (or coalesced) → P1 raid list → P3 hint last or
dropped stale, with the full raid list readable ≥ its scaled dwell and the
objective showing the outcome line, not "Repair now", after resolution;
(3) under pause, no P2/P3 visible or expired — the held message appears on
resume; (4) no string appears in two slots simultaneously (DOM query:
visible transient texts == 1). **Fail today on all four:** duplicate
banner+toast (raidSay severed only by S), four surfaces at once
(raidflow:98-101), 4.5 s fixed dwell for a 200-char list, toast buried/expired
under the pause overlay while the banner (z30) paints over it.

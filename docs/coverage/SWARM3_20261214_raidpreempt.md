# SWARM3 2026-12-14 — Quota banner vs raid telegraph preemption design

> Cloud/light lane: static audit + design only — **no browser run, no
> code edits**. Sources via junction `rogersville-world`, game HEAD
> `52dbde2` (probe commit "guard census probe (inert)…", verified this
> pass: `git rev-parse --short HEAD` → `52dbde2`; quotbanner lane was
> written at `726782d`, line drift re-checked below). Inputs:
> `SWARM3_20261214_quotbanner.md` §§2,4 + Risk 1 (the flagged boss
> call: card knowingly buries the raid banner), `SWARM3_20261214_toastq.md`
> priority table (P0 error > P1 raid), `SWARM3_20261214_raidflow.md`
> telegraph audit. This doc owns **only** the interaction between the
> (not-yet-shipped) P0 quota card and the P1 raid telegraphs.

## Verdict: GO for Option B — card yields to pill; boss must overturn quotbanner Risk 1

The quotbanner spec (§2 "Card vs raid banner" row) accepts losing the
telegraph: on card open, `hideRaidBanner()` and suppress `raidSay`
visuals while open, never queue. That was correct under a *stacking*
frame (two opaque centred banners at 390px are unreadable). It is the
wrong frame under an *asymmetry* frame:

- **P0 is persistent and demotable losslessly.** Collapsing card → pill
  loses nothing: latch, entry guards, save-line and pill reminder all
  survive dismissal (quotbanner §4). The card can be re-expanded on
  demand (pill tap) or on the next deliberate composite attempt.
- **P1 is transient and non-recoverable.** A telegraph suppressed at
  its crossing is gone for the day: the warned flags are set *before*
  `raidSay` (`game.js:4958,4966`), so it never refires, and its only
  fallback — the objective hold — is a 2-line-clamped, SR-invisible
  line in the `aria-hidden` survival root (`survival_hud.js:94,254`).

Toastq's P0 > P1 ordering governs *semantic* priority (what may
replace/queue behind what in the transient slot). It does not follow
that a persistent P0 surface must keep *visibility* over a one-shot
P1: visibility can yield temporarily while semantic priority is fully
retained — no save-lie is un-gated, no guard lifts, the pill still
says "not saving". **Recommendation: on a P1 telegraph/resolution, an
open quota card collapses to its pill, gains a raid badge, and the
raid banner shows at its normal anchor/dwell; the card does not
auto-reopen when the banner expires.** This supersedes quotbanner §2's
"Card vs raid banner" row and Risk 1, and flips QB-T6's expectation
(banner `display:none` while open becomes "card closed, banner shown,
pill badged"). Boss call required: quotbanner Risk 1 says "P0 outranks
raid warning" — Option B keeps P0's *consequences* outranking, only
its *pixels* yielding. If the boss rejects that distinction, Option A
(status quo) ships as spec'd and this doc closes as "accepted loss,
no change".

## Glossary (6)

- **Yield (collapse)** — the open P0 card dismisses itself into its
  pill for the duration of a raid banner. Latch/guards/save-line are
  untouched; yield is a visibility state, never a resolution.
- **Raid badge** — the `⚠ RAID` chip appended inside the pill button
  while a telegraph/resolution has yielded the card this day. It is
  the durable receipt after the 4.5 s banner expires (incl. under
  pause, where the banner timer burns unseen).
- **P1 kind** — telegraph (`raid-golden-D{n}`) or resolution
  (`raid-resolution-D{n}`) raid lines. The two `Damage not saved`
  raidSay calls are **not** P1 kinds (see surface audit) and never
  trigger a yield.
- **Busy guard** — collapse is deferred while an Export/Retry is in
  flight or Discard is armed; the badge is set immediately and the
  collapse lands when the action settles (yield ≠ disarm-by-surprise).
- **Coalesce key** — per-event dedupe key (toastq P1 row): both
  crossings landing in one tick render only the latest text; the card
  collapses once, the badge shows the latest kind.
- **Pending raid** — badge state carried from yield until dawn wrap,
  resolution, death, or run (re)start clears it — mirroring the five
  existing `hideRaidBanner()` sites.

## Surface audit (HEAD `52dbde2`, grep/read-verified)

| Surface | Where | Preemption-relevant behaviour |
|---|---|---|
| Raid banner element | `game.js:4777-4784` | `position:fixed`, centred, `top:calc(210px + safe-top)`, `width:min(92vw,560px)`, inline `cssText` with `z-index:30`, `pointer-events:none`, `display:none` default; appended once to `body` at module scope. |
| `raidSay(text, seconds)` | `game.js:4786-4793` | Sets text + `display:block`, **`setTimeout` wall-clock hide (`:4791`)**, then `toast(text, secs)` (`:4792`) — every raid line renders twice today (banner + `#toast`). No guard, no queue, no aria, no kind parameter. Timer burns under pause/photo (wall clock, unlike tick-driven `#toast` `game.js:5613-5616`). |
| `hideRaidBanner()` | `game.js:4794-4797`; callers `:5958` (start), `:6007` (stop survival), `:6126` (finish), `:6167` (death, skipped if resolved), `:6497` (dawn wrap) | The five sites any badge/pending state must also clear at — one missed site = stale badge next day. |
| Golden telegraph | `game.js:4957-4964` at `p≥0.5` | Flag set first (`:4958`), then `raidSay(text, 4.5)` (`:4961`), then objective hold + `setObjective` (`:4962-4963`). Text: `Tonight: S raiders, strength 30·S. Repair or run.` |
| Dusk telegraph | `game.js:4965-4981` at `p≥0.75` | Same order (`:4966` flag, `:4978` raidSay 4.5 s, `:4979-4980` objective). Damaged-perimeter list, or gate open/closed line. List can exceed 160 chars (toastq dwell note); objective clamps to 2 lines (`survival_hud.js:94`). |
| Resolution line | `game.js:4949-4950` | `raidSay('Night raid! …', 6)` in survival; report already persisted (`:4946-4947`) so the *outcome* survives reload — only immediate damage feedback is transient. |
| Save-error via raid channel | `game.js:4828,4837` (`Damage not saved — reverted`, 2.5 s) | **Misrouted P0**: save failures (`noteSaveOutcome(false)` follows at `:4830,4839`) ride the raid banner today (toastq Risk 5). Under a yield rule these must be excluded by kind, or a quota failure collapses/opens its own banner in a flicker loop. |
| Telegraph caller + build branch | `game.js:6513-6522` | `raidTelegraphTick(day01)` runs only in the **else** (non-build) branch (`:6518`); the day clock itself always runs (`:6483`, batch2a). In build, `day01≥0.8` exits build (`:6515`) and resolution fires next frame (`:6519-6521`) — telegraphs crossed in build fire late, compressed, or never (see edge cases). |
| Dawn wrap | `game.js:6485-6511` | Clears `raidAutoResolved`, golden/dusk flags, `raidObjectiveHold`, hides banner (`:6493-6497`); then dawn intro + `hud.toast` (`:6503-6511`). Any pending-raid/badge state must clear here too, latch or no latch. |
| Day lengths / windows | `game.js:98-106` | D2–D4 = 210 s: golden at 105 s, dusk at 157.5 s, nightfall `SWARM_NIGHT_AT=0.8` (`:106`) at 168 s → **dusk→resolution window is 10.5 s**; D5+ (120 s) → 6 s. Yield must be instantaneous — any "show card briefly then yield" eats the decision window. |
| Objective hold (fallback) | `game.js:5607`; `survival_hud.js:86-94,254` | Re-asserted every HUD tick; visually above the survival quota card (objective ends ~134px, card top 148px, quotbanner §2) so it *is* a real fallback — but 2-line clamped and inside the `aria-hidden` root, so SR players get nothing and long perimeter lists truncate. Fallback, not a substitute. |
| Quota card/pill spec (unshipped) | quotbanner §2 (`:82-99,107-117`), §4 (`:247-260`) | One `body`-level wrapper `z-index:31`, `pointer-events:none`, appended beside raid-banner creation; card `top:148px` survival / `64px` skate; pill survival `bottom:158px` right, skate `bottom:92px` right, 44px tall, label `✗ Not saving`. Card rect (≈148–478px at 390×844) fully covers the raid banner rect (top 210px) — co-visibility without collapse is geometrically impossible (§ Options C/E). |
| Toast queue spec (unshipped) | toastq `:83-88,97-103` | P0 replaces all, P1 replaces P2/P3 + queues behind P0, per-event keys, tick-driven dwell, modal holding. Yield is an *exception below* this table: P1 does not outrank P0 in the queue; the persistent surface voluntarily vacates its rect. The `:4828/:4837` sites must reclassify to P0 (toastq S) — the kind split in this design is the same edit, sequenced first. |
| Probes | `game.js:5294` (`__rsw.raidBanner`) | Existing probe returns the banner element — proof harness reuses it; quota spec already adds `__rsw.p0Banner()` (quotbanner QB1). No new probe surface needed beyond a `pendingRaid` field on the latter. |

## Options table

| # | Option | How it reads at 390×844 | Loss / cost | Verdict |
|---|---|---|---|---|
| A | **Status quo (quotbanner §2)** — card stays open, `raidSay` visuals suppressed, no queue | Card readable; banner hidden behind/under z31 card (z30 < z31, DOM order irrelevant once tiers differ) | Telegraph missed entirely as a banner; only clamped, SR-invisible objective remains. Zero code beyond the already-specced guard | Reject if boss accepts the asymmetry argument; otherwise ship as-is |
| B | **Yield to pill + raid badge (recommended)** — P1 kind collapses card→pill, badge set, banner shows normally; no auto-reopen on banner expiry | Card gone → banner at top:210px fully clear; pill persists bottom-right as the P0 reminder; objective above remains readable | Tap target can vanish under a (rare) in-flight tap — mitigated by busy guard; pill widens ~52px (proof asserts clearance); SR still misses the raid line (pre-existing, all channels) | **Recommended** — S-size on top of QB1/QB5, no new tier, no queue |
| C | **Raise raid banner above card (z32)** while card open | Two opaque centred banners overlap in the 210–478px band; long dusk list over card body/buttons | Unreadable stack; buttons under banner rect are pointer-dead visually (banner is `pointer-events:none`, so taps pass — worse: invisible affordance) | Reject |
| D | **Queue raid behind P0** (toastq queue, flush on collapse/resolve) | Card stays; banner appears whenever the latch resolves or user dismisses | Latency unbounded: an unresolved latch holds the telegraph past its 10.5 s decision window and possibly past resolution/dawn → stale or dropped-by-expiry logic, tick-dwell rewrite | Reject for telegraphs (resolution already persists via dawn report, so D buys nothing there either) |
| E | **Split geometry** — shrink/move card up, banner below card bottom (~480px) | Banner lands on prompt (`bottom:218px`) / pad zone; card at top:148 with 330px height has nowhere to give | New collision set at phone size; card copy/buttons are the P0's job and must not shrink | Reject |

### Option B normative rules

1. **Kind split at the `raidSay` boundary.** Add a kind discriminator
   (telegraph / resolution / error) at the five call sites
   (`:4828,:4837` error; `:4950` resolution; `:4961,:4978`
   telegraph). Only telegraph/resolution kinds may yield. Error kinds
   route to the quota path (`showP0Banner`/`noteSaveOutcome`) and
   never collapse the card they exist to open.
2. **Yield condition.** Card open **and** (survival mode — telegraphs
   only fire there, `game.js:4956`) **and** not busy. Busy = Export or
   Retry in flight, or Discard armed (quotbanner §§4–5 states). While
   busy: set badge/pending immediately, collapse the moment the action
   settles if still pre-resolution and pre-dawn; if dawn/resolution
   lands first, pending clears per rule 5 and the objective/report
   already carry the line.
3. **No auto-reopen.** Banner expiry (`game.js:4791` timer) leaves the
   pill badged in place. Re-expansion triggers are exactly quotbanner
   §4's existing three (pill tap, deliberate composite while collapsed,
   variant escalation) — raid expiry is not a fourth. A user who taps
   the pill mid-banner re-opens the card over the banner (user intent
   wins; opening calls `hideRaidBanner()` per quotbanner §2, banner
   timer dies, badge persists until rule 5 clears it).
4. **z-order unchanged: raid z30 < quota wrapper z31.** Under B the two
   are never co-visible expanded, so stacking order is moot — which is
   precisely why z30/z31 must **not** be "fixed" by swapping. Wrapper
   DOM order: quota wrapper appended after `raidBannerEl`
   (`game.js:4784`) beside its creation (quotbanner §2), so even if the
   overlays token slice later ties both at `--z-alert:30`, DOM order
   keeps P0 on top by accident-that-is-documented. Proof asserts
   computed z values are *distinct* (31 ≠ 30) and greps for exactly
   one new z literal outside the token slice (quotbanner QB-T1 gate).
   If overlays lands first with `--z-alert:30` for raid, quota takes
   `--z-alert-p0:31` in the same slice — never shared.
5. **Badge lifecycle.** Set on yield (or on busy-deferred yield).
   Text flips `⚠ RAID` (telegraph pending) → cleared at successful
   `resolveRaidNight` (resolution banner speaks for itself, report
   persisted) — or, if resolution itself yields the card (card
   re-opened between dusk and 0.8), badge shows `⚠ RAID HIT` until
   dawn. Cleared unconditionally at the five `hideRaidBanner()` sites
   (`:5958,6007,6126,6167,6497`) and on P0 resolution (Retry/Discard
   success hides pill entirely). Badge is session state only, never
   persisted (same rule as the latch, quotbanner Glossary).
6. **Copy (exact, asserted).** Pill idle unchanged: visual
   `✗ Not saving`, `aria-label="Not saving — tap for save options"`.
   Badged: visual `✗ Not saving ⚠ RAID` (`⚠ RAID` as an inner
   `<span>`, 11px, same 44px button height),
   `aria-label="Not saving — raid warning. Tap for save options."`
   Raid banner copy is **unchanged** (golden/dusk/resolution strings
   at `:4960,4972-4976,4949` verbatim). No new status-line text: the
   yield is visible (banner + badge), and a polite-region announce is
   deferred to the toastq queue slice (toastq Risk 3 overlap).

## Dawn/dusk crossing edge cases (normative)

| # | Case | What happens today | Required behaviour under B |
|---|---|---|---|
| E1 | Single crossing, card open (golden 0.5 or dusk 0.75) | Banner suppressed under card (Option A) or buried (no guard) | Yield once; banner full dwell; badge persists post-expiry until dawn/resolution |
| E2 | Both crossings in one tick — lag spike, probe jump `0.4→0.76`, or build-exit at 0.76 (`:6514-6518` else-branch fires both) | Golden `raidSay` overwritten same-frame by dusk (`:4961` then `:4978` — textContent + timer reset); golden never readable | Coalesce by key: latest (dusk) renders, card collapses once, badge = dusk. No flicker (assert via MutationObserver in proof) |
| E3 | Crossings expire inside build mode; build exits at `p≥0.8` (`:6515`) | Tick never ran in build; next frame telegraph + resolution (`:6518-6521`) land together, resolution overwrites instantly | Yield (if card open) once for the resolution line; badge goes straight to cleared/`RAID HIT` per rule 5 — never show a stale "tonight" badge after resolution. Accept: telegraphs were already effectively skipped by the build freeze; B must not resurrect them late |
| E4 | Dusk fires while card open **and busy** (Export tap in flight) | — | Badge set now; collapse on settle if `p<0.8` and same day; if 0.8/dawn intervenes, pending clears (rule 5) — objective hold + persisted report carry the line |
| E5 | Dawn wrap (`:6485-6497`) with card open, pill, or badged pill | Banner hidden, holds cleared; dawn intro/toast shows (`:6505,6511`) | Badge/pending cleared in the same block. Latch itself is day-independent: open card stays open over dawn intro (quotbanner §2 overlays rule), plain pill stays plain. Stale-badge-across-dawn is a proof failure |
| E6 | Death at `p≥0.75` (`:6162-6167`) | Raid resolved first if due; banner hidden unless resolved | Same clear rule at `:6167`; over-screen (z8) sits under quota z31 — card-over-death-panel is the existing quotbanner overlays decision, unchanged |
| E7 | Pause during banner dwell | `setTimeout` banner (`:4791`) burns under pause panel (z30 over z8 — overlays §4 known bug); `#toast` tick timer freezes | Badge survives pause as the only receipt; **no banner resurrection on resume** (stale "repair now" after resume is worse than badge-only). `clearTransientOverlays()` (`:6018`) still must not touch quota/badge |
| E8 | Photo mode during yield/banner | Quota wrapper `display:none !important` (quotbanner §2); raid banner not in photo hide list today | Yield state machine still runs (classes), CSS hides pill+badge; banner behaviour unchanged (pre-existing); photo exit restores badged pill exactly. Proof cell required |
| E9 | Save-error `raidSay` (`:4828/:4837`) while card open | Renders twice (banner+toast), then `noteSaveOutcome(false)` | Kind=error: **never yields**. Its correct surface is the P0 card itself (open/escalate per quotbanner §4). Yielding here would collapse the very card the failure just opened |
| E10 | Non-raid night / non-survival | Tick self-guards (`:4956`), `raidSay` resolution is survival-gated for dwell (`:4950`) | Badge machinery unreachable; generic `toast()` never sets it. No skate-mode badge path exists |

## Top risks

1. **Tap-target vanishing (MED).** Yield removes the card from under a
   finger mid-tap (Export/Retry/Discard). Busy guard (rule 2) covers
   in-flight actions but not a pointer already down. Mitigation is
   the guard + proof cell; residual risk accepted — the alternative
   (Option A) loses the telegraph *every* time, this loses a tap
   *rarely*, and the tap's action simply does not fire (no partial
   apply: guards re-check on the next tap).
2. **Badged pill width at 390px (MED).** `✗ Not saving ⚠ RAID` ≈
   180–195px right-anchored at `bottom:158px` (survival) starts at
   x≈183–198 — needs column ends x≈184 (`survival_hud.js:167`), palette
   x≤226 at `bottom:104px` (different row). Proof must assert pill
   bbox overlaps neither `.sh-needs` nor `#build-palette` nor
   `#use-btn`; if it clips, shrink badge font to 10px before touching
   the label (label is asserted copy, badge is not).
3. **Pill tap semantics (MED).** The whole badged pill is one button
   that expands the *quota* card (quotbanner §4); there is no tap
   target for "show me the raid line again". Raid detail after expiry
   lives only in the objective hold. Accepted for this slice: a
   second raid-detail surface is toastq-queue territory, and
   expanding quota *over* a re-shown banner recreates Option C.
4. **SR still misses the telegraph (MED, pre-existing).** Banner has
   no live region; objective is in the `aria-hidden` root. B fixes
   sighted players; SR parity waits for the toastq funnel (assertive
   P1 region). Do not claim otherwise in release notes.
5. **Stale badge via a missed clear site (MED).** Five
   `hideRaidBanner()` sites + spawn/dawn resets (`:5973-5975`) — the
   badge clear must be wired beside *each*, or a Day-N badge survives
   to Day N+1. Proof enumerates all five (proof bar step 5 + greps).
6. **z-tie via token slice (LOW).** If overlays M lands `--z-alert:30`
   for both banners, DOM order (quota appended later) decides —
   correct today by accident. Rule 4 + QB-T1 grep gate prevent it.
7. **Discard-armed disarm confusion (LOW).** Busy guard defers yield
   while armed; when the deferred collapse lands it disarms Discard
   (quotbanner §5: arm disarms on dismiss). Fail-safe direction
   (never discards by accident), but the status line vanishes with
   the card — pill badge + plain pill on return are the tell. Note
   in QB-T5-style proof if armed-deferral is exercised.

## Slice order

| Step | Content | Why here |
|---|---|---|
| R1 (=QB5 amendment) | `raidSay` kind discriminator at 5 call sites; yield-on-P1 (collapse if open && !busy, else pend); badge set/clear wiring at the 5 hide sites + dawn block; `__rsw.p0Banner()` gains `pendingRaid` | Kind split is also toastq-S prerequisite (error reclassification `:4828/:4837`); land together or neither — a yield without the split collapses on its own save-errors (E9) |
| R2 | Badge span + copy/aria per rule 6; 390px pill-bbox clearance proof | Visual only; depends on R1 state |
| R3 (proof hardening) | E2/E3/E5/E7/E8 cells below; QB-T6 flipped expectation written into quotbanner lane | Edge cases are the risk, not the happy path |

Explicit non-goals: toastq queue/dwell scaling (length-scaled dwell
would *extend* some telegraphs — owned by toastq S/M, composes after
R1 since the funnel replaces `raidSay` wholesale); SR live-region for
raid lines; raid-detail re-show surface; any change to telegraph copy,
thresholds (0.5/0.75/0.8), or day lengths.

## Proof bar — the dusk-collision scenario

Harness: one browser context, 390×844, `Storage.prototype.setItem`
stubbed in-page only (quota lane shape), driven via `__rsw` probes
(`raidBanner`, `p0Banner({reason, open, latched, pendingRaid})`)
+ DOM/computed-style/`getBoundingClientRect()` asserts + screenshot
(DOM-inclusive page shot; canvas capture cannot see this bug class).
Seed: survival, Day 4 (raid night, 210 s day, `game.js:98-106`), 3
damaged perimeter pieces, cycle parked at `p=0.74`.

| # | Step / assert | Proves |
|---|---|---|
| RP-T1 | Latch quota → card open survival. Assert card bbox top=148±2, banner `display:none`, pill hidden. Screenshot = coexistence baseline (clock/haul/objective above card, quotbanner QB-T6 geometry) | Precondition |
| RP-T2 | **Collision:** within 1 s fire quota-latch refresh (same variant) **and** advance to `p=0.75` (dusk tick). Assert: card `display:none`/class-collapsed, pill visible with `⚠ RAID` span, `aria-label` badged, `pendingRaid=true`; banner `display:block`, text **equals** dusk string for the seeded perimeter; pill bbox right-anchored, overlaps neither `.sh-needs`, `#build-palette`, nor `#use-btn`; objective = dusk text. Screenshot at collision frame | E1 + rules 1–3,6 · **fails today-by-spec** (Option A: banner suppressed) |
| RP-T3 | Let banner expire (4.5 s). Assert pill+badge persist, card stays closed, `latched=true`, save-line still `✗ Not saved…`; deliberate repair tap → refused pre-mutation, card re-expands, no `Repaired` toast. Dismiss × → plain badged pill (badge survives dismiss: it records the day's raid, not the card state) | No auto-reopen; guards intact; badge lifecycle |
| RP-T4 | Advance to `p=0.8` → resolution. Assert banner = `Night raid! …` outcome line, report persisted (`lastReport` in store), badge cleared (or `RAID HIT` per rule 5 variant — assert exactly one of the two specced states, never `⚠ RAID` "tonight" after resolution) | E3-adjacent, rule 5 |
| RP-T5 | Wrap dawn (`cycle ≥ len`, `:6485`). Assert `pendingRaid=false`, badge span gone, pill label back to plain `✗ Not saving`, latch still true, golden/dusk flags reset (probe), dawn intro visible | E5 — stale-badge regression gate |
| RP-T6 | **Same-tick double crossing:** fresh seed, card open, probe-jump `p 0.4→0.76` in one frame. Assert exactly one banner text rendered (dusk), card collapsed exactly once (MutationObserver: no open→close→open flicker), badge single | E2 coalesce |
| RP-T7 | **Error-kind exclusion:** with card open, force `Damage not saved` path (`:4828`). Assert card does **not** collapse, no badge set, error surfaces via P0 path only | E9 / rule 1 |
| RP-T8 | Photo enter/exit while badged (E8) + pause during a fresh banner then resume (E7): photo shows neither pill nor card, exit restores badged pill byte-identical label; pause burns banner timer, resume shows badged pill, banner **not** resurrected, zero console errors | E7/E8 |

Acceptance greps at patch time: yield call gated on kind ∈
{telegraph, resolution} only; badge-clear references at all five
`game.js:5958,6007,6126,6167,6497`-equivalent sites + dawn block;
`clearTransientOverlays` body unchanged (no quota/badge reference);
exactly one new z literal beyond raid `30` (quota `31`, rule 4);
telegraph copy strings byte-identical to `:4960,4972-4976`;
quotbanner QB-T6 flipped in that doc (banner-shown expectation).

Skipped by construction (cloud/light): no browser run this pass —
every geometry claim is CSS-spec arithmetic from the rects cited
(quotbanner §2, `survival_hud.js:86-94,160-171`), not measured; the
badged-pill width (Risk 2) and tap-vanish frequency (Risk 1) are
unverified until RP-T2/RP-T8 run on device. Option B must not ship
on this doc alone without RP-T1–T8.

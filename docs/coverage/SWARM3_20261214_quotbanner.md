# SWARM3 2026-12-14 — P0 quota/corrupt banner: exact copy + placement spec

> Cloud/light lane: static audit + diff-ready spec only — **no browser
> run, no code edits, snippets NOT applied**. Sources via junction
> `rogersville-world`, game HEAD `726782d` (verified this pass:
> `git rev-parse --short HEAD` → `726782d`). This lane narrows three
> prior lanes to the one surface they left undesigned:
> `SWARM3_20261214_quota.md` §5 (quota copy + Export/Retry),
> `SWARM3_20261214_quotlatch.md` §6 (corrupt copy, centred `z:31`
> sketch — **superseded on placement by §3 below**, copy kept with one
> wording fix), and `SWARM3_20261214_overlays.md` (the z-scale this
> banner must slot into). Latch mechanics, saver guards and eviction
> stay owned by quotlatch §§1–5,7; this doc owns **element, copy,
> placement, aria, dismissal, and coexistence** only.

## Verdict: GO — one new body-level element, two states, no new tier invented

At HEAD there is **no P0 banner**: no `showP0Banner`, no
`#quota-banner`, no `role="alert"` anywhere in shipped `web/` (grep:
0 hits; the only `role="alert"` is the QA page `web/base_test.html:44`).
Every storage failure today surfaces only as a transient toast and/or
the palette-only save line (`game.js:4253`). The spec below adds
exactly one element — a `z:31` direct `body` child with an expanded
card state and a collapsed pill state — carrying quotlatch/quota copy
verbatim, gated success toasts, and a dismissal that can never
masquerade as resolution. It deliberately does **not** wait for the
overlays lane's token scale: `31` is the next integer above the
existing top literal (`30`, raid banner), documented as the future
`--z-alert` value so the token slice renames one number, not a design.

## Glossary (6)

- **P0 banner** — the persistent save-failure surface (`#quota-banner`):
  expanded card or collapsed pill, shown while a `quotaLatched` /
  `corruptUnquarantined` latch (quotlatch glossary) is active. Session
  only; never persisted (persisting dismissal would need the very
  write that is failing).
- **Variant C / Q** — corrupt-primary copy (Export/Retry/**Discard**)
  vs quota copy (Export/Retry only). Priority C > Q > unavailable;
  escalation re-announces, same-variant repeats do not.
- **Collapsed pill** — the 44px `✗ Not saving` button the expanded
  card dismisses *into*. It is the dismissal-persistence mechanism:
  the reminder survives dismissal without the card's footprint.
- **Commit-gated toast** — a success toast/sound that fires only after
  its saver returned `true`. The four HEAD liars are audited in §2.
- **Discard arm** — Discard's first tap never discards; it arms
  (button text + status line change) and only a second tap discards.
  Export-tapped does not skip the arm.
- **Preemption** — while the card is expanded it knowingly buries the
  raid banner, survival toast and `#toast` slot (§3 table). Those are
  transient by design; the network of `@media`/state shifts needed to
  stack all four at 390px would be worse than the loss.

## 1. Banner-surface audit (HEAD `726782d`, grep/read-verified)

| Surface | Where | Tier / behaviour relevant to this banner |
|---|---|---|
| `#toast` (skate/survival shared) | `index.html:35-38`; `game.js:5399-5403` | No z-index, `pointer-events:none`, opacity-only; **no aria-live**. Survival retarget `top:172px` (`index.html:114`, rationale `:105-109`). Buried under every `.overlay` (overlays lane §3.2) — precedent that buried ≠ broken for transient text, which §3 relies on for the expanded card. |
| `.overlay` ×4 (`#title/#pause/#over/#credits`) | `index.html:73-78`, DOM `:149/166/206/220` | `z:8`, inset-0, centred `.panel` (`:80-85`, `max-height:calc(100dvh-32px)`, `overflow:auto` — the scroll pattern §3 copies). Title is `.open` at boot: a boot-time corrupt latch faces an already-open modal. |
| `#raid-banner` | `game.js:4757-4777` | `z:30`, `top:210px`, `width:min(92vw,560px)`, `pointer-events:none`, auto-hides on a timer; `raidSay` also fires `toast()` (`:4772`). The only existing "banner" — P0 clones its geometry, not its pointer/timer behaviour. |
| Survival root `#rsw-survival-hud` | `web/survival_hud.js:34-36,320-321` | `z:7` stacking context, `pointer-events:none`, `aria-hidden="true"` (`:254`). **Trap:** anything appended inside caps at z7, is click-dead, and is SR-invisible. P0 must be a `body` sibling, never a child. Children: clock `:49-53`, haul `:71-76`, objective `:86-94` (mobile `top:92px` `:166`), needs `:95-99` (mobile `:167`), prompt `:119-124`, `sh-toast` `top:30%` `:126-132`, intro `:133-138`, error `:154-159`; phone shrinkage `:160-171`. |
| `#save-shot-btn` / corner buttons / `#use-btn` | `game.js:4232-4233`; `game.js:4215-4222`; `index.html:115-119` | z9 (photo-only, unreachable over modals); z7 44px; z7 survival-only `bottom:104px`. The z8/z9 pair the brief names: P0 at z31 sits above both, and above z8 modals, by decision (§3), not by append order. |
| `#build-palette` + save line | `game.js:5027-5031,5036-5039`; text at `game.js:4253` | z7, `bottom:104px`, `width:216px`, `max-height:48vh`. Save line (`✗ Not saved — storage unavailable`) is **visible only inside the palette** — the gap Q1 ("save-line visible outside build mode") already flagged; the pill closes it (§4). |
| `pauseBuildHint` | `game.js:5149-5153` | The game's **only** live region (`aria-live="polite"`). Precedent for the status line pattern in §4; P0's alert text needs the stronger assertive treatment. |
| Photo-mode hide list | `game.js:4202-4213` | 17 selectors incl. all overlays + `#toast`; **not** raid banner / survival root (overlays lane §3.1). P0 needs an explicit rule either way (§3). |
| `clearTransientOverlays()` | `game.js:5998-6003` (callers `:6006,6038,6059`) | Clears photo/build/input on pause/quit/finish. P0 is **not transient**: it must never be added here, or pausing would silently bury an unresolved latch. |
| Success-toast liars | place sound `game.js:4429-4430`; refund `game.js:4458-4461`; gate `game.js:4635-4639`; repair wallet-half `game.js:4698-4704`; stamps `game.js:1321-1333` | Detail in §5. Note repair's base half is already honest (`:4688-4695`); only the wallet half lies. |
| Corrupt/quota triggers today | `game.js:4261-4274` (swallowed `.bak` `:4273`); `game.js:4257-4260`; `game.js:4248-4256` | No latch, no classification, single generic save-line reason. Banner triggers are quotlatch §§2–3 (`quarantineWalletRaw`, saver guards) — this spec only names the calls: `showP0Banner('corrupt'|'quota'|'unavailable', {expand})`. |

## 2. Placement spec (supersedes quotlatch §6 "centred")

Quotlatch §6 sketched a centred card. Rejected: at boot the title
panel is centred and open (`index.html:149`), so a centred P0 card
covers the title's buttons; in survival a centred card covers the
prompt/palette zone; and "centred" gives no anchor for the collapsed
state. **Top-anchored sheet + corner pill** instead — the card grows
down from a fixed anchor, the pill is a separate anchor, and in
survival the card starts *below* the surviving chrome.

### Structure (one element, two states)

A transparent, click-through `position:fixed;inset:0;z-index:31;
pointer-events:none` wrapper `#quota-banner` appended **once, at
module top level beside the raid banner creation** (`game.js:4757-4764`
region — creation must precede `initBase()`/`loadInventory()`
(`game.js:5242-5243`), which a lazy init-time creation would not
guarantee). Inside it, two `pointer-events:auto` children:

- `.p0-card` — the expanded sheet (heading row + alert text + status
  line + actions). Hidden by class, not `display` inline, so the
  photo rule in §3 can override and exiting photo restores it free.
- `.p0-pill` — a `<button>` (`✗ Not saving`, `aria-expanded="false"`,
  `aria-controls` → card id, `aria-label="Not saving — tap for save
  options"`), visible only in collapsed state.

A wrapper (survival-root pattern, `survival_hud.js:34-36,320`) is used
precisely because card and pill need *different* anchors; the wrapper
itself never blocks a tap outside its children's rects. Children cap
at z31 — intended, nothing may outrank P0. CSS lives in an injected
`<style>` (precedents: `photoStyle` `game.js:4202`, `buildStyle`
`:5017`, survival `STYLE_ID` `survival_hud.js:21`), **not** inline
`cssText` like the raid banner — three rules below need media queries
and `body`-class selectors that inline styles cannot express.

### Anchors and coexistence at 390×844 (phone-primary)

| State / mode | Anchor | What it covers / spares |
|---|---|---|
| Card, skate/title/build | `top:calc(64px + safe-top)`, centred, `width:min(92vw,560px)` | Below HUD (ends ~40px) and clear of `#pause-btn` (top:10 + 48px = 58, `index.html:57-59`) by 6px. Covers score/time corner — acceptable foreground preemption while saving is broken. |
| Card, survival | `top:calc(148px + safe-top)` (`body.survival-mode` override) | Clock/haul end ~90px, objective ends ~134px (mobile `:166` + two lines + padding) → **clock, haul and objective stay fully readable above the card**, 14px clear. This is the survival-coexistence requirement: the player keeps time-of-day and needs context while deciding Export/Retry/Discard. |
| Card, all | `max-height:calc(100dvh - 148px - 16px)` (survival; `-64px-16px` skate), `overflow-y:auto`, `overscroll-behavior:contain` (`.panel` precedent `index.html:80-81`) | Landscape/short viewports scroll the card instead of pushing buttons off-screen. Estimated expanded height at 390px ≈ 300–330px (copy §4 + 3 stacked 44px buttons) → bottom ≈ 480px in survival: above the prompt (`bottom:218px`, top ≈592px) and clear of `#pad`. |
| Pill, skate | `right:calc(12px + safe-right); bottom:calc(92px + safe-bottom)` | A 130px-wide pill sits above the pad cluster (bottom:16 + ~70px, `index.html:60-64`), right of `#hint` (phone hint already ends at x≈222, `:121-123`). Persistent "not saving" reminder in exactly the modes where the palette save-line is invisible. |
| Pill, survival | `right:calc(12px + safe-right); bottom:calc(158px + safe-bottom)` (`body.survival-mode`) | Stacks 8px above `#use-btn` (bottom:104 + h46 = ends 150, `:115-119`) as one right-hand column. Short label (~130px, x≈248–378) clears needs (ends x184, `survival_hud.js:167`) and palette (x≤226) entirely at 390px — the geometry that ruled out a bottom-centre pill. |
| Card vs raid banner | On card **open**: call `hideRaidBanner()` (`game.js:4774`) and suppress `raidSay`'s visuals while open (guard at `:4766`); do not queue/resurrect — raid text is transient by design (`:4771` timer), and a missed telegraph is the accepted loss vs two stacked opaque centred banners. On card **collapse**: raid banner (`top:210px`) is already clear of the survival pill (bottom-anchored) and skate pill (top-anchored card gone) — no shift rules needed. | |
| Card vs toasts | While open, per-op failure toasts are redundant (card says it) and would be buried under the opaque card anyway (survival `#toast` centre 172px and `sh-toast` at 30%≈253px both fall inside the card rect) → entry guards fire `build-error` sound only while open; while collapsed they fire the honest toast as today. `sh-toast` is trapped in the z7 root and **cannot** be raised — preemption here is forced, noted not fixed. | |
| Card vs overlays (z8) / save-shot (z9) | z31 wrapper paints over any open modal's top band. At boot (title open) the card covers the panel top; × → pill reveals Begin untouched. While paused, pause panel buttons sit mid-panel, below the card's bottom edge at 844px height. This inverts the raid-banner-over-modal bug (overlays §3.4) *deliberately and only for P0*: a save-latch outranks menu chrome, and unlike the raid banner it is dismissible to a 44px pill. | |
| Photo mode | Add `body.photo-mode #quota-banner { display:none !important; }` to the hide list (`game.js:4204-4210`). Class state persists underneath; exiting photo (`setPhotoMode(false)`) restores card-or-pill automatically with no JS. Canvas captures are unaffected either way (`saveShot` is canvas-only). | |

### DOM/z/phone rules (normative)

1. Direct `body` child; never inside `#rsw-survival-hud` (z7 trap +
   pointer-events + `aria-hidden`), never inside `.panel` (inherits
   z8 and vanishes with the overlay), never inside `#build-palette`.
2. `z-index:31` literal with comment `/* --z-alert when tokenised */`;
   `31` is chosen, not appended-into: it is the only value that is
   > raid `30` at equal DOM neighbourhood and < nothing else — there
   is no tier above it to collide with.
3. All buttons `min-height:44px` (dismiss × is 44×44), gaps ≥8px,
   body text ≥13px/1.5, heading 15–16px. Actions **stack full-width**
   at all widths (3-up rows truncate labels at 390px; the
   `width:min(92vw,560px)` card is single-column by design, so no
   media query is needed for stacking — the `@media` budget goes to
   anchors/pill placement only).
4. Discard sits last, separated by ≥12px margin + divider look +
   danger colour: it is the thumb-closest button in a stacked column
   and must not read as just-another-action (§5 arms it anyway).
5. Safe-area insets on every anchor (`calc(... + env(safe-area-inset-*))`,
   HUD precedent `index.html:14-18`). Card is `left:50%` +
   `translateX(-50%)` like the raid banner (`game.js:4759-4760`).

## 3. Copy spec (exact — asserted by QB-T1)

Headings/bodies are quotlatch §6 (C) and quota §5 (Q) **verbatim**,
with one fix: C's last sentence gains "photo stamps" to match Q and
the §5 entry guards. Do not paraphrase at patch time; the proof bar
asserts `textContent` equality.

**Variant C (corrupt, priority 1)** — buttons: Export save · Retry
save · Discard unreadable save:

> **Save data needs attention — Rogersville is NOT saving.**
> Your saved wallet could not be read, and no backup copy could be
> written (storage may be full). Your last save is untouched.
> Export it now, then free space and tap Retry — or discard the
> unreadable save to start fresh. Building, looting and photo
> stamps are paused until this is resolved.

**Variant Q (quota, priority 2)** — buttons: Export save · Retry
save. **No Discard**: the data is intact, only space is missing;
discarding a readable save to "fix" fullness destroys the thing
export exists to protect (quotlatch §7 reserves Discard for C).

> **Storage full — Rogersville is NOT saving.**
> Your last change may only exist in this tab. Export your save
> now, then free space (clear other site data / test data) and
> tap Retry. Building, looting and photo stamps are paused
> until storage works again.

**Variant U (unavailable, priority 3)** — Q's shell, two swaps, no
third copy block: heading `Saving unavailable — Rogersville is NOT
saving.` and body's second sentence replaced by `This browser
session won't keep saves (private mode or storage blocked). Export
your save now — it only exists in this tab.` Retry stays (a private
window closed/reopened is the real fix; Retry probes honestly, §5).
Rationale: quotlatch Risk 3 — labelling private mode "storage full"
sends the player to free space that is not the problem.

**Status line** (`#quota-banner-status`, `aria-live="polite"`, empty
by default — the `pauseBuildHint` pattern, `game.js:5150`):

| Moment | Exact line |
|---|---|
| Export starts | `Exporting…` |
| Export → download | `Exported ✓ — check your downloads for rogersville-save.json.` |
| Export → clipboard (phone Safari fallback) | `Exported ✓ — save JSON copied to the clipboard.` |
| Export fails | `Export didn't finish — nothing was copied. Free space, then tap Export again.` |
| Retry fails (still latched) | `Still not saving — free space, then tap Retry again.` |
| Discard armed (first tap) | `Discard is armed — tap the Discard button again to erase the unreadable save and start fresh.` |
| Dismiss × (tooltip/aria-label only, not status) | `Dismiss save warning (saving stays paused)` |
| Retry succeeds → card closes, toast fires | `Saving restored ✓ — the blocked change was not saved; do it again.` |

Neither variant promises permanence (quota Risk 7: Safari can evict
origin storage with no error) — copy says "export", never "you're
safe". No variant ever claims a blocked change was saved.

## 4. Aria, dismissal persistence, show/hide state machine

- **Live regions, split by job.** `.p0-text` carries `role="alert"`
  (assertive, `aria-atomic` default) and contains **only** heading +
  body text — buttons live outside it so SR users are not read a
  button list as part of the alert, and the status line's polite
  updates never re-trigger the alert. The element must exist in the
  DOM *before* first use (created at top level per §2): populate
  text while the card is still hidden, then unhide next frame — an
  alert that appears with its text in the same commit is the classic
  missed-announcement pattern.
- **No focus theft, no `alertdialog`.** Showing the banner never
  calls `focus()` (it fires mid-ride/mid-raid; stealing focus would
  ring Export and swallow the player's next tap target). It is not a
  modal — no trap — so `role="alertdialog"` would lie. Buttons are
  real `<button type="button">` in DOM order (Export → Retry →
  Discard arm → dismiss is last in tab order despite top-right
  placement; dismiss is first visually, reached by SR button
  navigation regardless). Dismissing via keyboard returns focus to
  the invoking control when the show came from a tap guard (§5);
  pill↔card toggling uses `aria-expanded` on the pill button.
- **Idempotence.** Same-variant repeat failures while open: no text
  rewrite, no re-announce, no flicker (the node is never
  display-toggled). Escalation (Q→C while open, or while collapsed):
  swap text + reveal Discard, re-announce via the alert region, and
  auto-expand from pill. De-escalation never happens in-session
  (latches only clear via Retry/Discard success, which closes).
- **Dismissal persistence (the point of the pill).** × collapses
  card → pill; **latches, save-line text, and entry guards are
  untouched** — "Not saved" stays true everywhere it is shown
  (palette line `game.js:4253`, pill label). Nothing about dismissal
  is written to storage (see Glossary). Re-expansion triggers,
  precisely:
  1. Pill tap (user intent) — always expands.
  2. A *deliberate* composite attempt while collapsed (place /
     remove / repair / gate / loot-Use / site-switch tap): the guard
     refuses pre-mutation (quotlatch §4), expands with
     `{expand:true}`, fires `build-error`. The player just tried to
     act; showing them why is the correct interruption, once.
  3. Variant escalation (above).
  Explicitly **not** a trigger: passive photo-stamp proximity checks
  (`game.js:1321-1333`) — those call `showP0Banner(reason,
  {expand:false})` (pill + suppressed stamp toast), else riding past
  a spot would re-open the card every few seconds.
- **Resolved.** Retry-success (probe + quarantine verified,
  quotlatch §7) or Discard-confirm: hide card *and* pill, clear
  latch, `noteSaveOutcome(true)` only after a real saver verifies,
  fire the §3 success toast. A pill must never linger after
  resolution — and the success toast is commit-gated like every
  other (§5).

```js
// NOT APPLIED — state machine sketch (game.js, beside raid banner :4757)
const p0 = { reason: null, open: false, latched: false };
function showP0Banner(reason, { expand = true } = {}) {
  const rank = { unavailable: 1, quota: 2, corrupt: 3 };
  p0.latched = true;
  if (rank[reason] < (rank[p0.reason] || 0)) reason = p0.reason;
  const escalated = reason !== p0.reason;
  if (escalated || !p0.reason) { setP0Copy(reason); p0.reason = reason; }
  if (expand || escalated || !p0.open) openP0Card(); // announce via role=alert text set while hidden
}
function dismissP0Banner() { /* card -> pill; latches + save line untouched */ }
function resolveP0Banner() { p0.reason = null; p0.latched = false; /* hide both; gated toast */ }
```

## 5. Recovery actions + success-toast gating (per quota lane)

| Action | Variant C | Variant Q/U | Contract (quotlatch §7 mechanics, banner-facing rules here) |
|---|---|---|---|
| **Export save** | ✓ primary | ✓ primary | Dumps **all** `rsw.*` raw incl. corrupt primary + `.bak` (live read at tap time, never the held `corruptRaw` copy) to `rogersville-save.json` via Blob download (precedent `game.js:5362`), clipboard fallback on phone Safari. Status line per §3 for each outcome; a failed export changes no state. Export is the *only* sanctioned copy above the `.bak` size cap. |
| **Retry save** | ✓ | ✓ | Re-runs quarantine (C) / sentinel probe (Q), quotlatch §7 incl. bounded eviction order. Fail → status line, card stays, **no flicker-off** (node never hides). Success → §4 resolved + gated toast. Retry saves nothing pending; refused ops were never applied and are **not** auto-flushed — the toast says "do it again". |
| **Discard unreadable save** | ✓ armed | ✗ hidden | First tap arms only (button text → `Tap again — unreadable save will be lost`, status line §3; arm disarms on dismiss/export/other-button). Second tap: clear corrupt latches, starter `saveInventory()` proceeds (quotlatch §7). Never single-tap, never reachable in Q/U. |
| **Dismiss × / pill** | ✓ | ✓ | §4. Dismiss is "not now", never "resolved"; pill is the persistent surface. |

**Success-toast gating** (quotlatch §4, re-verified at HEAD — each
row: capture the saver result, success toast/sound only on `true`,
failure reuses today's honest toast + `showP0Banner`):

| Op | Lie today | Gated behaviour |
|---|---|---|
| Place charge | `build-place` sound unconditional (`game.js:4429-4430`) | Sound + `noteSaveOutcome(true)` only if `saveInventory()` true; else rollback/honest path (`:4423` text) + banner. |
| Refund | `Refunded …` toast + sound on wallet fail (`:4458-4461`) | Roll back in-memory refund (haul pattern `:4392`); toast `Removal saved — refund not saved`; banner. |
| Gate | sound + `Gate open/closed` toast stand on fail (`:4635-4639`) | Revert gate map entry + collider; toast `Gate change not saved`; never toast success on fail. |
| Repair | wallet fail still `Repaired …` + sound (`:4698-4704`; base half already gated `:4688-4695`) | Wallet result gates toast/sound; on fail revert via snapshot, toast `Repair not saved — not charged` (`:4692` text) + banner. |
| Photo stamp | savers void; ★/spot toasts unconditional (`:1321-1333`) | Bool savers (Q0); snapshot rollback on either fail; toasts `:1331-1333` fire only if both writes ok; fail → `showP0Banner(..., {expand:false})`. |

Entry guards (quotlatch §4) are the primary path — saver guards are
the backstop — so under latch these success paths are unreachable;
gating exists for the quota-fills-mid-op race and single-key throws
where no latch was set when the op started.

## Top risks

1. **Preempted raid telegraph (HIGH, accepted).** While the card is
   open, `raidSay` visuals + toast are suppressed and not queued
   (§2). A raid warning during an unresolved save latch can be
   missed entirely. Mitigation is only the pill's 44px dismiss path;
   the alternative (stacking two opaque centred banners at 390px)
   is unreadable. Boss call: P0 (data honesty) outranks raid warning.
2. **Boot-over-title coverage (MED).** Corrupt-at-boot shows the card
   over the open title panel; on short/landscape viewports it can
   cover most of the panel until dismissed to the pill. Portrait
   390×844 is fine (Begin sits below card bottom after one × tap);
   landscape needs a proof cell (QB-T7).
3. **Dismiss-and-skate blindness (MED).** Free-skate has almost no
   composites, so a dismissed-to-pill latch during pure skating
   relies solely on the pill (and best-score saves stay silent-void
   today, `saveBest` `game.js:132`). The pill persisting in skate
   mode (§2) is the mitigation; do not "optimise" it away.
4. **`role="alert"` verbosity (MED).** Assertive announcement +
   `build-error` sound + possible raid audio at once can mask each
   other on first show. Split live region (§4) limits it to
   heading+body; device SR pass is QB-T8, not optional.
5. **Export on phone Safari (MED).** Blob/`a.download` behaviour
   varies; clipboard permission prompts can fail silently. Status
   lines must reflect the *actual* path taken, and QB-T8 must verify
   exported bytes on-device — a tapped button proves nothing.
6. **z31 literal vs overlays token slice (LOW).** If the overlays M
   slice lands first with `--z-alert:30` for the raid banner, P0
   must take `31` there too, or the two banners tie at 30 and DOM
   order (P0 appended later) decides — currently safe by accident,
   exactly what the token slice exists to prevent. Grep gate in QB-T1.
7. **Style-order fragility (LOW).** Banner CSS is injected at module
   top level; survival CSS injects later at `createSurvivalHud()`.
   All banner overrides therefore use `body.survival-mode`-qualified
   selectors (higher specificity, order-independent) and the photo
   rule uses `!important` — patch must not "simplify" these away.

## Slice order (banner-facing; composes with quotlatch Q-numbering)

| Step | Content | Why here |
|---|---|---|
| QB1 (=Q0+Q1 shell) | `isQuotaErr`/`noteSaveFailure`, `noteSaveOutcome(ok,reason)` save-line texts, **banner element + CSS + copy + state machine (§§2–4) with probes** (`__rsw.p0Banner()` → `{reason, open, latched}`), triggered only from classified failures | Banner must not ship showing quota copy for generic failures; classifier + surface land together or neither ships. |
| QB2 (=Q1 gating) | §5 success-toast gating (place sound, refund, gate, repair, stamp) + entry guards calling `showP0Banner` with correct `expand` per trigger kind | Stops the lying; cheapest trust win (quotlatch Risk 2). |
| QB3 (=Q2 triggers) | Latch wiring: `quarantineWalletRaw` / saver guards call `showP0Banner('corrupt')`; quota throws call `'quota'`; unavailable classification → `'unavailable'` | Surface exists before the rarest trigger (corrupt `.bak`) can fire it. |
| QB4 (=Q1/Q5 recovery) | Export (download + clipboard + status lines), Retry probe path, Discard arm/confirm | Recovery UI is phone-gated; latch escape hatch cannot wait for full import (Q5 stays future). |
| QB5 (overlays align) | Photo hide rule, `raidSay` suppression-while-open, `clearTransientOverlays` exclusion asserted, screenshot matrix QB-T6/T7 | Independent of overlays S/M slices; lands with whichever is current. Token rename of `31` rides overlays M if it lands first. |

Explicit non-goals: persisted dismissal/latch state, cross-tab
`storage` listener, focus trapping, import/restore UI, a third
banner surface for `base.js` internal errors (they route through
`noteSaveOutcome` + classification like every other saver).

## Proof bar

Harness shape inherits quota/quotlatch: one browser context, stub
`Storage.prototype.setItem` in one page's realm only, drive via
`window.__rsw` probes, assert on storage dumps + DOM + computed
style + `getBoundingClientRect()`. Additions specific to this lane
are QB-T1–T3 (copy/geometry/aria asserted, not eyeballed) and
QB-T6/T7 (390px coexistence screenshots — DOM-inclusive page shots,
`canvas.toDataURL` cannot see this bug class).

| # | Scenario | Proves |
|---|---|---|
| QB-T1 | Corrupt seed + `.bak` quota stub → card open; `#quota-banner-text.textContent` **equals Variant C exactly**, Discard present, Export/Retry present; computed `z-index:31`, parent is `body`, grandparent not `#rsw-survival-hud`; all buttons ≥44px tall at 390×844; grep: no new literal z besides `31` | §1–§4 copy + tier + trap avoidance |
| QB-T2 | Quota stub on place → Variant Q exact text, **no Discard node visible**, pill after ×: label `✗ Not saving`, `aria-expanded=false`; reopen via pill; same-variant second failure while open → text node identity unchanged, no display flicker (MutationObserver), alert region not re-populated | §3–§4 variants, idempotence |
| QB-T3 | A11y DOM assert: `.p0-text` has `role="alert"` and contains no `<button>`; status line is a separate `aria-live="polite"` node; zero `focus()` calls on show (document.activeElement unchanged); survival root `aria-hidden` does not contain banner (`closest('#rsw-survival-hud') === null`) | §4 aria split |
| QB-T4 | Dismissal persistence: × → pill; latch probe still true; save-line still `✗ Not saved…`; deliberate repair tap while collapsed → refused pre-mutation, card re-expands, no `Repaired` toast; passive stamp failure while collapsed → pill only, card stays collapsed, no stamp toast | §4 re-expansion triggers 1–3 + non-trigger |
| QB-T5 | Recovery: Export tap → status `Exported ✓…` matching actual path, downloaded/clipboard bytes contain all `rsw.*` incl. corrupt primary + `.bak`; Discard first tap discards **nothing** (storage dump identical, arm text shown), second tap clears latch + starter save lands; Retry with stub active → `Still not saving…`, card never hidden; un-stub → Retry resolves, pill gone, success toast exact §3 line | §5 actions + arm |
| QB-T6 | Survival 390×844 screenshot, card open: clock/haul/objective bounding boxes end above card top (no overlap); raid banner `display:none` while open even when `raidSay` fires; after ×, pill bbox overlaps neither `#use-btn`, `.sh-needs`, nor `.sh-prompt`; `#toast` refusal visible while collapsed | §2 coexistence table |
| QB-T7 | Boot corrupt over title (390×844 + landscape 844×390): card above title by computed z, panel buttons reachable after ×→pill in both orientations, card scrolls (`scrollHeight > clientHeight` reachable to Discard) in landscape | §2 boot/landscape |
| QB-T8 | Photo mode enter/exit with card open and with pill: banner absent in photo, exact prior state restored on exit; pause (`P`) with card open: pause panel under card top band, Resume reachable after ×; device gate phone Safari: export bytes verified, private-mode → Variant U wording (never "storage full"), zero console errors | §2 photo/pause, Risks 4–5 |

Acceptance greps at patch time: `showP0Banner` written only in
quotlatch trigger sites + §5 guards; `clearTransientOverlays` body
unchanged (no banner reference); `raidSay` guard references
`p0.open` only; exactly one new z literal (`31`); success-toast
sites (`:4430,4461,4639,4704,1331`) all commit-gated (QB-T4/T5
legs); zero `role="alertdialog"`.

Skipped by construction (cloud/light): no browser run this pass —
every geometry claim is CSS-spec arithmetic from the rects cited in
§2 (clock/haul/objective heights from `survival_hud.js:49-94,160-171`),
not measured. Safari export/clipboard behaviour and SR announcement
timing are unverified until QB-T8; the copy in §3 must not be
softened on the basis of this doc alone.

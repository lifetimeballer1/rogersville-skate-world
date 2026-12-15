# SWARM3 2026-12-14 — `notify()` funnel implementation spec

Scope: ONE funnel for every transient text in `web/game.js` + `web/survival_hud.js`
+ `index.html`, verified at HEAD `93fc92e` (boss batch1; line numbers below are
that tree, `web/game.js` clean at audit time). Inputs: toastq lane
(`SWARM3_20261214_toastq.md`), raidflow `:94-103,157-159`, copy `:50,83,90-91`,
overlays `:97-109,130-140`. **diff-ready spec only — no snippet below is applied.**
No code, browser, or asset changes in this lane.

Count basis (recounted by grep at `93fc92e`): **57 external emission sites** =
44 standalone `toast(` + 8 `survival.hud.toast(` + 5 `raidSay(` in `web/game.js`.
Plus 3 non-site internals: `toast()` def `:5371`, `raidSay()` def `:4748`
(inner `toast(text, secs)` `:4754`), comment `:4736`.

## Verdict

**Build one `notify(text, {p, key, secs})` funnel in `game.js` with a tick-driven
queue (error > raid > reward > hint), dwell scaled by rendered length, and a
single visible slot per mode painted at z9 only for P0/P1 over modals.** Today
there are two competing one-shot renderers (`#toast` tick-timer `:5371-5375`
vs `sh-toast` `setTimeout` `survival_hud.js:405-423`) plus a z30 raid banner
that re-renders its own text through `#toast` (`:4754`) — so one raid line is
visible twice, a reward can overwrite a save-error, P2/P3 toasts burn out
invisibly under z8 overlays (`index.html:77`), and the banner floats over modal
headings. The fix is S (dedupe + dwell + z-tier, hours) then M (queue,
mechanical 57-site swap, a day). No new assets, no save-format change.

Two deletions reach one-surface-per-message even before the queue: the inner
`toast()` in `raidSay` (`:4754`) and the duplicate vehicle-refusal write
(`:3914`). Everything else is a class literal at the call site.

## Glossary (6)

| Term | Meaning here |
|---|---|
| **Funnel** | The single `notify()` entry every emitter must use; owns queue, slot routing, dwell, dedupe. Direct writes to `#toast`/`sh-toast`/`#raid-banner` by emitters are bugs after M. |
| **Slot** | The one physical element allowed to show a transient text *right now*, per mode: skate `#toast`, survival `#sh-toast` (P1 gets banner skin, §Slot routing). Objective/intro are persistent state, never slots. |
| **Preemption** | A higher-priority arrival replaces the visible message; the displaced P1/P2 re-queues at front, a displaced P3 is dropped, a displaced P0 never happens (P0 arrivals queue FIFO behind a visible P0). Today every call preempts unconditionally. |
| **Coalescing** | Same-key repeats collapse into the visible slot instead of churning it: `award()` sums into the running `+N` while a combo is live; identical errors restart dwell and suffix `×N`. |
| **Dwell** | Seconds a message stays visible, derived from rendered length per class (§API), ticked only when unfrozen (§Freeze). Caller literals survive only as explicit `secs` overrides at micro-label sites. |
| **Held / buried** | *Held* = queued-not-painted because an overlay is open (P2/P3) or the game is frozen; dwell and P3 age do not advance. *Buried* (today's defect) = painted under a z8 overlay at z-auto/z7 while its timer burns. The funnel makes held the only two states; buried is impossible. |

## Current channels (what the funnel replaces)

| Channel | Element / renderer | Z | Timer | Defect |
|---|---|---|---|---|
| Skate/global toast | `#toast` (`index.html:35-38` top 26%; survival retarget 172px `:114`), `toast()` `game.js:5371-5375` | auto | `state.messageTimer`, decremented in `tickUi()` `:5565-5567` **unconditionally** (called from `frame()` `:6927` even when paused) | Buried under every `.overlay` z8; last-writer-wins; burns during pause |
| Survival HUD toast | `sh-toast` top 30% inside `#rsw-survival-hud` (`survival_hud.js:35,126-132,305-306`), `api.toast` `:405-423` | root z7 (child z cannot escape the root stacking context) | `setTimeout` via `later()` `:226-233`, restarts per call | Second renderer for the same concept; shows simultaneously with `#toast`; burns during pause/build |
| Raid banner | `#raid-banner` created `:4739-4746` (fixed, top ≥210px, `z-index:30`), `raidSay()` `:4748-4755` | z30 | own `setTimeout` `:4753` | **Calls `toast(text, secs)` internally (`:4754`) — every raid line renders twice**; floats over modal panels; nothing hides it on pause/result except explicit `hideRaidBanner()` calls |
| Objective hold | `hud.setObjective` + `raidObjectiveHold` (`:4924-4925,4941-4942,5559-5561`) | root z7, persistent | until dawn / next step | Not a slot; correct to stay so (see §API "objective is state") |

Double-render sites beyond `raidSay`: vehicle refusal fires the same string to
both renderers (`:3913-3914`). Three timer regimes for one concept: tick
(`#toast`, burns always), `setTimeout` (`sh-toast`, burns always), `setTimeout`
(banner `:4753`, burns always). None freeze on pause; `#toast`'s tick dismissal
is the only one that even notices `dt`.

## API spec (`notify()` funnel)

### Signature

```js
// game.js — defined once, near today's toast() (:5371). Canonical form:
notify(text, { p = 'hint', key = null, secs = null, once = false, micro = false })
//   p:    'error' | 'raid' | 'reward' | 'hint'   (ranks 0..3, lower wins)
//   key:  dedupe/coalesce identity; omit only for one-off objective-step hints
//   secs: explicit dwell override (micro sites only, §Dwell); null = scaled
//   once: re-fire of same key while visible/queued is a no-op (raid telegraphs)
//   micro: dwell clamp [1.1, 1.8] instead of class floor/cap (trick labels)
// returns: true if accepted (shown or queued), false if dropped/duplicate-no-op
```

Priority names used in the migration table: **P0 error, P1 raid, P2 reward,
P3 hint**. Bail (`:5419`) is error-family by effect but P1 by rank — the table
writes `error→P1-int`; it must preempt rewards/hints immediately and is allowed
over a modal, but must not outrank a save-error.

### Queue rules (normative)

| P | Preempts | Queues behind | Displaced | Dedupe / coalesce | Dwell `clamp(0.9 + len/16, lo, hi)` |
|---|---|---|---|---|---|
| P0 `error` | P1–P3 | equal P0 (FIFO) | n/a (never displaced) | Same `key` visible ≤4 s: restart dwell, `count++`, render suffix ` ×N` when N>1. Same key queued: latest text wins, position kept | lo 2.5, hi 8 |
| P1 `raid` (+ bail-int) | P2, P3 | P0 | P2 re-queues front; P3 dropped | `key` per event (`raid-golden-D4`, `raid-dusk-D4`, `raid-resolve-D4`); `once:true` re-fire is a no-op. Bail: `key:'bail'`, `secs:1.8` | lo 3, hi 12 (bail via `secs`); len >160 → short-form slot text + full text to objective (§Objective) |
| P2 `reward` | P3 | P0, P1 | P3 dropped | FIFO cap 3 queued. `key:'award'` while combo live → coalesce: sum points, latest label, dwell reset to 1.7 (§Coalescing). Other same-key repeats while visible: restart dwell, no `×N` | lo 1.1, hi 3.5 (`micro`: hi 1.8) |
| P3 `hint` | nothing | everything | dropped on any preemption | Same key while visible: restart dwell. Queued P3 expires after 8 s of *unfrozen* age | lo 1.7, hi 4 |

Global: queue cap 6 (visible + queued). Overflow drops oldest P3, then oldest
P2, then demotes oldest P1 to objective text (survival only; in skate drops
oldest P1 — unreachable today since skate has no P1 emitters except bail);
P0 is never dropped. Empty/whitespace text is a no-op returning `false`
(matches `survival_hud.js:407,413-416` tolerance).

### Dwell

`len` = rendered characters of the (possibly `×N`-suffixed) text; ~16 chars/s
glance-reading on a phone + 0.9 s orient floor. Bail/trick micro-labels keep
today's 1.1–1.8 s feel via `secs`/`micro` (sites `:5397,5419,6271,6389,6808,6831`),
so skate feel is unchanged and probes reading those labels still pass (§Probe).
Explicit `secs` is clamped `[0.3, 12]`; every other site deletes its literal.

### Slot routing (one visible transient per mode)

| Mode | Slot element | P1 skin | Hidden slot must be forced off |
|---|---|---|---|
| Skate (`!state.survival`) | `#toast` (`index.html:35-38`) | `data-p="raid"` box styling (below) — only bail reaches it | `sh-toast` cleared by `clearNotify()` on mode switch |
| Survival | `#sh-toast` (`survival_hud.js:126-132`) | same `data-p="raid"` box: `width:min(92vw,560px)`, banner bg/border, top 210px — replaces `#raid-banner` visuals | `#toast` cleared likewise |

Structural prerequisite (M, one line each): `#sh-toast` sits inside the z7
survival root, so no child `z-index` can paint it over a z8 overlay. Detach it
to `document.body` in `survival_hud.js` (remove `toastEl` from the `root.append`
at `:320`, append to body; CSS `position:fixed; top:30%`) and give both slot
elements `z-index:9`. `hud.hide()/destroy()` must also force the detached
element off. Until that lands, M must not ship modal-holding for survival P0/P1.

Skin snippet (diff-ready, not applied — both slots):

```css
/* index.html #toast + survival_hud.js .sh-toast */
#toast, #rsw-survival-hud .sh-toast { z-index: 9; }          /* overlay is z8 */
#toast[data-p="raid"], .sh-toast[data-p="raid"] {
  top: calc(210px + env(safe-area-inset-top, 0px));
  width: min(92vw, 560px); box-sizing: border-box; padding: 9px 14px;
  background: rgba(60,12,8,.92); border: 1px solid #e08a5a; border-radius: 10px;
  color: #ffe9d6;                                            /* = :4743-4745 */
}
```

`#raid-banner` element (`:4739-4746`) is retired in M: never `display:block`
again. Keep the node in the DOM (hidden) for one release so any out-of-repo
probe doing `querySelector('#raid-banner')` gets an element, not `null`;
`window.__rsw.raidBanner` re-points to the active slot (§Probe).

### Freeze semantics (pause / build / compare / photo)

Single clock: dwell and queued-age decrement inside `tickUi(dt)` only, and
only when **unfrozen**:

```js
const overlayOpen = !!document.querySelector('.overlay.open');
const frozen = buildMode || photoMode || overlayOpen ||
  (state.mode !== 'play' && !compare.active);
```

- **Pause/title/over/results** (overlay open ⇒ frozen): P2/P3 are *held*
  (not painted, §Holding); a visible P2/P3 at the moment an overlay opens is
  un-painted back to the queue front with its remaining dwell intact. P0/P1
  keep painting at z9 with dwell frozen, so the alert is still readable after
  dismissing the modal for its remaining dwell. Rationale: today's buried +
  burning toast returns from pause already expired.
- **Build mode** (`buildMode`, mode still `'play'`): same freeze. The survival
  clock/swarm already freeze in build (`:6430`); notify matching them means a
  placement error stays up for the next action to replace, and queued rewards
  cannot drain unseen behind the palette. Arrivals still enqueue/preempt while
  frozen (P0 replaces a frozen visible message). On `exitBuildMode()` dwell
  resumes from the remainder — no message is ever aged out by building.
- **Compare** (`compare.active`, mode forced `'paused'` `:2792-2799`, but no
  `.overlay.open`): **not frozen** — the `:2824` spot hint must dwell normally
  while the player reads `cmp-info`. This is why the freeze test is
  overlay-based, not mode-based.
- **Photo mode**: frozen and CSS-hidden (`:4187-4193` lists `#toast`; add
  `.sh-toast` there in M so survival photo shots are clean too).
- **Hidden tab**: rAF stops ⇒ `tickUi` stops ⇒ frozen by construction. Correct.
- `pauseGame()` already exits build/photo via `clearTransientOverlays()`
  (`:5976-5977,5970-5974`), so pause-freeze and build-freeze compose with no
  new calls. `clearNotify()` (drop current + queue, hide slot) is called from
  `startRun()` (replacing the bare `state.messageTimer = 0` `:5814`, which
  stays as a legacy mirror), `quitToTitle()`/`stopSurvivalMode()` (no
  survival text may leak into skate), and NOT from `pauseGame()`/`finishRun()`
  (held messages must survive them).

### Holding (modal rule)

While `.overlay.open`: only P0/P1 may be the visible current. P2/P3 arrivals
queue silently. Bail cannot fire under an overlay (gameplay is halted), mute
(`:5636`, P3) therefore reports on resume — accepted, see Risks. The former
exception "resolved raid banner stays over the death panel" (`:6118`) is
subsumed: a P1 resolve line paints at z9 over `overScreen` by the general
rule, frozen, replacing the z30 float-over-heading defect. `hideRaidBanner()`
callers map as: `:5910` (survival start), `:5959` (stop survival), `:6077`
(day rollover), `:6448` (dawn refill) → `clearNotify({p:'raid'})` (dismiss
visible P1 + drop queued raid keys, leave other classes); `:6118` → **delete**
(keep-by-default under the general P1-over-modal rule; if the death panel is
up the P1 line is the resolution the player must read).

### Objective is state, queue is event

Telegraphs write the objective once (persistent, `:4924-4925,4941-4942`
unchanged) and notify once with a short form; the slot never re-renders the
full objective text verbatim. At resolution the objective flips to the outcome
line (raidflow S1 — out of this spec's diff, but the funnel must not fight it):
`resolveRaidNight` notifies `raid-resolve-D{n}` with the full `lines.join(' ')`
msg (`:4911-4912`) *and* the caller sets the objective to a one-line outcome.
Texts >160 chars: slot shows first sentence/`Night raid! …` summary, full text
goes to objective/intro (dawn report already persists via
`saveSurvivalStore({lastReport})` `:4909`).

### Coalescing (`award()`, `:5390-5399`)

Keep `sound('point')` per award (audio unchanged). Funnel-side: while the
visible current has `key:'award'` and `state.comboTimer > 0`, a new award
arrival updates its text to `label + ' +' + summedTotal + (mult>1?' x'+mult:'')`
(summed since the award burst began), resets dwell to 1.7, and does not queue.
Label-only toasts (`Grind!` `:6389`, manual `:6271`) are separate keys and are
never coalesced into the points suffix. This preserves the exact text shape
probes read (`label + ' +' + total`) — only the total becomes cumulative.

### Core snippet (diff-ready, not applied)

```js
// game.js, replacing toast() (:5371-5375); tickUi (:5564-5570) gains tickNotify(dt)
const NOTIFY_RANK = { error: 0, raid: 1, reward: 2, hint: 3 };
const NOTIFY_CAP = { error: [2.5, 8], raid: [3, 12], reward: [1.1, 3.5], hint: [1.7, 4] };
let notifyCur = null, notifyQ = [], notifySeq = 0, notifyDropped = 0;
function dwellFor(text, p, o) {
  if (o.secs != null) return Math.min(12, Math.max(0.3, +o.secs || 0.3));
  const [lo, hi] = o.micro ? [1.1, 1.8] : NOTIFY_CAP[p];
  return Math.min(hi, Math.max(lo, 0.9 + text.length / 16));
}
function notify(text, o = {}) {
  const p = NOTIFY_RANK[o.p] != null ? o.p : 'hint';
  const s = text == null ? '' : String(text).trim();
  if (!s) return false;
  const item = { text: s, p, key: o.key || null, once: !!o.once, micro: !!o.micro,
                 secs: o.secs, count: 1, dwell: dwellFor(s, p, o), age: 0, seq: notifySeq++ };
  const dup = (notifyCur && notifyCur.key === item.key && item.key) ||
              notifyQ.find(q => q.key === item.key && item.key);
  if (dup) { /* same-key collapse: restart dwell; award summing handled by caller total */
    const t = notifyCur && notifyCur.key === item.key ? notifyCur : dup;
    if (item.once && t === notifyCur) return false;
    t.text = item.text; t.count++; t.dwell = dwellFor(s, p, o); renderNotify(); return true; }
  if (!notifyCur) { if (!canPaint(p)) return enqueue(item); notifyCur = item; renderNotify(); return true; }
  if (NOTIFY_RANK[p] < NOTIFY_RANK[notifyCur.p]) {           // preempt
    if (notifyCur.p !== 'hint') enqueue(notifyCur, true);    // displaced P3 dropped
    notifyCur = item; renderNotify(); return true; }
  return enqueue(item);
}
```

`enqueue` enforces cap/overflow (§Queue), `renderNotify` writes the active-mode
slot (`data-p`, `×N` suffix for P0 repeats, `state.messageTimer = dwellLeft`
mirror), `tickNotify(dt)` decrements/ages only when unfrozen, expires queued
P3 at 8 s unfrozen-age, and pops the next eligible item on expiry (skipping
P2/P3 while an overlay is open). `toast(text, secs)` survives M as a deprecated
shim `notify(text, {p:'hint', secs})` for one slice, then is deleted when grep
shows zero callers.

## `raidSay` double-render removal

Today `raidSay()` (`:4748-4755`) writes the banner *and* calls `toast(text, secs)`
— two slots, two timers, same string. Removal is slice S, before any queue:

```js
// S slice: delete line 4754 only. Banner stays the sole renderer; z30 -> z9.
function raidSay(text, seconds) { /* :4748-4753 unchanged, minus toast() call */ }
// + raidBannerEl z-index 30 -> 9 (:4745), + scaled secs at callers (:4912,4923,4940):
//   secs = clamp(0.9 + text.length / 16, 3, 12)  (delete 4.5 / 6 / 3.5 literals)
```

M slice: `raidSay(text, secs)` becomes a thin wrapper
`notify(text, {p:'raid', secs, key: <caller key>})` or is deleted outright once
its 5 callers are migrated (preferred — wrapper only if the same commit cannot
touch all 5). The two `raidSay` sites carrying errors (`:4790,4799` damage-save)
do **not** go through the wrapper: they reclassify to `{p:'error',
key:'save-damage'}` on the normal slot, or a raid banner would outrank the
error it carries (toastq risk 5).

## `hud.toast` / `sh-toast` unification (per mode)

- **Skate emitters never touch `sh-toast`; survival emitters never touch
  `#toast`.** The funnel routes by `state.survival` at render time, so call
  sites stop branching (today: `:3913-3914` writes both — becomes one
  `notify(msg, {p:'error', key:'vehicle-lock'})`; `:5862-5863` start lines
  become two `notify` calls in their existing mode branches).
- `survival_hud.js` `api.toast` (`:405-423`) becomes a shim, not a renderer:
  `createSurvivalHud({ notify })` accepts an optional sink; `api.toast(text,
  secs)` delegates to `notify(text, {p:'hint', secs})` when a sink is set and
  falls back to the legacy local render only in the standalone test harness
  (`survival_hud_test.html:190,253`, which constructs the HUD without a sink).
  The `later()`/`toastTimer` machinery (`:222-223,235-238` toast uses) is
  deleted once the sink path is the only game path; `intro()` timers stay.
- `game.js` callers of `survival.hud.toast(` (8 sites) swap to `notify(`
  directly; the HUD object is no longer in the message path at all.

## Migration table — all 57 sites

Class = proposed priority. `key` is the dedupe identity to pass. Lines are
HEAD `93fc92e`. Subclasses: SAVE (persistence failure), AFFORD, EXEC (action
threw/failed), TARGET (nothing valid selected), MODE (wrong mode/blocked),
SITE, VEH, HIT, INT (interrupt), BASE (base-module message).

### Error family — 32 sites, individually

| # | Line | Today | New call | Class |
|---|---|---|---|---|
| 1 | `:2783` | `toast('Exit build mode for photo spots', 1.7)` | `notify(…, {p:'error', key:'mode-photo-spots'})` | error/MODE |
| 2 | `:3913` | `toast(msg, 2.5)` (vehicle unlock refusal) | `notify(msg, {p:'error', key:'vehicle-lock'})` — **merged with #3** | error/VEH |
| 3 | `:3914` | `survival.hud.toast(msg, 2.5)` same string | **DELETE line** (duplicate surface) | error/VEH dup |
| 4 | `:4398` | `toast(type + ' needs ' + missingCost(…), 2)` + `sound('build-error')` | `notify(…, {p:'error', key:'afford-place'})` | error/AFFORD |
| 5 | `:4401` | `toast('Place failed: ' + e.message, 2)` | `notify(…, {p:'error', key:'place-failed'})` | error/EXEC |
| 6 | `:4406` | `toast('Placement not saved — not charged', 2.5)` | `notify(…, {p:'error', key:'save-placement'})` | error/SAVE |
| 7 | `:4435` | `toast('Removal not saved — no refund', 2.5)` | `notify(…, {p:'error', key:'save-removal'})` | error/SAVE |
| 8 | `:4627` | `toast('Select a gate first', 1.7)` | `notify(…, {p:'error', key:'gate-select'})` | error/TARGET |
| 9 | `:4633` | `toast('No gate there', 1.7)` | `notify(…, {p:'error', key:'gate-target'})` | error/TARGET |
| 10 | `:4658` | `toast('Select a piece to repair', 1.7)` | `notify(…, {p:'error', key:'repair-select'})` | error/TARGET |
| 11 | `:4661` | `toast(recLabel(…) + ' is undamaged', 1.7)` | `notify(…, {p:'error', key:'repair-undamaged'})` (keeps `build-error` sound) | error/TARGET |
| 12 | `:4663` | `toast('Repair needs ' + missingCost(cost), 2)` | `notify(…, {p:'error', key:'afford-repair'})` | error/AFFORD |
| 13 | `:4669` | `toast('Repair failed', 2)` | `notify(…, {p:'error', key:'repair-failed'})` | error/EXEC |
| 14 | `:4674` | `toast('Repair not saved — not charged', 2.5)` | `notify(…, {p:'error', key:'save-repair'})` | error/SAVE |
| 15 | `:4790` | `raidSay('Damage not saved — reverted', 2.5)` | `notify(…, {p:'error', key:'save-damage'})` — **reclassify off raidSay** | error/SAVE |
| 16 | `:4799` | `raidSay('Damage not saved — reverted', 2.5)` | `notify(…, {p:'error', key:'save-damage'})` (same key ⇒ `×N` collapse) | error/SAVE |
| 17 | `:4853` | `toast('Death penalty not saved — no deduction', 2.5)` | `notify(…, {p:'error', key:'save-death-penalty'})` | error/SAVE |
| 18 | `:4953` | `toast('Base data still loading…', 1.7)` | `notify(…, {p:'error', key:'base-loading'})` | error/MODE |
| 19 | `:4955` | `toast('No active base site', 1.7)` | `notify(…, {p:'error', key:'site-none-active'})` | error/SITE |
| 20 | `:4963` | `toast('Site layout failed to restore', 2)` | `notify(…, {p:'error', key:'site-restore-failed'})` | error/SITE |
| 21 | `:4968` | `toast('Unknown site: ' + id, 2)` | `notify(…, {p:'error', key:'site-unknown'})` | error/SITE |
| 22 | `:4970` | `toast('Walk to ' + rec.name + ' to claim it', 2)` | `notify(…, {p:'error', key:'site-walk-to-claim'})` — **changed from toastq's hint**: a blocked claim with a required action, same family as #1/#30 mode refusals | error/SITE |
| 23 | `:4974` | `toast('Site switching unavailable in base module', 2.5)` | `notify(…, {p:'error', key:'site-switch-unavailable'})` | error/SITE |
| 24 | `:4982` | `toast('Site layout failed to restore', 2)` (dup of #20) | `notify(…, {p:'error', key:'site-restore-failed'})` (same key ⇒ collapse) | error/SITE |
| 25 | `:4988` | `toast('No base sites surveyed yet', 1.7)` | `notify(…, {p:'error', key:'site-none-surveyed'})` | error/SITE |
| 26 | `:5073` | `toast(rec.label + ' needs ' + missingCost(rec.cost), 2)` | `notify(…, {p:'error', key:'afford-' + rec.type})` | error/AFFORD |
| 27 | `:5147` | `toast(state.survival ? 'Build in survival only…' : 'Building is free-skate only', 1.7)` | `notify(…, {p:'error', key:'mode-build-blocked'})` | error/MODE |
| 28 | `:5149` | `toast('Base data still loading…', 1.7)` | `notify(…, {p:'error', key:'base-loading'})` (same key as #18) | error/MODE |
| 29 | `:5230` | `toast(m.message, m.level === 'error' ? 3 : 1.7)` (base `onMessage` `:5228`) | three-way: `error→{p:'error',key:'base-'+m.reason}`, `ok→{p:'reward',key:'base-ok'}`, `info→{p:'hint',key:'base-'+m.reason}` (base.js emits `error|ok|info`, `base.js:425-640`) | error/BASE (+reward/hint branches) |
| 30 | `:5323` | `toast('Exit build mode for photo mode', 1.7)` | `notify(…, {p:'error', key:'mode-photo'})` | error/MODE |
| 31 | `:5419` | `toast('Bail!  combo lost', 1.8)` in `bail()` | `notify(…, {p:'raid', key:'bail', secs:1.8})` — error-family interrupt at P1 rank, micro dwell kept | error/INT→P1 |
| 32 | `:6831` | `survival.hud.toast('Hollow hit you.', 1.2)` | `notify(…, {p:'error', key:'hollow-hit', secs:1.2})` — `secs` keeps hit feedback tight under the P0 floor | error/HIT |

### Raid — 5 sites

| Line | Today | New call | Class |
|---|---|---|---|
| `:4912` | `raidSay(msg, state.survival ? 6 : 3.5)` (resolution, msg built `:4911`) | `notify(msg, {p:'raid', key:'raid-resolve-D'+raidDayNow(), once:true})` (scaled dwell replaces 6/3.5) | raid |
| `:4923` | `raidSay(text, 4.5)` golden telegraph | `notify(shortText, {p:'raid', key:'raid-golden-D'+d, once:true})`; full `text` still to objective `:4924-4925` | raid |
| `:4940` | `raidSay(text, 4.5)` dusk telegraph | `notify(shortText, {p:'raid', key:'raid-dusk-D'+d, once:true})`; full `text` still to objective `:4941-4942` | raid |
| `:6462` | `survival.hud.toast('Dawn — day ' + survivalDay + '.', 4)` | `notify(…, {p:'raid', key:'dawn-D'+survivalDay})` | raid |
| `:6790` | `survival.hud.toast('Night — the Hollow are coming.', 4)` | `notify(…, {p:'raid', key:'night-coming-D'+d})` | raid |

### Reward — 10 sites

| Line | Today | New call | Class |
|---|---|---|---|
| `:1331` | `toast('★ Photo Tourist — all 10 spots stamped', 3.5)` | `notify(…, {p:'reward', key:'photo-star'})` | reward |
| `:1333` | `toast('Photo spot … ✓ (n/10) — press C to compare', 3)` | `notify(…, {p:'reward', key:'photo-spot-'+s.n})` | reward |
| `:4444` | `toast('Refunded ' + rStr, 1.7)` | `notify(…, {p:'reward', key:'refund'})` | reward |
| `:4686` | `toast('Repaired ' + recLabel(…) + ' · hp ' + maxHp, 1.7)` | `notify(…, {p:'reward', key:'repaired'})` | reward |
| `:4964` | `toast('Site: ' + cur.name + ' (layout restored)', 2)` | `notify(…, {p:'reward', key:'site-restored'})` | reward |
| `:4983` | `toast('Site: ' + rec.name + (saved ? … : ' (claimed)'), 2)` | `notify(…, {p:'reward', key:'site-claimed'})` | reward |
| `:5397` | `toast(label + ' +' + total + …)` in `award()` (no secs ⇒ 1.7) | `notify(label + ' +' + total + …, {p:'reward', key:'award', micro:true})` + coalescing (§Coalescing) | reward |
| `:6271` | `toast(manual.kind === 'wheelie' ? 'Wheelie!' : 'Tail manual!', 1.1)` | `notify(…, {p:'reward', key:'manual', secs:1.1})` | reward |
| `:6389` | `toast('Grind!', 1.1)` | `notify(…, {p:'reward', key:'grind', secs:1.1})` | reward |
| `:6808` | `survival.hud.toast('Hollow down.', 1.2)` | `notify(…, {p:'reward', key:'hollow-down', secs:1.2})` | reward |

### Hint — 10 sites

| Line | Today | New call | Class |
|---|---|---|---|
| `:2824` | `toast('Photo spot … Tap II to leave.', 3.0)` in `compareSpot()` | `notify(…, {p:'hint', key:'compare-spot'})` — paints while `compare.active` despite paused mode (§Freeze) | hint |
| `:4142` | `toast('Gate: tap again to open/close', 1.7)` | `notify(…, {p:'hint', key:'gate-hint'})` | hint |
| `:4622` | `toast('Gate ' + (open ? 'open' : 'closed'), 1.7)` | `notify(…, {p:'hint', key:'gate-state'})` | hint |
| `:4993` | `toast('Only one surveyed site so far — ' + cur.name, 2)` | `notify(…, {p:'hint', key:'site-one'})` | hint |
| `:5307` | `if (!silent) toast(name, 1.6)` (vehicle switch) | `notify(name, {p:'hint', key:'vehicle-name'})` | hint |
| `:5636` | `toast(muted ? 'Sound off (M)' : 'Sound on (M)', 1.2)` | `notify(…, {p:'hint', key:'mute'})` — held under overlay, reports on resume (Risk 3) | hint |
| `:5862` | `survival.hud.toast('Scavenge, build, survive the night swarm.', 4)` | `notify(…, {p:'hint', key:'survival-start'})` | hint |
| `:5863` | `toast(state.timed ? 'Two minutes: go!' : 'Free skate: go!', 1.8)` | `notify(…, {p:'hint', key:'run-start'})` | hint |
| `:6896` | `survival.hud.toast(step.hint, 3.6)` (objective step) | `notify(step.hint, {p:'hint', key:'objective-step-'+stepIndex})` | hint |
| `:6901` | `survival.hud.toast('Town Hall reached. Now survive the swarm.', 5)` | `notify(…, {p:'hint', key:'townhall-reached'})` | hint |

Totals: error 32 lines (31 `notify` calls after the `:3913/:3914` merge; `:5230`
is one line with three class branches) + raid 5 + reward 10 + hint 10 = **57
sites → 56 `notify` call sites** after migration. Mechanical check for M:
`grep -cE "toast\(|hud\.toast\(|raidSay\(" web/game.js` must fall to the shim
definition only, then to zero when the shim is deleted.

### Non-site internals (same diffs, not counted in the 57)

| Location | Change |
|---|---|
| `game.js:5371-5375` `toast()` def | Replaced by funnel + `tickNotify`; deprecated shim for one slice, then delete |
| `game.js:4748-4759` `raidSay`/`hideRaidBanner` | S: delete `:4754`, z30→9. M: delete both; callers use `notify`/`clearNotify({p:'raid'})` |
| `game.js:5565-5567,5814` `messageTimer` | Kept as mirror of current dwellLeft (probe compat); reset via `clearNotify()` |
| `survival_hud.js:405-423` `api.toast`, `:223` timer, `:126-132,305-320` element/CSS | Shim-to-sink (§unification); detach `sh-toast` to body, z9, `data-p` skins |
| `index.html:35-38,114` `#toast` CSS | Add `z-index:9` + `[data-p="raid"]` skin; survival top stays 172px |

## Top risks

1. **Skate feel / probe text regression from coalescing.** `award()` is the
   highest-frequency emitter; cumulative `+N` changes the literal a probe or a
   player's muscle memory expects. Mitigation built into §Coalescing: latest
   label, same `label + ' +' + total + ' xM'` shape, label toasts (`Grind!`,
   manuals) never coalesced, `sound('point')` still per-award.
2. **Survival slot detach (z9) is the one structural risk.** Moving `#sh-toast`
   out of the z7 root can break `hud.hide()/destroy()` cleanup or the test
   harness's standalone layout if a cleanup path is missed. Mitigation: detach
   + force-off in `hide()`/`destroy()` land in the same commit as the first
   survival P0/P1-over-modal use; S slice verifies skate-only z9 first.
3. **Held-message surprises.** P2/P3 held under pause appear on resume (e.g.
   mute feedback `:5636` fires while paused and reports seconds later);
   a frozen visible P1 during a long pause is intended but must be in the
   proof screenshots so it is a decision, not a surprise. Caps: P3 expiry 8 s
   unfrozen, `clearNotify()` on quit/title transitions.
4. **Build-freeze queue stall.** In build mode nothing drains, so a burst of
   P2 placements queues (cap 3, overflow drops oldest P2 after P3s). Players
   may see a reward backlog ticking after exiting build. Accepted (it replaces
   today's invisible burn-off); if playtest hates it, the one-line escape is
   exempting P0 from build-freeze — errors then dwell in build while rewards
   still hold. Flagged, not pre-decided.
5. **Priority misclassification at the margins.** Already handled by fiat in
   the table, but the two traps for implementers: save-errors routed through
   `raidSay` (`:4790,4799` → P0, never P1) and the base-module three-way split
   (`:5230` — `ok` is reward, not hint; collapsing it to error/hint loses the
   placement confirmations players rely on). Bail at P0 would outrank raid
   telegraphs in survival; it is P1 by design (#31).

## Slice order

**S (hours) — `raidSay` dedupe + dwell first, no queue.** Delete
`toast(text, secs)` inside `raidSay` (`:4754`); delete the duplicate
`survival.hud.toast` at `:3914`; move `#raid-banner` z30→z9 (`:4745`) and
`#toast` to `z-index:9` (`index.html:38`); scale the three raid durations
(`:4912,4923,4940`) by length `clamp(0.9 + len/16, 3, 12)`; reclassify
`:4790,4799` to direct `#toast` writes (temporary, pre-funnel). Proof: dusk
screenshot shows the telegraph text **exactly once**; a pause-open error is no
longer buried. Leaves all other double-surfaces and timer regimes untouched —
explicitly acceptable for S.

**M (a day) — the funnel.** Land §API core + slot detach + freeze/holding +
coalescing; swap all 57 sites per the table (56 calls); `survival_hud.js`
sink shim; `hideRaidBanner` caller mapping (§Holding); probe bridges (§Probe).
Grep gate: no `toast(`/`hud.toast(`/`raidSay(` outside shim/defs.

**L (later, optional) — persistence & richness.** P0/P1 survive reload via the
survival store (dawn report already does, `:4909`); "last 3 messages" log in
the pause panel; per-class skins/sounds overlapping the audio-caption lane;
objective demotion for >160-char raid lists beyond the short-form rule.

## Probe compatibility (`__rsw` toast readers?)

In-repo scan at `93fc92e` (`scripts/`, `tests/`, `tools/`, `web/`): **no
committed probe reads `#toast`/`#sh-toast` text or `messageTimer`.** The only
toast-adjacent bridge is `window.__rsw.raidBanner = () => raidBannerEl`
(`:5246`), which no in-repo script calls. `survival_hud_test.html:190,253`
uses `hud.toast` manually — preserved by the sink shim (§unification).
Out-of-repo QA (see `docs/coverage/PLAYTHROUGH_QA2.md`, `PLAYTHROUGH_AUDIT.md`)
reads toast text for photo stamps, bail, manual/wheelie, and vehicle refusal —
those read the live DOM/screenshots, so compatibility = element ids and
`textContent` shape survive:

- Skate slot stays `#toast`; survival slot stays `#sh-toast`; current message
  is always that element's `textContent` (P0 `×N` is appended *after* the base
  text, so substring probes still match; award text keeps its exact format).
- `state.messageTimer` keeps mirroring current dwell-left (§API render).
- M adds: `__rsw.notify(text, p, opts)` (probes can fire/seed),
  `__rsw.queue()` → `{current:{text,p,key,count,dwellLeft}|null, queued:[…],
  dropped:n}`, `__rsw.toastEl()` → active slot element, `__rsw.clearNotify()`.
- `__rsw.raidBanner()` in M returns the active slot element (documented
  change; in-repo callers: none). `#raid-banner` node stays hidden one release.

## Proof bar — the dusk-collision scenario

Seed a raid night (Day 4, `__rsw.setSurvivalDay(4)` + `forceRaidNight`) with
3 damaged perimeter pieces and an open gate; at p≈0.75 fire within 1 s: dusk
telegraph (long list), a Hollow hit (P0), a scavenge hint (P3), and a forced
save-failure (P0); then open pause mid-display. Capture collision frame,
+2 s, under pause, and after resume at 390×844, plus a skate-mode control run
(bail + award burst). **Pass:** (1) exactly **one** transient text visible in
every frame — never banner+toast, never both renderers, never `sh-toast` and
`#toast` together (DOM check: visible transient count == 1, and the hidden
slot's text is empty or `display:none`); (2) order P0 save-error → P0 hit
(or `×N`-coalesced) → P1 raid list → P3 last-or-dropped-stale, raid list
readable ≥ its scaled dwell, objective showing the outcome line (not stale
"Repair now") after resolution; (3) under pause, no P2/P3 visible or expired —
P0/P1 frozen at z9 over the modal — and the held message appears on resume with
its remaining dwell; (4) no string in two slots at once; (5) skate control:
bail interrupts a reward within one frame, award burst shows one cumulative
label, `Grind!`/manual labels unchanged. **Fail today on all five:** duplicate
banner+toast (`raidSay:4754`), four surfaces at dusk, 4.5 s fixed dwell for a
200-char list, toast buried/expired under pause while the z30 banner paints
over the panel heading.

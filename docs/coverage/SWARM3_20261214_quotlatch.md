# SWARM3 2026-12-14 — corruptUnquarantined latch implementation spec

> Cloud/light lane: static audit + diff-ready spec only — **no browser
> run, no code edits, snippets NOT applied**. Sources via junction
> `rogersville-world`, game HEAD `726782d` (verified this pass:
> `git rev-parse --short HEAD` → `726782d`; batch1 inventory
> quarantine `93fc92e` is in HEAD history). Scope is the one quota
> lane briefed: at `game.js:4273` a quota-failed `.bak` quarantine is
> overwritten by the next starter-based save. Builds on
> `SWARM3_20261214_quota.md` §§3–5 (same Q-slice numbering) and narrows
> it to the latch itself.

## Verdict: GO — small, saver-contained, must land before wallet compensation

The hole is exactly as briefed and grep-verified: `loadInventory`
(`game.js:4261-4274`) copies a corrupt/unknown-version raw to
`rsw.inventory.v1.bak` at `:4273` and swallows a quota throw with
"`/* quota: original still untouched */`". True for that load only —
the starter inventory stays in memory, and the first
`saveInventory()` (grant `:4355`, charge `:4429`, refund `:4458`,
repair `:4698`) overwrites the corrupt primary, destroying the only
copy batch1 exists to protect. Nothing records the failure.

Fix shape (no new store, no transaction claims): **two session
latches + one guard predicate per saver class + skip-if-identical +
readback-verified quarantine + P0 banner + export-before-wipe**.
`saveInventory` refusing to write while latched plugs into every
caller’s existing `false` handling (haul rollback `:4392`, steal
`:4851`, death `:4869` already correct); a guarded `base.save()`
feeds the existing `baseStorageFailures` counter (`:5257`) so
place/remove/repair/damage/rotate detection needs no new plumbing.

## Glossary (6)

- **Quarantine `.bak`** — verified copy of a corrupt/unknown-version
  raw under `<key>.bak` (`:4273`, wallet only today). "Verified" =
  written **and read back identical**; a throw leaves it absent/stale.
- **`corruptUnquarantined`** — session latch: primary is
  corrupt/unknown (or unreadable at boot) and no verified identical
  `.bak` exists. Blocks wallet writes. Re-derived every boot by
  `loadInventory`; never persisted (persisting it would itself need
  the failing write).
- **`quotaLatched`** — session latch: any quota-class `setItem`
  throw. Blocks composites (entry + `base.save()`), distinct from
  `corruptUnquarantined` so a corrupt wallet does not mislabel
  private-mode as "storage full".
- **Composite op / commit point** — ≥2-key player action (place =
  base + wallet); guards must refuse *before* mutation, saver guards
  are the backstop, success toasts fire only after the commit write.
- **Export-before-wipe** — no eviction/discard/reset runs until the
  user has tapped Export or explicitly confirmed Discard in the
  banner dialog. The only sanctioned recovery for the corrupt raw.
- **Skip-if-identical** — `getItem(key+'.bak') === raw` ⇒ quarantine
  already done (second boot, other tab) ⇒ zero quota churn, latch
  never engages. A throwing `getItem('.bak')` proves nothing ⇒ latch.

## Saver-site audit (HEAD `726782d`, grep-verified)

Every `setItem` in shipped `web/` (`three.module.js` excluded):

| Site | Saver | Returns | Callers / notes |
|---|---|---|---|
| `game.js:132` | `saveBest` | void, silent (private-mode comment) | `rememberBest :138`; non-composite, Q0 makes it bool |
| `game.js:942` | `saveRiderVariant` | void, silent | choice only; non-composite |
| `game.js:1279` | `saveChalBest` | void, silent | stamp half B (`chalSet :1323`); toast lies today |
| `game.js:1304` | `savePhotoTour` | void, silent | stamp half A (`:1321`, again `:1327`); toast lies today |
| `game.js:4258` | `saveInventory :4257-4260` | bool + `noteSaveOutcome(false)` | **guarded here**; callers below |
| `game.js:4273` | `.bak` inline in `loadInventory` | — (swallowed) | **latch set here** |
| `game.js:4349` | `saveSurvivalStore :4335-4352` | bool | most callers ignore (`:4399,4927,5936,5972,6105,6469,6489,6940`); pending-patch is quota.md Q3, not this latch |
| `game.js:4499` | `saveGateState :4498-4501` | bool | caller `:4635` notes false but toast `:4639` still fires |
| `game.js:4523` | `saveSiteArchives` | void, swallowed | `archiveActiveSite :4531` returns id regardless; switch `:4974` proceeds |
| `base.js:422` | `base.save() :419-428` | bool, emits `STORAGE` | internal callers **ignore**: `reset :482`, `tryPlace :496`, `removeSelected :525`, `rotateSelected :547`; shell checks: repair `:4688`, damage `:4813`; ignores: switch `:4978,4997` |
| `base_test.html:139` | test expect write | void | QA-only disposable — eviction candidate #1 |

`saveInventory` callers (all inherit the guard for free):
first-run starter `:4264`; `grantResources :4355` (haul caller rolls
back in memory on false `:4392` ✓); place charge `:4429` (notes
outcome, but `sound('build-place') :4430` fires regardless — Q1
gating); refund `:4458` (toast `:4461` regardless); repair `:4698`
(toast `:4704` regardless); steal `:4851` and death `:4869` (both
roll back + `notSaved:true` ✓ already honest).

Base entry points feeding `baseStorageFailures` (`:5257`,
`m.reason==='storage'`): place `:4416-4422`, remove `:4468-4473`,
rotate `:4654-4656`, repair `:4682-4694`, damage `:4788-4819` —
all already detect a refused `base.save()` **if** the refusal emits
reason `storage`. That is the seam the base guard uses below.

## Latch spec (diff snippets NOT applied)

### 1. State (`game.js`, beside `lastSaveOk :4248`)

```js
let corruptUnquarantined = false; // primary corrupt/unreadable, no verified identical .bak
let corruptRaw = null;            // exact raw held for retry/export (null when > cap)
let walletReadBlocked = false;    // getItem(INV_KEY) threw at boot (:4263): primary unknown
let quotaLatched = false;         // any quota-class setItem throw this session
let walletSavedSinceQuarantine = false; // superseded-.bak eviction precondition (§5)
const walletSaveBlocked = () => corruptUnquarantined || walletReadBlocked;
const compositeBlocked = () => walletSaveBlocked() || quotaLatched;
const BAK_MAX_BYTES = 64 * 1024;  // wallet raw is <100 B today; cap is for foreign writers
const isQuotaErr = e => !!e && (e.name === 'QuotaExceededError' || e.code === 22 || e.code === 1014);
```

Single writer for failures, replacing bare catches on savers (Q0):

```js
function noteSaveFailure(e, key) {
  if (isQuotaErr(e)) latchQuota(key);        // sets quotaLatched, shows P0 banner
  else noteSaveOutcome(false);               // today's generic "storage unavailable"
}
```
`noteSaveOutcome(ok, reason)` gains an optional reason for the save
line (`:4253`): quota → `✗ Not saved — storage full`; corrupt →
`✗ Not saved — save needs export`; else existing text. A future
divergence proxy must not be labelled quota (quota.md §1).

### 2. `loadInventory` rewrite (`:4261-4274`) — batch1 interplay

Batch1 (`93fc92e`) invariant — never overwrite the only copy *on that
load* — is preserved verbatim; the latch extends it across the whole
session. First-run (`:4264`) and valid-v1 (`:4268`) branches unchanged
(guard is false in both). Called once from `initBase :5243`, before
`createBaseSystem :5250`, so latch state exists before any base save.

```js
function loadInventory() {
  let raw = null;
  try { raw = localStorage.getItem(INV_KEY); }
  catch (e) { walletReadBlocked = true; return; } // unknown primary: block like corrupt (§3)
  if (!raw) { saveInventory(); return; }          // first run only: starting grant
  try {
    const p = JSON.parse(raw);
    if (p && p.version === 1) { /* adopt as today :4268 */ return; }
  } catch (e) { /* fall through to quarantine */ }
  quarantineWalletRaw(raw); // sets corruptUnquarantined on any failure; clears + holds raw on success
}
function quarantineWalletRaw(raw) {
  corruptRaw = raw.length <= BAK_MAX_BYTES ? raw : null;
  let existing = null;
  try { existing = localStorage.getItem(INV_KEY + '.bak'); } catch (e) { /* proves nothing */ }
  if (existing === raw) { corruptUnquarantined = false; return true; } // skip-if-identical
  if (raw.length > BAK_MAX_BYTES) { corruptUnquarantined = true; showP0Banner('corrupt'); return false; }
  try {
    localStorage.setItem(INV_KEY + '.bak', raw);
    if (localStorage.getItem(INV_KEY + '.bak') !== raw) throw new Error('bak readback mismatch');
    corruptUnquarantined = false; return true;    // verified copy: wallet writes may proceed
  } catch (e) {
    corruptUnquarantined = true;
    if (isQuotaErr(e)) quotaLatched = true;
    noteSaveOutcome(false, 'corrupt'); showP0Banner('corrupt');
    return false;
  }
}
```
Unknown-version (parse ok, `version!==1`) takes the same path —
it may be the only copy of newer data and is never evictable (§5).
On verified quarantine the block lifts (next save overwriting the
primary is now safe, batch1 intent); `corruptRaw` is dropped after
that first successful `saveInventory` (§3).

### 3. Saver guards

`saveInventory :4257` — hard backstop, first line:

```js
function saveInventory() {
  if (walletSaveBlocked()) { noteSaveOutcome(false, 'corrupt'); showP0Banner('corrupt'); return false; }
  try {
    localStorage.setItem(INV_KEY, JSON.stringify(inventory));
    if (corruptRaw !== null && !corruptUnquarantined) corruptRaw = null;
    walletSavedSinceQuarantine = true;
    return true;
  } catch (e) { noteSaveFailure(e, INV_KEY); return false; }
}
```
Note: under `quotaLatched` alone (wallet readable, quarantine fine)
`saveInventory` still *attempts* — the attempt is what discovers
recovery; composites are refused earlier (§4) so no half-state starts.

`base.js save() :419` — refuse without touching storage, emit so the
shell counter (`:5257`) moves and every existing detector fires:

```js
// base.js, beside :217
const isSaveBlocked = typeof opts.isSaveBlocked === 'function' ? opts.isSaveBlocked : null;
// base.js save() :419, after the !storage check
if (isSaveBlocked && isSaveBlocked()) {
  emit('error', BASE_REASONS.STORAGE, 'Saving paused — storage full or corrupt save not yet exported');
  return false;
}
```
Wire at `game.js:5250-5255`: `isSaveBlocked: () => compositeBlocked()`.
Known residue (document, don’t fix here): `tryPlace` pushes the piece
(`base.js:493`) before `save() :496`, so under latch a piece can
stand in memory only — not charged (`:4423` honest), reload clean.
`reset() :482` likewise clears in memory only; Q3 makes its callers
check. `window.__rsw.base :5260` raw exposure bypasses shell entry
guards — devtools-only, accepted.

Publish probes beside `:5266`: `window.__rsw.saveBlocked = () => compositeBlocked()`
and `window.__rsw.corruptUnquarantined = () => corruptUnquarantined`
for the proof harness.

### 4. Composite entry guards + success-toast gating (P0)

Entry refusal (before any mutation) at the shell wrappers —
`basePlaceAt :4413`, `baseRemoveSelected/At :4467/4471`,
`repairSelectedPiece :4673`, `setGateOpen :4629`,
`photoTourStampCheck :1309`, `switchSite :4970`:

```js
if (compositeBlocked()) { toast('Not saved — storage full. Export your save, then retry.', 2.5); sound('build-error'); noteSaveOutcome(false, quotaLatched ? 'quota' : 'corrupt'); showP0Banner(...); return { ok: false }; }
```
(Return shape per wrapper: `false` where that is today’s refusal.)
These make the saver guards a backstop for the quota-fills-mid-op
race, not the primary path.

Success toasts gated on the commit result — the four known liars:

| Op | Today | Spec |
|---|---|---|
| Repair `:4698-4704` | wallet fail still toasts "Repaired", `build-repair` sound | `const ok = saveInventory(); noteSaveOutcome(ok); if (!ok) { base.load(snapshot); rebuildBaseColliders(); toast('Repair not saved — not charged',2.5); sound('build-error'); showP0Banner(); return false; }` — snapshot revert may itself be latch-refused in memory only; reload may keep the paid-in-base repair unpaid. Toast must say "not saved" either way; banner carries the rest (double-failure, quota.md Risk 1) |
| Refund `:4458-4461` | "Refunded …" + `build-remove` on wallet fail | capture `ok`; fail → roll the in-memory refund back (haul pattern `:4392`), toast `Removal saved — refund not saved`, `build-error`. Pending-refund queue is walletdelta/Q3, not this slice |
| Gate `:4635-4639` | toast "Gate open/closed" stands on fail | `const ok = saveGateState();` fail → revert the map entry (`:4633-4634` inverse) + collider, toast `Gate change not saved`; sound/toast only on ok |
| Stamp `:1321-1333` | savers void; ★/spot toasts unconditional | Q0: `savePhotoTour`/`saveChalBest` return bool. Snapshot `photoLife` (deep copy, tiny) before mutate; photo fail → restore snapshot, skip `chalSet`, toast `Stamp not saved`; chal fail → restore `chalBest` mirror, suppress ★/success toast. Toasts at `:1331-1333` fire only when both writes ok |

Place sound `:4430` likewise moves behind the wallet result.

### 5. `.bak` eviction order (only inside Retry, only after export offer)

To make room for a quarantine retry, evict in this order, one
`removeItem` + one re-attempt each, bounded loop, `try/catch` every
removal (removal itself can throw where storage is blocked):

1. `rsw.base.test.expect` (`base_test.html:139`) — disposable by definition.
2. A superseded `.bak`: its primary now parses valid-v1 **and**
   `walletSavedSinceQuarantine` is true. (Wallet-only today this
   rarely exists; written generally for future shadow `.bak`s.)
3. Abort: stay latched, banner remains. This is the expected common
   outcome under real quota pressure.

Never evict: any primary key; the active site’s archive
(`rsw.base.sites.v1` entry); a `.bak` holding a version this build
does not support; the `.bak` currently being written. Size cap
(§2) is checked before eviction is even considered — eviction never
bypasses the cap.

### 6. P0 banner copy + DOM (quota.md §5, latch variants)

Clone the raid-banner pattern (`:4757-4764`) but interactive:
`position:fixed`, centred, `width:min(92vw,560px)`, `z-index:31`
(above raid banner `:4763` z-30), `pointer-events:auto`,
`role="alert"`, buttons `min-height:44px`, stacked under 600px.
`showP0Banner(reason)` is idempotent; reason priority
corrupt > quota > unavailable. Dismiss × hides the banner but
**latches persist** (save line stays "Not saved", composites stay
refused) — dismiss must never pretend otherwise.

Corrupt variant (exact copy):

> **Save data needs attention — Rogersville is NOT saving.**
> Your saved wallet could not be read, and no backup copy could be
> written (storage may be full). Your last save is untouched.
> Export it now, then free space and tap Retry — or discard the
> unreadable save to start fresh. Building and looting are paused
> until this is resolved.

Buttons: **Export save** · **Retry save** · **Discard unreadable save**.
Quota variant reuses quota.md §5 copy verbatim ("Storage full —
Rogersville is NOT saving…") with Export/Retry only.

### 7. Recovery: export-before-wipe, retry, discard

- **Export** (new): enumerate `localStorage` keys with prefix
  `rsw.` (covers `.bak`), dump raw strings to one JSON blob
  `{exportedAt, keys:{…}}`, download via `Blob`+`a.download`
  (precedent `:5362`), clipboard fallback
  (`navigator.clipboard?.writeText`) for phone Safari. This is the
  only sanctioned copy of a corrupt raw above the size cap
  (`corruptRaw===null` there — export reads the primary live).
- **Retry**: if `corruptUnquarantined`, re-run `quarantineWalletRaw`
  (with §5 eviction); then one sentinel probe
  (`setItem`+`removeItem` on a scratch `rsw.` key, guarded — note
  `localStorage` itself is referenced unguarded at `:5253` today).
  Both ok ⇒ clear `quotaLatched`, hide banner,
  `noteSaveOutcome(true)` only after a real saver verifies — Retry
  itself saves nothing pending (refused ops were never applied;
  in-memory-only pieces are *not* auto-flushed, player re-does them).
- **Discard** (corrupt variant only): visible only after Export was
  tapped once this dialog **or** an explicit second confirm tap
  ("Discard anyway — the unreadable save will be lost"). Clears
  `corruptUnquarantined`/`walletReadBlocked`/`corruptRaw`, then the
  starter `saveInventory()` proceeds. No wipe path exists in-tree
  today (no `removeItem`/`clear()` on storage in `game.js`) — this
  gate binds the new code.
- **Restore/import** stays future (quota.md Q5): validate blob,
  confirm overwrite-all, write raws, reload; `.bak` restore only
  when primary corrupt/absent and `.bak` exists, after an export
  prompt. Out of this latch slice.

## Top risks

1. **In-memory divergence under base-internal ops (HIGH).**
   `tryPlace :493`/`removeSelected :522`/`rotateSelected :545`
   mutate before `save()`; the latch makes them session-only.
   Shell entry guards (§4) prevent starting them latched, but the
   mid-op quota race and `__rsw.base :5260` bypass remain. Honest
   toasts + reload-clean is the ceiling without a module API change.
2. **Stale second tab overwrites the latched primary (HIGH).**
   No `storage` listener/proxy exists at HEAD; a pre-fix tab
   whole-writes over the protected raw while this tab latches.
   Deployment mitigation only: reload-all-tabs note rides the patch.
3. **Private-mode misclassification (MED).** Safari private throws
   on every `setItem` and possibly on `localStorage` access itself
   (`:5253` unguarded). `isQuotaErr` requires name/code match;
   everything else is "unavailable", never "full". Device proof T8.
4. **Latch deadlock UX (MED).** Oversized raw or truly full storage
   has exactly two exits — free space + Retry, or Export/Discard.
   Both must be reachable one-handed on phone (44px, stacked);
   Discard must never be the *only* obvious button.
5. **Export reliability on phone Safari (MED).** Blob download
   behaviour varies; clipboard fallback is mandatory, and T8 must
   prove the actual exported bytes, not the tap.
6. **`corruptRaw` held copy going stale (LOW).** Above cap it is
   null (export reads primary live); another tab rewriting the
   primary between boot and export makes the export differ from
   boot state — accepted, export-at-tap-time is the honest copy.
7. **Snapshot revert under latch is memory-only (MED).** Repair /
   damage reverts (`:4689`, `:4814`) call `load`, which does not
   save; storage may keep the repaired layout unpaid. Banner +
   gated toast carry it; never claim atomicity (quota.md Risk 1).

## Slice order (inherits quota.md Q-numbering)

| Step | Content | Why here |
|---|---|---|
| Q0 | `isQuotaErr`/`noteSaveFailure`, `noteSaveOutcome(ok,reason)`, bool returns on `savePhotoTour`/`saveChalBest`/`saveBest`/`saveSiteArchives`, boot sentinel probe | Additive plumbing everything else reads |
| Q1 | P0 `#quota-banner` (both variants) + Retry, entry guards, success-toast gating (repair/gate/stamp/refund/place-sound) | Stops the lying; cheapest trust win |
| Q2 | **This latch**: `quarantineWalletRaw` (skip-if-identical, readback, cap), `saveInventory` guard, `base.js` `isSaveBlocked` opt + wiring, probes | Must land before walletdelta compensation builds on the saver seam |
| Q3 | Composite ordering fixes (quota.md §2; `reset()` result check, pending survival patch/refund) | Independent of latch, composes with it |
| Q4 | Preflight headroom refusing composites before mutation | Needs Q0 probe + T8 device numbers |
| Q5 | Export/import + `.bak` restore + sites LRU — **except** the §7 export + discard/Retry path, which is pulled into Q1/Q2 | Recovery UI is phone-gated; the latch’s escape hatch cannot wait for it |

Explicit non-goals: persisted latch state, cross-tab `storage`
listener, multi-key transactions, auto-eviction of primaries,
retro-saving latch-refused in-memory pieces on Retry.

## Proof bar (Q-T1–T8, adapted to the latch)

Harness shape unchanged (quota.md): one browser context, two pages;
quota legs stub `Storage.prototype.setItem` **in one page’s realm
only** (per-key + Nth-call selectors throwing `QuotaExceededError`);
drive via `window.__rsw` probes; assert on storage dumps, third-page
reload, banner DOM, toast text. Stubs prove logic; T8 proves device.

| # | Scenario | Proves |
|---|---|---|
| Q-T1 | Corrupt primary seeded, `.bak` write stubbed to throw quota → banner corrupt-variant exact copy; grant/charge attempts write **zero** primary bytes (spy on `setItem(INV_KEY)`), `corruptUnquarantined` probe true, `saveInventory()` false | §2–§3, the briefed hole |
| Q-T2 | Same latch: repair attempt refused pre-mutation (hp + wallet in storage unchanged on third page, no "Repaired" toast); refund attempt refused (piece + wallet unchanged, no "Refunded" toast); gate attempt refused (state/collider unchanged after reload, no "Gate open" toast) | §4 entry guards + toast gating |
| Q-T3 | Haul sync under latch: wallet grant refused, haul inventory + `lastHaulSeen` unchanged, no credit anywhere; un-stub + quarantine succeeds → next sync credits exactly once, no dupe after reload | `grantResources :4355` false-path + `syncHaul :4397` interplay |
| Q-T4 | Stamp under latch: no spot toasted/stamped in session mirror after reload; single-key photo/chal throws (unlatched legs) → no ★/success toast, mirrors rolled back | §4 stamp row |
| Q-T5 | `.bak` mechanics: (a) second boot, same corrupt primary, `.bak` already identical → spy shows **0** `.bak` writes, latch false, saves proceed; (b) readback-mismatch stub → latched despite "successful" write; (c) raw >64 KiB → no `.bak` attempt, latched, export contains the raw | §2 skip-identical/readback/cap |
| Q-T6 | Base guard: latched, direct `__rsw.basePlaceAt` / rotate / `base.save()` → storage bytes unchanged, `baseStorageFailures` moved, save line "Not saved — save needs export"; switch-site archive leg unchanged but no success toast over a refused base save | §3 base seam, `:5257` counter |
| Q-T7 | Recovery: Export downloads JSON with **all** `rsw.*` incl. corrupt primary + `.bak`; Discard before Export requires the second confirm and only then clears latch + starter save lands; Retry with quota still stubbed stays latched (no banner flicker-off), un-stubbed Retry quarantines, clears latch, primary still corrupt-original until next real save | §5–§7 export-before-wipe |
| Q-T8 | Device gate (phone Safari): fill origin (`rsw.base.test.expect` dummy) to near-limit → corrupt-seed boot latches with corrupt copy, zero console errors; private-mode session → "unavailable" wording, never "storage full"; export bytes verified on-device | Risks 3/5 — stub pass does not substitute |

Acceptance greps at patch time: `corruptUnquarantined` written only
in `quarantineWalletRaw`/Discard and read in `walletSaveBlocked` +
probes; every `setItem` catch in `game.js` routes through
`noteSaveFailure`; zero bare `catch (e) { /* quota… */ }` left at
`:4273`; success-toast sites (`:4430,4461,4639,4704,1331`) all
commit-gated; `base.js` `save()` refuse path emits reason `storage`.

Skipped by construction (cloud/light): no browser run this pass —
every outcome traced from the write paths above, not exercised.
`navigator.storage.estimate()` accuracy and Safari private-mode
throw shapes are unverified; Q4 thresholds and T8 wording must come
from device numbers, not this doc.

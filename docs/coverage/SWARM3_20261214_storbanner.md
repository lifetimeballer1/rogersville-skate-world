# SWARM3 2026-12-14 — Storage-event divergence banner + merge-on-write spec (lane S)

> Cloud/light lane: static audit + spec only — **no browser run, no code
> edits, diff snippets NOT applied**. Sources via junction
> `rogersville-world`, game HEAD `93fc92e` (verified this pass:
> `git rev-parse --short HEAD` → `93fc92e boss batch1…`; line refs are
> `93fc92e` anchors, re-grep by symbol when patching). Extends
> `SWARM3_20261214_multitab.md` (the all-stores race table + S/M/L sketch):
> this doc specs **lane S only** — re-read+merge-on-write for the monotonic
> stores, the `storage`-event divergence banner, and latch semantics.
> The wallet delta is lane M (referenced, not designed here); the leader
> tab / transactional store is lane L.

## Verdict: S is shippable as specified — merges make records safe, latch makes the rest fail-visible

Today (grep-verified): **no `storage` listener, no `BroadcastChannel`, no
Web Locks anywhere in `web/`** — the only cross-tab-adjacent hook is the
`visibilitychange` pause (`game.js:4079-4081`). Every monotonic writer
blinds whole values from a boot-time cache, so two tabs silently lose each
other's records (multitab.md table). The one good pattern in-tree is
`saveSurvivalStore` (`game.js:4318-4335`): fresh-read → patch → write,
one synchronous block — but its *field* merges are still replace-on-patch,
so same-field races survive inside the survival key.

Lane S in one paragraph: **(a)** generalise the survival pattern to the
four monotonic/preference stores (`rsw.best` max, `rsw.challenges` per-id
max, `rsw.photo.v1` union/max/OR, `rsw.survival.v1` per-field merges
below) — these converge with no banner and no latch, because the merge is
commutative and the write is one synchronous fresh-read→merge→setItem
block (the other tab cannot interleave inside it; residual OS-preemption
window documented in Risks). **(b)** For the non-commutative stores S
cannot merge (wallet, base layout, gates, site archives — lane M/L own
their fixes), a `storage`-event listener latches a **divergence banner**
and a write-block: the stale tab keeps playing in memory but stops saving
those keys until reload. **Yes, the stale tab must stop saving** — for
exactly the non-mergeable keys (§Latch). Records keep merging even in a
latched tab: blocking them would lose legitimate background-tab records
and gain nothing, since merge-on-write already makes them safe.

Explicitly not in S: wallet deltas (M), base-layout merge or per-piece
patching (L), leader election (L), auto-reload on event (discards the
in-memory layout mid-build — worse than a banner; multitab.md S2 agrees),
server sync/CRDTs.

## Glossary (6)

- **Merge-on-write** — a writer re-reads storage immediately before
  writing and merges its change into the fresh value in one synchronous
  block, instead of writing back its boot-time cache.
- **Monotonic store** — a value that only ever legitimately grows
  (best, per-challenge best, photo visited/unlocks): `max`/union merge is
  order-independent, so tabs converge regardless of write order.
- **Absorb** — handling an incoming `storage` event by updating only the
  in-memory cache (per-id max, union, …) with **no** write-back — hence
  no event ping-pong between tabs.
- **Latch** — a one-way per-session flag set on divergence: blocks
  further writes to the non-mergeable keys until reload; never cleared
  in-page (no "keep mine" override in S).
- **LastSeen snapshot** — the raw string this tab last read or wrote per
  watched key; the baseline an incoming event is diffed against.
- **Tier 0 / Tier 1 key** — Tier 0 = mergeable, absorb-only, never
  latches. Tier 1 = non-mergeable, latches on any other-tab change.
  (`rsw.survival.v1` is Tier 0 for its monotonic fields and Tier 1 for
  day/report — see its spec.)

## Per-store writer audit (HEAD `93fc92e`, S-scope + latch context)

Load = where the tab-global is seeded; Write = every `setItem` path
(grep-verified). "Fresh?" = re-reads immediately before writing.

| Store | Load (cached) | Writer(s) | Fresh? | Failure today | Tier |
|---|---|---|---|---|---|
| `rsw.best` | `loadBest` `game.js:121-128`; seeded `:6991` into `state.best` | `saveBest :130-136` (blind `state.best`) via `rememberBest :138-145` (guard `score > state.best` `:141`) and inline `finishRun :6041-6046` (`record = score > state.best` `:6042`) | **No** | Regression: A banks 1200, stale B banks 1100 → storage drops. B also celebrates a non-record (`record` vs stale base). | 0 |
| `rsw.challenges` | `loadChalBest :1272-1277` (unvalidated object) → `chalBest = loadChalBest()` `:1281` | `saveChalBest :1278-1280` (blind whole object) via `chalSet :1354` only when `nv > (chalBest[id]\|\|0)` | **No** | Cross-id lost update: A `grind`, B `kickflip` from same stale object → B erases A. Same-id lower-over-higher regresses. | 0 |
| `rsw.photo.v1` | `loadPhotoTour :1288-1302` (validates spots/`tourRuns>=0`/bool) → `photoLife`, called `:1306` | `savePhotoTour :1303-1305` (blind) at stamp `:1321` **and** completion `:1327` (after `tourRuns += 1` `:1326`, unlock `:1317-1319`, push `:1315`) | **No** | Lost update: A stamps spot 1, B stamps spot 2 → second write drops spot 1; `tourRuns`/★ regress likewise. Double write on completion widens the window. | 0 |
| `rsw.survival.v1` | `loadSurvivalStore :4299-4314` (sanitises all fields; fresh at survival entry `:5900`, objective restore `:5885`) | `saveSurvivalStore(patch) :4318-4335` (`cur = loadSurvivalStore()` `:4319`, patch fields replace, `setItem :4332`). Callers: haul `emptied+day` `:4382`; raid `lastReport` `:4909`; dawn-clears `{day, emptied:[]}` `:5908, :6076, :6440`; report-consume `{lastReport:null}` `:5944, :6460`; `objIndex` `:6891` | **Yes** (best in tree) | Disjoint fields survive. **Same-field replace remains**: `emptied` `:4323-4327` (A's crates respawn under B's patch), `day` `:4322` (stale dawn clears new day), `objIndex` `:4329` (A banks 3, B writes 1), `lastReport:null` consume `:4328` (clears a report the other tab just wrote). | 0/1 |
| `rsw.rider` | `loadRiderVariant :935-940`; `currentRider` `:944` | `saveRiderVariant :941-943` via `swapRiderVariant :1198-1199` (whole swap `:1173-1203`) | n/a (scalar) | Benign LWW preference; other tab keeps its rider until reload. No data loss. | 0 |
| `rsw.inventory.v1` *(latch context; fix = M)* | `loadInventory :4244-4257` once `:5215` | `saveInventory :4240-4243` from `grantResources :4336-4341`, place `:4411-4412`, refund `:4440-4441`, repair `:4679-4680`, steal `:4832-4833`, death `:4850-4851` | **No** | Lost update / free actions (multitab HIGH). S only latches + guards it. | 1 |
| `rsw.base.v1` *(latch context; fix = L)* | `base.load()` `base.js:440-477` at boot `game.js:5281` (site peek `:5274`) | `base.save()` `base.js:419-422` blind whole `serialize()`; module-internal place/remove/rotate/reset + shell repair `:4670`, raid `:4795`, `switchSite :4960,:4979` | **No** | Whole-layout LWW: resurrection/erasure of pieces, raid damage undone. `siteId` guard is per-load (`base.js:460-463`), not per-save. | 1 |
| `rsw.base.gates.v1` *(latch context)* | `loadGateState :4485-4491` at `:5216` → `gateOpenBySite` | `saveGateState :4481-4484` via `setGateOpen :4612-4618`; prune-on-rebuild `:4547-4552` | **No** | A opens gate 1, B opens gate 2 → B's write loses gate 1; stale prune can delete gates just opened by the other tab. | 1 |
| `rsw.base.sites.v1` *(latch context)* | `loadSiteArchives :4498-4504` fresh per call | `archiveActiveSite :4508-4516` (fresh read → `arch[site.id]=serialize()` → `saveSiteArchives :4505-4507`) | **Yes** | Other sites survive; **same-site LWW** (both archive site X from divergent layouts). Still Tier 1: the archived layout itself is stale-snapshot. | 1 |

Not S stores: `rsw.inventory.v1.bak` (quarantine copy `:4256`, LOW),
`rsw.besthist.e3` (spec-only, display-only — stays accepted-loss per
besthist; if built it must adopt the `rsw.best` max-merge form),
`rsw.base.test.expect` (`web/base_test.html:139` — a second racing
context on the same origin; see Risks), `window.__rsw.*` (per-document).

## Spec per store (diff snippets NOT applied — anchors at `93fc92e`)

Pattern for every Tier-0 writer: **fresh-read → merge → adopt merged into
the tab-global → one `setItem` → refresh `lastSeen[key]`**. Adoption
(cache := merged) is what makes the next local write and the next event
comparison correct without a reload.

### S1a — `rsw.best`: `max(fresh, local)`, truthful record flag

```js
// replaces saveBest :130-136
function saveBest() {
  const merged = Math.max(loadBest(), Math.round(state.best));
  state.best = merged;
  try { localStorage.setItem('rsw.best', String(merged)); noteSeen('rsw.best'); }
  catch (e) { /* private mode: does not persist (unchanged) */ }
  return merged;
}
```

`finishRun :6041-6046` must compute `record` against the *fresh* base,
not the stale cache, or tab B still toasts "New best score." for a
non-record:

```js
  const score = Math.round(state.score);
  const record = score > loadBest();
  state.best = Math.max(loadBest(), score); saveBest();
```

(`rememberBest :138-145` needs no change: its `score > state.best` guard
is only an optimisation — `saveBest`'s max makes a stale-cache call
harmless. Title/over labels (`:5852, :6025, :6053, :6058`) stay correct
because `state.best` is now always the merged value.)

Event absorb (Tier 0): `state.best = max(state.best, parseInt(newValue)||0)`;
refresh `titleBest` (+ `overBest` if the over screen is open). No banner.

### S1b — `rsw.challenges`: per-id `max(fresh, local)`, adopt union

```js
// replaces saveChalBest :1278-1280
function saveChalBest() {
  const fresh = loadChalBest(), num = v => { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : 0; };
  for (const id of Object.keys(chalBest)) fresh[id] = Math.max(num(fresh[id]), num(chalBest[id]));
  chalBest = fresh; // adopt: cache converges, menu rows (refreshChalRow :1338) read true bests
  try { localStorage.setItem('rsw.challenges', JSON.stringify(chalBest)); noteSeen('rsw.challenges'); } catch (e) { /* private mode */ }
  refreshChallengesMenu();
}
```

Notes: coercion is in the merge only — `loadChalBest`'s lax loader
(`:1272-1277`, accepts any object) is unchanged, but a corrupt fresh
value (`"999"` string, negative, `NaN` serialised as `null`) can no
longer poison the max. `chalSet :1354`'s write-only-when-improving-local
guard stays; the merge makes a stale-cache "improvement" safe. Completion
bonuses are per-run (`chalDone` `:1355-1357`) and untouched cross-tab —
each tab pays its own run's bonus exactly once, which is correct.

Event absorb: per-id `max` into `chalBest`, `refreshChalRow(id)` for
changed ids. Never touch `chalRun`/`chalDone` (absorbing another tab's
best must not re-pay or mark-done this run).

### S2 — `rsw.photo.v1`: union visited, max tourRuns, OR unlocked

First extract a pure parser so the merge reuses the loader's validation
instead of re-implementing it (loader `:1288-1302` mutates the global;
the merge needs the sanitised *fresh* value without clobbering local
state mid-stamp):

```js
// parsePhotoTour(rawString) -> sanitized {visited, tourRuns, cosmeticUnlocked}
//   (body = :1290-1300 moved verbatim, returning the object; loadPhotoTour
//    becomes: const o = parsePhotoTour(getItem(...)); if (o) photoLife = o;)
// replaces savePhotoTour :1303-1305
function savePhotoTour() {
  const fresh = parsePhotoTour(safeGet('rsw.photo.v1')) || { visited: [], tourRuns: 0, cosmeticUnlocked: false };
  const visited = [...new Set([...fresh.visited, ...photoLife.visited])].sort((a, b) => a - b);
  photoLife = { visited, tourRuns: Math.max(fresh.tourRuns, photoLife.tourRuns),
                cosmeticUnlocked: fresh.cosmeticUnlocked || photoLife.cosmeticUnlocked };
  try { localStorage.setItem('rsw.photo.v1', JSON.stringify(photoLife)); noteSeen('rsw.photo.v1'); } catch (e) { /* private mode */ }
  return fresh;
}
```

Completion double-count (`:1321` save, `:1326 tourRuns += 1`, `:1327`
save): after merge-on-write both saves are idempotent — keep the flow,
change only the increment guard so two tabs completing the same lifetime
tour in the same window count **once**:

```js
    if (justCompleted) {
      const freshPre = parsePhotoTour(safeGet('rsw.photo.v1'));
      if (!freshPre || !freshPre.cosmeticUnlocked) photoLife.tourRuns += 1;
      savePhotoTour();
    }
```

`tourRuns` has **no reader** besides the loader at HEAD (grep: only
`:1298, :1326` touch it) — even if the guard missed a race, the cost is
an invisible counter off by one, accepted per the besthist precedent.
Do not change `:1317-1319` (unlock check vs local `photoLife`): after an
absorb/merge the local copy already reflects the union, and a tab whose
own stamps complete the set still earns ★ in-tab. `photoRunVisited`
(per-run set `:1314`, feeds `chalSet('photoTour', …)` `:1323`) is
**never** touched by merge/absorb — no free run-completion bonus.

Event absorb: union/max/OR into `photoLife` (same merge, no write),
`refreshChalRow('photoTour')`. No ★ toast for the other tab's earn.

### S3 — `rsw.survival.v1`: per-field merges inside `saveSurvivalStore`

All merges live in the one saver (`:4318-4335`) so every caller benefits;
callers keep their current patch shapes. Rules per field:

- **`day`: never regress.** `next.day = max(cur.day, patchDay)`. A patch
  with `patchDay < cur.day` is a stale tab's dawn — drop its `day` **and**
  its `emptied` (see next) entirely.
- **`emptied`: union same-day, clear on genuine advance.** Callers pair
  the fields: dawn-clears pass `{day: survivalDay, emptied: []}`
  (`:5908, :6076, :6440`), the haul path passes
  `{day: raidDayNow(), emptied: loot.serialize().empty}` (`:4382`).
  So: `patchDay > cur.day` → `emptied = []` (new day refills — the local
  tab's own dawn, or a legitimately ahead tab); `patchDay === cur.day`
  (or no `day` in patch) → `emptied = union(cur.emptied, patch.emptied)`
  (both tabs' looted crates stay locked — no respawn farm); `patchDay <
  cur.day` → keep `cur.emptied`.
- **`objIndex`: max.** No writer intentionally resets it (only the
  corrupt-store default `:4313`); restore (`:5885`) only reads. Monotonic
  within the cap `sanitizeObjIndex` already applies (`:4295-4298`).
- **`lastReport`: first-wins per day; consume-by-token.** Non-null patch:
  write only if there is no current report, or the patch report's `day`
  is *later* than the current report's day; a same-day duplicate (both
  tabs resolved the same raid night before either latched) keeps the
  stored (first) report. Null patches (consume at `:5944, :6460`) carry
  no identity today and can erase a fresh report — change the two
  callers to pass the consumed report's day (both already have it in
  scope: `storedReport` `:5921`, `dawnReport` `:6454`):
  `saveSurvivalStore({ lastReport: null, consumeReportDay: storedReport.day })`
  and clear only when `cur.lastReport.day === patch.consumeReportDay`;
  an untokened null (future callers) never clears a non-null current
  report. This is the one deliberate caller change in S3 — two lines.

```js
// inside saveSurvivalStore, replacing :4320-4330 field handling
  const next = { version: 1, day: cur.day, emptied: cur.emptied, lastReport: cur.lastReport, objIndex: cur.objIndex };
  if (patch && typeof patch === 'object') {
    const patchDay = 'day' in patch ? Math.max(1, Math.round(Number(patch.day)) || 1) : cur.day;
    const staleDawn = patchDay < cur.day;
    if (!staleDawn) next.day = Math.max(cur.day, patchDay);
    if ('emptied' in patch && !staleDawn) {
      const inc = Array.isArray(patch.emptied) ? patch.emptied.filter(n => Number.isInteger(n) && n >= 0) : [];
      next.emptied = patchDay > cur.day ? [] : [...new Set([...cur.emptied, ...inc])];
    }
    if ('objIndex' in patch) next.objIndex = Math.max(cur.objIndex, sanitizeObjIndex(patch.objIndex));
    if ('lastReport' in patch) {
      const rep = sanitizeSurvivalReport(patch.lastReport);
      if (rep) { if (!cur.lastReport || rep.day > cur.lastReport.day) next.lastReport = rep; }
      else if (!cur.lastReport || patch.consumeReportDay === cur.lastReport.day) next.lastReport = null;
    }
  }
```

Event absorb for survival: parse `newValue` with the loader's
sanitisers. **Absorb silently** (cache-only; no live mutation — never
touch `survival.loot`/`survivalDay` mid-run; the next `startSurvivalMode`
already fresh-loads at `:5900, :5885`) when the only diffs are `emptied`
superset and/or higher `objIndex`. **Latch (Tier 1)** when `day` is
greater than lastSeen's day, or `lastReport` differs (day/reason/JSON) —
mid-run day/report state (`survivalDay`, `raidAutoResolved` `:5924`) has
diverged and only a reload re-syncs it honestly.

### S4 — `rsw.rider`: remote-apply, no latch, no write-back

```js
// swapRiderVariant :1173 gains an options arg; save suppressed for remote applies:
function swapRiderVariant(variant, opts) { /* …existing… */ 
  currentRider = variant;
  if (!opts || !opts.remote) saveRiderVariant(variant); // :1199
  updateRiderButtons(); window.__rsw.riderVariant = variant; return true; }
```

Event: valid variant (`RIDER_VARIANTS[v]`, `:930-934`) and
`v !== currentRider` → `swapRiderVariant(v, {remote:true})`. If the
template isn't loaded yet in this tab (`swapRiderVariant` returns false
at `:1174` — early-boot race), drop it: the next reload picks the choice
up via `loadRiderVariant :944`. Cosmetic only; do not latch or banner.

### S5 — Listener, lastSeen, banner, latch (the divergence half of S)

**Where:** install once, after the boot loads exist — anchor just after
`loadGateState()` (`:5216`, inside the base/probe init block where
`loadInventory :5215` also runs), so the snapshot covers wallet/gates;
best/challenges/photo/rider are seeded at module scope (`:944, :1281,
:1306`) and `state.best` at `:6991`, all before any user action can
write. Snapshot = raw `getItem` per watched key into `lastSeen = {}`
(guarded try/catch — private-mode tabs must not throw at install).
Every Tier-0 merge-write and every other local `setItem` on a watched
key calls `noteSeen(key)` (post-write `getItem`, or the string just
written) so own writes never look like divergence.

**Watch list:** Tier 0 — `rsw.best`, `rsw.challenges`, `rsw.photo.v1`,
`rsw.rider`, `rsw.survival.v1` (field-split per S3). Tier 1 —
`rsw.inventory.v1`, `rsw.base.v1`, `rsw.base.gates.v1`,
`rsw.base.sites.v1`. Not watched: `rsw.inventory.v1.bak`,
`rsw.base.test.expect`.

**Handler sketch (NOT applied):**

```js
window.addEventListener('storage', e => {
  if (e.storageArea && e.storageArea !== localStorage) return;
  if (e.key === null) return latchDiverge(ALL_TIER1_KEYS, 'cleared'); // clear()
  if (!WATCHED.has(e.key)) return;
  if (e.key === TIER1) return latchDiverge([e.key]);            // any other-tab change
  if (e.key === 'rsw.survival.v1') return absorbSurvival(e.newValue); // S3 split
  absorbTier0(e.key, e.newValue);                               // S1/S2/S4, read-only
});
```

Semantics that must hold: the event fires **only in other documents**
(own writes never self-trigger — no guard needed); absorb paths perform
**zero** writes (except suppressed-save rider swap) so there is no
ping-pong; corrupt/unparseable Tier-0 `newValue` is ignored (the next
merge-write's fresh loader already tolerates corrupt → safe defaults;
for `rsw.best` corrupt parses to 0 and `max` preserves local).

**Latch:** `let storageDiverged = false; const divergedKeys = new Set();`
`latchDiverge(keys)` sets both, updates the banner's key list, shows the
banner, and fires **one** `toast(…, 3)` on first latch only (no per-event
spam). While latched: further Tier-1 events just refresh the key list;
Tier-0 absorbs/merges continue. Never auto-clears — not on re-focus, not
if the other tab writes back the lastSeen value (conservative; a "revert"
is indistinguishable from coincidence). Only reload clears it.

**Focus revalidation (backstop):** on `window` `focus` and on
`visibilitychange` → visible, re-read Tier-1 keys (+ survival day/report)
and `latchDiverge` any whose raw string ≠ `lastSeen`. Covers storage
events delayed/dropped for background tabs (notably iOS Safari — see
Risks) and writes from non-document contexts. Cheap: ≤5 `getItem`s on
focus. This complements, never replaces, the event listener.

## Banner spec (text/behaviour)

**Element:** dedicated `#diverge-banner`, JS-created beside the raid
banner pattern (`:4739-4759`) but **persistent and interactive** — the
raid banner auto-hides (`raidSay :4748-4755`) and is `pointer-events:none`
(`:4745`); divergence must do neither. Fixed, centred, width
`min(92vw,560px)`, `z-index:31` (above raid banner 30), `role="alert"`,
new key in `index.html` CSS or inline `cssText` like `raidBannerEl`.
Vertical placement: below the survival stack
(objective → `#toast` 172px → survival toast ~215px → raid banner 210px;
`index.html:105-114`, `game.js:4734-4738`) — i.e. `top: calc(262px +
env(safe-area-inset-top,0px))` in survival; in free-skate `#toast` sits
at 26% (`index.html:35`) transiently — overlap for ≤3s on first latch is
accepted, the persistent banner itself is the durable signal. Exact px
must be screenshot-checked at 390×844 (proof T6/T7), not trusted from
arithmetic.

**Exact text** (first latch; key list humanised and appended):

> **Saved in another tab — this tab is out of sync.**
> Rogersville changed in another tab or window (<keys>: e.g. "resources",
> "base layout", "gates", "site layouts", "survival day"). Saving from
> this tab is paused so it can't overwrite that progress. Records
> (best score, challenges, photo spots) still merge automatically.
> Tap **Reload to sync** — unsaved changes in this tab will be lost.

Button: `Reload to sync`, full-width, `min-height:44px` (phone rule;
`.panel button` precedent `index.html:91-92`), handler
`location.reload()`. **No dismiss/× in S** — dismissing would be a lie:
the tab stays diverged. Ignoring the banner and keep riding is the
intended escape (writes blocked, play continues in memory).

**Behaviour on latch:** no pause forced (player may be mid-run; the
existing `visibilitychange` pause `:4079` is untouched), no auto-reload,
no base/loot mutation. The banner is the *only* change to the single-tab
experience — and in a true single tab it never appears (own writes fire
no event; focus revalidation compares against own `lastSeen`).

## Latch semantics — should a stale tab stop saving? Yes, per key class

| Class | Writes while latched | Why |
|---|---|---|
| Tier 0 records (`best`, `challenges`, `photo`, `rider`) | **Continue** (merge-on-write) | Commutative; blocking loses legit records and gains nothing. |
| `rsw.survival.v1` | **Blocked** (`saveSurvivalStore` returns false, writes nothing) | Day/emptied/report merges are safe only against a *current* tab; a latched tab's day is stale by definition. (Its same-day union/max cases are handled by S3 merges *before* any latch — i.e. when the other tab's write was absorbable, there is no latch at all.) |
| Wallet / gates / sites (`saveInventory`, `saveGateState`, `saveSiteArchives`) | **Blocked** (return false pre-`setItem`) | Whole-object writes from stale caches are exactly the corruption being prevented. Existing false-paths already fail-visible (`noteSaveOutcome(false)` save-line `:4233-4239`; grant rollback `:4373-4377`; steal/death rollback `:4833-4836, :4851-4855`). |
| Base layout (`base.save()` module-internal) | **Blocked via storage proxy** (below) | The module saves inside tryPlace/remove/rotate/reset — shell entry-guards alone can't cover every path. |

**Enforcement points (all must be guarded; the proxy is the backstop):**

1. **Entry guards** (primary, player-visible refusal): top of
   `basePlaceAt :4396`, `baseRemoveSelected/baseRemoveAt :4450-4457`,
   `repairSelectedPiece :4655`, `setGateOpen :4612`, `switchSite :4952`
   (+ `cycleSite`), `resolveRaidNight :4864`, and the haul transfer in
   `syncHaulToInventory :4354` (before `grantResources :4366` — otherwise
   the cross-key composite "emptied locked, credit rolled back" from
   multitab.md recurs). Guard action: `toast('Out of sync — reload to
   sync before building', 2.5)` + `sound('build-error')` (existing
   refusal idiom `:4398`) + return the function's existing failure shape
   (`{ok:false}` / `false`).
2. **Saver guards:** `saveInventory :4240`, `saveGateState :4481`,
   `saveSiteArchives :4505`, `saveSurvivalStore :4318` — first line
   `if (storageDiverged) { noteSaveOutcome(false); return false; }`
   (survival saga: its non-Tier-0 callers ignore the return and proceed
   in memory — correct: storage is protected, play continues stale
   until reload, banner says so).
3. **Storage proxy (backstop):** pass a guarded storage to
   `createBaseSystem` instead of raw `localStorage :5225`:
   `{ getItem: k => localStorage.getItem(k), setItem: (k,v) => { if (storageDiverged) throw new Error('storage diverged'); localStorage.setItem(k,v); }, removeItem: k => localStorage.removeItem(k) }`.
   Throwing is deliberate: `base.save()` catches and emits the storage
   error (`base.js:424-427`), the shell counter increments
   (`:5229`), and the existing D6 no-charge/no-refund paths
   (`:4405-4409, :4669-4677, :4795`) already handle "piece didn't
   persist" honestly. Module-internal saves (place/remove/rotate/reset,
   prune `:4552` via shell saver) are covered with zero `base.js` edits.

**What latched play loses (accepted, banner-worded):** survival progress
(haul banked, emptied locks, day advance) and any in-memory layout/wallet
edits made in the stale tab are discarded on reload — haul inventory is
never persisted except via the emptied lock, so there is nothing honest
to salvage in S. Records survive via merge. This tradeoff is the spec's
core: **lose the stale tab's unmergeable progress loudly, never silently
corrupt the fresh tab's.**

**When lane M lands**, `rsw.inventory.v1` leaves Tier 1 (delta writes
absorb/commute) and the latch shrinks to base/gates/sites/survival;
**when lane L lands**, the leader lock replaces latch+merge for writes
and this banner becomes the follower's "view-only" surface. S must not
preclude either: keep `storageDiverged`/`divergedKeys` as the single
named seam.

## Top risks

1. **iOS Safari storage-event delivery (phone is the primary target).**
   Two same-origin tabs share `localStorage`, but event delivery to
   background tabs on iOS Safari is historically delayed/unreliable.
   Mitigation in-spec: focus/visibility revalidation (S5) latches on
   return even if the event never arrived. Proof T7 is a hard phone gate
   — a desktop-only pass proves nothing here (repo rule).
2. **False-positive latch from non-player writers.** Any other context
   on the origin writing Tier-1 keys latches the game tab: the QA page
   `web/base_test.html:141` binds the *real* `rsw.base.v1`, devtools
   probes (`__rsw.grantResources :5258`, `baseReset :5266`) in a second
   page, another harness page. The banner is truthful (the key *did*
   change) but will annoy QA. Accepted for S; documented unsupported
   combo: test page + game tab same origin. (Never watch
   `rsw.base.test.expect` — different key, no latch.)
3. **Banner/HUD overlap at 390×844.** Toast, raid banner, survival
   objective/toast stack and the new banner compete for the top-centre
   (raid `top:210px game.js:4742`, survival `#toast` 172px
   `index.html:114`). Wrong px = banner hidden behind the raid banner or
   covering the objective. Screenshot gate in T6/T7; do not ship on
   arithmetic.
4. **Merge RMW is synchronous but not transactional.** Fresh-read→merge→
   `setItem` cannot interleave with the other tab's *event loop*, but an
   OS pre-emption between the adjacent `getItem`/`setItem` lines is a
   residual window (multitab.md). Probability negligible; true fix is
   L (locks/IDB tx). Do not add locking theatre to S.
5. **QA fixture breakage from monotonic day (S3).** `probe
   setSurvivalDay :5250-5254` can jump the in-memory day *backwards*;
   today a backward `saveSurvivalStore({day, emptied:[]})` lowers the
   stored day and `startSurvivalMode :5905-5908` refill-clears on
   mismatch. Under never-regress-day, a stale-day patch is dropped — a
   fixture relying on backward-save to reset will silently not reset.
   Fixtures must seed storage directly (they already do for presets);
   call this out in the patch landing, and cover it in T4's backward-patch
   leg.
6. **Record-toast truthfulness beyond `finishRun`.** `rememberBest`
   callers (`:5802, :5979, :6010`) and any "New best" copy keyed off
   `state.best` pre-merge must read the *post-merge* value (S1a makes
   `saveBest` adopt merged into `state.best` before returning — audit
   each display site `:5852/:6025/:6053/:6058` in the patch; they are
   correct iff they read `state.best` after `saveBest()`, which all
   current sites do).
7. **Reload data-loss surprise.** A player who builds for minutes in a
   background tab, returns, reads the banner and taps Reload loses that
   work (by design — banner says so in plain words). The alternative
   (keep saving) corrupts the other tab silently. If playtest shows the
   banner firing in normal single-device use (e.g. Safari restoring a
   duplicate tab), revisit: that is a T7 finding, not a reason to drop
   the latch pre-emptively.

## Slice order (S1→S5, dependency order)

1. **S1 — `rsw.best` + `rsw.challenges` merge-on-write** (S1a/S1b).
   Smallest, no listener yet; immediately stops record regression/loss
   even with the banner absent. Proof T1–T2.
2. **S2 — `rsw.photo.v1` merge** (parser extraction, union/max/OR,
   completion guard). Proof T3.
3. **S3 — `rsw.survival.v1` field merges** inside `saveSurvivalStore`
   + the two consume-token callers. Proof T4.
4. **S4 — `storage` listener + `lastSeen` + Tier-0 absorbs + rider
   remote-apply.** No visible behaviour change yet (absorbs are silent);
   proves the event plumbing and snapshot bookkeeping. Proof T1–T4
   re-run with absorbs active (cache convergence without reload).
5. **S5 — Tier-1 latch + banner + entry/saver guards + storage proxy +
   focus revalidation.** The user-visible slice; smallest blast radius
   last, on top of proven merges. Proof T5–T7.

Each slice lands independently shippable: S1–S3 are pure writer changes
with zero UI surface; S4 is invisible; S5 is the only slice that can
show the banner. Do not reorder S5 before S1–S3 — a banner latching on
*mergeable* keys while records still regress would be the worst of both.

## Proof bar (two-page same-context scenarios T1–T7)

Harness shape (unchanged from multitab.md): **one browser context, two
pages** (same-context pages share `localStorage`; separate contexts are
isolated and prove nothing). Drive via `window.__rsw` probes
(`state :5353`, `chalSet :5360`, `photoTour :5361`, `grantResources
:5258`, `basePlaceAt :5235`, `setSurvivalDay :5250`, `survivalStore
:5248`, `setRiderVariant :1250`) + preset storage fixtures; assert on
storage dumps, a fresh third page load, and banner DOM state
(`#diverge-banner` display/text — expose `__rsw.storageDiverged()` /
`__rsw.divergedKeys()` in S5 for the harness). Photo stamps need the
player at a station (`photoTourStampCheck :1309-1336` is proximity-only)
— the harness's existing goto/teleport fixture is a precondition for T3;
if none exists, seed `visited` presets and stamp the final spot. No
claim ships on desktop evidence alone for the phone — T7 is the gate.

| # | Scenario (seed → act in A → act in B → assert) | Proves |
|---|---|---|
| T1 | `rsw.best=1000` both tabs → A banks 1200 → B banks 1100 → storage = **1200**; B's title/over best shows 1200; B shows **no** "New best" for 1100. Then A (no reload) focus event/absorb already shows 1200. | S1a max-merge + truthful record |
| T2 | Both stale `rsw.challenges={}` → A `chalSet('grind',50)` → B `chalSet('kickflip',3)` → storage has **both** ids; B's challenge menu (absorb, no reload) shows grind best 50; neither tab re-pays a completion bonus. | S1b per-id max + absorb |
| T3 | Both stale empty photo → A stamps spot 1, B stamps spot 2 → storage `visited=[1,2]`. Seed both `visited=[1..9]`, unlocked=false → A stamps 10, B stamps 10 → storage: all 10 visited, `cosmeticUnlocked=true`, `tourRuns` incremented **once**; B's run set still requires its own 10 stamps for the `photoTour` bonus (no free completion). | S2 union/max/OR + completion guard |
| T4 | Both tabs same survival day D → A loots crate 0 (`emptied=[0]`), B loots crate 3 from stale loot → storage `emptied ⊇ {0,3}` (same-day union). A banks `objIndex` 3, B banks 1 → storage 3 (max). Stale-dawn leg: B (day D) writes `{day:D, emptied:[]}` after A advanced to D+1 with `emptied=[5]` → storage stays day D+1, `emptied=[5]`. Consume leg: A writes a day-D+1 report; B (stale) consumes with old token → report survives; A consumes with its own token → cleared. | S3 field merges incl. stale-dawn + consume-token |
| T5 | A places a base piece (or `grantResources`) while B open → B: Tier-1 latch fires, `#diverge-banner` visible with humanised key list, exactly one toast; B attempts place/repair/gate/haul-bank → refused with "Out of sync" toast, **storage unchanged** (dumps equal pre-attempt); B banks a photo stamp + challenge best meanwhile → both still merge into storage (Tier-0 unaffected). B taps Reload → fresh wallet/layout shown, latch clear, zero console errors. | S5 latch + guards + proxy backstop + banner |
| T6 | Single-tab regression: full boot → run → survival dawn → raid → quit, one page only → **zero** banners, zero `storageDiverged`, zero console errors; banner screenshot at 390×844 in survival *and* free-skate showing no overlap with objective/toast/raid banner. | No false positives; layout |
| T7 | Phone Safari 390×844 (repo primary target): two tabs same origin → change rider in A, B swaps live on absorb (no banner); A grants resources → B latches on event *or* on focus-return (either acceptable, record which), banner ≥44px button tappable, build refused, records still merge. Desktop two-window pass does not substitute. | S4/S5 on the real target; Risk 1 verdict |

Skipped by construction (cloud/light): no browser run this pass — every
outcome above is asserted from the write paths traced in the audit table,
not exercised. T1–T2 need no new probes; T3 needs the harness goto
fixture; T4's consume leg needs the S3 token change to exist before it
can pass (today it fails by design — that failure is the regression
test). Wallet/base merge proofs (multitab T4/T5/T7) stay with lanes M/L
and are **not** claimed by S: under S, T5's latch-refusal is the pass
condition, full convergence is not.

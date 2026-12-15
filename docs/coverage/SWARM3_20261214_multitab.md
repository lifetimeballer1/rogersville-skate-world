# SWARM3 2026-12-14 — Multi-tab / multi-context behaviour audit

> Cloud/light lane: static audit only — no browser, no code edits. Sources via
> junction `rogersville-world`, game HEAD `93fc92e` (verified this pass:
> `git rev-parse --short HEAD` → `93fc92e boss batch1…`; line refs below are
> `93fc92e` anchors, re-grep by symbol when patching). Extends
> `SWARM3_20261214_besthist.md` Risk 6 (multi-tab RMW loss, accepted for
> history) and `SWARM3_20261214_saves.md` Risk 2 (cross-key writes
> non-atomic) to **all** `rsw.*` writers. Two tabs/windows of the same origin
> share one `localStorage`; every writer below was found, none excluded.

## Verdict: FAIL for simultaneous two-tab play — silent divergence, economy-relevant

**Single-tab-at-a-time is the only supported contract today; nothing in the
code enforces or even detects a second context.** Every store is loaded once
into a tab-global at boot (`state.best`, `chalBest`, `photoLife`,
`inventory`, `gateOpenBySite`, base `pieces`) and later written back whole
from that stale cache. There is **no** `storage`-event listener, **no**
`BroadcastChannel`, **no** `navigator.locks`, and no `pagehide` flush
anywhere in `web/game.js` / `web/base.js` (grep-verified; the only
cross-tab-adjacent hook is `visibilitychange` pausing a hidden tab,
`game.js:4079-4081`, which reduces — does not remove — overlap: two visible
windows on desktop, or a test page + game page, still race freely).

Consequences are worse than the besthist lane's accepted cosmetic loss:

- **Monotonic records can regress**: `rsw.best` can go *down* in storage
  (tab with the lower stale base overwrites the higher bank); challenge
  bests and photo stamps vanish wholesale, not per-entry.
- **The wallet is a lost-update surface**: a charge, refund, grant, raid
  steal, or death penalty computed against a stale wallet silently erases
  the other tab's wallet write — free builds/repairs and undone penalties
  fall out of ordinary interleavings, not exotic timing.
- **The base layout is whole-object last-writer-wins**: pieces placed,
  removed, rotated, repaired, or raid-damaged in one tab are resurrected or
  erased by the other tab's next `save()`, while its wallet half may stick.
- Cross-key actions (place = `rsw.base.v1` + `rsw.inventory.v1`; raid =
  damage + steal + `rsw.survival.v1` report + site archive) interleave
  freely, so even the *surviving* half of an action can be the wrong half.

Sole partial mitigation in-tree: `saveSurvivalStore` (`game.js:4318-4334`)
re-reads fresh and merge-writes its patch, and `archiveActiveSite`
(`:4508-4516`) re-reads the archives before writing — disjoint-field /
disjoint-site updates survive. Same-field and whole-snapshot races remain
everywhere (table below). Risk appetite call for the boss: until at least
the S slice lands, **two tabs open = unsupported, save at your own risk** —
and the game should say so (banner) rather than diverge silently.

## Glossary (6)

- **RMW race** — read-modify-write race: tab reads a value, computes locally,
  writes back later from its stale copy; the other tab's intervening write
  is overwritten unseen.
- **Last-writer-wins (LWW)** — with whole-value writes and no merge, the
  final `setItem` for a key decides the stored value, whatever it overwrites.
- **Lost update** — an LWW outcome where a *different* field/entry/action
  than the writer touched is erased (e.g. tabs improving different
  challenges; the second write keeps only its own).
- **Cross-key non-atomicity** — one player action spanning several keys
  (layout + wallet; damage + steal + report) persists its halves in
  separate writes, so tabs (or a crash) can keep either half alone.
- **Storage event** — browser event fired in *other* same-origin documents
  when a key changes; the platform's built-in cross-tab invalidation hook.
  Absent here: no tab is ever told another tab wrote.
- **Leader tab** — exactly one context holds write authority (e.g. via the
  Web Locks API); followers must not write, only observe or wait.

## Per-store race table (all `rsw.*` writers, HEAD `93fc92e`)

Load = where the tab-global is seeded (once, at boot / first survival
entry). Write = every `setItem` path found by grep. "Fresh read?" = does the
writer re-read storage immediately before writing?

| Store | Load (cached) | Writer(s) | Fresh read? | Two-tab race outcome | Sev |
|---|---|---|---|---|---|
| `rsw.best` (scalar int) | `loadBest` `game.js:121-128`, seeded `:6991` into `state.best` | `saveBest :130-132` via `rememberBest :138-145` and inline `finishRun :6041-6046` | **No** — writes cached `state.best` | **Regression**: A banks 1200, B (stale base 1000) banks 1100 → storage drops to 1100. Monotonicity is per-tab only. Run-over toast in B also celebrates a non-record. | MED |
| `rsw.rider` (`A`–`E`) | `loadRiderVariant :935-944` | `saveRiderVariant :941-942` via `swapRiderVariant :1198-1199` | No (scalar, no RMW) | Benign LWW preference: last click wins; other tab keeps its rider until reload. No data loss beyond the choice itself. | LOW |
| `rsw.challenges` (`{id:number}`) | `loadChalBest :1272-1281` → `chalBest` | `saveChalBest :1278-1279` via `chalSet :1354` (only when `nv >` cached best) | **No** — whole object | **Lost update, cross-id**: A improves `grind`, B improves `kickflip` from the same stale object; B's write erases A's `grind` even though ids differ. Same-id: lower-but-above-stale value overwrites higher. Bonus already paid in-tab, so the *record* silently regresses after reload. | MED |
| `rsw.photo.v1` | `loadPhotoTour :1288-1306` → `photoLife` | `savePhotoTour :1303-1304` at `:1321` and again `:1327` (completing stamp) | **No** — whole object | **Lost update**: A stamps spot 1, B stamps spot 2 from stale `visited`; second write drops spot 1. `tourRuns`/`cosmeticUnlocked` (★) regress the same way; the double write on completion widens the window. Needs union-merge, not max. | MED |
| `rsw.inventory.v1` (wallet) | `loadInventory :4244-4257`, once at `:5215` → global `inventory` | `saveInventory :4240-4242` from: haul grant `grantResources :4336-4341` (via `syncHaulToInventory :4366`), place charge `:4411-4412`, remove refund `:4439-4441`, repair `:4679-4680`, raid steal `:4832-4833`, death penalty `:4850-4851` | **No** — whole object from stale global | **Lost update / free actions**: affordability (`canAfford :4389-4391`) and every delta read the stale wallet. B spending/grants/refunds overwrite A's charge/refund/steal/penalty unseen → erased charges (free build/repair), erased steals & death penalties, lost haul credits. In-tab failure rollbacks (`:4373-4377, 4833-4836, 4851-4855`) cannot see cross-tab overwrites. | **HIGH** |
| `rsw.survival.v1` | `loadSurvivalStore :4299-4314` (fresh at survival entry `:5900`) | `saveSurvivalStore :4318-4334` (merge-write: fresh `loadSurvivalStore()` at `:4319`, patch fields, `setItem :4332`); callers: haul/day `:4382`, dawn `:5908, :6076, :6440`, report/consumption `:4909, :5944, :6460`, death `:6075-6076`, objIndex `:6891` | **Yes** — best pattern in tree | Disjoint fields survive (day patch vs report patch). **Same-field LWW remains**: `emptied` is replaced wholesale from tab-local loot (`:4382`) → A's emptied crates respawn if B's patch lacks them (re-farmable loot); `objIndex` regresses (A banks 3, B writes 1 at `:6891`); report consumption (`:5944`) can clear a report the other tab just wrote; both tabs can resolve the same raid night (`resolveRaidNight :4864`, `raidAutoResolved` is per-tab) → double damage/steal attempts, one report wins. Residual: fresh-read→write is one synchronous block, so interleaving needs OS pre-emption mid-function — negligible vs the same-field logic races. | HIGH |
| `rsw.base.v1` (active layout) | `base.load()` `base.js:440-477` at boot `game.js:5281` (boot peek of `siteId` only, `:5274`) → module `pieces` | `base.save() base.js:419-422` (whole `serialize()`) from place `:496`, remove `:525`, rotate `:547`, reset `:482`; shell: repair round-trip `:4668-4670`, `switchSite` `:4960, :4979`, raid damage via `applyBaseDamage` (`:4897`) | **No** — blind whole-layout write | **Whole-layout LWW**: A places/removes/damages from snapshot α, B from stale β; last `save()` resurrects erased pieces / deletes the other's new piece / undoes raid damage or a repair. Wallet halves (below) may still stick, decoupling "piece exists" from "was paid". | **HIGH** |
| `rsw.base.sites.v1` (archives) | `loadSiteArchives :4498-4504` (fresh per call) | `archiveActiveSite :4508-4516` (fresh read → `arch[site.id]=serialize()` → `saveSiteArchives :4505-4506`); called `:4910, :4956, :5166` | **Yes** (per archive op) | Other sites' archives survive; **same-site LWW**: both tabs archive site X from divergent layouts, one layout silently lost. `switchSite :4952-4984` (archive → select → load archive → `base.save()`) is a 4-step non-atomic flow: B building on the old site during A's switch gets archived/restored at stale points. Archive write failures still swallowed (`:4506`). | MED-HIGH |
| `rsw.base.gates.v1` | `loadGateState :4485-4491` at `:5216` → `gateOpenBySite` | `saveGateState :4481-4483` via `setGateOpen :4612-4618`; prune-on-rebuild `:4547-4552` | **No** — whole map from boot cache | A opens gate 1, B opens gate 2 (same site): B's write loses gate 1. Stale tab may also prune (`:4550-4552`) gates the other tab just opened, evaluating against its stale piece list. Defence consequence is immediate (open gate = no collider) in the writing tab, invisible in the other. | MED |
| `rsw.inventory.v1.bak` | — (quarantine copy) | `loadInventory :4256` on corrupt wallet | — | Not a live store; noted for completeness. Two tabs hitting corruption race the same `.bak` slot — evidence loss only. | LOW |
| `rsw.besthist.e3` *(spec only, not in code at HEAD)* | spec: `loadBestHist` at boot (besthist §Loader) | spec: `appendHistClose`/`saveBestHist` at the 3 closes | Spec: no (in-memory `bestHist`) | As accepted in besthist Risk 6: concurrent closes lose an entry to LWW. Acceptable **only** while history stays display-only and no best is ever derived from it. If bestsplit's proposed per-bucket scalar keys land, they inherit the `rsw.best` regression race unless saved as `max(fresh, local)` (see S slice). | LOW* |
| `rsw.base.test.expect` *(test page)* | `web/base_test.html:246` | `web/base_test.html:139`; page also binds real `rsw.base.v1` via `createBaseSystem({storage: localStorage}) :141` | — | A second *kind* of context on the same origin: QA test page open beside the game is a racing writer for the real base key. Any two-context proof must use throwaway origins/keys or accept this. | MED (QA hygiene) |

Not stores: `window.__rsw.*` (per-document only, invisible cross-tab — which
is itself the point: probes and HUDs in tab B know nothing of tab A);
survival haul contents, health/needs, player/run state (never persisted,
die with their tab — but see cross-key farm race below).

## Cross-key composite races (the saves-lane hazard, multi-tab form)

Single-tab, these are already "not atomic" (saves.md Risk 2). Two tabs turn
"crash between halves" into "ordinary interleaving between halves":

1. **Place** (`game.js:4396-4417`): `base.tryPlaceAt` persists the piece
   (`base.js:496`) *before* the wallet charge (`:4411-4412`). If tab B does
   any wallet write (grant/refund/spend from its stale wallet) between A's
   charge and B's write, A's charge is erased while A's piece stands →
   **free piece**. Reverse order (B's layout write after A's) → piece gone,
   charge kept → **paid-for-nothing**. Either half alone is a wrong world.
2. **Haul→wallet** (`:4366-4382`): grant writes wallet, then
   `saveSurvivalStore({emptied})` locks the crates. B's stale-wallet write
   erases A's credit while A's `emptied` patch (fresh-read merge) sticks →
   **loot gone, credit gone**. B's stale-`emptied` patch overwriting A's
   (`:4382` replaces the array) → **loot respawns, credit kept** = farm.
3. **Raid night** (`:4897-4910`): damage persists via base save, steal via
   wallet (`:4832`), report via survival merge-write, archive via
   sites — four writes, two tabs can each run the whole sequence against
   divergent snapshots. Outcomes compose arbitrarily: damage undone by B's
   stale layout, steal undone by B's wallet, report lost to B's
   consumption (`:5944`), archive overwritten same-site.
4. **Site switch** (`:4952-4984`): archive→select→load→save across three
   keys with a live other tab building meanwhile; the other tab's next
   `save()` writes its old-site layout into `rsw.base.v1` under the new
   site's context (module `siteId` guard is per-load, `:460-463`, not
   per-save).

## Top 5 risks

1. **Wallet lost-update → free builds / erased penalties (HIGH).** Most
   probable economy break: it needs only *any* second-tab wallet write
   between a charge and reload (grant in background tab suffices). Invisible
   until the player notices resources that shouldn't exist.
2. **Base layout resurrection/erasure (HIGH).** Whole-layout blind writes
   (`base.js:419-422`) mean the second tab *actively undoes* the first tab's
   building, repairs, removals, and raid damage. Colliders rebuild from the
   stale layout, so play in tab B collides with ghosts (or misses walls)
   relative to storage.
3. **Duplicate raid resolution + survival same-field LWW (HIGH).** No
   cross-tab raid lock: two tabs at raidNight both resolve (`:4864-4913`);
   `emptied`/`objIndex`/`lastReport` then LWW per field. Farmable crates or
   regressed objective progress are the player-visible forms.
4. **Lifetime records regress (MED).** `rsw.best` storage value can decrease;
   challenge/photo gains from one tab vanish when the other tab next writes.
   This is the besthist-accepted loss generalized — but best/challenges are
   *authoritative* records, not display-only history, so acceptance does not
   transfer.
5. **Silent divergence reads as corruption (MED).** With no storage-event
   handling, tab B happily plays hours on a stale world and then clobbers
   tab A. To the player this is indistinguishable from save corruption, and
   to QA it contaminates every fixture (a stray second page/window — or the
   `base_test.html` context — rewrites the keys under test). The
   `visibilitychange` pause (`:4079`) hides the common same-device case;
   side-by-side windows defeat it.

## Slices (S/M/L, in dependency order)

### S — merge-on-write for monotonic/union stores + divergence banner (hours)

1. **Re-read-then-merge writes**, generalising the existing
   `saveSurvivalStore` pattern (`game.js:4319`) to the stores whose merge is
   commutative: `rsw.best` → `max(fresh, state.best)`; `rsw.challenges` →
   per-id `max(fresh, local)`; `rsw.photo.v1` → union `visited`, `max`
   `tourRuns`, `OR cosmeticUnlocked`. Each becomes one synchronous
   fresh-read→merge→write block, which closes the race for all practical
   purposes (the other tab cannot interleave inside a synchronous JS block;
   residual OS-preemption window is documented, not chased). This also
   de-risks bestsplit's future bucket keys if they adopt the same form.
2. **Storage-event divergence banner** for the non-commutative stores
   (wallet, base, gates, survival same-field): listen for `storage` events
   on `rsw.inventory.v1` / `rsw.base.v1` / `rsw.base.gates.v1` /
   `rsw.survival.v1`; on event, toast + persistent HUD chip *"Changed in
   another tab — reload to sync before building/saving again"*, and latch a
   `diverged` flag that blocks further writes to those keys (fail-visible
   instead of fail-silent) until reload. Cheap, no behaviour change in the
   single-tab case, and converts data loss into a told-to-the-player pause.
   Auto-reload on event is **not** in S: discarding a mid-build in-memory
   layout is worse than a banner.
3. **`rsw.rider`**: optionally ride the same listener to swap the variant
   live (scalar, safe) — cosmetic, bundle only if free.

### M — delta wallet + write-authority plumbing (a build)

4. **Wallet as deltas against fresh storage**: express every writer as
   `applyWalletDelta({wood:-3})` = fresh-read → add delta (clamp ≥0 per
   resource, re-check affordability against the *fresh* value for charges)
   → write, synchronously. Grants, charges, refunds, steals and penalties
   then commute cross-tab instead of overwriting. Needs the charge/refund
   call sites (`:4411, :4440, :4679, :4832, :4850`, `grantResources :4336`)
   refactored to deltas — mechanical, no schema change.
5. **Base/gates/survival same-field**: per-piece patching is not well-defined
   (removals vs stale snapshots resurrect). M-step proper: gate the
   economy writes behind the divergence latch (S2) *plus* survival
   same-field merges (`emptied` = union, `objIndex` = max) in
   `saveSurvivalStore` callers that carry tab-local snapshots (`:4382`,
   `:6891`). Full base-layout merge is deliberately **not** attempted here.

### L — single-writer guarantee (leader tab / transactional store)

6. **Leader tab via Web Locks** (`navigator.locks.request('rsw-leader', …)`
   with feature-detect fallback): only the leader writes `rsw.*` wallet/base/
   survival keys; followers render read-only with a "tab B is controlling —
   this tab is view-only" banner, optionally mirroring via storage events.
   Correctness then rests on the lock, not merge commutativity. Watch:
   Safari support/version floor, lock-holder crash = lock released by the
   platform (good), leader hidden-tab throttling (pause already helps).
7. **Alternative/complement — one transactional home**: move wallet+base+
   sites+gates+survival into a single IndexedDB database with multi-store
   transactions per player action (place = one tx). This kills cross-key
   non-atomicity generally (crash *and* tab races), at migration cost.
   Do not do both 6 and 7 without a reason; pick by whether multi-tab
   support or crash-atomicity is the actual goal.

Explicit non-goals: server sync / accounts (no backend exists); CRDTs;
deriving any best from history (besthist invariant stands).

## Proof bar (two-context scenarios)

Harness shape: **one browser context, two pages** (same-context pages share
`localStorage`; separate contexts are isolated and prove nothing). Drive via
`window.__rsw` probes (`grantResources :5258`, `basePlaceAt :5235`,
`chalSet :5359`, `photoTour :5361`, `baseReset :5266`) and preset storage
fixtures; assert on storage dumps + a fresh third page load. No claim ships
on desktop evidence alone for the phone — T9 is the phone gate (repo rule).

| # | Scenario (seed → act in A → act in B → assert) | Proves |
|---|---|---|
| T1 | `rsw.best=1000` both tabs → A banks 1200 (`rememberBest` path) → B banks 1100 → storage = **1200** (S1 max-merge) / today: 1100 | Best regression closed |
| T2 | Both tabs stale `rsw.challenges={}` → A `chalSet('grind',50)` → B `chalSet('kickflip',3)` → storage has **both** ids | Cross-id lost update closed |
| T3 | Both stale empty photo → A stamps spot 1, B stamps spot 2 (drive player to stations or probe-set `photoLife`) → storage `visited=[1,2]`; completing in B after A yields ★ once | Photo union merge |
| T4 | Wallet 10/6/2 both → A places piece costing 3 wood (base+charge) → B `grantResources({wood:+5})` → storage wallet reflects **both** (12 wood) *and* piece present; today: charge erased (15) | Cross-key free-piece closed (needs M4; S2 latch must at minimum refuse B's write with banner) |
| T5 | Both tabs same layout → A places fence → B removes a *different* pre-existing piece → reload: **both** edits present or B was latched read-only with banner — never fence resurrected/erased silently | Base LWW contained (S2/M5, full fix = L6) |
| T6 | A loots crate 0 (`emptied=[0]`), B loots crate 3 from stale loot → storage `emptied ⊇ {0,3}`; A banks `objIndex` 3, B banks 1 → storage 3 | Survival same-field merges |
| T7 | Both tabs at raid night, same day → resolve in A (`runRaidNow :5243`) → resolve in B → exactly **one** damage application, one steal, one report in storage dumps; second resolve refused/latched | Duplicate-raid closure (L6 or latch) |
| T8 | S2/S3 behaviour: A writes `rsw.inventory.v1` while B open → B shows divergence banner, B's next build write is blocked, B reload clears latch and shows A's wallet; single-tab regression: zero banners, zero console errors | Storage-event slice, no false positives |
| T9 | Phone Safari 390×844 (repo primary target): two tabs same origin; change rider in A, reload B (rider follows); attempt a build in B after A changed wallet → banner/latch visible, ≥44px dismiss, no console errors | Phone gate; two-window desktop pass does not substitute |
| T10 | Leader slice (if built): open A+B+C → exactly one accepts builds; close leader → next tab takes over within one lock timeout; closing followers never frees the lock | L6 election correctness |

Skipped by construction (cloud/light): no browser run this pass — every
outcome above is asserted from the write paths traced in the table, not
exercised. T1–T3 today require no new probes; T4–T7 need the two-page
harness to exist (none in-tree today — `web/base_test.html` is single-page
and itself a racing context, table last row).

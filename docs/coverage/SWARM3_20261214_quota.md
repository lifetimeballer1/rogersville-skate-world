# SWARM3 2026-12-14 — Cross-key quota double-failure design

> Cloud/light lane: static audit + spec only — **no browser run, no code
> edits, diff snippets NOT applied**. Sources via junction
> `rogersville-world`, game HEAD `726782d` (verified this pass:
> `git rev-parse --short HEAD` → `726782d`). Extends
> `SWARM3_20261214_walletdelta.md` Risk 1 (cross-key quota
> double-failure, `:310-317`), `SWARM3_20261214_storbanner.md` (Tier-1
> latch — **spec only, not in tree at HEAD**: no `storage` listener, no
> `storageDiverged`, no storage proxy in `web/` today), and
> `SWARM3_20261214_saves.md` §§1–3. This doc designs quota handling for
> the two composite pairs — **wallet+base** and **survival+photo** —
> plus the two composites they actually hide (haul wallet+survival,
> stamp photo+challenges; see matrix note).

## Verdict: NO-GO silent, GO with preflight + compensation + P0 latch

`localStorage` has no multi-key transaction: a composite op is N
independent `setItem`s, and quota is one shared pool, so the failure
that blocks half B usually blocks the compensation for half A too
(walletdelta Risk 1). Today that lands badly in three ways, all
grep-verified below:

1. **Ignored wallet/survival results.** Place/remove/repair detect a
   failed *base* save (D6 counter) but only `noteSaveOutcome(...)` the
   wallet result — repair even toasts "Repaired" on wallet failure
   (`game.js:4698,4704`). Haul transfer ignores the `emptied` lock
   result (`:4399`); raid ignores the report result (`:4927`).
2. **Silent stores.** Photo/challenges/best/rider swallow every throw
   (`:1304,1279,133-135,942`) and the stamp toast still claims success
   (`:1331-1333`); gate toggle toasts "Gate open/closed" on save
   failure (`:4635,4639`).
3. **`.bak` is quota-fragile.** The batch1 quarantine copy
   (`:4273`) can itself throw on quota; the corrupt original survives
   that load, but the *next* starter-based wallet save overwrites it
   anyway — the copy that was supposed to save it may never exist.

Best achievable without a transactional store (lane L): **preflight**
refuse composites when storage is unusable/full, **ordered writes**
with the commit point last, **snapshot compensation** on the
healthy-storage path, and on double-failure a **latched, loud,
exportable degraded state** — never a success toast. Single-key writes
are treated as old-value-preserving on throw (platform behaviour to
verify on device, Proof T8); multi-key atomicity is explicitly not
claimed.

## Glossary (6)

- **Composite op** — one player action persisting ≥2 keys (place =
  `rsw.base.v1` + `rsw.inventory.v1`). Half-persisted = the bug class.
- **Commit point** — the last write of a composite; everything before
  it must be compensable or re-runnable. No write after it may fail
  silently.
- **Compensation** — undoing a persisted half (snapshot `load`+`save`,
  wallet debit-back, in-memory mirror rollback) when a later half
  fails. Assumes storage is healthy enough to undo.
- **Double-failure** — the compensating write fails too (same quota
  pool), leaving a persisted-but-unpaid / paid-but-unpersisted state
  that only a loud latch can make honest.
- **Quota latch** — session flag (distinct from storbanner's
  divergence latch): set on quota-class failure; blocks new
  composites, keeps play in memory, shows the P0 banner. Cleared only
  by a successful probe write.
- **Quarantine `.bak`** — copy of a corrupt/unknown-version raw under
  `<key>.bak` before any overwrite (`:4273`, wallet only today). It
  consumes the same quota it protects against.

## Pair-matrix audit (HEAD `726782d`, grep-verified)

Saver primitives: `saveInventory :4257-4260` (bool, notes outcome),
`saveSurvivalStore :4335-4352` (bool, most callers ignore),
`base.save() web/base.js:419-428` (bool; module-internal callers at
`:496,525` ignore it — shell detects via `baseStorageFailures`
counter, wired `game.js:5257`), `savePhotoTour :1303-1305` /
`saveChalBest :1278-1280` / `saveBest :130-136` (void, silent),
`saveGateState :4498-4501` (bool), `saveSiteArchives :4522-4524`
(void, swallowed), `archiveActiveSite :4525-4533` (returns site id
regardless of archive result).

### Pair A — wallet + base

| Op | Order today (file:line) | Base-half fail | Wallet-half fail (base ok) | Both fail |
|---|---|---|---|---|
| Place | `tryPlaceAt`→`base.save()` `base.js:496` (ignored), counter check `game.js:4422`; charge `:4428-4429` | Not charged ✓ (`:4423` toast) but piece stands **in memory** until reload | **Free piece on reload**; success sound/toast path `:4430` | Piece in memory only; reload clean — misleading session |
| Remove/refund | `removeSelected`→`save()` `base.js:525`; refund `:4456-4458` | No refund ✓ (`:4451`) but removal stands in memory; reload resurrects piece | **Refund toasted (`:4461`) but lost on reload** | As base-fail; refund correctly withheld |
| Repair | `load(data)`+`save()` `:4686-4688`, snapshot `:4683`; charge `:4697-4698` | Revert ✓ (`:4689-4695`) | **Free repair; "Repaired" toast still fires `:4704`** | Revert is in-memory `load` only — storage still old snapshot, consistent ✓ |
| Rotate | `base.js` save; counter→`noteSaveOutcome` `:4653-4656` | Single-key: in-memory rotation diverges from storage silently until reload | n/a | n/a |
| Gate toggle | `saveGateState :4635` (notes false) | n/a | **Toast "Gate open/closed" + collider change stand (`:4636-4639`); reload reverts** | n/a |
| Raid | damage base save `:4803,4813` (revert ✓) → steal wallet `:4851` (rollback ✓, `notSaved` in report) → survival report `:4927` **ignored** → sites archive `:4928` **swallowed** | Damage reverted ✓ | Steal rolled back in memory ✓, report says so (`:4301`) | Damage revert is in-memory; storage = pre-raid ✓ |
| Site switch | archive sites `:4974` **swallowed** → `selectSite :4991` → `load` → `base.save() :4978,4997` **ignored** | n/a | **Archive fail → old layout lost on switch-back. Base-save fail → in-memory new site, storage still old site; next save clobbers** | Switch claims success (`:5001`) over lost layout |

### Pair B — survival + photo (and the composites they hide)

Survival and photo **never co-write**: stamps are refused in survival
(`:1310`). They are paired here because both are silent-swallow
stores sharing the quota pool. The real composites are:

| Op | Order today | Fail A | Fail B |
|---|---|---|---|
| Haul transfer (survival+wallet) `syncHaulToInventory :4371-4399` | grant wallet `:4383` → decrement loot+`banked` `:4384-4389` → `saveSurvivalStore({emptied}) :4399` **ignored** → `lastHaulSeen` advanced `:4397` unconditionally | Wallet fail: rollback ✓ (`:4392`) **but emptied lock still saved `:4399`** — nodes locked, haul uncredited, and `:4397` strands the unspent haul (no retry until next delta) | Emptied fail: **wallet credited + crates respawn on reload = loot dupe farm** |
| Stamp (photo+challenges) `photoTourStampCheck :1309-1334` | mutate `photoLife` → `savePhotoTour :1321` (silent) → `chalSet :1323`→`saveChalBest :1354` (silent; bonus awarded `:1355-1357`) → if completed `tourRuns++`+`savePhotoTour :1326-1327` (silent) → success toast `:1331-1333` | Photo fail: spot/★ lost on reload, challenge best+bonus banked — ★ and challenge disagree | Chal fail: spot stamped, best/bonus lost on reload, paid in session. 2nd photo fail: `tourRuns` lost, spot kept |
| Dawn/day `saveSurvivalStore({day,emptied:[]}) :5936,6105,6469` **ignored** | — | Day/emptied revert on reload: dawn replays, nodes re-locked; `objIndex :6940` and report-consume `:5972,6489` fail similarly (consume-fail = report replays, benign) | Raid report fail (`:4927`): `raidAutoResolved` derives from stored report (`:5952`) — reload can **re-resolve the same raid** (double damage/steal) |

## `.bak` audit (batch1 quarantine, wallet only at HEAD)

`loadInventory :4261-4274`: absent → starter save (`:4264`); valid v1
→ adopt; corrupt/unknown-version → copy raw to `rsw.inventory.v1.bak`
(`:4273`), keep starter in memory, primary untouched *this load*.
Gaps under quota:

- **`.bak` write throws → next save destroys the original anyway.**
  Nothing records the failure; the first grant/charge/refund
  `saveInventory()` overwrites the corrupt primary with
  starter+mutation and the only copy is gone.
- **No skip-if-identical.** Every boot against a still-corrupt primary
  rewrites the same `.bak` raw — wasted quota churn exactly when
  quota is the problem, and a second tab can interleave the two
  writes.
- **No size cap, no restore path.** Raw is whatever sat in the wallet
  key (ours is <100 B, but a foreign/test writer on the origin can
  bloat it); `.bak` content is visible in no UI and would be lost on
  any future "clear saves" flow.
- **Unknown-version ≠ corrupt for quota purposes.** A future build's
  v2 wallet quarantined by this build is the *only* copy of newer
  data (walletdelta Risk 4). It must never be an eviction candidate.

No other key has a `.bak` at HEAD (grep: only `:4273`). Shadow backups
for survival/base/sites are saves.md M7 — proposal, not in tree; the
eviction policy below is written so it extends if they land.

## Handling spec (diff snippets NOT applied)

### 1. Discriminate failures; make every saver answer

```js
const isQuotaErr = e => !!e && (e.name === 'QuotaExceededError' || e.code === 22 || e.code === 1014);
let quotaLatched = false;            // distinct from storbanner's divergence latch
function noteSaveFailure(e, key) {   // single writer beside noteSaveOutcome :4250
  if (isQuotaErr(e)) latchQuota(key); else noteSaveOutcome(false);
}
```

- `savePhotoTour`, `saveChalBest`, `saveBest`, `saveSiteArchives`
  return `true/false` (additive; existing callers ignore safely).
- `archiveActiveSite` returns `false` when its archive write failed
  (today `:4531-4532` returns the id unconditionally).
- Every catch routes through `noteSaveFailure`; generic/unavailable
  errors keep today's "storage unavailable" save-line text, quota
  errors get the P0 path below. (Storbanner's future proxy throws a
  plain `Error('storage diverged')` — must not be mislabelled quota;
  give it a named error when S lands.)
- Boot probe (saves.md S5): one sentinel `setItem`+`removeItem` in
  try/catch at init; distinguishes *unavailable/private* from
  *works* before any composite runs. Note `storage: localStorage`
  (`:5253` area) is evaluated unguarded — referencing `localStorage`
  itself can throw where storage is blocked; probe must guard it.

### 2. Ordering guarantees per composite (commit point last)

| Op | Spec order | On mid-fail |
|---|---|---|
| Place/repair | Preflight (§4) → base save → wallet delta (walletdelta `walletTxn`) **[commit]** | Wallet fail → snapshot revert `load`+`save` (repair pattern `:4689`); revert fail → **double-failure latch**, piece/repair stands unpaid, P0 banner, in-memory wallet adopts fresh storage (never lies) |
| Remove | Base save → wallet refund **[commit]** | Base fail → restore piece in memory from snapshot (new; today it stands removed); refund fail → piece stays removed, refund queued as pending delta retried on next successful wallet save, toast "Removal saved — refund not saved" |
| Haul | **Emptied lock first** → wallet credit **[commit]** → only then decrement loot, `banked++`, advance `lastHaulSeen` | Emptied fail → no credit, haul untouched, retryable. Wallet fail → emptied stands, haul unspent + `lastHaulSeen` **not** advanced (fix `:4397`), next sync retries credit; reload in between loses the haul (not persisted by design) but not credited twice |
| Stamp | Mutate visited/unlock/`tourRuns` → **one** `savePhotoTour` → `chalSet` **[commit]** (completion computed from `photoRunVisited.size`, not from post-`chalSet` state — kills the second save `:1327`) | Photo fail → roll back `photoLife` mirror, skip `chalSet`, toast "Stamp not saved"; chal fail → roll back `chalBest` mirror + suppress ★/success toast (`:1331`), in-session bonus already awarded is per-run-only and dies on reload — acceptable, labelled |
| Raid | Damage (exists) → steal (exists) → report → archive; check report+archive results | Report fail → toast "Raid report not saved — tonight may re-resolve after reload"; archive fail → warn only (damage+steal already committed; re-running raid is the risk, banner covers it) |
| Switch site | Archive **[commit-for-switch]** → `selectSite` → load → base save | Archive fail → **abort before `selectSite :4991`**, toast "Couldn't archive this site — switch cancelled". Base-save fail → P0 warn, do not claim success |
| Gate | `saveGateState` → collider/toast | Fail → revert in-memory gate map + collider, toast "Gate change not saved" |
| Dawn/objIndex/report-consume | Single-key; keep a coalesced **pending survival patch** merged into the next `saveSurvivalStore` call | Fail → patch stays pending (day patch is absolute, so retry is idempotent); success clears it |

Success toasts/sounds fire only after the commit write verifies:
repair (`:4704`), gate (`:4639`), stamp (`:1331`), remove-refund
(`:4461`) are the known liars today.

### 3. `.bak` eviction policy

1. **Skip-if-identical:** `if (localStorage.getItem(key+'.bak') !== raw)`
   before writing — second boot costs zero quota.
2. **Unquarantined block:** if the `.bak` write throws, set
   `corruptUnquarantined = true`; `saveInventory`/`walletTxn` refuse
   to overwrite the primary until quarantine succeeds or the user
   exports + explicitly discards (P0 banner offers both). This closes
   the destroy-on-next-save hole without touching the `:4273`
   invariant.
3. **Never evict to make room for `.bak` except, in order:**
   `rsw.base.test.expect` (QA-only, disposable by definition) →
   a `.bak` whose primary now parses valid *and* has since saved
   successfully (superseded generation) → abort quarantine + latch.
   Never evict: any primary key, the active site's archive, or a
   `.bak` holding a higher version than this build supports.
4. **Cap:** skip quarantine above a size cap (wallet-class keys:
   64 KiB is generous) with a P0 warn; original stays untouched.
   If shadow `.bak`s land for base/sites (big payloads), keep exactly
   one generation and evict the previous only after a successful
   primary save.
5. **Real quota filler is ours:** `rsw.base.sites.v1` grows one
   archive per site unbounded (saves.md Risk 5). Cap archives
   (LRU by switch time, active site exempt) — but only behind the
   export offer in §5, never silently.

### 4. Preflight (shrinks the double-failure window)

Before any composite: if `quotaLatched`, refuse with the P0 toast
playbook. Otherwise estimate headroom — `navigator.storage.estimate()`
where present, else sum `key.length+value.length` over `rsw.*` keys
as a conservative proxy — and compare against the composite's
payload sizes (`JSON.stringify(...).length`). Below headroom →
refuse *before mutating anything*: "Storage full — export your save
or free space, then retry." The sentinel probe (§1) covers the
unavailable/private case. Residual window (quota fills between
preflight and commit, e.g. another tab writes) is what compensation
+ latch are for; preflight makes it rare, not impossible. Thresholds
must be device-verified (Safari reports estimates inconsistently) —
ship the probe-for-writability first, headroom numbers second.

### 5. User messaging (P0) and recovery — export before wipe

- **First quota failure or double-failure per session:** persistent
  `#quota-banner` (`role="alert"`, z above raid banner, ≥44px
  buttons, phone-stacked per storbanner banner rules), exact copy:

  > **Storage full — Rogersville is NOT saving.**
  > Your last change may only exist in this tab. Export your save
  > now, then free space (clear other site data / test data) and
  > tap Retry. Building, looting and photo stamps are paused
  > until storage works again.

  Buttons: **Export save** · **Retry save**. Dismiss × allowed
  (unlike the divergence banner) but the save-line stays
  "✗ Not saved" and composites stay refused — dismiss must not
  pretend otherwise. Transient per-op toasts keep today's honest texts
  ("Placement not saved — not charged" `:4423` etc.) for
  non-quota failures.
- **Export (new, spec):** enumerate `localStorage` keys with prefix
  `rsw.` (including `.bak`), dump raw strings to one JSON blob,
  download via `Blob`+`a.download` (precedent `:5362`) with
  copy-to-clipboard fallback. This is the *only* sanctioned
  recovery for a quarantined/unquarantined corrupt save.
- **Wipe/eviction rule:** no eviction, reset, or "discard corrupt
  save" action runs before the export offer has been shown and
  either tapped or explicitly skipped by the user in that dialog.
  There is no wipe path in-tree today (no `removeItem`/`clear()` in
  `game.js`) — this rule binds the future eviction/reset code, and
  the browser clearing site data entirely is exactly the loss
  export prevents.
- **Restore (future slice):** import validates the blob, confirms
  overwrite-all, writes raws back, reloads. `.bak` restore button
  appears only when primary is corrupt/absent and a `.bak` exists;
  restoring writes `.bak` raw to primary *after* an automatic
  export prompt.

## Top risks

1. **Double-failure compensation (HIGH).** Place/repair persisted
   half stands unpaid when revert also fails. Preflight narrows it;
   latch+banner make it honest; only lane L (transactional store)
   removes it. Never claim atomicity in patch notes.
2. **Lying success toasts (HIGH, cheap fix).** Repair/gate/stamp/
   refund toast success on failed saves today (`:4704,4639,1331,4461`)
   — under quota the player is actively misinformed, worse than the
   data loss. Gate every success toast on the commit result.
3. **Unquarantined `.bak` cascade (HIGH).** Quota-failed `.bak` +
   next starter save = permanent loss of the corrupt original, the
   exact data batch1 exists to protect. §3.2 block is mandatory
   before walletdelta M3 lands compensation on top.
4. **Sites-archive growth is the realistic quota source (MED).**
   Our keys are otherwise tiny (wallet <100 B, ≤64 pieces/site,
   report capped 50×500 chars `:4287`); `rsw.base.sites.v1` is the
   unbounded one, and its failure is swallowed (`:4523`) while
   switch proceeds (`:4974`). Abort-on-archive-fail + capped LRU.
5. **Private-mode misclassification (MED).** Safari private mode
   throws on *every* `setItem` (and possibly on `localStorage`
   access itself, `:5253`); labelling it "storage full" sends the
   player to free space that isn't the problem. Discriminator
   (§1) + probe must separate unavailable from quota; device proof
   T8.
6. **Mixed-version tabs (MED, operational).** Pre-M/pre-quota tabs
   whole-write over post-fix state; a quota-latched tab beside a
   stale tab still gets overwritten. Reload-all-tabs note must ride
   the patch (walletdelta Risk 3); fix is deployment, not code.
7. **Browser eviction is outside app control (MED).** Safari can
   purge origin storage (ITP-style) with no `setItem` error at all —
   next boot looks like first run. Export (§5) is the only
   mitigation; do not promise permanence anywhere in UI copy.

## Slice order (composes with S/M, does not reorder them)

| Step | Content | Why here |
|---|---|---|
| Q0 | `isQuotaErr` + `noteSaveFailure`, saver return values (`savePhotoTour`/`saveChalBest`/`saveSiteArchives`/`archiveActiveSite`), boot sentinel probe | Additive plumbing; zero behaviour change; everything else reads these |
| Q1 | P0 `#quota-banner` + Retry, success-toast gating (repair/gate/stamp/refund), save-line visible outside build mode | Stops the lying; cheapest player-trust win |
| Q2 | `.bak` hardening: skip-if-identical, size cap, `corruptUnquarantined` write-block | Must precede walletdelta M1 (parser extraction inherits this seam) |
| Q3 | Composite ordering: haul emptied-first + `lastHaulSeen` gate, stamp single-save, switch abort-on-archive-fail, gate revert, survival pending-patch retry, place in-memory revert | The matrix fixes; lands with/after walletdelta M3 compensation |
| Q4 | Preflight headroom (estimate/char-sum) refusing composites before mutation | Needs Q0 probe + device numbers; refusal UX from Q1 |
| Q5 | Export/import + `.bak` restore + sites-archive LRU cap behind export offer | Recovery path; UI-heavy, phone-gated |

Explicit non-goals: multi-key transactions, retry queues beyond the
survival pending patch + refund delta, auto-eviction of primaries,
quota simulation in production code (harness-only).

## Proof bar (quota-stub scenarios)

Harness shape (unchanged from multitab/storbanner/walletdelta):
**one browser context, two pages** sharing `localStorage`; quota
legs stub `Storage.prototype.setItem` **in one page's realm only**
(per-key + Nth-call selectors, throwing a `QuotaExceededError`-named
error), other page unaffected — ideal for the mixed-version leg.
Drive via `window.__rsw` probes; assert on storage dumps, third-page
reload, banner DOM, and toast text. Stubs prove logic; T8 proves
device.

| # | Scenario | Proves |
|---|---|---|
| Q-T1 | Place: (a) wallet-only throw → piece reverted on third-page load, wallet unchanged, no success toast; (b) wallet throw **and** revert throw → piece stands on third page, `quotaLatched`, P0 banner exact text, save-line "Not saved" | §2 place row, double-failure honesty |
| Q-T2 | Repair: wallet throw → no "Repaired" toast (`:4704` gated), third page = pre-repair hp, full wallet. Remove: refund throw → piece gone, "refund not saved" toast, pending refund lands after un-stub + next wallet save | §2, Risk 2 |
| Q-T3 | Haul: (a) emptied-save throw → zero wallet credit, haul inventory + `lastHaulSeen` unchanged, retry after un-stub credits exactly once; (b) wallet throw after emptied ok → haul still unspent in memory, next sync credits, third page: emptied locked, wallet credited once, no dupe after reload+re-loot | §2 haul row (dupe + strand fixes) |
| Q-T4 | Stamp matrix, 3 legs: photo throw / chal throw / both ok → third page lifetime `visited`, `chalBest`, `tourRuns` each match the toast shown in-session; no success toast on any fail leg; `tourRuns` increments ≤1 across the double-save removal | §2 stamp row |
| Q-T5 | `.bak`: corrupt primary seeded, `.bak` setItem stubbed to throw → grant attempt writes **zero** primary bytes (spy), banner offers export; un-stub → quarantine+rebase succeeds. Second boot against same corrupt primary → spy shows **0** `.bak` writes (skip-if-identical). Oversized raw >cap → no `.bak` write, primary untouched | §3.1–3.4 (batch1 interaction) |
| Q-T6 | Switch: sites-archive throw → switch aborted, still old site in memory+storage, layout intact on switch-back. Gate: throw → gate state/collider unchanged across reload, no success toast | Risk 4, §2 gate/switch rows |
| Q-T7 | Dawn: survival throw at dawn patch → pending patch retained; next successful `saveSurvivalStore` (any field) persists the advanced day; raid-report throw → warn shown, `raidAutoResolved` in-memory only | §2 pending-patch, raid row |
| Q-T8 | Recovery + device gate: export downloads JSON containing **all** `rsw.*` incl `.bak`; fresh context import boots identical wallet/base (when Q5 lands). Then real-device: fill origin quota with a dummy key to near-limit on phone Safari → place attempt refuses pre-mutation with P0 banner, zero console errors; private-mode session → "unavailable" (not "full") wording | §5, Risks 5/7 — stub pass does not substitute |

Acceptance greps at patch time: every `setItem` in `game.js`/`base.js`
routes a quota-classified failure to `noteSaveFailure`; zero bare
`catch (e) { /* private mode */ }` on savers; success-toast sites
(`:4461,4639,4704,1331`) all commit-gated; `archiveActiveSite`
callers check the return (`:4928,4974,5194`).

Skipped by construction (cloud/light): no browser run this pass —
every outcome traced from the write paths in the matrix, not
exercised. `navigator.storage.estimate()` availability/accuracy on
the phone target is unverified; Q4 thresholds must come from T8
device numbers, not this doc.



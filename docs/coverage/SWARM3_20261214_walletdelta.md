# SWARM3 2026-12-14 — Delta-based wallet writes design (lane M)

> Cloud/light lane: static design only — **no browser run, no code edits,
> diff snippets NOT applied**. Sources via junction `rogersville-world`,
> game HEAD `93fc92e` (verified this pass: `git rev-parse --short HEAD`
> → `93fc92e`; line refs are `93fc92e` anchors, re-grep by symbol when
> patching). Implements the wallet half of lane M item 4 in
> `SWARM3_20261214_multitab.md` ("Wallet as deltas against fresh
> storage", `:176-184`) against the lane-S latch in
> `SWARM3_20261214_storbanner.md` §Latch semantics (`:414-419`: when M
> lands, `rsw.inventory.v1` leaves Tier 1). Base layout, gates and
> survival remain lane L / S territory — named where they bound this
> design, not designed here.

## Verdict: GO after S — one sync fresh-read→delta→one-setItem primitive closes wallet lost-update; cross-key atomicity stays bounded

Today the wallet is seven call sites mutating a boot-time cache and
writing it back whole via `saveInventory()` (`game.js:4240-4243`).
Any second tab's grant/charge/refund/steal/penalty computed from its
stale copy silently erases the first tab's (multitab.md HIGH row).
The fix is mechanical and schema-free: replace every mutation+whole-
write with **one primitive** — synchronously read the fresh
`rsw.inventory.v1`, apply a per-resource integer delta to *that*,
validate, write the one JSON blob back with a single `setItem`, adopt
the result into the tab cache. Fixed deltas (grants, charges, refunds)
then commute across tabs in any order; steal/death amounts are derived
from the fresh wallet inside the same transaction so they are always
valid against current storage (order-dependent by design, §R3).

Three honest bounds, stated up front so nobody oversells the slice:

1. **Wallet-internal atomicity only.** A multi-resource charge is
   all-or-nothing inside the one `setItem`. Place/repair still persist
   the piece *before* the charge (`base.js:496`), so a failed charge
   needs compensation (snapshot revert, §Caller migration) — and a
   quota failure that blocks the wallet write will usually block the
   revert too. That residual is lane L, not M.
2. **Sync-turn atomicity is practical, not transactional.** Fresh-read
   →validate→`setItem` runs in one synchronous block with no `await`;
   the other tab cannot interleave on *this* tab's event loop. A
   second process can still be scheduled between the adjacent
   `getItem`/`setItem` lines (the residual window storbanner.md Risk 4
   already accepts). True exclusion is L (Web Locks / IDB tx).
3. **Mixed-version tabs are unsupported.** A pre-M tab open beside a
   post-M tab still whole-writes its stale cache and erases deltas.
   No version stamp can fix this (the loader whitelists fields,
   `:4251` — a stamp field would be dropped on next load). All tabs
   must reload after M lands; S's latch is what makes the interim
   safe, which is why M sequences *after* S (§Slice order).

No schema change: same key, same `{version:1, wood, cloth, metal}`
ints, same uncapped balances (cargo.md: wallet must stay uncapped).
All edits are `web/game.js` shell-side; `web/base.js` owns no
inventory (`base.js:3`) and is untouched.

## Glossary (6)

- **Delta** — a per-resource signed integer map (`{wood:-5}`) applied
  to the fresh wallet, instead of a replacement wallet snapshot.
  Fixed deltas commute: order of application does not change the sum.
- **Fresh read** — `getItem(INV_KEY)` + parse at transaction time, the
  opposite of the boot cache seeded once at `:5215`. The transaction's
  base is storage, never the cache.
- **WalletTxn** — the single sync primitive: fresh-read → caller
  function computes a delta from a copy of the fresh wallet →
  validate → one `setItem` → adopt. No awaits, no re-entrant calls.
- **Quarantine (batch1)** — corrupt/unknown-version raw copied to
  `rsw.inventory.v1.bak` before any overwrite (`:4255-4256`);
  the original is untouched until that copy succeeds.
- **Absorb** — handling another tab's wallet write by updating only
  the in-memory cache/display from the new value, with no write-back
  (storbanner Tier-0 treatment, post-M).
- **Compensation** — undoing the already-persisted base half of an
  action (snapshot `load`+`save`) when its wallet delta fails;
  repair's existing revert path (`:4670-4677`) is the pattern.

## Wallet writer inventory (HEAD `93fc92e`, grep-verified)

One saver, seven call sites. `INV_KEY='rsw.inventory.v1'` (`:4225`);
cache `inventory={version:1,wood:10,cloth:6,metal:2}` starter
(`:4226`), loaded once at `initBase` (`:5215`) by `loadInventory`
(`:4244-4257`: sanitises to the three resources, `|0`, clamp ≥0,
`:4251`; absent → starter write `:4247`; corrupt → quarantine
`:4256`, starter kept in memory, original untouched).

| # | Operation | Today: mutate cache → `saveInventory()` | Context already persisted before it | Failure today |
|---|---|---|---|---|
| 1 | Seed (first run) | `loadInventory:4247` (starter) | — | Benign: identical bytes from both tabs |
| 2 | Grant (haul) | `grantResources :4336-4341` (mut `:4337`, save `:4338`), via `syncHaulToInventory :4366`; gain map `HAUL_TO_BUILD :4352`, deltas `:4361-4364` | nothing (loot decrement after, `:4370-4372`) | Save-fail rollback loop `:4375` is in-memory only; cross-tab overwrite invisible |
| 3 | Place charge | `:4411-4412` (clamp-≥0 mut, save) after stale pre-check `:4398` | **Piece persisted** by `base.tryPlaceAt` (`base.js:496`) before charge; D6 storage-fail gate `:4405-4409` | Wallet save fail → piece stands, charge lost on reload (free piece); clamp silently undercharges when fresh < cost |
| 4 | Remove refund | `:4440-4441` in `baseRefundRemoved`, after `saveFailed` gate `:4434-4437` (callers `:4450-4457`); amount `refundOf :4420-4429` (floor×hp-frac) | **Removal persisted** (`base.js:525`) | Wallet save fail → in-memory refund toasted (`:4443-4444`) but lost on reload; empty refund `{}` still whole-writes stale cache |
| 5 | Repair charge | `:4679-4680`, after stale pre-check `:4663`; cost ceil-half `:4650-4654` | **Repaired layout persisted** + verified (`:4668-4670`, snapshot `:4665`) | Wallet save fail ignored except save-line (`noteSaveOutcome :4680`): free repair on reload |
| 6 | Raid steal | `:4832-4836`: pick largest + amount from stale cache (`:4826-4830`), mut, save, in-memory rollback on fail | **Raid damage persisted** (`applyBaseDamage :4897`, caller `resolveRaidNight :4899`) | Steal erased by other tab's stale write; amount/resource chosen from wrong wallet |
| 7 | Death penalty | `:4850-4855`: largest-stock −1 from stale cache (`:4845-4849`), save-verified rollback `:4851-4854` (caller `finishSurvivalDeath :6117`) | raid (if resolved first, `:6113-6116`) + survival report | Penalty erased cross-tab; toast lies after reload |

Not writers (readers patcher must not "fix" into writers):
`canAfford :4389-4391` / `missingCost :4392-4395` (stale-cache UX
pre-checks; authoritative check moves into the delta), palette click
guard `:5073`, `refreshPalette :5098-5126` (invLine `:5100`,
aria-disabled `:5118,5122`), haul-side `loot.inventory()`
(`syncHaul :4357` — the *loot* object, `web/scavenge.js:375`, not the
wallet; conversion is `:4361-4366`), probe alias
`window.__rsw.inventory = inventory` (`:5221`, a live reference —
see Risk 5). `grantResources` is also probe-exposed (`:5258`); its
boolean return contract (`:4366` branch) must survive.

## Delta API spec (diff snippets NOT applied)

Invariants: **(a)** storage is the only base — the cache is a display
shadow adopted after every transaction; **(b)** one transaction =
one `setItem` of the whole `{version:1,…}` blob (per-resource keys
would reintroduce partial-application under quota — rejected);
**(c)** fully synchronous, no `await`, no storage-event handlers run
mid-transaction; **(d)** negative deltas are all-or-nothing — any
resource short ⇒ no write at all, never today's silent `Math.max(0,…)
` clamp (`:4411,4679`); **(e)** no cap on positive balances (matches
loader today); **(f)** unknown resource keys or non-finite amounts
reject the whole delta (`bad-delta`) — today `grantResources :4337`
accepts any key and the next load silently drops it (`:4251`), an
inconsistency the delta form removes. Amounts truncate with `|0`,
matching the loader's coercion (`:4251`).

```js
// --- replaces saveInventory :4240-4243 and loadInventory's parser ---
const INV_RES = ['wood', 'cloth', 'metal'];
const INV_STARTER = { version: 1, wood: 10, cloth: 6, metal: 2 };
function parseInventory(raw) {           // body extracted from :4248-4252
  try { const p = JSON.parse(raw);
    if (p && p.version === 1) return { version: 1,
      wood: Math.max(0, p.wood | 0), cloth: Math.max(0, p.cloth | 0), metal: Math.max(0, p.metal | 0) };
  } catch (e) { /* fall through */ }
  return null;
}
function readInventoryFresh() {
  let raw = null;
  try { raw = localStorage.getItem(INV_KEY); }
  catch (e) { return { status: 'unavailable' }; }      // never overwrite blind (:4246)
  if (!raw) return { status: 'absent', wallet: { ...INV_STARTER } };
  const w = parseInventory(raw);
  if (w) return { status: 'ok', wallet: w };
  // batch1 quarantine (:4255-4256): copy raw aside BEFORE any overwrite.
  try { localStorage.setItem(INV_KEY + '.bak', raw); return { status: 'corrupt-rebased', wallet: { ...INV_STARTER } }; }
  catch (e) { return { status: 'corrupt', raw }; }     // original still untouched
}
function adoptWallet(w) { // field-wise: keeps __rsw.inventory alias (:5221) live
  inventory.wood = w.wood; inventory.cloth = w.cloth; inventory.metal = w.metal;
}
```

```js
// fn(freshCopy) -> delta map | {} ; called exactly once, synchronously,
// and must be pure (no wallet/storage calls inside).
function walletTxn(fn) {
  if (storageDiverged) return { ok: false, reason: 'diverged', wallet: inventory }; // S seam (§Slice order)
  const fresh = readInventoryFresh();
  if (fresh.status === 'unavailable' || fresh.status === 'corrupt') {
    noteSaveOutcome(false); return { ok: false, reason: fresh.status, wallet: inventory };
  }
  const delta = fn({ ...fresh.wallet }) || {};
  const next = { version: 1, wood: fresh.wallet.wood, cloth: fresh.wallet.cloth, metal: fresh.wallet.metal };
  const missing = {}; let dirty = false;
  for (const [k, v] of Object.entries(delta)) {
    if (!INV_RES.includes(k) || !Number.isFinite(v)) return { ok: false, reason: 'bad-delta', wallet: fresh.wallet };
    const d = v | 0; if (!d) continue;
    if (fresh.wallet[k] + d < 0) missing[k] = -(fresh.wallet[k] + d);
    next[k] += d; dirty = true;
  }
  if (Object.keys(missing).length) { adoptWallet(fresh.wallet); return { ok: false, reason: 'insufficient', missing, wallet: fresh.wallet }; }
  adoptWallet(next);                                   // cache converges even on no-op/quota-fail below
  if (!dirty) return { ok: true, reason: 'noop', wallet: next };   // empty refund/steal-0: NO write (kills stealth whole-write)
  try { localStorage.setItem(INV_KEY, JSON.stringify(next)); }
  catch (e) { noteSaveOutcome(false); return { ok: false, reason: 'quota', wallet: fresh.wallet }; }
  noteSaveOutcome(true);
  if (typeof noteSeen === 'function') noteSeen(INV_KEY);           // S lastSeen seam, when present
  return { ok: true, wallet: next };
}
const applyWalletDelta = delta => walletTxn(() => delta);
const negateCost = cost => Object.fromEntries(Object.entries(cost || {}).map(([k, v]) => [k, -v]));
```

Notes for the patcher: `storageDiverged` is the S-lane seam
(storbanner.md Latch) — M1 introduces it as `let storageDiverged =
false` if M lands any part before S5, S adopts the same name; it must
be declared before `initBase` first runs (`:5215`), no `typeof`
guards on a TDZ `let`. `noteSaveOutcome` (`:4233-4239`) stays the
single save-line writer. `refreshPalette` stays caller-owned (every
current call site already refreshes). `saveInventory` is **deleted**
once all seven callers migrate — a leftover whole-writer defeats the
design; acceptance grep: zero `saveInventory` callers, and direct
`inventory[k] =` writes only inside `adoptWallet`.

**Fresh-status semantics.** `absent` bases the delta on the starter
(this also materialises starter+delta in one write; boot seeding at
`:4247` remains as an explicit starter `setItem` — two tabs seeding
absent storage write identical bytes, benign). `corrupt-rebased`:
quarantine succeeded, so overwriting the primary with starter+delta
continues batch1's intent (`.bak` holds the only original copy) —
this deliberately mirrors today's in-memory-starter behaviour rather
than soft-locking the wallet forever; the unknown-version downgrade
cost is Risk 4. `corrupt` (the `.bak` write itself threw, e.g.
quota): abort, write nothing, original byte-identical — exactly
`:4256`'s "quota: original still untouched". `unavailable`
(`getItem` throws): abort, cache untouched, **never** write the
starter-from-cache over unreadable storage (`:4246` invariant).

## Caller migration (compensation per operation)

| Caller | Migration | On delta failure |
|---|---|---|
| `grantResources(res) :4336` | Body becomes `const r = applyWalletDelta(res); refreshPalette(); return r.ok;` (probe `:5258` + haul `:4366` contracts unchanged). Delete the haul rollback loop `:4375` — a failed delta never mutated the cache, so there is nothing to roll back; haul decrement (`:4370-4372`) already only runs on success. | Haul stays unspent (today's `:4373-4377` intent, now structural) |
| Place `:4396-4417` | Snapshot `base.serialize()` before `tryPlaceAt` (repair pattern `:4665`); replace clamp+save `:4411-4412` with `applyWalletDelta(negateCost(baseCostOf(type)))`. Stale pre-check `:4398` stays as UX; delta is authoritative. | `base.load(snapshot); base.save()` revert; toast `insufficient` → "<type> needs <missing> — not charged", else existing "Placement not saved — not charged" (`:4406`); `noteSaveOutcome(false)`. Return shape of `basePlaceAt` unchanged. |
| Repair `:4655-4688` | Replace `:4679-4680` with the same delta; fold failure into the existing D6 revert branch (`:4670-4677`): base-ok + wallet-fail ⇒ `load(snapshot)`+`save()`, "Repair not saved — not charged", `return false`. | As place; snapshot path already proven in-tree |
| Refund `:4430-4449` | Replace `:4440-4441` with `applyWalletDelta(refund)`; keep `saveFailed` (module-side) branch `:4434-4437` untouched. Toast refund only on `ok`; empty refund is a `noop` success with zero writes. | Removal stands (already persisted), refund lost loudly: "Removal saved — refund not saved"; no re-place compensation (a re-placed piece would come back at full hp via `base.js:493`, corrupting `refundOf`'s hp basis — accepted, documented) |
| Steal `:4824-4839` | Compute inside the txn: `walletTxn(fresh => { …best/amt from fresh…; return amt ? {[best]:-amt} : {}; })`; preserve return shapes `{res, amount}` / `{…, notSaved:true}` (`:4838,4835`) and report sanitiser path (`:4282-4285`). `amt=0` ⇒ `noop`, no write (matches `:4831`). | `{res, amount:0, notSaved:true}`, raid report unchanged in shape |
| Death `:4844-4858` | Same fresh-compute form (−1 from fresh largest stock, ties wood>cloth>metal as `:4846-4848`). Preserve `notSaved` toast (`:4853`) and caller copy (`:6126-6128`). | `{amount:0, notSaved:true}`; insufficient is impossible by construction (amount derived from fresh) |
| Seed `:4247` | Explicit starter `setItem` on absent only, via `readInventoryFresh` status from the shared parser; `loadInventory` becomes boot adopt + seed. | Unavailable ⇒ keep in-memory starter, write nothing (`:4246` today) |

Cross-key honesty: place/repair compensation assumes the revert
`base.save()` can succeed. Insufficient-fresh failures occur with
storage healthy, so revert works; quota failures usually fail both
writes (storage is one pool) — then the piece stands unpaid and the
save-line/toast must say so (Risk 1). Raid steal runs *after* damage
(`:4897→:4899`): a failed steal leaves damage persisted + `notSaved`
report — today's D6 posture, unchanged.

## Failure paths (quota mid-delta and friends)

| Failure | Wallet storage | Cache | Caller-visible result |
|---|---|---|---|
| `setItem` throws (quota/private) mid-delta | **Old string intact** — one `setItem`, all resources or none; no partial JSON, no half-charged cost | Adopted = fresh (pre-delta), truthful | `reason:'quota'`; grant→haul unspent, place/repair→revert attempt, refund→lost-loud, steal/death→`notSaved` |
| `getItem` throws | Untouched (no write attempted) | Unchanged (stale, but never written back) | `reason:'unavailable'`; same caller branches as quota |
| Fresh insufficient (other tab spent) | Untouched | Adopted = fresh (palette now truthful) | `reason:'insufficient'` + `missing`; place/repair revert, others n/a by construction |
| Corrupt fresh, `.bak` copy ok | Primary overwritten only by starter+delta; `.bak` = corrupt original | Starter+delta | `ok` (rebased) — batch1 continuation |
| Corrupt fresh, `.bak` throws | **Byte-identical corrupt original** | Unchanged | `reason:'corrupt'`; wallet frozen until space frees — loud, not destructive |
| `storageDiverged` (S latch) | Untouched | Unchanged (absorb may still update display) | `reason:'diverged'`; entry guards (S) normally refuse composites before this |
| Empty/zero delta | Untouched — **no write** (today's rubble-refund whole-write gone) | Adopted = fresh | `ok/noop` |

Retry semantics: none automatic. A quota-failed grant leaves the haul
unspent in memory (`lastHaulSeen` re-read `:4380`), so the next haul
sync re-offers it — existing behaviour, preserved. A failed charge is
never retried silently after its piece was reverted.

## Two-tab worked races (seed `{wood:10, cloth:6, metal:2}` both tabs)

Costs: campfire `{wood:5}`, gate `{wood:6, metal:2}`
(`data/game/base_pieces.json:4,8`).

- **R1 grant + charge commute (the multitab T4 case).** A places
  campfire (−5 wood), B grants +5 wood (probe `:5258` / haul).
  Today: B writes stale 15 — charge erased, piece free. Delta,
  either order: 10−5+5 = **10 wood**, piece stands (base-key races
  are S/L's; under S, B is latched by A's base write and the grant
  is refused instead — both outcomes honest, never silent-free).
- **R2 charge vs charge, fresh-insufficient.** Both tabs place a
  gate. A serialises first: 10/6/2 → 4/6/0. B's stale pre-check
  passes, B's piece persists, B's delta `{wood:-6, metal:-2}` reads
  fresh 4/6/0 ⇒ `insufficient {wood:2, metal:2}`, no write, B
  reverts its placement snapshot. Final: wallet 4/6/0, exactly one
  gate in storage. Today: B clamps to 0/6/0 — paid 4 wood + 0 metal
  for a 6+2 gate, both pieces stand.
- **R3 steal recomputes from fresh (order-dependent by design).**
  A grants +10 wood (→20/6/2, total 28). B resolves a raid from its
  stale 10/6/2 cache. Today B steals `min(2, 5, ⌊18/10⌋)=1` wood and
  writes 9 — A's grant erased, steal under-amounted. Delta: B's txn
  computes from fresh 20/6/2 ⇒ `min(2, 10, ⌊28/10⌋)=2` wood → final
  **18/6/2**. Reverse order (steal first, then grant) yields 19 —
  steal amount is a function of the wallet it actually steals from,
  which is the correct semantics; fixed deltas commute, derived
  amounts serialise. What delta guarantees is no lost update either
  way.
- **R4 refund + charge.** A removes a damaged fence (refund
  `⌊4×hpFrac⌋=+2` wood, `:4425`), B places a campfire (−5). Delta:
  any order ⇒ seed+2−5. Rubble variant (hp 0, refund `{}`): delta is
  a `noop` with **zero** wallet writes — B's concurrent grant cannot
  be clobbered by A's removal at all.
- **R5 corrupt fresh.** Storage preset `'{corrupt'`. Both tabs boot:
  `.bak='{corrupt'`, caches = starter. A grants +3 wood: fresh read
  corrupt ⇒ re-quarantine (`.bak` rewritten with same raw) ⇒ rebase
  starter+3 ⇒ writes `{13,6,2}`. B's next delta reads A's valid
  wallet. Quota-on-`.bak` variant: A's grant aborts `corrupt`,
  storage still `'{corrupt'` byte-identical.

## Slice order vs storbanner S

**S first, in storbanner's own order (S1→S5), then M.** Rationale:
S5's Tier-1 latch+entry guards are the only interim protection for
the wallet (S1–S4 leave it Tier-1 by design, storbanner.md table
`rsw.inventory.v1` row), and M-without-S still leaves the base half
of R1/R2 silently desyncing (piece erased, charge kept). Landing M
first is *possible* — M2–M4 commute wallet writes with no banner —
but buys a partially-safe window nobody can explain to a player.

| Step | Content | Why here |
|---|---|---|
| S1–S5 | best/challenges/photo/survival merges → listener/absorbs → latch+banner+guards+proxy (storbanner.md §Slice order) | Interim wallet contract = "stale tab stops saving, loudly"; introduces `storageDiverged`/`noteSeen` seams M reuses |
| M1 | Extract `parseInventory`/`readInventoryFresh`/`adoptWallet`; `loadInventory` rebuilt on them; seed parity. No caller changes. | Zero-behaviour-change parser extraction; batch1proof quarantine cases are the regression gate |
| M2 | `walletTxn`/`applyWalletDelta`; migrate grant + refund (no compensation needed); delete haul rollback loop + `saveInventory` callers for these two | Pure-wallet ops; proves commutation first (R1/R4) |
| M3 | Place + repair charges with snapshot compensation | The cross-key risk concentrated in one slice; reuses repair's proven revert (`:4670-4677`) |
| M4 | Steal + death fresh-compute txns | Derived-amount semantics (R3); return-shape/report compatibility |
| M5 | S integration: `rsw.inventory.v1` Tier 1→Tier 0 absorb (event + focus revalidation update cache/palette, no banner for wallet alone); `walletTxn` keeps the `diverged` write-block; delete `saveInventory` entirely | Wallet events stop latching; base/gates/sites/survival latch unchanged; composite entry guards (S) remain the cross-key protection |

Explicit non-goals: Web Locks / leader tab (L6), single-transaction
IDB store (L7), per-resource keys, wallet schema bump, caps, retry
queues, fixing duplicate raid/death *resolution* across tabs (that is
a semantic dedupe problem — delta applies both tabs' operations
faithfully; R3/R5-era duplicate-resolve stays L).

## Top risks

1. **Cross-key quota double-failure (HIGH, bounded).** Place/repair
   persist the piece before the charge; quota that fails the wallet
   `setItem` likely fails the compensation `base.save()` too →
   free piece/repair persists, mitigated only by toast + save-line.
   M cannot fix this without reserving quota or reordering to
   charge-first (which swaps in paid-no-piece). L's transactional
   store is the real fix; M's job is to make the failure loud and
   the healthy-storage path exact (R2).
2. **Residual RMW pre-emption window (LOW probability).** Between
   `getItem` and `setItem` a parallel tab process can interleave
   (sync-turn atomicity is per-realm). Window is ~3 adjacent lines;
   accepted identically in S (Risk 4 there). Do not bolt locks onto
   M — that is L6 and changes the sync call sites' shapes.
3. **Mixed-version window (MED, operational).** Any pre-M tab (old
   cached page, second device/browser profile not yet reloaded)
   whole-writes over deltas. Deployment note must ride the patch:
   reload every tab; S latch covers post-S/pre-M tabs only. Wallet
   JSON gains no stamp field (loader whitelist `:4251` drops it).
4. **Corrupt-rebase downgrade (MED).** `corrupt-rebased` continues
   batch1: an unknown-version (future-build) wallet gets quarantined
   to `.bak` then overwritten with starter+delta by an old build.
   `.bak` is the only recovery and has no player-facing restore UI
   today. Stricter abort-on-version-mismatch was rejected: it would
   soft-lock the wallet in a tab whose boot loader already adopted
   the starter. Flag for the saves lane, don't relitigate in M.
5. **Probe/harness cache-poking breaks (MED, QA).** Fixtures that
   poke `__rsw.inventory` fields directly (`:5221` alias; QA docs
   probe-set wallets this way) will silently stop persisting — the
   next delta adopts fresh storage over the poked cache. Fixtures
   must seed `rsw.inventory.v1` storage directly or use
   `grantResources` deltas. `adoptWallet` field-wise assignment
   keeps the alias *readable*, not writable-as-API.
6. **Stale display between absorbs (LOW).** `canAfford`/
   `refreshPalette` read the cache; it converges at own writes and
   (post-M5) on absorb/focus, but a tab can still false-refuse a
   gate-check (`:4398,5073`) another tab just funded, until event/
   focus/reload. Authoritative delta check prevents false-*allow*
   damage; false-refuse is cosmetic and self-heals. M without M5's
   absorb degrades this to reload-only — another reason M5 is in
   the same landing, not a follow-up.
7. **Duplicate semantic operations (MED, L-owned).** Both tabs
   resolving the same raid night or death produce two steals/
   penalties — delta applies both serially (R3) instead of erasing
   one, which is faithful but not deduped. S's latch does not fully
   close this either (storage events are queued tasks; a sync
   `resolveRaidNight :4864` completes its writes before the other
   tab's handler runs). Recorded here so M is not blamed for it;
   proof T7 in multitab.md stays L's gate.

## Proof bar (two-page same-context scenarios)

Harness shape (unchanged from multitab.md/storbanner.md): **one
browser context, two pages** sharing `localStorage`. Deterministic
interleavings suffice — act in A, then B **without reloading B**
(that *is* the stale-cache race; no true-parallel timing needed).
Drive via probes: `grantResources :5258`, `basePlaceAt :5235`,
`baseRemoveSelected :5236`, `repairSelectedPiece :5239`,
`runRaidNow :5243`, `inventory :5221`, `lastSaveOk :5238`; assert on
storage dumps, a fresh third-page load, and save-line/toast text.
Quota/unavailable legs stub `Storage.prototype.setItem/getItem` in
one page's realm only (per-realm, other page unaffected — ideal).
No claim ships on desktop evidence alone for the phone — T9 is the
gate (repo rule).

| # | Scenario (seed → act A → act B, no B reload → assert) | Proves |
|---|---|---|
| M-T1 | Seed 10/6/2, both boot. A places campfire (probe `basePlaceAt` with ghost set). B `grantResources({wood:+5})`. Storage wood = **10** (10−5+5), piece present on third-page load. Reset seed, reverse order ⇒ same 10. Today: 15 (R1). | Grant/charge commutation (M2+M3) |
| M-T2 | Seed 10/6/2 both. A gate (−6w/−2m) ok. B gate attempt: B toast names missing `2wood 2metal`, wallet storage stays **4/6/0**, third-page base has exactly A's gate (B's reverted). Today: 0/6/0 + two gates (R2). | Fresh-insufficient all-or-nothing + compensation |
| M-T3 | Seed + raid fixture (stash breach) both tabs. A grants +10 wood. B `runRaidNow` ⇒ stolen = **2 wood** (fresh formula), storage **18/6/2**. Reset, steal-first order ⇒ amount 1 then grant ⇒ 19/6/2 (order-dependence documented, no lost update either way). | Steal fresh-compute (M4, R3) |
| M-T4 | Death leg: seed 10/6/2, A grants +5 cloth (→ largest still wood). B dies (existing health-0 probe path) ⇒ storage 9/11/2, "Lost 1 wood." Reverse: B dies first (9/6/2), A grant ⇒ 9/11/2. Same end-state, penalty never erased. | Death penalty delta (M4) |
| M-T5 | Quota legs, stubbed per-realm: (a) throw once on INV `setItem` during B's place ⇒ wallet unchanged, B's piece reverted (third-page base = seed layout), save-line "Not saved"; (b) throw once during haul grant ⇒ haul inventory + `banked` unchanged, storage unchanged; (c) permanent INV throw during repair ⇒ repair reverted or (if revert save also stubbed to fail) storage piece repaired + **loud** not-saved toast — assert the labelled limit, not silent success. (d) `getItem`-throw stub ⇒ zero INV `setItem` attempts (spy), cache byte-identical. | Quota/unavailable failure matrix |
| M-T6 | Corrupt legs: seed `rsw.inventory.v1='{corrupt'`, boot both ⇒ `.bak` verbatim, caches starter. A grant +3w ⇒ storage `{13,6,2}`, `.bak` still `'{corrupt'`; B grant +1c ⇒ `{13,7,2}`. Variant: stub `.bak` write to throw ⇒ grant fails, primary still `'{corrupt'` byte-identical, zero INV writes. | Batch1 quarantine interaction (R5) |
| M-T7 | S+M integration: A grants while B open ⇒ B **absorbs** (invLine updates, no banner, no latch) post-M5; A places a piece ⇒ B latches on base key, B's next place/repair/grant refused "Out of sync" with storage unchanged; B reload clears latch, shows A's wallet+layout. Single-tab regression: zero banners, zero console errors, storage byte-identical to pre-M behaviour for the same action script. | Tier-1→0 promotion, seams intact |
| M-T8 | Empty-delta leg: seed, B grants +5w; A removes a 0-hp rubble piece (refund `{}`) ⇒ storage string **unchanged by A** (grant survives, no whole-write), A gets no refund toast. Today A whole-writes and erases the +5. | Noop-no-write (R4 rubble) |
| M-T9 | Phone Safari 390×844, two same-origin tabs: A grants ⇒ B absorbs on event or on focus-return (record which), palette truthful, build in B against fresh-insufficient wallet refuses with ≥44px-visible toast, no console errors. Desktop two-window pass does not substitute. | Real-target gate (unreliable iOS storage-event delivery absorbed by focus revalidation) |

Acceptance greps at patch time: `saveInventory` = 0 callers (function
deleted); `inventory\[` mutation sites = `adoptWallet` only;
`Math.max(0, (inventory[` charge clamps gone; wallet schema in
storage dumps unchanged `{version:1,wood,cloth,metal}`.

Skipped by construction (cloud/light): no browser run this pass —
every outcome above is traced from the write paths in the inventory
table, not exercised. M-T3 needs the existing raid-fixture setup;
M-T5's per-realm stubs are harness work that does not exist in-tree
today (`web/base_test.html` is single-page and itself a racing
context, multitab.md last row).

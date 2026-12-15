# SWARM3 — Save / Persistence Robustness (2026-12-14)

Scope: every `rsw.*` localStorage store, schema migration, corruption /
partial-write behaviour, Safari private-mode quota, and the survival-haul ↔
village-wallet transfer. Code-only review (no browser run); line refs are
`web/game.js` / `web/base.js` at junction HEAD `85415a4` (docs-only commit
over the stated `9a35bbd`). `docs-only` hardening proposals — no backend, no
breaking of existing saves.

## Verdict

**Fail-soft at read, fail-destructive at write.** Reads are well sanitized
(survival report, photo tour, base pieces, inventory clamp) and every write
is try/catch-wrapped, so corrupt or unavailable storage never crashes boot.
But there is **no backup, quarantine, or migration shim anywhere**: a failed
or refused load leaves an empty in-memory state whose next save overwrites
the only copy of the player's data, cross-key economy writes (base layout +
wallet + site archives) are not atomic and several ignore their failure
result, and any non-v1 payload is silently discarded and overwritten by
older code. Two of the top findings (F8/F9) were already filed in
`docs/BUG_SWEEP_2026-12-14.md` and are still present at current lines.

Single-player local saves, so tamper-resistance is out of scope; the risk
here is **accidental loss/duplication**, not cheating.

## Glossary

- **Idempotent migration** — a load→save upgrade that can run any number of
  times and always lands on the same shape; re-running it is a no-op.
- **Fail-soft** — on bad storage, keep playing with sane defaults instead of
  throwing at boot. (Current reads do this; current writes then destroy.)
- **Quarantine** — before overwriting an unreadable value, copy the raw
  string to a side key (`<key>.corrupt`) so it stays recoverable.
- **Merge-write** — patch-style save: load current store, overwrite only the
  patched fields, write back (`game.js:4316-4333` for survival). Prevents one
  writer clobbering another's fields.
- **Shadow backup** — keep the previous good value under `<key>.bak`; load
  falls back to it when the primary fails to parse.
- **Cross-key atomicity** — an economy action spanning two keys (layout +
  wallet) must not persist one half when the other half fails.

## Store inventory

| Key | Shape / version | Read (file:line) | Write (file:line) | Validation on load | On corrupt / quota fail |
|---|---|---|---|---|---|
| `rsw.best` | plain int string, unversioned | `game.js:120-127` | `game.js:129-135` (via `rememberBest :137-144`) | `parseInt`, finite & >0 else 0 | Silent 0 / write swallowed. No indicator. |
| `rsw.rider` | `'A'..'E'`, unversioned | `game.js:934-939` | `game.js:940-942` | Must be a known variant else `'A'` | Silent default / write swallowed. |
| `rsw.challenges` | JSON `{id:number}`, unversioned | `game.js:1271-1276` | `game.js:1277-1279` | **Weak**: any non-null object passes (arrays, string/negative values enter `chalBest` unchecked; uses at `:1341,1353` coerce ad hoc) | `{}` / write swallowed. |
| `rsw.photo.v1` | `{visited:number[], tourRuns, cosmeticUnlocked}` | `game.js:1287-1301` | `game.js:1302-1304` | **Good**: filters to known spot ids, dedupes, clamps `tourRuns`, coerces flag (`:1291-1299`) | Empty tour / write swallowed. |
| `rsw.inventory.v1` | `{version:1, wood, cloth, metal}` (village wallet) | `game.js:4243-4255` | `game.js:4239-4242` | `version===1` required; values `\|0` + clamp ≥0 (`:4249`); missing fields → 0 | **Destructive**: parse fail / wrong version falls through to `saveInventory()` at `:4254`, immediately overwriting with the starter kit. Quota fail returns `false` + save-state line (`:4232-4241`). |
| `rsw.survival.v1` | `{version:1, day, emptied:number[], lastReport?, objIndex?}` | `game.js:4297-4312` | `game.js:4316-4333` (merge-write) | **Good**: version+day gate, deduped non-negative int `emptied`, `sanitizeSurvivalReport :4263-4289` (caps lines 50×500ch, damaged/stolen shapes), `sanitizeObjIndex :4293-4296`; additive fields stayed v1 (the model migration pattern) | Defaults `{day: raidDayNow(), emptied: [], …}`; next merge-write overwrites the corrupt raw. Save fail → `false` + indicator, but most callers ignore the result. |
| `rsw.base.v1` | `{version:1, siteId, pieces[{type,cell,rot,hp}]}` (active site layout) | `web/base.js:440-477`; boot peek `game.js:5271-5279` | `web/base.js:419-428` | **Good per-piece**: `normalizePiece :429-438` (known type, finite cell, hp clamped 0..max, legacy missing-hp = full), cap 64, skipped counted (`:464-476`) | **Destructive (F9)**: corrupt/wrong-version/storage-throw → `fail`, `pieces` stays `[]`; boot ignores the result (`game.js:5279`); next place/remove/rotate `save()` overwrites the saved layout with the session one. |
| `rsw.base.sites.v1` | `{siteId: serialize()}` archives | `game.js:4496-4502` | `game.js:4503-4505`, `4506-4514` | Object-or-`{}` only; per-site payload validated later by `base.load()` | **Silent (F8)**: write throw swallowed ("in-memory layout stays"); `archiveActiveSite` still returns the site id as if archived. |
| `rsw.base.gates.v1` | `{siteId: {gateKey: true}}`, unversioned | `game.js:4483-4489` | `game.js:4479-4482` | Object-or-`{}`; stale keys pruned against live pieces (`:4545-4551`) | `{}` / in-memory only; failure noted only via `noteSaveOutcome(false)` at `:4616`. |
| `rsw.base.test.expect` | test-page only (`web/base_test.html:139,246`) | — | — | — | **Shares the game origin**: the test page also binds the real `rsw.base.v1` (`base_test.html:141`), so QA on the same origin can clobber a real save. |
| *(muted)* | **not a store** — `let muted = false` (`game.js:5571`), toggled at `:5629-5633` | — | — | — | Resets every reload. Not corruption, just missing persistence. |

Not persisted at all (by design, noted for completeness): survival haul
contents (only `emptied` + the converted wallet persist; loot resets at
`game.js:5871`), health/needs, player position, run score, per-run photo set.

## Top 5 corruption / loss risks

### 1. Failed load → next save destroys the only copy (no quarantine/backup) — HIGH (loss)
`base.load()` failure leaves `pieces=[]` and boot ignores it
(`game.js:5279`); the first placement then overwrites `rsw.base.v1`
(F9, still open). Same shape in miniature: `loadInventory()` overwrites a
corrupt/wrong-version wallet with the starter kit at boot (`game.js:4254`),
and the survival merge-write overwrites corrupt raw with defaults on the
next patch. One transient `getItem` throw (Safari) or a future version
bump turns a recoverable save into permanent loss. *Effort to fix: S.*

### 2. Cross-key economy writes are not atomic; wallet-save failures ignored — HIGH (duplication/loss)
Place/remove/repair correctly detect a failed *layout* save via the D6
failure counter, but then ignore the *wallet* save result
(`noteSaveOutcome(saveInventory())` at `game.js:4410, 4439, 4678` — indicator
only). Under quota/private mode: place → piece persists, charge doesn't
(free build on reload); remove → piece gone, refund doesn't (lost refund);
repair → full hp persists, cost doesn't. The haul→wallet transfer handles
its wallet half correctly (rollback at `game.js:4371-4375`) but ignores the
`saveSurvivalStore({emptied})` result at `:4380` — if that write fails, the
wallet keeps the credit, the nodes respawn after reload, and the same loot
can be farmed again (duplication). Raid night is two verified-but-separate
writes (damage `game.js:4793`, steal `:4831-4834`) plus an ignored report
save (`:4907`): a crash between halves applies damage without the steal.
The snapshot-revert pattern needed to fix this already exists in repair
(`:4663-4675`) and damage (`:4769-4800`). *Effort: M.*

### 3. Site switch proceeds after a failed archive — HIGH (loss, F8 still open)
`saveSiteArchives()` swallows quota throws (`game.js:4503-4505`);
`switchSite` (`:4954-4977`) archives, then `selectSite()` clears the live
layout, loads the target, and `base.save()` overwrites `rsw.base.v1` —
its result also ignored (`:4958, 4977`). Switch back and the previous
site's layout is whatever stale archive remains. Invisible until pieces
are gone. *Effort: S (abort switch when archive write fails).*

### 4. No schema-migration path: non-v1 = discard + overwrite — MEDIUM
Every versioned store accepts exactly `version===1` (`game.js:4248, 4302`;
`base.js:456`). The survival store's additive-in-v1 evolution
(`lastReport`, `objIndex` — `game.js:4257-4262`) is the right pattern and
is backward-compatible, but the day someone bumps `BASE_VERSION` or the
inventory version, older builds silently reset those saves and overwrite
them (downgrade destroys newer data; no forward-compat preserve). The
unversioned stores (`rsw.best`, `rsw.rider`, `rsw.challenges`,
`rsw.base.gates.v1`) have no such gate but also no sanitization contract —
`rsw.challenges` is the worst (`game.js:1273-1275`). *Effort: M for a
migration registry; S for "preserve unknown-version raw under
`<key>.v<n>` and refuse to overwrite."*

### 5. Safari private mode / quota: safe boot, silent session-only play — MEDIUM
Credit where due: every `setItem`/`getItem` is wrapped, boot never throws
on storage, and build mode shows "✗ Not saved" (`game.js:4235`). But the
cosmetic/profile stores (`rsw.best`, `rsw.rider`, `rsw.challenges`,
`rsw.photo.v1`) swallow failures with no indicator at all — in private
mode the player silently loses best score, rider choice, challenge bests
and photo-tour stamps every session. Quota pressure is otherwise low
(≤64 pieces/site, report capped at 50×500 chars) except that
`rsw.base.sites.v1` grows one archive per claimed site with no eviction.
Two unverified edges: `storage: localStorage` is evaluated unguarded at
`game.js:5223` (referencing `localStorage` itself can throw where storage
is blocked — needs a device check), and `base_test.html` sharing the real
save keys (inventory table). *Effort: S for a boot storage probe + banner.*

## Hardening slices (no backend, existing saves untouched)

### S — hours, each independently shippable
1. **Quarantine before overwrite.** In `loadInventory`, `loadSurvivalStore`
   and `base.load`: on parse/version failure, copy the raw string to
   `<key>.corrupt` (once) before any save can overwrite it; drop the
   boot-time starter-kit overwrite at `game.js:4254` (defer first save
   until first real change). Fixes risk 1's data destruction; F9's
   in-memory clobber still needs the latch below, but the raw survives.
2. **Honour wallet-save results.** In place/remove/repair wrappers, treat
   `saveInventory()===false` like a base-save failure: roll the in-memory
   wallet back (charge/refund reversal) and toast. Reuse the existing
   snapshot-revert pattern. Fixes risk 2's free-piece/lost-refund.
3. **Abort site switch on archive failure.** `saveSiteArchives` returns
   bool; `switchSite` checks it *before* `selectSite()` and toasts
   "couldn't archive current site — switch cancelled". (F8 fix direction.)
4. **Sanitize `rsw.challenges`** like photo tour: non-array object, keep
   only known ids with finite ≥0 numbers.
5. **Boot storage probe.** One try/set/remove at boot; if it throws, show
   a one-time "storage unavailable — progress won't persist this session"
   toast. Covers cosmetic stores honestly.
6. **Persist muted** as `rsw.muted` (`'1'`/`'0'`), read at `game.js:5571`.

### M — a day or so
7. **Shadow backups.** Before each overwrite of `rsw.inventory.v1`,
   `rsw.survival.v1`, `rsw.base.v1`, `rsw.base.sites.v1`, copy current raw
   to `<key>.bak`; loaders fall back to `.bak` when primary parse fails
   (and quarantine-log it). Purely additive — old builds ignore `.bak`.
8. **Economy transaction helper.** One `saveEconomy()` used by
   place/remove/repair/transfer/raid: layout save → wallet save → survival
   patch, with snapshot revert of whichever half didn't verify (pattern at
   `game.js:4663-4675`). Also check the `:4380` emptied-save result:
   on failure, roll the transfer back (wallet debit + haul restore)
   instead of leaving loot farmable.
9. **Load-failure latch in base module.** `load()` failure sets
   `loadFailed=true`; `save()`-writing ops refuse (or require explicit
   reset) until then. Completes F9.
10. **Unknown-version preserve.** If `version > supported`, copy raw to
    `<key>.v<n>`, load defaults read-only-ish, and never overwrite the
    original key from this build.

### L — deliberate, still no backend
11. **Versioned envelope + migration registry** for the versioned stores:
    `{v, savedAt, payload}` written alongside (not instead of) today's raw
    v1 shapes during transition; migrations v1→v2 idempotent and pure;
    v1 fixtures from today's shapes are the regression corpus. Only bump
    versions once the registry + tests exist.
12. **Player export/import.** A settings button copying all `rsw.*` raw
    values to/from a JSON blob — manual backup, support-friendly, and the
    recovery path for quarantined saves.
13. **Sites-archive eviction**: cap archived sites / drop archives for
    unclaimed sites so `rsw.base.sites.v1` can't grow unbounded.

## Proof bar

- **Fault-injection harness** (fake Storage object, extendable to the
  shell wrappers): per store — corrupt JSON, truncated JSON, wrong type,
  `version: 9999`, missing fields, quota-throw on the Nth write. Assert:
  boot never throws; raw quarantined before overwrite; defaults sane.
- **Atomicity cases**: quota-fail injected at each write of
  place/remove/repair/transfer/switch/raid → simulate reload → assert no
  free piece, no lost refund, no double-farmable loot, no lost site layout.
- **Migration corpus**: seed today's exact v1 shapes (one fixture per
  store) → load → save → reload → deep-equal semantics; run twice
  (idempotence).
- **Existing suites green**: python tests + headless game checks that
  touch base/survival (`base_test.html` persistence check pattern).
- **Device lane (boss)**: real Safari private-mode session on the phone
  build — boot, place a piece, reload page; expect the storage-unavailable
  banner and zero console errors. Desktop/headless evidence does not
  substitute for this.

# SWARM3 2026-12-14 — Archive / long-term retention design

> Cloud/light audit only: no browser, code, or Blender edits. Scope is the
> *lifetime* stores only — `rsw.photo.v1`, `rsw.best`, `rsw.challenges` —
> over multi-month-to-decade play. Corruption mechanics (quarantine,
> atomicity, quota-fail handling) are `SWARM3_20261214_saves.md`'s lane and
> are not repeated here except where they become retention facts. Source:
> `web/game.js` at junction HEAD `80d325f` (docs-only over stated game HEAD
> `a2ffe75`), `web/photo_spots.js`, `data/photo_spots.json`,
> `scripts/export_web_town.py`. Re-grep before fixing.

## Verdict: CONCERNS — durable for months, archival for nothing

The three lifetime stores are tiny, bounded, and written at the moment they
are earned (stamp, improvement, record), so a crash loses almost nothing and
months of play are safe. But there is **no archive design**: the sole copy of
a player's album, best score, and challenge history is origin-bound
`localStorage` with no export, no import, no user view/reset, no version or
migration contract for two of the three keys, no dates, and spot/challenge
identity pinned to ordinals that a future content edit can silently
reassign. Over a season this is fine. Over years — a host/domain move, a
browser data clear, a phone replacement, a spot renumber, a scoring
rebalance — the player's history either vanishes whole or quietly changes
meaning. The stores deserve a *never-evict* tier designation and a portable
envelope; today they have neither.

## Glossary (6)

- **Lifetime tier** — stores meant to outlive any single run, save, or world
  state: `rsw.best`, `rsw.challenges`, `rsw.photo.v1` (adjacent:
  `rsw.rider`). Distinct from world stores (`rsw.inventory.v1`,
  `rsw.base.*`) and per-run state, which may legitimately reset or evict.
- **Stamp** — one banked photo-spot visit in `photoLife.visited`
  (`game.js:1314`). An album is the *set* of stamps, not a count.
- **Dignity** — an old save rendered honestly: completions stay completed,
  retired content shows as vintage rather than disappearing or transferring
  to whatever now occupies its slot, and era changes are labelled.
- **Retirement vs eviction** — *retirement* is a design act (a spot or
  challenge is removed by a future build); *eviction* is an accident (the
  browser, quota pressure, or a data clear removes the store). Retention
  design must survive the first and minimise the second.
- **Stable identity** — a key that names a thing forever (a slug derived
  from name/lat-lon), as opposed to an ordinal (`n` 1–10, array position)
  that names whatever currently sits in that slot.
- **Export envelope** — one versioned, portable JSON bundle carrying the
  lifetime tier (and later, optionally, world stores), so the player — not
  the origin — owns the archive.

## Lifetime-store audit

| Store | Shape | Load | Write | Identity / version | Growth |
|---|---|---|---|---|---|
| `rsw.best` | plain int string, unversioned | `game.js:120-127` (`parseInt`, finite & >0 else 0) | `:129-135`, via `rememberBest :137-144` and finish-bank `:6031-6036`; boot `:6981-6983` | The number itself. No date, mode, vehicle, or scoring era. (`rememberBest` excludes survival `:138`; finish path is timed-only by construction `:6027-6030`.) | ≤ ~7 chars forever. Zero growth. |
| `rsw.challenges` | JSON `{id: number}`, unversioned | `:1271-1276` — **weakest loader in the game**: any non-null object (incl. arrays) passes unchecked; string/negative/HUGE values enter `chalBest` and are coerced ad hoc at use (`:1341`, `:1353`) | `:1277-1279`, on every improvement (`:1353`); banked before run reset via `chalSyncScore :1377` (`:5820,5970,6024`) | Challenge `id` strings from the fixed table `:1256-1266` (labels hardcode "all 10 spots" `:1265`). No target version, no completion date; completion is per-run only (`chalDone :1354-1356`), never persisted. | 9 keys today (~120 B). **Unknown/retired ids are never pruned** — the whole object is re-saved (`:1278`), so ghosts persist indefinitely. |
| `rsw.photo.v1` | `{visited:number[], tourRuns, cosmeticUnlocked}` (`:1285`) — the only key with a version, and only in its name | `:1287-1301` — **best loader of the three**: dedupes, filters to current spot ids (`:1292-1294`), clamps `tourRuns`, coerces flag. But reconstruction `:1295-1299` **drops unknown fields**, so a newer build's extra fields die on any downgrade→save round-trip | `:1302-1304`, **on every stamp** (`:1320`) — crash-safe by design | Spot identity = integer `n` (`web/photo_spots.js:3-114`, generated `:1-2` from `data/photo_spots.json:6-17`, `schema:1`; exporter passes stations verbatim, `scripts/export_web_town.py:177-182`). No slug, no per-stamp date. | ≤10 ints today (~80 B). Bounded by spot count only. |

Writers/guards that protect dignity already (keep): `resetChallenges`
zeroes per-run state but explicitly never touches `photoLife` (`:1368-1374`,
comment `:1371`); survival and Compare teleports never stamp (`:1309`);
`cosmeticUnlocked` is a one-way latch (`:1316-1318`, trusted on load
`:1298`) — once a Photo Tourist, always one, even if `visited` later shrinks.

Display surface (where dignity is or isn't visible): best shown on title
(`:5848,6015,6048,6983`) and results (`:6043`); challenge bests only as a
`· best X` suffix on pause rows (`:1341-1344`), ★ prefix for photo tour
(`:1342`); album state `✓ stamped / not stamped` in Compare (`:2817-2820`).
No screen lists the album, dates, or history as a whole.

User control today: **none.** No export, import, view-as-text, reset, or
`removeItem` anywhere in `game.js` (grep: zero hits); the only download is a
photo-mode PNG screenshot (`:5332`), which is a picture, not the archive.
`__rsw.photoTour()` (`:5359`) and `__rsw.chalBest()` (`:5355`) are console
probes, not a player-facing path. Writes fail silently in private mode
(`:133,1278,1303`) — the player is never told a stamp didn't bank.

## Top 5 retention risks

### 1. One origin-bound copy, no escape hatch — HIGH (total loss over years)
Every lifetime byte lives under one origin's `localStorage`. That storage
has no expiry (good), but it dies whole with: a host/domain/path move, a
"clear site data" tap, browser storage eviction under pressure, or simply a
new phone — and the game offers no export to carry the archive across any of
them. Over months the probability is low; over the decades-scale horizon this
lane was asked about, it approaches certainty, losing album, best, and
challenge history together with no recovery and no warning. Compounding:
all tiers share one quota/fate, so future growth in *world* stores (the
unbounded `rsw.base.sites.v1` archives flagged in the saves lane) could get
the *lifetime* tier evicted as collateral. *Fix effort: S for export, M for import.*

### 2. Album identity is an ordinal — HIGH (silent theft/transfer on content edits)
Stamps key on `n` 1–10 (`game.js:1293,1314`). `n` comes from a generated,
hand-maintained JSON (`data/photo_spots.json:6-17`) with no stability
contract: insert a new station, renumber after a road edit, delete one —
and (a) a renumbered spot inherits a stranger's stamp or loses its own,
(b) a deleted spot's stamp is silently filtered out on next load+save
(`:1293`), (c) `cosmeticUnlocked` stays latched (`:1298`) so the ★ survives
while the album beneath it changed meaning, and (d) completion is
triple-hardcoded — challenge target 10 (`:1265`), toast `/10` (`:1332`), and
`visited.length >= PHOTO_SPOTS.length` (`:1316`) disagree the moment an 11th
spot exists: bonus pays at 10/11, ★ (if unearned) demands 11/11. Two smaller
dignity bugs ride along: `tourRuns` counts only single-run completions
(`:1324-1326`), so a player who banked the album across runs owns the star
with `tourRuns: 0`; and stamps carry no dates, so the album can never show
*when* — the core pleasure of a long-kept album. *Fix effort: M (slug identity + vintage handling).*

### 3. `rsw.best` is an unlabelled scalar — MEDIUM (era changes make it incomparable forever)
One monotonic integer (`:137-144`), no achieved-date, vehicle, or
scoring-formula era. Scoring *will* change over a multi-year life (the
challenges lane already proposes flat challenge pay, which alone re-prices
every bonus feeding this number). After any material rebalance the old best
is either unreachable (demoralising: every run for years reads as failure
against a fossil) or trivial (meaningless). There is no history list, no
"best by era/vehicle", and no capsanity bound on load — `parseInt` accepts
any digit string (`:122`), so a corrupted/hand-edited `999999999` is
permanent truth. Note the asymmetry: `rsw.best` at least rejects junk to 0
whereas `rsw.challenges` (`:1273`) accepts junk — two lifetime stores, two
opposite failure philosophies. *Fix effort: M (era-stamped history, additive).*

### 4. Challenge bests: unversioned, unsanitised, unpruned — MEDIUM
Load accepts any object (`:1271-1275`); save re-persists the whole object
(`:1278`). Consequences over years: retired challenge ids persist as
invisible ghosts and **resurrect with stale values if an id is ever reused**
for a different target/unit; a string or negative value from an old bug is
carried forever; and when a target legitimately changes (grind 50 m → 100 m),
a stored best of 50 silently flips from "completed" to "halfway" with no
record that it was ever completed — completion itself is never persisted
(`chalDone` is per-run, `:1354`), so lifetime dignity rests entirely on
comparing a bare number to *today's* target. The pause row shows `best`
only while the challenge exists (`:1341-1344`); retired challenges
lose their history display entirely. *Fix effort: S to sanitise/prune, M for versioned bests.*

### 5. No retention policy tiers anything — MEDIUM (the design gap under 1–4)
Nothing in code or copy states: lifetime keys never expire, never evict,
and outrank world stores; world archives may be capped. Sizes are currently
trivial (best ~7 B, challenges ~120 B, photo ~80 B — risk 1 is identity/host,
not quota), but the *absence* of a stated policy means the next unbounded
feature (run-history lists, saved photos, site archives) grows into the same
origin quota with the same fate as the album. Forward-compatibility is also
inconsistent: photo load drops unknown fields (`:1295-1299`) while
challenges load preserves unknown ids (`:1273`) — a downgrade-then-upgrade
cycle loses photo additions but immortalises challenge ghosts. *Fix effort: S to declare + probe, M to implement tiers.*

## Slices (retention design; existing shapes stay readable throughout)

### S — declare, export, label (hours–a day, each shippable alone)
1. **Lifetime-tier export button.** Settings/pause action: download (and
   copy-to-clipboard) `rogersville-archive.json` —
   `{app:"rsw", exportedAt, stores:{"rsw.best":…, "rsw.challenges":…,
   "rsw.photo.v1":…}}` raw values verbatim. Read-only, zero migration risk;
   this alone retires risk 1's "no escape hatch" for the careful player.
2. **Album/best/challenge viewer + storage honesty.** One pause/settings
   panel listing stamps (✓/— per spot), best, challenge bests; boot storage
   probe banner when writes will fail ("progress won't persist this
   session" — overlaps saves-lane S5, do once). A stamp that fails to save
   says so in its toast instead of the current silent catch (`:1303`).
3. **Sanitise `rsw.challenges` like photo tour** (`:1291-1299` pattern):
   known ids only, finite ≥0 numbers; unknown ids moved to
   `rsw.challenges.retired` sidecar rather than deleted or immortalised.
4. **Dates, additively.** `photoLife.stamps:{n:ISO}` written beside
   `visited` (v1 key unchanged; old builds ignore it — though note the
   `:1295-1299` reconstruction must then preserve unknown fields, a 2-line
   change); `rsw.best.at` sidecar (ISO) stamped in `rememberBest`/`finishRun`
   when a record banks. No shape break, immediate dignity gain.
5. **Stated policy.** One line in README/docs + the settings panel:
   "Album, bests and challenge records never expire and are never
   auto-deleted; only you (or clearing this site's data) can remove them —
   export to keep them forever." Sets the contract future stores must join.

### M — identity and eras (the real archive work)
6. **Stable spot identity (photo v2, migrated in place).** Add `id` slug to
   `data/photo_spots.json` stations (from name/lat-lon, e.g.
   `tl-south-end`), exported alongside `n`. `rsw.photo.v1` load maps
   `n→id` once, stores stamps under `id`; retired ids move to a `vintage`
   list (shown greyed "201… spot, retired"), never reassigned. ★ becomes
   "completed an album" with the era recorded; new spots start a visibly
   new vintage instead of breaking the hardcoded 10s (`:1265,1332` →
   derive from `PHOTO_SPOTS.length`).
7. **Versioned challenge bests.** `{id:{best, completedAt, target}}` under
   a v2 key with v1 read-fallback; target changes no longer rewrite history
   — a completed-against-50 record stays completed, displayed as such.
8. **Scoring eras for `rsw.best`.** `rsw.best.v2 = {current:{value,at,era},
   history:[{value,at,era}…]}`; a material scoring change (boss-declared)
   snapshots the old best into history and starts a fresh era, old value
   shown as heritage ("Best of the '26 scoring: 12,340"). History capped
   (eras are rare; cap is policy, not decay).
9. **Import with merge-never-shrink.** Paste/drop an export envelope →
   preview diff → confirm: stamps union, bests max, `tourRuns` max,
   current stores quarantined to `<key>.pre-import` first (saves-lane
   pattern). Unknown/newer envelope versions refuse cleanly without
   touching live stores.

### L — full archive programme
10. **Tiered retention enforcement.** Lifetime tier: never evict, written
    first, verified by read-back probe. World tier: `rsw.base.sites.v1`
    and any future history/photo lists get an explicit cap + LRU with
    user-pinned exemptions, so growth there can never pressure the album.
    Boot-time size audit per key shown in settings.
11. **Shareable album card.** Export stamps+dates+best+challenge records as
    a printable/shareable page or image (the screenshot PNG at `:5332` is
    the seed of the mechanism, not the data) — the decades-scale artefact
    players actually keep.
12. **Cross-device continuity.** Only if/when a backend exists: envelope
    sync keyed by the same merge-never-shrink rules (items 1+9 are the
    prerequisite; no backend is proposed here).

## Proof bar

No slice above is done on code inspection alone:

1. **Fixture corpus (today's exact shapes).** Seed fake storage with:
   `rsw.best="12345"`; `rsw.challenges={"grind":50,"ghostId":7,"kickflip":"3"}`;
   `rsw.photo.v1={visited:[1,3,3,99],tourRuns:2,cosmeticUnlocked:true,
   futureField:1}`. Load → save → reload ×2 must be idempotent; no stamp
   lost except documented retirements; unknown challenge ids sidecarred,
   not immortalised; assertions run headless (extend the `__rsw` probe
   pattern `:5355,5359` or a fake-Storage harness).
2. **Spot-lifecycle cases.** Fixture spot sets: (a) +11th spot — existing ★
   and stamps intact, album shows new vintage, bonus target derives from
   set size; (b) spot removed — stamp becomes vintage, not deleted, not
   transferred; (c) two spots swap `n` — stamps follow identity
   (slug/lat-lon), not slot. Each asserts the *displayed* album, not just
   the stored array.
3. **Export/import round-trip.** Export from seeded storage → wipe fake
   storage → import → deep-equal semantics per store. Corrupt envelope,
   `version:9999` envelope, and a *smaller* archive (fewer stamps/lower
   bests) must all refuse or merge without ever shrinking live data;
   pre-import quarantine present.
4. **Bounded-growth proof.** Scripted 1,000-run simulation (or
   storage-size assertions per write): serialized sizes of the three
   lifetime keys stay within a stated bound (today: <200 B each) and never
   grow per run; any added history carries its cap in the same test.
5. **Era case.** Simulate a scoring-era bump: pre-bump best preserved in
   history with date, new era starts at 0, title/results show both
   labelled. Challenge target change: prior completion remains completed.
6. **Failure honesty.** Quota/private-mode fake storage: stamp toast and
   boot banner state non-persistence; zero console errors. **Device lane
   (boss):** real Safari on the phone build — earn a stamp, export the
   envelope, confirm the file opens/downloads, reload, confirm album + best
   intact. Desktop/headless evidence does not substitute.

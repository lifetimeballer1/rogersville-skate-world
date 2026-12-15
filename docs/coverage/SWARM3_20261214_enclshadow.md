# SWARM3 20261214 — Enclosure shadow-mode implementation spec (lane S)

Sources via junction only, game HEAD `93fc92e` (verified `git rev-parse
--short HEAD` + grep): `web/game.js` rebuild/gate/raid/probe sections,
`web/base.js` grid/footprint/serialize, `data/game/base_sites.json`,
`data/game/base_pieces.json`, siblings `SWARM3_20261214_enclosure.md`
(hybrid design + F1–F12 layouts) and `SWARM3_20261214_defensefloor.md`
(FLOOR 0.25 candidate — **not shipped at HEAD**, see §1). Cloud/light
only; no browser, no code edits. **All snippets are diff sketches, NOT
applied. Code governs where docs are stale.**

This spec narrows the enclosure design to its first implementable
slice: compute flood-fill + 64-ray coverage inside the existing
`rebuildBaseColliders()` choke point, log/probe the result, and change
**zero** damage behaviour. Promotion to live per-target factors (M) is
gated in §5, not assumed.

## Verdict

**Ship S as a shadow-only compute + probe + log, hooked once, guarded
by a layout signature. The count-based live factor
(`max(0, 1−0.25·n)`, `web/game.js:4885`) stays exactly as-is.**

- Compute runs only from `rebuildBaseColliders()` (`web/game.js:4520`),
  after gate-prune (`:4547-4553`) and before gate visuals (`:4555`) —
  one insertion line, every existing caller covered (§1), never per
  frame.
- Early-out by string signature (`siteId + serialize() + active-site
  gate map`, §2.5): repeated rebuilds with an unchanged layout cost one
  ≤64-piece serialise + string compare, zero raster work.
- Shadow factor uses an isolated `FLOOR_SHADOW = 0.25` constant
  (§2.4). This is a *candidate* formula for M, deliberately separate
  from today's live floor 0: telemetry always logs raw `enclosed` +
  `c_p` alongside both factors, so a floor decision later never
  invalidates shadow data.
- No palette/HUD/telegraph/dawn-report change in S (deviation from
  `enclosure.md` §5-S palette readout, deliberate): players cannot read
  a shadow number as a promise tonight. Readout ships with M, quoted
  with the spill term.
- Failure-isolated: any exception in compute clears the cache and logs
  `{available:false}`; colliders, visuals, saves, and the raid resolver
  proceed untouched (§2.6).
- Cost at current sites is trivially bounded (§2.1): 26×34 padded
  raster, ≤884 flood visits, 384 rays for the M-relevant 6 targets
  (≤4,096 worst-case all-pieces), ~8 KB transient buffers. These are
  arithmetic bounds, **not measurements** — §7/G3 gates promotion on
  measured p95.

## Glossary (6)

| Term | Meaning |
|---|---|
| Microgrid | 0.5 m raster over the site polygon bbox, +1-cell ocean padding (§2.1). Quarter-cell placement snap unit (`web/base.js:363`) |
| Barrier segment | Rasterised footprint of an intact (`hp>0`) fence, or an intact **closed** gate (`!isGateOpen`). Rubble/open gates/other types never rasterise (§2.2) |
| Enclosed | Target footprint centre-cell not reached by the 4-connected outside flood (§2.3). Shadow-only predicate in S |
| Coverage `c_p` | Fraction of 64 evenly spaced DDA rays from a target centre that enter a barrier cell before leaving the padded domain (§2.4) |
| Shadow factor `fS_p` | Candidate M factor: enclosed ⇒ 0.25; else `1 − 0.75·c_p ∈ [0.25,1]`. Logged only; never applied in S |
| Live factor `fL` | Today's global count factor `max(0, 1−0.25·n)` (`web/game.js:4885`), `n` = intact gate+fence count. Unchanged by S |

## 1. Hook audit [CODE, HEAD `93fc92e`]

| Fact | Evidence |
|---|---|
| Live resolver: closed-gate-anywhere absorb (`:4869,4873-4875`) pre-empts; breach branch uses global `fL` (`:4884-4885`), first fence 30-share + unfactored spill to stash (`:4882,4887`), `firstOf` interior shares × `fL` (`:4888-4894`), steal if a stash merely existed (`:4895`). **FLOOR is 0 today** — defensefloor's 0.25 is spec-only | `web/game.js:4864-4897` |
| `rebuildBaseColliders()` is the single choke point: strips old tail by identity, rebuilds from `base.footprint()` rects, skips walk-through (`:4537`, set `:4474`), rubble (`:4538`), open gates (`:4539`); prunes orphan gate keys + saves (`:4547-4553`); sets `__rsw.baseColliders` (`:4554`); rebuilds gate visuals last (`:4555`). Early-returns when `!base.isLoaded()` (`:4521`) | `web/game.js:4520-4556` |
| Every layout/gate/hp mutation already funnels through it: place `:4403`, remove `:4432`, gate toggle via `setGateOpen :4620`, rotate `:4639`, repair revert+success `:4672,4684`, damage revert×2+success `:4788,4797,4804`, site switch (same-site + cross-site) `:4961,4980`, build-mode exit `:5167`, `__rsw.baseReset :5266`, boot load `:5282` | `web/game.js` (grep `rebuildBaseColliders()`) |
| Gate state is shell-side: key ``type\|cell\|rot`` (`:4480`), per-site map in `rsw.base.gates.v1` (`:4476,4478`), `isGateOpen` default-closed on missing/corrupt (`:4492-4497`). **Prune-then-compute ordering matters**: orphan keys are deleted inside rebuild (`:4547-4553`), so the signature/segments must be taken *after* prune or a rotated gate's stale key pollutes one cycle | `web/game.js:4475-4497,4547-4553` |
| Footprint API: `base.footprint(type,cell,rot)` → `{cx,cy,w,d,hw,hd,corners}`, rot swaps w/d (`base.js:342-358`); centre from polygon min corner (`base.js:337-341`); fence/gate 2×0.3 m (`base_pieces.json:7-8`); strict-overlap placement (`base.js:366-369,387-391`) — square corners overlap 0.15×0.3 m and are placement-invalid, hence pinwheel (§4) | `web/base.js`, `data/game/base_pieces.json` |
| Site data: all 8 sites are 12×16 m rectangles (`size_m:[12,16]`, `base_sites.json:11,21,32,43,54,65,76,87`). Flat canonical fixture site: `survey-leemid`, ground range 0.002 m (`:67`) — slope rejection (`base.js:394-400`) cannot flake fixtures there | `data/game/base_sites.json` |
| Piece cap 64 (`base.js:18`, enforced `:382`); `listPieces()` returns `{...p, cell, index}` in array order (`base.js:673`) — index is the resolver's currency (`:4871`), and removal shifts indices, which is why the cache is keyed by signature, not index alone | `web/base.js:18,673` |
| `serialize()` captures `type/cell/rot/hp` per piece + `siteId` (`base.js:412-418`) — sufficient signature payload: damage, repair, place, remove, rotate all change it (hp included) | `web/base.js:412-418` |
| Probe pattern to mirror: `__rsw.gateState = () => JSON.parse(JSON.stringify(gateOpenBySite))` (`:5265`), `__rsw.baseColliders` scalar (`:4554`), `__rsw.rebuildBaseColliders` exposed (`:5259`), `__rsw.base` raw module (`:5232`). Init block `initBase :5214-5287` | `web/game.js:5214-5287` |
| Log pattern to mirror: capped ring array assigned live to `window.__rsw` (`buildSoundLog`, cap 50, `:5729-5734`); console convention `console.log('[rsw] …')` (`:1774,2027`) — used sparingly, once per raid in S (§3) | `web/game.js:1774,2027,5729-5734` |
| Bypass path: `__rsw.base` (`:5232`) lets a probe call `base.load/tryPlace` directly, skipping rebuild. Mitigation is in the probe/raid read paths (§2.5 `ensureEnclosureShadow()`), not at every mutation site | `web/game.js:5232` |
| Shell `pointInPoly` (`:3791-3799`) has **no** boundary-inside rule; module `pointInPolygon` does (`base.js:183-203`, EPS 1e-6). For the ocean mask, follow the module rule (boundary = inside); today immaterial (rect-site cell centres sit at +0.25/+0.75 m, never on an edge), pinned for future polygons | `web/game.js:3791`, `web/base.js:183-203` |
| Telegraphs forecast neither `fL` nor geometry (`:4917-4943`) and stay untouched in S; dawn report lines (`:4902-4906`) likewise. S must not quote `fS` to players | `web/game.js:4900-4906,4917-4943` |

## 2. Compute spec (all bounds derived, none measured)

Helper lives shell-side in `web/game.js` (gate state is shell-side;
`base.js` stays scene-only per its header `:3-5`). State + helpers go
textually **before** `rebuildBaseColliders` (anchor: after
`archiveActiveSite()` ends `:4516`, before the `:4517` comment) so the
`let` cache is initialised before any call can execute. Function
declarations hoist; `let` state does not — do not rely on hoisting.

### 2.1 Raster domain — numbers at a 12×16 m site

| Item | Value | Derivation |
|---|---|---|
| Cell | 0.5 m | Placement snap (`base.js:363`) |
| Unpadded grid | 24 × 32 = **768 cells** | 12/0.5 × 16/0.5 (all sites `size_m:[12,16]`) |
| Padded grid | 26 × 34 = **884 cells** | +1-cell ocean ring each side (flood seed + ray exit) |
| Origin | polygon min corner | `base.js:338-339` pattern, recomputed from `base.getSite().polygon_m` (`base.js:654`) — never hardcode 12×16 |
| Ocean mask | cell centre outside polygon ⇒ ocean (passable), boundary = inside | module rule `base.js:183-203`; site boundary is **not** a barrier (§4/F8) |
| Coarsening guard | if bbox needs >128 cells/axis at 0.5 m (>64 m), `cell = max(0.5, maxDimM/128)` | never triggers today; semantics degrade per `enclosure.md` Risk 5. A site needing coarsening blocks M promotion (G3 note) |
| Buffers (transient, per compute) | barrier `Uint8` 884 B + visited 884 B + inside 884 B + segment `Int16` 1,768 B + BFS queue `Int32` 3,536 B ≈ **8.0 KB** | allocated per compute; GC-trivial at per-action frequency. No pooling in S |

### 2.2 Barrier rasterisation

For each piece with `hp>0` and (`fence`, or `gate && !isGateOpen(p)`):

- rect from `base.footprint()` (`base.js:345-358`): `[cx−hw, cx+hw] × [cy−hd, cy+hd]`;
- mark every microcell with **positive-area overlap on both axes**
  (`>1e-9`, mirroring `rectsOverlap base.js:366-369`): cell index range
  `ix ∈ [floor((minX−ox)/cell) … ceil((maxX−ox)/cell)−1]` clamped to
  the padded grid, same for `y`;
- store owning piece index in the segment array (M/L breach targeting;
  unused in S beyond counts).

Why overlap-area, not centre-in: a 0.3 m fence marks 1 row centred
mid-cell, 2 rows on a boundary — either way uncrossable — and it seals
the ≤0.5 m perpendicular corner notches that legal pinwheel pens
require (§4), which centre-in would leak. Cost: a 2×0.3 m rect touches
at most 5×2 = **10 cells** (offset along length) → ≤64 pieces × 10 =
**≤640 writes**, typical aligned fence 4×1 or 4×2 = 4–8 cells. Other
types never rasterise, even collidable ones (`:4537-4539`): a ring of
stashes is not a wall.

### 2.3 Flood-fill (enclosure test)

4-connected BFS from the padded border ring through every non-barrier
cell (ocean and in-polygon free cells equally passable). Enclosed
cells = in-polygon, non-barrier, never visited. Barrier connectivity
is implicitly 8-connected (standard pairing: diagonal wall contact
seals, diagonal free contact does not leak). Target test: target
footprint centre-cell ∈ enclosed set — safe because placement forbids
footprint overlap (`base.js:387-391`), so no barrier rect can cover a
target's centre-cell with positive area. Cost: **≤884 visits**,
Int32 ring queue, no recursion.

### 2.4 Coverage rays + shadow factor

Targets in S: **every intact interior-type piece** (stash, workbench,
water_collector, campfire, garden_plot, bedroll — the `RAID_DMG`
interior set `:4711,4889-4894`), rubble interior pieces included in
the probe with `intact:false, c:null, fS:null`. Computing all pieces
(not just `firstOf`) costs more but gives M/L duplicate evidence
(F9) for free; the timing gate (G3) can shrink this to the 6-type
`firstOf` set if p95 fails.

Per target, from footprint centre `(cx, cy)`:

- 64 headings `θ_k = k·2π/64`, k=0 = +x (`cos/sin` table precomputed
  once at module scope — 64 floats, no per-compute trig);
- Amanatides & Woo DDA over the same raster starting at the centre
  cell; **tie rule: step both axes on an exact tMax tie** (pinned so
  fixtures are reproducible; the flood/enclosed override below makes
  ray corner-cutting non-load-bearing);
- hit = first entered cell is barrier; miss = exits padded domain.
  `c_p = hits/64`.
- `fS_p = enclosed(p) ? FLOOR_SHADOW : 1 − (1 − FLOOR_SHADOW)·c_p`,
  `FLOOR_SHADOW = 0.25` (module-scope const beside the cache; the
  *only* place the candidate floor is named in S).

The enclosed override is load-bearing: DDA can corner-cut a diagonal
seal and score `c_p<1` for a truly closed ring; enclosed must win.

Cost: DDA steps per ray ≤ `nx+ny` = 60 grid crossings (padded
26+34). M-relevant set: 6 × 64 rays = 384 rays ≈ **≤23,040 steps**.
Shadow all-pieces worst case: 64 × 64 = 4,096 rays ≈ **≤245,760
steps**. Segments count at full weight while `hp>0` (V1, matching
collider semantics `:4538`); hp-weighting is an L decision, pinned by F6.

### 2.5 Signature guard + hook (diff sketch — NOT applied)

```js
// ANCHOR: web/game.js after archiveActiveSite() (:4516), before :4517 comment
const ENCLOSURE_FLOOR_SHADOW = 0.25, ENCLOSURE_CELL_M = 0.5, ENCLOSURE_RAYS = 64;
let enclCache = null, enclSig = '', enclComputes = 0, enclHits = 0, enclLastMs = 0, enclMaxMs = 0;
const enclShadowLog = [];               // cap 50, mirror buildSoundLog :5729-5734

function enclosureSignature() {          // '' when unavailable
  if (!base || !base.isLoaded()) return '';
  const site = base.getSite(); if (!site) return '';
  return site.id + '\n' + JSON.stringify(base.serialize())
       + '\n' + JSON.stringify(gateOpenBySite[site.id] || {});
}
function ensureEnclosureShadow() {       // sig-checked; computes iff stale
  const sig = enclosureSignature();
  if (!sig) { enclCache = null; enclSig = ''; return null; }
  if (sig === enclSig && enclCache) { enclHits++; return enclCache; }
  const t0 = performance.now();
  try { enclCache = computeEnclosureShadow(/* §2.2–2.4 */); }
  catch (e) { enclCache = null; pushEnclLog({ error: String(e && e.message || e) }); }
  enclSig = enclCache ? sig : '';        // failed compute retries next call
  enclComputes++; enclLastMs = Math.round((performance.now() - t0) * 100) / 100;
  enclMaxMs = Math.max(enclMaxMs, enclLastMs);
  return enclCache;
}
```

Hook — exactly one line, **after** prune (`:4553`) so segments and
signature see post-prune gate state, before visuals (`:4555`):

```js
// in rebuildBaseColliders(), between :4554 probe line and :4555:
  window.__rsw.baseColliders = baseTailPolys.length;
+ ensureEnclosureShadow();
  rebuildGateVisuals();
```

`serialize()` already includes `siteId`, type/cell/rot/hp for ≤64
pieces (`base.js:412-418`) ≈ ≤2 KB string — one serialise per rebuild
call (per player action, never per frame) is the guard's whole cost.
`update()` ghost re-validation (`base.js:643-646`) is the pattern
explicitly **not** copied.

Read paths call `ensureEnclosureShadow()` first (cheap sig check):
the `__rsw.enclosure()` probe (§3) and the raid shadow-compare (§3).
This covers the direct-`base.*` bypass (§1) without new mutation
hooks — freshness no longer depends on any caller remembering rebuild.

### 2.6 Failure isolation

`computeEnclosureShadow` failures (null footprint, missing site,
exception) must never propagate into `rebuildBaseColliders`: colliders
and gate visuals are gameplay, enclosure S is telemetry. Catch in
`ensureEnclosureShadow` (sketch above), clear cache, keep `enclSig=''`
so the next rebuild retries once rather than caching a failure as
valid. Probe then reports `available:false` (§3) — distinguishable from
"computed, nothing enclosed".

## 3. Shadow telemetry (`__rsw` probe + log)

Two surfaces, both mirroring existing patterns (§1). Assign in the
`initBase` probe block beside `gateState` (`:5265`):

```js
window.__rsw.enclosure = () => {          // fresh clone, gateState pattern
  const c = ensureEnclosureShadow();
  return c ? JSON.parse(JSON.stringify(c)) : { mode: 'shadow', available: false };
};
window.__rsw.enclosureLog = enclShadowLog; // live ref, buildSoundLog pattern (:5734)
```

Probe object (plain JSON, no Sets/Maps — stringify-safe):

```js
{ mode:'shadow', available:true, siteId, sig,
  grid:{ cellM:0.5, nx:26, ny:34, pad:1 }, barrierCells, enclosedCells,
  live:{ intactPerim, factor },            // fL recomputed as :4884-4885 does; for comparison only
  targets:[{ index, type, hp, intact, enclosed, c, fShadow }],   // §2.4 target set
  stats:{ computes, cacheHits, lastMs, maxMs } }
```

Log entries (ring, cap 50 by shift — exact `buildSoundLog` discipline):

1. **Compute entries** — pushed inside `ensureEnclosureShadow` only
   when a recompute actually runs (never on cache hits):
   `{kind:'compute', siteId, pieces, barrierCells, enclosedCells, ms}`.
2. **Raid-compare entries** — one per `resolveRaidNight` call, pushed
   in the breach branch immediately after `factor` is computed
   (`:4885`, before `applyBaseDamage :4897`) and in the closed-gate
   branch (`:4873`, informational only). Read-only: it must not touch
   `entries`, spill, or `stealEligible`. Shape:
   `{kind:'raid', branch:'breach'|'closed-gate', day, S, liveFactor,
     intactPerim, targets:[{index,type,enclosed,c,fShadow,
     liveAmt, shadowAmt}]}` where amounts use shipped scaling
   (`raidScaled :4733` × `RAID_DMG :4711`, JS `Math.round`):
   `liveAmt = round(raidScaled(base)·fL)`,
   `shadowAmt = round(raidScaled(base)·fS_p)`. First-`stash` spill
   hypothetical (M semantics, logged not applied):
   `shadowSpill = enclosed(stash) ? round(spill·0.25) : round(spill·fS_stash)`.
3. **Console**: exactly one line per raid-compare entry, house prefix:
   `console.log('[rsw] enclosure shadow: ' + branch + ' live×' + fL +
   ' stash enc=' + … + ' c=' + … + ' fS=' + …)`. **No** console output
   on ordinary recomputes (placement spam); the log array is the
   recompute record. Headless probes read `__rsw.enclosureLog` /
   `__rsw.enclosure()`; nothing here writes localStorage (save shapes
   `rsw.base.v1` `base.js:17`, `rsw.base.sites.v1`/`gates.v1`
   `game.js:4475-4476` untouched).

## 4. Fixtures F1–F12 — shadow expectations

Layouts/coordinate conversion per `enclosure.md` §6 (metres from site
polygon min corner; `cell = centre/2 − 0.5`; build via `tryPlace`,
assert `ok`; canonical site `survey-leemid`). S asserts **shadow
values only**; "live today" is the regression column (must be
byte-identical pre/post S). Coverage ranges ±1 ray (±0.016) unless
stated; damage via JS `Math.round` (.5 rounds up).

**F2 canonical pinwheel pen** (placement-valid: collinear neighbours
touch exactly, no rect overlaps — strict `rectsOverlap base.js:366-369`):
centre-lines x 4–8, y 6–10; stash (6,8). South (5.5,6),(7.5,6) rot0;
east (8,7.5),(8,9.5) rot1; north (6.5,10),(4.5,10) rot0; west
(4,8.5),(4,6.5) rot1. Probe `baseColliders` = 8 pen pieces + interior.

| # | Layout | Shadow expectation (S) | Live today (regression) |
|---|---|---|---|
| F1 | 4 fences scattered corners (1.5,1.5),(10.5,1.5),(1.5,14.5),(10.5,14.5) rot0; stash (6,8) | Not enclosed; `c∈[0.10,0.30]`, `fS∈[0.78,0.93]` (point ≈0.19/0.86) | `n=4 ⇒ fL=0`, stash 0 — the exploit S exists to expose |
| F2 | Pinwheel above; stash + one of each interior type inside | **Enclosed** all inside targets; `fS=0.25`; hypothetical S3 interior stash6·bench5·collector4·campfire3·garden3·bedroll1 = 22 | `fL=0` (n=8) interior 0 — identical live total, different reason (logged) |
| F3 | F2 south-east fence → gate (7.5,6) rot0. Closed, then open via `toggleGateAt` (`:5260`/`setGateOpen :4612-4624`) | Closed: enclosed, `fS=0.25`. Open: not enclosed, `c∈[0.84,0.95]` (2 m gap at 2 m subtends ≈53° ⇒ point ≈0.85), `fS∈[0.29,0.37]`, probe/cache flips on toggle without manual rebuild call beyond `:4620` | Closed: absorb branch (gate 45-share S3 + chip, interior 0). Open: breach, `fL=0` (n=8) |
| F3b | F3-open + isolated closed gate (1.5,14.5) | Shadow: pen **not** enclosed (gate segment is local only); log branch=`closed-gate` | Absorb branch — interior 0 despite open pen. **Pinned known flaw**; M retains, L removes (`enclosure.md` Risk 2) |
| F4 | F2 minus north pair (3-sided), stash (6,8) | Not enclosed; `c∈[0.67,0.80]`, `fS∈[0.40,0.50]` — strictly between open and enclosed, no cliff | `fL=0` below n≥4 pieces remaining (6) → 0 |
| F5 | F2, first fence hp=10 (hp via load payload `base.js:436`); forced S7 (`dayLengthFor`/`forceRaidNight :4726` path) | Enclosed stash; log `shadowSpill=round(60·0.25)=15`, hypothetical stash total = 15 + `round(58·0.25)=15` = **30** (JS .5-up) | Spill 60 unfactored (`:4887`) + stash share 0 (`fL=0`) = **60** applied |
| F6 | F2, every fence hp=1 | Enclosed, `fS=0.25` (V1 binary pin); hypothetical S3 stash = `round(29·0.25)+round(25·0.25)` = 7+6 = **13** (first fence 1 hp ⇒ spill 29) | `n=8 ⇒ fL=0`; applied stash = spill 29 only. 1-hp loop still "encloses" in shadow — deliberate, L hp-weighting decision |
| F7 | F2, south-east fence hp=0 | Not enclosed; `c∈[0.84,0.95]`, `fS∈[0.29,0.37]`; `__rsw.baseColliders` drops exactly 1 vs F2 (`:4538,4554`) — collider/enclosure agreement asserted | Breach branch, `n=7 ⇒ fL=0` |
| F8 | (a) 3-sided pen + 4th-side fence centred on south boundary row (y≈0.5). (b) Same minus that fence, stash hugging border | (a) Enclosed — fence's own raster row seals it. (b) Not enclosed — **boundary is not a segment** (§2.1) | Both `fL=0` when n≥4 pieces present (a); (b) n=6 ⇒ 0. Shadow differentiates, live cannot |
| F9 | F2 pen; outside stash at (10,8) placed **before** inside stash (`firstOf` picks outside) | Probe targets: inside stash enclosed `fS=0.25`; outside stash not enclosed, westward rays hit pen ⇒ `fS∈(0.25,1)` partial, strictly > inside stash's. Both listed (all-pieces targets, §2.4) | Only `firstOf` (outside) stash ever damaged (`:4888`); inside duplicate immune — pinned |
| F10 | F2 variant, one full 0.5 m straight gap mid-south-side (ends offset so exactly one microcell column is free in the fence row; builder verifies placement `ok` + gap via probe `enclosedCells` leak path) | **Not enclosed** (flood leaks) **and** `c≥0.95 ⇒ fS≤0.29` — flood/coverage disagree by design; both asserted, neither overridden | `fL=0` (n=8). Shadow's no-cliff property is the point |
| F11 | F3 closed gate rotated 90° to east side (8,7.5) rot1 replacing E1 (via `baseRotateSelected :4636-4641`); then F3-open gate rotated in place | Rotated-closed: still enclosed (footprint swap `base.js:342-344`, recompute via `:4639`). Rotated-open: gate key orphans (`:4480,4547-4553`) ⇒ live state defaults **closed** ⇒ enclosed again. Fixture pins the surprise (Risk 7) | Same state-default behaviour today (absorb branch) — shadow follows live `isGateOpen` by construction |
| F12 | Build F2 → archive → `switchSite` (`:4952-4985`) to empty site → switch back; reload mid-test | Empty site: probe `targets:[]`, `enclosedCells:0`, or `available:false` pre-load — never stale F2 data (sig includes `siteId`, cache clears). On return: enclosed restored. **No new localStorage keys**; existing key set byte-identical shapes | Unchanged by S |

## 5. Promotion criteria to live M (all gates required)

M = replace breach-branch interior factor with per-target `fS_p`,
factor spill by stash `fS`, gate steal on `!enclosed(stash)`
(`enclosure.md` §2.5) — a separate diff, not this slice. Promote only when:

- **G1 Fixtures:** F1–F12 shadow assertions (§4) pass headless on
  `survey-leemid`, including F10's flood/coverage disagreement and
  F12's no-stale-cache swap.
- **G2 Shadow-only regression:** live raid outcomes on F3-closed,
  F3b, F1, open/no-piece layouts are **identical** to HEAD `93fc92e`
  (same `__rsw.lastRaidReport` damaged list/hp) with S applied —
  proves zero behaviour change, including via the raid-compare log
  path (§3).
- **G3 Measured cost:** 200 recomputes over F2 + a 64-piece worst case
  (all barriers + all interior types): p95 <2 ms desktop-class,
  <5 ms phone-class CPU, read from `stats.lastMs/maxMs` + log `ms`
  fields (measure, don't assume — §2 numbers are bounds). Failure ⇒
  drop rays 64→32 (re-pin `c` ranges ±2 rays = ±0.0625) or restrict
  targets to the 6-type `firstOf` set, then re-run G1+G3. A site
  needing raster coarsening (§2.1) also blocks promotion.
- **G4 Cache discipline:** 10× `rebuildBaseColliders()` with unchanged
  layout ⇒ `stats.computes` +0, `cacheHits` +10. Direct
  `base.load()` bypass (§1) ⇒ next `__rsw.enclosure()` recomputes
  exactly once and reflects new layout.
- **G5 Divergence audit:** ≥20 forced raids (`__rsw.runRaidNow :5243`)
  across F1/F2/F3-open/F3b/F5 fixtures; every raid-compare log entry's
  live-vs-shadow divergence is classified (floor-diff / enclosed /
  coverage / spill / branch). Zero *unexplained* divergences. Count
  of enclosed-but-`c<0.9` targets (DDA corner-cut cases) recorded —
  enclosed-override in M rests on this count being small/explained.
- **G6 Owner decisions recorded:** (a) FLOOR for M — ship
  defensefloor 0.25 first, or adopt 0.25 inside the M diff (live is
  floor 0 at HEAD, §1); (b) factored-spill + no-steal-when-enclosed
  balance deltas signed off (F5: 60→30 is a defence buff beyond any
  floored-count table); (c) L commitments for closed-gate absorb
  removal + hp-weighting noted as roadmap (else M's geometry is
  bypassed by one shut gate anywhere, F3b).
- **G7 Failure isolation:** unavailable-state probe (fresh page,
  pre-`base.ready`, or cache-cleared) returns `available:false` while
  `__rsw.baseColliders`, gate visuals, and a forced raid all still
  work; a throwing compute (forced fault injection in test only)
  leaves the same trail in the log (`{error}` entry, `enclSig=''`).

## 6. Top risks

1. **Floor conflation.** Live `fL` floors at 0 today (`:4885`);
   `fS` floors at 0.25. Every F1/F2/F6 divergence mixes a floor change
   with geometry. Mitigated by logging raw `enclosed`/`c_p` + both
   factors (§3) and gate G6 — but any consumer quoting only `fS` vs
   `fL` will misattribute. M diff must state its FLOOR explicitly.
2. **Corner tolerance is a tuning knob in raster form.** Overlap-area
   marking (§2.2) seals ≤0.5 m perpendicular notches centre-in would
   leak; too generous ⇒ sloppy pens read enclosed, too strict ⇒ no
   legal pen exists (square corners placement-invalid, `base.js:390`).
   F2/F10 pin the chosen middle; any cell-size/ray-count change
   re-opens it and must re-run G1.
3. **Closed-gate absorb dominates M.** F3b: one shut gate anywhere ⇒
   interior 0 (`:4869,4873`) regardless of enclosure. S is invisible
   to players so nothing is learned yet, but promoting M without the
   L roadmap (G6c) teaches "shut any gate = safe" permanently.
4. **1-hp binary segments (F6).** Cheapest legal loop earns the floor
   tonight, mutating the exploit from scattered fences (F1) to an
   unrepaired pinwheel. Strictly better than today (8+ connected
   pieces; breach/spill still land), but the L hp-weight rule is an
   owner decision, not a detail.
5. **Stale-cache surface.** Signature covers serialize+gate map, but
   the raw `__rsw.base` bypass (§1) and index shifts on remove mean
   any *future* read path that skips `ensureEnclosureShadow()` can
   serve wrong-site/wrong-index factors. M must call the ensure at
   every factor read; G4 tests the two known paths.
6. **Phone cost unmeasured.** 246k DDA steps worst-case (§2.4) is
   arithmetic, not a profile; phone-class CPUs + GC from per-compute
   allocs could miss G3. Fallbacks are pre-pinned (rays 32, targets
   `firstOf`-only) so a G3 failure is a spec branch, not a redesign.
7. **Gate-key fragility leaks in.** Rotate/remove/replace orphans the
   gate key ⇒ state silently defaults closed (`:4547-4553`, F11).
   Enclosure follows live state (consistent colliders/visuals), but a
   player rotating an open pen gate may find the ring sealed. Fix
   belongs to a gate-identity lane; S only pins the behaviour.

## 7. Slice order (implementation, not applied here)

1. **S1 — compute + cache + hook + probe.** State/signature/ensure
   (§2.5 sketch) anchored after `:4516`; core compute (§§2.1–2.4);
   one-line hook after `:4554`; `__rsw.enclosure/enclosureLog`
   beside `:5265`. No raid-path edits. Acceptance: G1 (values),
   G4, G7.
2. **S2 — telemetry.** Compute-entry pushes (in ensure) + raid-compare
   entries + one console line per raid (§3). Read-only at `:4885` /
   `:4873`; `entries`/spill/steal untouched. Acceptance: G2, G5
   data collection begins.
3. **S3 — measure + audit (docs/probe only).** 200-recompute timing
   runs (G3), ≥20 forced-raid divergence classification (G5), owner
   G6 decisions recorded. No code change unless G3 fallback triggers.
4. **M — separate spec/diff:** live breach-branch `fS_p`, factored
   spill, steal gate, telegraph/dawn/palette readout quoting
   share+spill combined. Rollback = one flag; cache is derived state,
   saves already compatible both ways.

## 8. Proof bar

- **Fixtures:** §4 F1–F12 shadow assertions via headless probe
  (`__rsw.enclosure()`, `__rsw.enclosureLog`, `__rsw.baseColliders`,
  `__rsw.lastRaidReport`), builders asserting `tryPlace` `ok` on
  `survey-leemid` (`base_sites.json:67`, slope-safe).
- **Regression:** G2 byte-identical live outcomes vs HEAD on
  closed-gate / open / no-piece / F3b layouts; `python -m pytest
  tests -q` unaffected (no Python surface touched) — supporting
  evidence only, game.js has no Python harness.
- **Timing/cache:** G3 p95 + G4 counter assertions from probe stats.
- **Persistence:** F12 — localStorage key set/shapes unchanged
  (`rsw.base.v1`, `rsw.base.sites.v1`, `rsw.base.gates.v1`); shadow
  cache rebuilt on boot (`:5281-5282` path) with no save-shape change.
- **Phone:** S has no player-facing surface, so no phone acceptance
  in S; M's readout/telegraph copy requires real-device portrait
  evidence before M is "done" (headless = supporting only).

Skipped: browser/phone run, any code change, and the M/L diffs
(cloud/light brief) — compute exists only as this spec + fixture
expectations. Risk the owner must know: Risk 1 — at HEAD the live
floor is 0, so shadow-vs-live divergences in F1/F2/F5 are part
geometry, part the not-yet-shipped 0.25 floor; promote M only after
G6 records which change is being adopted, or the dawn-report numbers
will credit enclosure for defensefloor's work.

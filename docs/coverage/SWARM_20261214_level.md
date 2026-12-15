# SWARM 2026-12-14 — World & Level Design (rebuild #4)

Cloud/light pass only: `docs/coverage` latest checkpoint
(`CRITIC_CHECKPOINT_20261214-2005.md`), `REBUILD4_QA_CHECKLIST.md`,
`MAP_COMPLETENESS_AUDIT.md` rebuild‑#4 re‑audit, `data/game/*.json`,
`data/photo_spots.json` + `web/photo_spots.js`, `web/game.js` (grind
extras, minimap, survival route), `web/scavenge.js`, `web/base.js`.
No Blender, render, browser or GLB parse.

## Verdict

**Geometry‑ready, POI‑starved.** Rebuild #4 measured buildings
2,271/2,284 = **99.4% in‑extent** and corridor roads 244/271 = **90.0%**
(unchanged vs #3; the 26 corridor misses sit outside TERRAIN_RECT by
design, +1 bridge‑naming artifact — audit §§rebuild‑#4). The masses exist
town‑wide, east and north included. But all three gameplay layers —
survival, skate, photo — collapse onto Turner Lindsey + downtown/US‑72
+ the downtown spawn block, and survival onto a single fixed ingress
corridor. With the likeness gate removed (checkpoint 20:05), the next
failure mode is not facade accuracy; it is that the built east/north
town has no POI, no route and no minimap reason to visit it.

Counts that drive the verdict:

| Layer | Records | Spatial span | Concentration |
|---|---|---|---|
| Survival base sites | 8 (`data/game/base_sites.json`) | x −224…2306, y −3334…1604 | 3 within ~200 m downtown/US‑72 east (placeholder, downtown‑edge, strip‑east) |
| Survival loot + objectives | ≤10 nodes, 3 steps (`game.js:6862`, `scavenge.js:109`) | one segment [1500,−2420]→[2280,−2665] (~820 m) | west‑ingress corridor only; objectives sign→strip→hall on the same line |
| Skate spots | 3 grind props (`game.js:3482–3505`) | ±16 m along / ±11 m side of downtown spawn anchor | one cluster at spawn; no `data/game/skate_spots.json` exists |
| Photo spots | 10 (`data/photo_spots.json`, `web/photo_spots.js`) | TL corridor + downtown | 7/10 Turner Lindsey (6 of them in the south cluster), 3/10 downtown/US‑72 |
| Base pieces | 8 types (`data/game/base_pieces.json`) | — (not spatial) | all flat, h 0.25–1.2 m |

Terrain extent is −712…6100 × −3512…4500 (~6.8 × 8.0 km). **Zero base
sites, photo spots, skate clusters or loot nodes sit at x>2306 or
y>1604** — the entire eastern third and far north are built (slice‑16
Tier2, QA views `se_tail`, `church_us72e_yaw0`, `qa4_veg_east19`,
`qa4_veg_north19`) and gameplay‑empty.

## Glossary (this world's usage, 7 terms)

- **POI** — a named, reachable point the player is given a verb for
  (loot, grind, shoot, build, objective); a building with none is scenery.
- **Sightline** — the unobstructed view cone from a POI/approach to its
  target landmark or next POI; here mostly road‑axial, eye 1.65 m.
- **Landmark / readability** — a silhouette+label a player can identify
  and steer by at distance (Town Hall, church, strip pylon); minimap
  currently labels only 4 of these.
- **Negative space** — open, buildable/rideable emptiness around POIs;
  essential for bases and skate run‑up, dead when it has no POI in it.
- **Ingress/escape route** — the road corridor in and a *different*
  corridor out; survival currently has ingress only (one fixed segment).
- **Dead zone** — built, traversable space no layer rewards visiting:
  x>2306 / y>1604 for every mode, plus the two loot‑0 base fields.
- **Verticality** — usable height difference (overlooks, raised lines,
  multi‑level pieces); currently ~zero — skate lift 0.47 m, pieces
  ≤1.2 m, all photo eyes at 1.65 m.

## Top 5 world gaps

### 1. East/north dead zone — the built town has no destination (all modes)

Slice‑16 east/north Tier2 masses and slice‑19 vegetation (+179 trees,
east/north gains) materialised in rebuild #4, and the QA checklist
already proves camera positions there (`qa4_veg_east19` eye
4169,−3254; `qa4_veg_north19` 1937,4287; `se_tail` 4308,−3291;
`church_us72e_yaw0`/`us72_vista` 3097,−2921). Against that: 0/8 base
sites, 0/10 photo spots, 0 skate clusters, 0 loot nodes in that space.
A player in any mode who rides east or north leaves every scoring,
loot and completion system behind. This is the single largest
placement‑first fix: the geometry cost is already paid.

### 2. Survival is one corridor, disconnected from base choice

`initSurvival` hard‑codes loot to `planRouteNodes([1500,−2420] →
[2280,−2665], max 10, spacing 55)` and the 3 objectives sit on the same
line (town sign → strip → Town Hall). The 8 surveyed base sites are
build plots only; picking one does not move loot, objectives or
ingress. Two sites survey **loot_250m = 0** (US‑72 west −224,−1718;
LeeMid 1198,−3334, 0 buildings in 30 m, enclosed_frac 0.0) and the
north terminus has 14/250 m at 196 m from water — viable as "quiet
camps" only if a route feeds them, which none does. Result: the
survey's richest sites (downtown‑edge 58/250 m, strip‑east 61/250 m)
sit on the one corridor that already has loot, while remote sites
strand the player off‑economy. There is also no second ingress and no
escape loop: raid pressure (Phase E) on a 12×16 m plot with
enclosed_frac 0.0 at 7/8 sites means defence is fence‑pieces on an
open field edge, identical everywhere.

### 3. Skate coverage = one spawn‑block cluster

Skateable extras are generated in code, not data: at the downtown
spawn anchor, candidates at along ∈ {−16,−6,6,16} × side ±11 m, capped
at **3 props** (2 ledges + 1 rail, 4 m long, lift 0.47) that pass
`clearOfBuildings(…,3.0)`. That is the whole town's grindable surface.
The 2:00 timed run can only chain tricks within ~32 m of spawn; every
other POI the game names (photo spots, strip forecourt, TL bend) is
grind‑dead. The 10 photo spots are *not* skate POIs — no data links
them — so the two systems that both want "places along roads" ignore
each other. Minimap cyan dots (`grindSpots`) faithfully show one dot
cluster and nothing else.

### 4. Photo spots teach a two‑place town

Stations 1–6 are all Turner Lindsey south/central (1109,−899 …
276,−708), #7 is the isolated north terminus (−49,1586), #8–10 are
downtown/US‑72 within ~200 m of each other. Missing entirely: US‑72
east church vista (already a QA view at 3097,−2921, not a station),
SE tail, LeeMid, Wheeler‑lake shore, US‑72 west, and the V3 north
connector (Wheeler→Co55→AL‑207→Co92) which has a drive‑video route
but no station on it. Because visiting all 10 is the photo‑challenge
completion condition, completion currently certifies "saw Turner
Lindsey and downtown" and nothing about the other 80% of the extent.
The 6‑station south‑TL cluster also wastes sightline variety: stations
2/3/4 are ~140 m apart looking at overlapping frontage.

### 5. Flat, identical, unenclosed build space — and the default site is the placeholder

All 8 base sites are the same 12×16 m rectangle; enclosed_frac is 0.0
except downtown‑edge (0.2). No site offers a chokepoint, a back wall, a
water edge with road access (shore site: water 9 m but road 102 m), or
any vertical option — pieces top out at 1.2 m (gate), so "build and
hold" has one spatial shape everywhere. Compounding it:
`web/base.js:615` boots on `sites[0]`, which is
`us72-strip-placeholder` — the only record with `conf:"estimated"`, no
metrics, note "placeholder, needs visual approval" — while the
best‑surveyed site (downtown‑edge: slope range 0.15 m, road 5.5 m,
loot 58/250 m, water 50 m) sits at index 1. First‑run readability
points at the least‑verified plot. (All 7 survey sites still carry
"needs visual approval"; none should be promoted silently — see proof
bar.)

Cross‑cutting: the minimap (150 px, ±350 m window, `game.js:2052+`)
draws roads, cars, grind dots and **4 landmark labels only** (Town
Hall, Church, Turner Lindsey pts[0], US‑72 strip). No base sites, no
photo spots (except #8 via the strip label), no loot nodes, no
objectives. Even if POIs existed east/north, the player could not
navigate to them; at 700 m window and town scale 6.8×8 km, most POIs
are simply off‑map.

## Prioritised slices

### S — data‑only / small code, no Blender (do first, placement+survival first)

- **S1. Promote the default site.** Reorder `base_sites.json` so
  `survey-downtown-edge` is `sites[0]` (or point boot selection at
  `conf:"survey-estimated"` best‑metrics site); demote/flag the
  placeholder. JSON‑only; keep per‑site archives keyed by id.
- **S2. Two photo stations on already‑proven QA roads.** #11 US‑72 east
  church vista (reuse `church_us72e_yaw0`/`us72_vista` eye 3097,−2921,
  eye‑height back to station standard 1.65 m, yaw from QA re‑aimed
  at the church), #12 SE tail (4308,−3291, yaw 37). These are road
  points with known‑good frames; cost is two records + regen of
  `web/photo_spots.js`. Do not copy QA `eye_h` 9 m veg views as
  stations without re‑aiming at 1.65 m.
- **S3. Minimap POI layer.** Draw, inside the existing ±350 m window
  and existing 34×11 px declutter: base sites (all 8; colour‑tier by
  loot_250m: ≥50 rich / 1–49 modest / 0 quiet), photo spots
  (visited/unvisited), survival loot nodes + current objective, skate
  dots (already). Labels only for the booted base site + nearest POI.
  Pure `drawMinimap()` work; proves or refutes gaps 1–4 on screen.
- **S4. `data/game/skate_spots.json` as the single source.** Move the
  spawn cluster into data (anchor, props, lift) so clusters become
  listable/testable like base sites; no new clusters yet.

### M — small systems work, rides next rebuild only where geometry is needed

- **M1. Second survival ingress + escape loop.** Add a second
  `planRouteNodes` segment (e.g. north terminus −70,1604 → Turner
  Lindsey → town sign, or east church 3097,−2921 → Town Hall), max 10,
  its own objective steps, so remote/north/east base sites sit on a
  fed route and the first ride‑in is no longer the only way in/out.
  Reuse north‑terminus metrics (14 loot/250 m, road 8.4 m) as the
  viability floor; LeeMid/US‑72‑west stay "quiet camp" flavour, now
  honestly off‑route instead of silently stranded.
- **M2. Skate clusters at existing POIs.** 4 more clusters × (2 ledges
  + 1 rail) anchored at photo #9 forecourt, #5 TL bend, #7 north
  terminus, US‑72 east church (#11/S2) — each through the existing
  `clearOfBuildings` gate and the switchable extras mesh. Timed runs
  can then chain spawn → strip → east.
- **M3. Two new surveyed base sites (east, north‑mid).** Survey with
  the same metric set already in `base_sites.json` (ground_range,
  road_dist, loot_100/250 m, water_dist, enclosed_frac) near the S2/M2
  anchors; include only after the proof‑bar views pass. Targets:
  one east near the church vista, one mid‑north on the Co55/AL‑207
  connector so the V3 route has a destination.
- **M4. One verticality POI.** A raised lookout/ledge line at the
  strip or church (the QA veg views already prove 5.5–9 m sightlines
  read well there). Geometry rides rebuild #5 (pine/awning already
  queued per checkpoint); until then, no elevated POI is claimed.

### L — later / owner calls

- **L1. Ring route + full‑map minimap.** A signed loop (west ingress →
  downtown → east church → north connector → TL north → back) with
  loot/skate/photo nodes chained, and a zoom‑out/full‑extent minimap
  toggle. Only worth it once M1–M3 put POIs on the ring.
- **L2. Backdrop roads (57/222 = 25.7% covered) and the 142
  outside‑extent buildings.** Terrain‑extension decision, not level
  tuning: do not route any POI onto unbuilt road until the corridor
  decision is made; the 26 outside‑terrain corridor misses are the
  hard boundary for S/M slices.
- **L3. Multi‑level holdings.** Interiors/animation are PARKED
  (checkpoint 20:05); keep bases single‑level 12×16. Revisit only if
  M4's vertical POI proves players use height.

## Proof bar (named in‑world views + minimap)

A slice passes only with: (a) the named view below at the stated eye/
target, (b) the minimap state at that position, (c) POI reachable on
built corridor geometry (90% corridor; never on an outside‑terrain
miss), loot node 5–8 m off‑wall off‑road per `scavenge.js` spec, base
plot clear of buildings, skate prop passing `clearOfBuildings(·,3.0)`.
Existing QA views are reused, not re‑shot differently
(`REBUILD4_QA_CHECKLIST.md` §2 conventions: yaw 0=N, eye/target table).

| Claim | Named view(s) | Pass observable |
|---|---|---|
| S1 default site | NEW `base_boot_downtown_edge`: eye on Wheeler St ~30 m from (2306,−2572) toward plot centre | flat plot legible, no building/road conflict, matches survey metrics; minimap shows site dot + "home" label at spawn |
| S2 photo #11/#12 | `church_us72e_yaw0` + `us72_vista` (3097,−2921) reused; `se_tail` (4308,−3291) reused, at 1.65 m | station frame contains church/strip vista (resp. SE cluster); compare‑mode parks without clipping a building |
| S3 minimap POIs | minimap captures at Town Hall (2318,−2568), photo #7 (−49,1586), east church (3097,−2921) | correct dots in ±350 m window, ≤1 label clash per declutter rule, no POI drawn for unbuilt/outside‑extent roads |
| M1 route 2 | NEW `surv_route2_mid`: mid‑segment eye looking along route to next loot node, plus arrival view at north‑terminus site | ≥1 loot node per ~55 m spacing visible off‑road; route joins built corridor roads end‑to‑end (no 90%‑gap crossing) |
| M2 skate clusters | NEW `skate_forecourt9`, `skate_tlbend5` at photo‑spot eye/targets | 2 ledges + 1 rail in frame, grindable line continuous with road run‑up, removed cleanly by extras toggle |
| M3 new sites | per‑site views in the checklist pattern (eye = plot − offset, yaw toward road) | plot empty, slope/road/water relations match its survey metrics; "needs visual approval" cleared by boss, not by metrics alone |
| M4 verticality | reuse `qa4_veg_east19`/`qa4_veg_north19` elevated‑eye pattern (eye_h 9) | raised POI reads as destination from road below; ground‑level sightline to it unobstructed |

**Not proof:** building/loot counts alone, minimap dots without a
ground view, QA veg/tree views as base‑site approval, or any view on
backdrop/outside‑extent road. Likeness scores stay advisory (gate
removed); placement, reachability and survival‑route logic are the bar.

## Risks / unresolved

- All 7 survey base sites remain `survey-estimated` + "needs visual
  approval" — S1/M3 promotion needs the boss's eye on the named views,
  not this document.
- `web/blender_buildings.json` ghost rates in the #4 audit still use
  #3‑extracted rects; collision truth for any new POI anchor must come
  from `clearOfBuildings`/runtime, not rect counts.
- Read/written via junction
  `C:\Users\Bubs\.config\opencode\midnight-manor\rogersville-world`
  (direct `.gemini` scratch path is permission‑denied in subagent
  sessions; same repo/files per boss path fix).

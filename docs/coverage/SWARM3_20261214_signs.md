# SWARM3 2026-12-14 — Business signs + street furniture legibility audit

> Cloud/light audit only: no Blender, render, browser, or code edits. Source
> read via junction `midnight-manor/rogersville-world/` at HEAD `85415a4`:
> `assets/textures/signs/` (28 PNGs, dims measured), `scripts/generate_sign_textures.py`,
> `web/businesses.js` + drawing path in `web/game.js`, `data/world/businesses.json`,
> `scripts/export_web_town.py:188-206`, Blender sign use in
> `src/rogersville_world/blender_scene.py` (targeted), `town.json` frontage counts
> (recomputed). Hard rules honoured throughout: original/parody names only, no real
> brands, no Google imagery shipped or used as evidence here.

## Verdict: CONCERNS — boards everywhere, identity nowhere consistent, readable only up close

The web game puts a sign on nearly every downtown/retail frontage
(`web/game.js:3643-3653`), drawn from data at runtime — the right architecture.
But three separate identity systems disagree about what a building is called,
street blades name the wrong street by construction, and at phone-portrait
skate speed a fascia's capitals reach a readable 12 px only inside ~13 m and a
blade only inside ~8 m (math below). The Blender world is worse in the opposite
direction: boards 3× larger (bank 12 m wide) but assigned from a hash pool to
buildings with no business record at all. Nothing here needs hand-painted art
to fix — the generator + export pipeline can regenerate one consistent set —
but until it does, a sign in this town is decoration, not information.

## Glossary (6)

- **Legibility distance** — the range at which cap height still rasterises to
  ≥12 px on a 390×844 phone portrait frame: the range where a sign becomes a
  name instead of a colour block. Computed per board class below.
- **Sign hierarchy** — the size/perpendicularity ladder by approach: pylon
  (tall, perpendicular, read along the street) > fascia (flat, read square-on)
  > blade (small, at the corner). The web build has only the middle rung.
- **Fascia board** — the flat name plane over a storefront (`web/game.js:3646-3653`,
  4.4×0.7 m named / 3.2×0.62 m generic).
- **Blade** — the street-name board on its post (`web/game.js:3747-3751`,
  1.3×0.34 m at z 2.35 m).
- **Identity consistency** — one building, one displayed name, in every
  renderer. Currently broken three ways (web canvas vs Blender PNG vs the
  `ORIGINAL_NAMES` dict).
- **Reverse-side mirroring** — `DoubleSide` planes (`web/game.js:3306`) show
  the texture flipped from behind; a readable-from-one-side sign reads
  backwards from the other approach.

## Inventory vs downtown frontage

### Assets: `assets/textures/signs/` — 28 PNGs, all generated

| Group | Files | Dims | Source of truth |
|---|---|---|---|
| Business fascia/pylon | `grocery_market`, `discount_store`, `soda_panel`, `auto_parts`, `nails_salon`, `fuel_fascia`, `fuel_price`, `grill_pylon`, `bank_sign`, `insurance`, `realty_sign`, `fuel_store` | 2048×256 … 512×256; `fuel_fascia` 1024×128 | `ORIGINAL_NAMES` in generator (21 entries, only 12 ever drawn) |
| Place boards | `church_sign`, `cemetery_sign`, `sports_sign`, `jwsp_sign` | 1536×420 / 1024×320 / 1536×288 / 1536×460 | Generator literals |
| Standards | `stop_sign` 256², `deadend_sign`, `crossroad_sign`, `us_flag`, `bd_storefront` (glass module, not a sign) | — | Generator literals |
| Street blades | `street_sign_{lee,hannah,co92,spring,thornton,townview,church}` | 1024×192 each | Generator literals, 7 roads |

Generator dead entries: `tyres`, `storage`, `car_wash`, `winery`, `billiards`,
`dental`, `mexican`, `pizza`, `sandwich` exist in `ORIGINAL_NAMES`
(`generate_sign_textures.py:37-59`) but no `save()` ever draws them. Conversely
`grocery/soda/nails/realty/insurance` PNGs are never referenced by any business
record — they exist only for the Blender hash pool (below).

### Records: `data/world/businesses.json` — 32 records

- 15 records carry a `sign_png` (10 distinct files); **17 are `null`**
  (4 of 5 fast-food, both storage, dentist, winery, car wash, restaurant,
  tyres, billiards, library, town hall, school, 2 parks).
- Shared PNGs erase identity: `fuel_fascia.png` ×3 (Redrock / Hometown /
  Bluebird Fuel all say BLUEBIRD FUEL in Blender), `auto_parts.png` ×2
  (Ridgeline + Cypress Auto Supply), `church_sign.png` ×2,
  `sports_sign.png` ×2.
- `web/businesses.js` (31 entries) is **not** the same data: the export
  (`export_web_town.py:195-199`) keeps only `{kind, real, game}` — `sign_png`,
  id, addr, lat/lon are dropped — and excludes `conf: "unknown"` (the unnamed
  US-72 church), hence 31 vs 32. The web therefore *cannot* use the PNGs even
  where they exist.

### Web drawing (`web/game.js:3241-3316, 3643-3653`)

- Named businesses: runtime canvas 512×96, `bold 46px`, `fillText(text,…,462)`
  (`3268-3291`) — the maxWidth argument horizontally squashes long names to
  fit. 10 `SIGN_STYLES` colour pairs + one `default`; kinds without a style
  (variety_store, dentist, winery, car_wash, restaurant, tyres, storage,
  billiards, …) all fall to identical charcoal.
- Unnamed shops: one of 12 generic words (`MARKET…DINER`, `2603-2604`) cycled
  in building order by a running counter.
- PNG path exists (`signTexture`, `3245-3253`) but in the web build serves
  **only street blades**. `stop_sign/deadend/crossroad/fuel_price/grill_pylon`
  PNGs are never loaded by `web/game.js`.
- Materials: `MeshStandardMaterial`, roughness 0.76, `DoubleSide`, no emissive
  (`3305-3306`). Canvas textures get anisotropy 4; PNG textures get none.

### Downtown frontage (recomputed from `town.json`, Town Hall centroid 2318,−2553)

- 2,557 buildings town-wide; **only 20 carry an OSM name**, only 10 of those
  match a business record (replication of `businessFor`, `2698-2709`).
- Within 420 m of Town Hall (the game's `DOWNTOWN_R`, `3433-3434`): **158
  buildings, 134 with area > 70 m²** — the web eligibility bound for a
  storefront + sign (`3600`: downtown *or* retail, area > 70, street edge
  within 42 m of a road). Only 9 of the 158 are named; 38 are `retail`, 110
  are generic `yes`.
- Named roads in that radius include Wheeler, Bank, College, Cedar, Lee,
  Church, Spring, Thornton Ter, Townview Dr, US-72, Dement, Patton. Blade
  textures exist for Lee/Church/Spring/Thornton/Townview (+ Hannah Dr and
  Lauderdale Co 92, which are not downtown-core) — **no blade for Wheeler St
  (the spawn street), Bank St, College St, Cedar St, or US-72**.

### Blender path (for contrast, same assets)

Boards are far larger — bank 12×2.2 m (`blender_scene.py:8098`), blades
2.2×0.45 m (`8270`), fuel price pylon 3.6×3.2 m at 7.3 m (`6914`) — but the
downtown loop assigns signs by building-id hash from an 11-item pool
(`10275-10277`) and by an explicit 5-id table whose own comment admits the
records "carry no business linkage" (`10262-10267`). Same buildings, different
names than the web build.

## Top 5 legibility / identity risks

1. **Street blades name the wrong street — guaranteed, not occasionally.**
   Placement cycles `STREET_SIGNS[streetSign++ % 7]` down every downtown road
   regardless of `r.name` (`game.js:3748-3751`), every 150 m with a 45% random
   skip and random side (`3735-3744`), mid-block rather than at junctions.
   LEE ST can stand on Wheeler St; the spawn street has no blade at all.
   Board is 1.3×0.34 m (cap ≈0.15 m): 12 px at **7.8 m**, 8 px floor at
   11.7 m portrait — inside a single glance at skate speed, and mirrored from
   the far approach. Wayfinding value: negative.

2. **Three identity systems, and the web matcher is provably wrong on a fuel
   station.** `businessFor` sorts records by real-name length and accepts a
   substring match in either direction (`2698-2709`); replicated against
   `town.json`, OSM `Shell` → **Bluebird Mart** (convenience), not Bluebird
   Fuel, because `shell convenience store` is the longest `shell`-containing
   key. Meanwhile the generator's `ORIGINAL_NAMES` (`RIDGELINE AUTO`,
   `CYPRESS SAVINGS`, `SHOALS TIRE`…) match neither `businesses.json`
   game_names (`Ridgeline Auto Parts`, `Cypress Savings Bank`,
   `Shoals Tire & Wheel`) nor the web canvas text. Blender shows one BLUEBIRD
   FUEL fascia on all three fuel records; the web shows three different
   names. A player telling a friend where they are will be contradicted by
   whichever build they open.

3. **Legibility distance collapses at phone-portrait skate speed.** Portrait
   390×844 at skate FOV 68° (`196-198`) gives hfov ≈34.6° and 1.35 m of
   vertical world per metre of distance per 844 px. Fascia cap ≈0.24 m
   (46 px of 96 on a 0.7 m board) → 12 px at **12.5 m**, 10 px at 15 m, 8 px
   floor at 18.8 m — before obliquity. Fascias face the street, so a player
   riding *along* it sees them at grazing angle, compressed by sin(θ) and
   mostly outside a 35° horizontal FOV until close; speed-FOV widening
   (+5° at full skate speed, `6658`) shrinks caps further. Long names are
   pre-distorted: `fillText` maxWidth 462 squashes *Lauderdale County High
   School* (29 chars, ≈800 px natural) and *Rogersville Sports Complex* by
   ~40%, and the 4.4×0.7 m plane (6.3:1) stretches the 512×96 canvas (5.3:1)
   ~18%. No emissive term means backlit/downhill faces go dark.

4. **Sign saturation destroys the signal.** Eligibility is footprint-based,
   not use-based: any downtown building >70 m² fronting a road — house
   included — gets storefront glass, a white fascia band, and a board
   (`3600-3653`). Unnamed boards cycle 12 generic words in building order, so
   adjacent shops read MARKET, HARDWARE, CAFE… unrelated to anything. In
   Blender the same frontage gets hash-assigned GROCERY/FUEL/GRILL identities.
   When every building is signed, "has a sign" stops distinguishing a shop
   from a house, and the named-vs-generic size difference (4.4 vs 3.2 m) is
   the only hierarchy left.

5. **The web build has no perpendicular tier and no regulatory standards.**
   The forms that read at approach speed — pylon and price board
   (Blender: 3.6×3.2 m at 7.3 m, `6914-6915`), STOP/DEAD END/crossroad
   diamonds — exist only as Blender PNGs. The shipped game shows none of
   them: its only standards are the 7 mis-placed blades. Hierarchy risk is
   therefore structural, not a texture problem: along-street approaches (the
   skate direction) get grazing sheets, and junction decisions get no
   STOP/crossroad cue at all. PNG blades also lack the canvas path's
   anisotropy 4, blurring at exactly the oblique angles they are viewed from.

## Slices (regen-only: every output from the generator/export pipeline, no hand-edited PNGs)

### S — one identity source, generate what the data names

- **S1 · Generator iterates `businesses.json`.** Replace the hand-written
  per-kind blocks in `generate_sign_textures.py` with a loop over the 32
  records drawing `game_name` (two-line layout above ~18 chars instead of
  squash), keeping the existing colour pairs as the style table. This draws
  the 9 dead `ORIGINAL_NAMES` kinds and the 17 `sign_png: null` records, and
  deletes the name divergence at the root. Output filenames stay the
  `sign_png` values, so Blender needs no reference changes.
- **S2 · Export carries `sign_png` to the web.** Add the field in
  `export_web_town.py:196` (regen of `businesses.js`) and pass it through the
  existing `spot.tex` branch of `addSigns` (`3301-3304`) for matched
  businesses. One data field, no new drawing code path — the PNG branch
  already exists and is exercised by blades today.
- **S3 · Blade textures for the roads that exist.** Generate blades from the
  road-name set in `data/world/` (add Wheeler St, Bank St, College St,
  Cedar St, US-72) at the Blender board aspect (2.2×0.45 m plane, texture
  drawn to match), retiring the 7 hard-coded literals.

### M — restore the hierarchy

- **M1 · Three generated board classes.** Pylon (perpendicular, ≥2.5 m cap
  zone) for fuel/grill/bank-type records, fascia for shops, blade for streets
  — generated at plane-matched aspects (kill the 6.3:1-vs-5.3:1 stretch),
  cap-height floors: fascia ≥0.30 m, blade ≥0.20 m, pylon name ≥0.45 m.
- **M2 · Blade placement keyed by road.** Emit blade spots from the export
  keyed to the actual road record + junction, replacing the round-robin
  cycle (`3749`). This is a data/regen change to `town.json` spots plus a
  lookup where the cycle is — flagged as the one small placement-code touch
  S/M cannot avoid; the alternative (wrong names) is risk 1.
- **M3 · Generic-word list shared.** Blender pool and web `FASCIA_NAMES`
  read one list from data; unnamed buildings get generic words only, never a
  named business's PNG (retires the hash pool, `10275-10277`, and the
  no-linkage id table).

### L — standards + night + guardrails

- **L1 · Regulatory set in the shipped game.** STOP / DEAD END / crossroad
  spots exported from data at actual junctions and road ends, loaded through
  the same PNG path (assets already exist; only placement is new).
- **L2 · Night legibility.** Small emissive term using the sign map itself
  (or a lit-material variant for pylon/blade classes) so boards survive
  backlit approaches; verify in the proof bar's dusk capture.
- **L3 · `tests/test_signs.py`.** Assert: every record with `conf != unknown`
  has a non-null `sign_png` that exists; generator output names equal
  `game_name` for every record; every blade texture matches a road name in
  `data/world/roads.json`; no texture contains a real-name string. (Today's
  tests only check banned brand filenames + existence —
  `tests/test_world_data.py:38-68`.)

## Proof bar (named views + phone-size capture)

No slice is done on code inspection. Each ships with 390×844 portrait
captures (Safari/device toolbar), riding captures not just parked ones:

1. **Wheeler St storefront block, eastbound from spawn** (Town Hall /
   Library / bank frontage): at 25 m, 12 m, 6 m approach stills — fascia caps
   measure ≥12 px at 12 m, name matches `businesses.json`, no generic word on
   a named building. Wheeler St blade present and correct at its junction.
2. **US-72 fuel cluster, eastbound approach** (the `Shell` building): correct
   original identity (fuel, not convenience), pylon/price board readable
   along-street at ≥20 m, fascia square-on at 12 m. Repeat westbound —
   backside must not mirror text (two planes back-to-back or accept-and-test).
3. **Lee St × Church St junction, both approaches:** blade names the street
   you are crossing onto, cap ≥12 px from ≥10 m; STOP/crossroad standard
   visible if L1 claimed.
4. **Route 72 Grill + First Community Church:** pylon class readable
   along-street ≥20 m; church board two-line layout un-squashed in capture.
5. **Register check, 100% crop:** no real brand name/logo visible anywhere in
   frame; long-name boards (*Lauderdale County High School* or sports
   complex, whichever is in frame) show no horizontal squeeze distortion.
6. **Dusk/backlit capture** of view 2 if L2 is claimed: sign face legible
   against its own building, HUD untouched.
7. **Parity still (desktop 16:9, same pose as view 1):** Blender render and
   web capture show the same name on the same building — the identity-
   consistency claim, checked visually, not by counts.

Skills used: none loaded (targeted audit pipeline per brief). Skipped: live
render/browser capture and exact signed-building run count (no browser in
scope — eligibility bound given instead); Blender stage rebuild not attempted.
Risk: legibility distances are computed from board geometry/FOV, not measured
from frames — the proof-bar captures are the measurement, and cap-height
estimates (±20%) could shift the 12 m/8 m figures by a couple of metres
without changing any ranking.

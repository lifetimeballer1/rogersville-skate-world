# Provenance: everything Google-derived, and how it gets rebuilt

This repo was first built against Google Street View and Google satellite tiles.
Both are banned (see `data/sources.json`). This file is the work order: every
value the old build took from Google imagery, what replaces it, and where it
stands. It carries **no panoids, no Street View measurements and no copied
colours forward** — the old numbers are not evidence, so they are not repeated
here as facts.

Status words: **todo** (not rebuilt yet), **wip**, **done** (rebuilt from an
allowed source), **unknown** (no allowed source shows it; marked unknown in the
data and asked of the local).

## What was removed on 2026-12-12 (Phase 0)

| Removed | Why |
|---|---|
| `scripts/fetch_streetview_us72.py` | requested Google Street View thumbnails |
| `scripts/fetch_satellite_audit.py` | requested Google satellite tiles (`mt1.google.com`) |
| `scripts/fetch_satellite_us72.py` | same, US-72 mosaic |
| `scripts/make_audit_pairs.py`, `scripts/make_us72_pairs.py` | compared Blender against the Google mosaics |
| `data/google_maps_notes.md` | Street View panoids, hand-entered Street View values |
| 13 sign PNGs: `foodland`, `dgmarket`, `cocacola`, `advance`, `nailspa`, `shell`, `shellfascia`, `shell_price`, `mcd_sign`, `brickdriven_sign`, `brickdriven_mural`, `brickdriven_tiger`, `firstnational` | real brand names/looks, a copied mural, a school mascot |

Replaced by `scripts/generate_sign_textures.py` (original names and logos of the
same type), `scripts/fetch_naip.py`, `scripts/fetch_lidar.py` (allowed sources),
and `data/photo_spots.json` + the photo compare mode in `web/game.js`.

## The inventory

Every row is a class of value the old build took from Google imagery. Column 3
is the allowed source that replaces it. A "todo" row must be rebuilt or marked
unknown in `data/world/` before the chunk that contains it is scored.

### Turner Lindsey hero lots (D-class: unseen sides, facades, yard objects)

| # | Item | Rebuild from | Status |
|---|---|---|---|
| T1 | 1205: roof colour, wing/garage door faces, porch posts, window/shutter layout | photos; lidar roof shape; OSM footprint | todo |
| T2 | 1295 white house: dormer vs cross-gable, siding tone, porch, shower? (no), window grid | photos; lidar roof planes | todo |
| T3 | 1295 grey house, 1535 house: wall material, roof, porch side | photos; NAIP roofs; OSM | todo |
| T4 | Infill S1/N1/N2: siding/roof colours, porch form, shutters, TV antenna, fence line, garden plot | photos; NAIP; lidar | todo |
| T5 | TL-east four lots (217, 323, 316, 361): facade detail behind canopy | photos; lidar canopy holes; NAIP | todo |
| T6 | TL-south A–G: shutters, porch forms, shed positions, wire fence | photos; NAIP; lidar | todo |
| T7 | Driveway materials + entrance positions per lot | NAIP newest year; lidar intensity; photos | todo (positions came from Google imagery in places) |
| T8 | Mailbox, bin, yard-tree, parked-car type/colour/position per lot | photos only; cars generic by rule | todo |
| T9 | Pole line spacing/crossarm side, wire count, culvert positions | lidar (poles show as returns); NAIP shadows; photos | todo |

### US-72 / downtown frontage

| # | Item | Rebuild from | Status |
|---|---|---|---|
| U1 | 74 frontage buildings' wall colours, storefront bands, awnings, fascia heights | NAIP roofs; photos; lidar heights | todo |
| U2 | All business identities, sign lettering, tenant boards | OSM names (real) -> original game names/logos from `data/world/businesses.json` | todo |
| U3 | Canopy colours (fuel stations), pump positions, forecourt pads | OSM + lidar + NAIP; colours from photos | todo |
| U4 | Lot striping, stall rows, parked cars | NAIP (striping is visible); cars generic | todo |
| U5 | Route shields, speed signs, traffic signals, lot lights | OSM tags; standard sign shapes are public; photos for placement | todo |
| U6 | Treelines and backdrop vegetation | lidar canopy; NAIP species | todo |
| U7 | Wheeler St: storefront strip massing, mural walls, Town Hall entrance, flags, lamps, STOP | OSM footprints (measured); murals = unknown, walls plain until a photo | todo (murals: unknown) |
| U8 | 16060 AL-2 tenant signs (market, auto parts) | OSM names -> original names; no brand looks | todo |

### Scene-wide (not a place)

| # | Item | Rebuild from | Status |
|---|---|---|---|
| S1 | Asphalt tone, faded double-yellow, edge lines | NAIP + photos (paint is nearly invisible in NAIP: photos decide) | todo |
| S2 | Grass/field palette, dirt vs concrete drives | NAIP + photos | todo |
| S3 | Sky, sun angle/energy, exposure, haze | physical: Rogersville is 34.85 N; midday sun ~60 deg altitude in June, ~35 deg in December; a clear-sky model baked into `trim_atlas` colours | todo |
| S4 | Terrain ditch depth/shoulder width per road class | lidar cross-sections | todo |
| S5 | All panoid-based camera anchors in stage docstrings and compare mode | photo spots (`data/photo_spots.json`) | wip: compare mode + docs done; stage docstrings still name panos (listed below) |

### Code that still names Street View

`blender_scene.py` docstrings/comments record panoids and "Street View says"
claims in the stage functions for 1205, 1295, TL-east, TL-south, TLmids, SWwest,
US-72 hero, and the streetscape. These are **evidence claims, not geometry**: the
build runs, but the claims are void. They are being replaced by photo-spot ids
as each chunk is rebuilt (tracked as `docs/ASSET_FEEDBACK.md` AF-101..).

## Nothing here changes the geometry that is already measured

Footprints, road centrelines and widths measured from NAIP/Census/OSM are not in
this inventory: they were never Google-derived. Roof shapes and heights measured
from lidar are not either. What is listed is the street-level *appearance* layer
that only Street View could show — and that the local's photos will replace.

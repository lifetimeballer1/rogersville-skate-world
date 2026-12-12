# Rogersville build notes (evidence log)

Running log of what each pass changed and which allowed source backs it. The old
`data/google_maps_notes.md` (Street View panoids and hand-entered Street View
values) was deleted on 2026-12-12 under the copyright rules in `AGENTS.md`; it
stays in git history. This file replaces it and carries no Google content.

Format: date, change, source, confidence.

## 2026-12-12 — Phase 0 cleanup and Phase 1 data start

**Sources fetched (allowed).**
- OpenStreetMap snapshot of the town, bbox `-87.360,34.790 .. -87.260,34.900`,
  via the OSM API: `data/raw/osm_rogersville_2026-12-12.osm` (10.6 MB, 127k
  lines). A tighter snapshot of the US-72 / downtown strip is also kept
  (`data/raw/osm_us72_strip.osm`, 1.4 MB) so it stays readable in review.
  Licence ODbL; credited in `CREDITS.md`.
- Census TIGERweb place polygon, GEOID 0166216 (Rogersville):
  `data/raw/census_place_0166216.geojson` (7 KB, public domain).
- USGS 3DEP lidar `AL_17Co_1_2020` EPT metadata:
  `data/raw/usgs_lidar_AL_17Co_1_2020_ept.json` (public domain). The point cloud
  itself is fetched per chunk by `scripts/fetch_lidar.py`.

**Removed.** Five Google-imagery scripts, thirteen brand/mural sign PNGs, and
the old notes. Full list and rebuild plan: `docs/PROVENANCE_GOOGLE.md`.

**Added.**
- `data/sources.json` — the only sources allowed, with licences and dates.
- `CREDITS.md` + `web/credits.js` — generated from it by
  `scripts/generate_credits.py`; the web build shows the same list.
- `data/world/` — the data-first map: schema, businesses, overrides, limits.
- `data/photo_spots.json` — numbered photo stations for Compare mode and the
  photo list.
- `docs/LANDMARK_CHECKLIST.md`, `docs/PHOTO_LIST.md`.

**What the OSM snapshot says (measured, class A).** Rogersville is mapped as
`place=village`, population 1,286 (2020 census). Named POIs inside the strip
snapshot include: Rogersville Town Hall (36 Wheeler St), Rogersville Public
Library (74 Bank St), Lauderdale County High School (201 Cedar St), First Baptist
Church (222 College St), Bank Independent (20 Bank St) — the full list with OSM
ids is `data/world/businesses.json`. The US-72 strip
carries O'Reilly's and Advance auto parts (16090), Pizza Hut Delivery (16100),
Dollar General (16100), Dental Associates (16100), Taco Bell (16391), Bloom
Winery (16312), Tiger Wash (7703 Lambs Ferry Rd), Fiesta Mexicana (41 Market
Square), The Breakroom Billiards, Rogersville Tire, Marathon (16337), Fuel City,
Shell (fuel + convenience), McDonald's, Subway, Hardee's, North Lake Storage,
Rogersville Mini Storage. Heritage Park, Graceland Park, Liberty Cemetery,
baseball/basketball pitches and playgrounds are mapped; Joe Wheeler State Park
touches the south-east corner of the strip.

**Honesty.** None of the above is a rendering decision: it is OSM-listed place
identity. Positions are OSM survey positions (class A), not Street View. Game
names for businesses are original (`data/world/businesses.json:game_name`) and
the logos are generated fresh.

**Open.** UTM migration of the scene frame (data layer switches first, see
`docs/RECONSTRUCTION_CONFIDENCE.md` §2), NAIP fetch per chunk, lidar tiles per
chunk, sign texture regeneration with the original names, and the photo shoot.

## 2026-12-12 (later) — history purge prepared, businesses in the web build

- `docs/HISTORY_PURGE.md` + `.github/workflows/purge-history.yml`: the exact
  `git filter-repo` rewrite that removes the five Google scripts, the 13
  brand/mural PNGs, the old notes and the panoid strings from every commit.
  Manual dispatch only; it changes every commit id and is the user's call.
- Web build: business boards are now drawn from `data/world/businesses.json`
  (exported to `web/businesses.js`) and matched to the buildings by OSM name, so
  the strip shows `Route 72 Grill`, `Bluebird Fuel`, `Pinewood Outlet`,
  `Cypress Savings Bank` and the rest. Canvas boards, original names, no brand
  image loaded; unnamed shops get a generic word. `FASCIA_SIGNS` (which still
  listed the deleted brand PNGs) is gone.

## 2026-12-12 (game layer) — the run

- `index.html` + `web/game.js` are now the game, not a test build: title →
  2:00 run → pause → result, with free skate. Scoring: air tricks (air time ×
  spin, "Ollie / 180 / 360 / 720"), storefront grinds (the extras are recorded
  as grindable lines), a combo multiplier to ×8, and a bail that drops it.
  Session target 2,500; best score saved on the device; restart and pause.
- Sound is synthesised (WebAudio): a roll that follows the speed, chimes, a
  bail thud, start and end stings. Created on the Play tap (iOS gesture rule),
  totally optional (every call guarded).
- Extras stays a switch: the ledges and rails are gameplay additions, off in one
  tap, and Compare still parks the camera at a numbered photo spot.
- Not verified in a browser from here (no screen check was asked for); the page's
  HUD reports any script error instead of going blank.

## 2026-12-12 (game layer 2) — physics and the rides

- **New rides** ported from the same Blender kit: crew-cab pickup and SUV
  (`vehicles.build_pickup` / `build_suv`, same profiles and axle positions),
  joining the skateboard, bicycle and sedan. Keys 1-5 or the pause menu switch.
- **Player car is procedural now**, not a parked GLB: it has spinning wheels,
  steering front wheels, brake lenses that light only under braking, body roll
  and throttle/brake pitch. The parked fleet still uses the CC0 Kenney GLBs.
- **Skate and bike animate**: the deck rolls into a carve and noses up on the
  pop, the rider crouches to charge the ollie, the bike cranks turn with the
  drivetrain and the rider leans and turns the bars.
- **Physics**: the grade of the real DEM 2 m either side of the rider drives
  gravity (downhill gains, uphill scrubs), steering tightens with speed, carving
  scrubs a little speed, and the ollie charges while Space is held.

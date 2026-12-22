# Photo list — numbered stations and drive-through videos

Shoot from public roads only. Mounted phone or a passenger, never the driver.
Location tagging **on**, so every frame carries its GPS and the build can line
it up against lidar and NAIP. Photos go to `reference/photos/`, which is
gitignored: this repo is public and the photos are yours.

Each station is also a Compare station in the web build (the tab is in
`data/photo_spots.json`): stand at the point, face the heading, and the render
can be overlaid on your frame without scaling.

## Stations

| # | Where | Face | What to fill |
|---|---|---|---|
| 1 | Turner Lindsey, south end at Turner Lane (34.840175, -87.307357) | south down Turner Lane toward the church | the church down the road, the first houses on Turner Lane, road width, shoulder, the junction |
| 2 | 1205 Turner Lindsey frontage (34.8422395, -87.3177159) | south-west at the 1205 house and garage | driveway material, porch, garage doors, mailbox, bins, poles |
| 3 | 1295 at Coleman Drive (34.8426129, -87.3192203) | south-west at the 1295 houses and shared drive | white and grey houses, shared concrete drive, big oak |
| 4 | S1 west yard (34.8423553, -87.3181793) | south-south-west at S1 | shed, fence, garden plot, tractor, field edge |
| 5 | Turner Lindsey mid-south bend (34.843047, -87.322087) | west into the bend | ditch lines, poles and wires, canopy over the road |
| 6 | Turner Lindsey east cluster (34.841903, -87.316485) | east at the wooded lots | the U-drive, the 323 house, the woods wall |
| 7 | Turner Lindsey north terminus (34.862651, -87.320048) | south toward town | County 92 junction, the last houses, what changed |
| 8 | US-72 strip at 16060 AL-2 (34.824811, -87.296730) | east along the strip | north strip fronts, signage, lots, poles, treelines |
| 9 | US-72 fuel forecourt (34.8240698, -87.2948225) | south into the forecourt | canopy, pumps, fascia colours, price pylon |
| 10 | Wheeler St at Town Hall (34.8253378, -87.2943891) | west along Wheeler | Town Hall entrance, storefront strip, lamps, flags, sidewalks |

At each station, shoot a **four-way set** (0/90/180/270 relative to the facing
heading) plus a **close-up** of the nearest building's road face. The four-way
set is what settles a chunk; the close-up is what settles materials.

## Drive-through videos

| # | Route | Length | Notes |
|---|---|---|---|
| V1 | Turner Lane -> Lee St -> Wheeler St -> Town Hall | 2.3 km | once each direction |
| V2 | Turner Lindsey, County 92 -> Turner Lane | 3.9 km | the corridor template: slow at every driveway |
| V3 | Wheeler St -> County 55 -> AL-207 -> County 92 | 6.0 km | the north connector |
| V4 | US-72 through the strip and downtown, both ways | 3.2 km | the commercial frontage |

Record 1080p at 30 fps if the phone allows it; the frame with the location tag
is worth more than resolution. Stop, don't slow, at anything that looks
important: a stop in the video is a clean frame in the build.

## The shot list, by what it settles

- **Driveways** (settles materials and where they meet the road): station 2, 3,
  4 and V2. One straight-on frame from the road edge and one from the drive
  looking back at the road.
- **Buildings** (settles roof, walls, windows, doors, porch, carport, chimney):
  the close-up at every station, plus V2 stopping at each lot.
- **Stores** (settles fascia, awnings, canopy, pumps, price pylon): stations 8,
  9, 10, and V4. Include one frame of the whole frontage and one of each sign.
- **Trees and bushes** (settles pine vs hardwood and crown shape): any station
  frame with sky behind the canopy; V2 through the woods.
- **Road paint and shoulders** (settles lane lines and edge lines): a frame
  looking down the road from each station, plus V2 and V4.
- **The small stuff** (settles poles, wires, mailboxes, bins, culverts,
  fences, signs): the close-up at 2, 4, 6 and 10.

## Privacy rules for the shoot

- No faces. If someone is in frame, wait or reframe.
- No licence plates. Parked cars may be photographed from the side or rear
  three-quarter, never straight on at the plate.
- No names on mailboxes, no house numbers on homes. If the shot needs the
  mailbox, frame the post and box, not the lettering.
- The game gets generic parked cars, not copies of what residents drive.

## What happens to each photo

1. Filed under `reference/photos/<date>/<station>-<direction>.jpg`.
2. Read for one thing at a time (material, roof, door, fence), and the value is
   written to `data/world/` with `"src": ["user_photos"]`, `"conf": "seen"` and
   the photo path.
3. Never used as a texture. Nothing is copied pixel for pixel; the renderer
   redraws the surface from the written value (trim atlas tiles, generated
   sign art).
4. The photo stays out of git; the written value and the photo path go in.

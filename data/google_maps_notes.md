# Rogersville landmarks — source notes

Provenance for the Tier 1 hero placements in `build_stage_tier1_landmarks`
(`src/rogersville_world/blender_scene.py`):

- Building positions/massing come from OpenStreetMap footprints in
  `data/rogersville_osm.json` (merged Tier 1 mesh: 928 buildings).
- Hero skate plazas are placed at the known street addresses, converted to
  project meters:
  - Rogersville UMC, 51 Turner Lindsey Rd (~1110, -1100)
  - Town Hall / fountain plaza, 50 Wheeler St (~2318, -2540)
  - Rogersville Public Library, 74 Bank St (~2527, -2608)
  - Lauderdale County High School, 201 Cedar St (~2460, -2226)
  - US-72 commercial strip lots and the parks in `osm["parks"]`
    (Heritage Park, Lovers Lane Public Park, Graceland Park)

## 1205 Turner Lindsey Rd — detail start point (2026-12-10)

- Address pin: 34.841952, -87.3178614 → project meters (150.2, -702.7), z ≈ -19.3.
- Street View pano on Turner Lindsey Rd in front of the lot:
  panoid `NHTOGpp8CWcjpM_A4sNYnA` at 34.8422395, -87.3177159 → (163.5, -670.9).
  Blender Camera parked there (+2.6 m), aimed at the house footprint center.
- OSM footprints near the pin: main house (148.5, -707.7), shed/carport
  (137.2, -695.7), west neighbor (112.1, -683.8), east outbuilding (217.1, -716.4),
  long south-yard shed (144.8, -775.8). House is ~41 m south of the road centerline;
  road point nearest the house ≈ (145.5, -666.7).
- Street View / place-photo detail inventory (summer imagery):
  - Single-story house, brown shingle gable roof, beige siding, covered porch with
    red posts, attached 2-car garage with white doors facing the road (north).
  - Wide light-gravel driveway from Turner Lindsey Rd south to the house/garage;
    mailbox on a post and a grey wheeled trash bin at the road edge by the drive.
  - Open carport + small shed west of the house (lean-to with stored items).
  - Large pine in the front yard near the mailbox; mature oaks west/behind the shed;
    open grass field north across the road, tree line beyond; neighbor houses
    east and west along the road.
  - Utility poles with overhead lines along the road; double-yellow centerline.
  - White SUV/hatchback parked in the side yard (satellite, winter imagery, also
    shows vehicles and a log/lumber shed in the south yard).
- Not yet modeled at this lot: gravel driveway, mailbox, trash bin, yard trees,
  carport/shed detailing, utility poles/lines, porch/garage-door detail.

Honesty note (2026-12-10 finish pass): a dedicated Google Maps visual-recon
session (lane counts, awnings, parking-lot striping, plaza stair layouts)
was **not** completed. Plaza pads, stairs, rails, ledges and parking blocks
are placed from the OSM footprints/address coordinates above at the
spec's skate-flow proportions, not traced from Maps imagery. A visual
pass against Google Maps is recommended before treating these as
survey-accurate; expect overlaps where a plaza pad meets a large OSM
building footprint (e.g. downtown Wheeler St).

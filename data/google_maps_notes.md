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

Honesty note (2026-12-10 finish pass): a dedicated Google Maps visual-recon
session (lane counts, awnings, parking-lot striping, plaza stair layouts)
was **not** completed. Plaza pads, stairs, rails, ledges and parking blocks
are placed from the OSM footprints/address coordinates above at the
spec's skate-flow proportions, not traced from Maps imagery. A visual
pass against Google Maps is recommended before treating these as
survey-accurate; expect overlaps where a plaza pad meets a large OSM
building footprint (e.g. downtown Wheeler St).

# Archetype kit sources (slice 10)

All adopted files are **CC0 1.0** (public domain dedication,
https://creativecommons.org/publicdomain/zero/1.0/). No attribution is
required; recorded here for provenance. Boss integrates `data/sources.json`
+ credits at the rebuild checkpoint.

## Kenney — City Kit (Suburban) + City Kit (Commercial) + Nature Kit (scouted)

- Pack pages: https://kenney.nl/assets/city-kit-suburban ,
  https://kenney.nl/assets/city-kit-commercial ,
  https://kenney.nl/assets/nature-kit
- Licence: CC0 1.0 (see bundled `LICENSE.txt` in each kit folder, as shipped
  in the packs: "City Kit Suburban (2.0), Created/distributed by Kenney
  (www.kenney.nl)").
- Files adopted here were fetched from a GitHub mirror of the packs
  (Mcamento8/omnimod-3d-library, `models/kenney/...`) because kenney.nl
  direct zip downloads are click-through gated (403 on hotlink). Kenney's
  own site states all assets are CC0.
- Adopted: `kenney_suburban/building-type-{a,b,c}.obj/.mtl` +
  `kenney_suburban/Textures/colormap.png` (houses, 1174/1748/1196 tris),
  `kenney_commercial/building-{a,b,c}.obj/.mtl` +
  `kenney_commercial/Textures/colormap.png` (stores, 1242/1272/1191 tris).
  Kenney nature-kit trees were scouted and rejected (cone/blob silhouettes,
  cyan-tinted colormap leaves — worse than the procedural oak).
- Note: Kenney OBJs are unit-scale (~1 m). Placement scales them 10–17×;
  the colormap is a flat palette texture so this does not blur.

## Quaternius — Ultimate Buildings Pack, Medieval Village Pack, Simple Nature Pack

- Pack pages: https://quaternius.com/packs/ultimatetexturedbuildings.html
  (buildings_pack_2), https://quaternius.com/packs/medievalvillage.html ,
  https://quaternius.com/packs/simplenature.html
- Licence: CC0 1.0 per pack page ("All in FBX, OBJ and Blend formats, free
  to use in personal and commercial projects"; Quaternius site footer:
  "using the CC0 License"). Per-pack licence table verified in the
  trebeljahr/quaternius-showcase LICENSES.md (buildings_pack_2,
  medieval_village_pack, simple_nature_pack all listed CC0-1.0).
- Files fetched from that showcase mirror (raw GLBs):
  - `quaternius_medieval_stable.glb` — Medieval Village Pack `Stable.glb`
    (6246 tris source, decimated to 3000 at import; barn candidate).
  - `quaternius_simple_nature_tree2.glb` — Simple Nature Pack `Tree2.glb`
    (518 tris; oak candidate).
- Scouted and rejected: buildings_pack_2 House1/House2/Building1_Small/
  Building3_Small/Building4 (European multi-storey blocks, 5k–28k tris —
  wrong silhouette class for Rogersville ranch/storefronts, over budget);
  medieval House_1/House_3/Inn/Bell_Tower (timber-framed fantasy look).

## Church — no adoption

No CC0 church with a nave+steeple silhouette was found in the scouted
packs (Kenney city kits/castle kit, Quaternius buildings/medieval packs,
Poly Haven models API — no church/chapel/steeple assets; PH entries are
photogrammetry scans in any case). The procedural church (boss-scored 7)
stays. Category placed through the same `_place_archetype` path so a
future find can be adopted by adding one file + table entry.

## Scouted and rejected on style/tri grounds

- Poly Haven models: photogrammetry scans (photo textures, high tri
  counts) — wrong look for the flat-shaded atlas world; no church/house
  assets in the catalog listing checked.
- Quaternius Simple Nature Tree1/3/4: stacked-disc/blob canopies read
  worse than the procedural oak.
- Kenney Nature Kit trees: cone/blob silhouettes, off-palette cyan leaves.

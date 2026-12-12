# Downtown street-level detail audit (W2)

Scope: `build_stage_terrain_and_roads`, `build_stage_downtown_props`
(`blender_scene.py:5556`), `build_stage_tier1_landmarks` (:1211).
Key distinction the roads scout conflates:

- **No dedicated stage** (DOWNTOWN_ROADS.md): stage-1 ribbon only.
- **No sidewalk**: piece classifies tier2/rural/trunk ⇒ `build_tier2_road_mesh`
  instead of `build_tier1_road_mesh(sidewalk_width=1.5)` (`road_mesh.py:113`).

Re-running `classify_road_tier` per FOCUS-clipped piece: nearly every downtown
residential piece hits the any-point tier-1 zone (`geo.py:274-388`), so
**sidewalk ribbon exists on almost all interior streets; props/markings are
what is missing**. "Ribbon-only" is literally true only for the tier2 list.

## Per-street status

Sidewalk = stage-1 tier1 mesh. Props = downtown_props / tier1 landmarks.

| street (way id) | sidewalk? | driveways? | props? | biggest gap |
|---|---|---|---|---|
| Lee 7785033 | partial: tier1 W of Rose, E of Bank; Rose→Bank forced rural (`split_lee_mid_rural`) | no | hero (Bank×Lee cluster, picket+gazebo, tree loop) | rural mid-Lee: nothing |
| Rose 7779331 (+7775805) | yes | no | junction only (roseadams stage) | mid-block bare |
| Church 7777255 | yes* | no | junction only (Church×College) | mid-block bare (*roads-doc partial) |
| College 7778578 | yes | no | junctions + tree loop + double-yellow chunk | S of Cherry bare mid-block |
| Cedar 7781415 | yes (named tier1) | no | HS pad/stairs/2 light poles (tier1 landmarks) | rest of street bare |
| Park 7779477 | yes | no | none | entirely bare |
| Taylor 7780267 | yes | no | none | entirely bare |
| Comer 7779309 | yes | no | US-72 junction only (us72tails) | mid-block bare |
| Dement 7779349/51 | yes | no | none | entirely bare |
| Mackey 7779605 | yes | no | none | entirely bare, 457 m |
| Dora 7779885 | **no — tier2 ribbon** (outside tier1 zones) | no | none | no sidewalk; only true ribbon-only interior street |
| Rolling Brook 607799631+727843893/4+1061403940 | yes | no | none | entirely bare |
| Pine Ridge 1540069856/7 | yes | no | none | entirely bare, ~800 m |
| Hickory 7779495 / Patton 7778141 | yes* | no | none | bare (*roads-doc partial; Hickory 16.8% cross-slope) |
| Wheeler 7783606 (+498636170) | yes (non-trunk tier1) | 1 hand gravel drive | junction only (sports fence/lights/sign) | street bare (*roads-doc partial) |
| AL-207 96663508 | **no — tier2** S of Wheeler | no | Wheeler junction only | long bare tail |
| Co.92 607799628/1540085623 | **no — tier2** | no | TL-terminus pole row only | rural tail, lowest priority |
| Optimist Dr (3 pc) | **no — tier2** | no | none | no sidewalk |
| US-72 (7 trunk ways) | no by design (17 m double-yellow tier2 mesh) | no | junction clusters + guardrails (us72tails) | frontage between junctions bare |
| Bank/Adams/Civitan/Ezell/Jimmy Sims | yes (dedicated/tier1) | no | junction clusters (Bank, Civitan in downtown_props) | mid-block bare |
| Lamoray/Thornton/Turner Ln/Hannah | yes | no | full hero junction, stops ~100 m out | beyond junction bare |
| Service ways, 48 in town sub-rect | 36 pc tier1 mesh, 12 pc tier2 plain | **no graded corridor** | 5 hand slabs total | see below |

Ribbon-only count: **9 ways** by roads-doc definition (AL-207, Wheeler,
Church, Church/College block, Hickory, Patton, Co.92 ×2, Samuel Harden path);
**9 named streets truly lack sidewalk** (Dora, Optimist, AL-207 S, Co.92 ×2,
Samuel Harden path, Lee mid, TL north, US-72 by design). Of the scout's 9
interior streets, only Dora is truly ribbon-only; the other 8 have tier1
sidewalk ribbon and zero props.

## What downtown_props builds today

Hand-placed at ~10 hero junctions; only the tree loop is per-street:

- Lee: picket fence ~300 pickets (72 m) + rails, gazebo (deck, 6 posts, rails, cone).
- Bank×Lee: crosswalks 10, stop bars 2, yield 3, shrubs ~51, riprap 34, bank
  signs + roof overlay, flagpole/flags, lamps 2, LEE blade + stop sign, dumpster+pad.
- Church×College: playground fence/slide/swings, covered walkway, riprap ~23,
  CHURCH blade, 2 porches, lean-to, 2 roof overlays.
- Spring/Wheeler: SPRING+TOWNVIEW blades, poles 2, trash bin 1, chain-link 30 m,
  sports fence ~730 m + floodlights 2 + sign, gravel drive, mailbox 1, 5 pines.
- Civitan/US-72: cemetery ~64 stones, oaks 4, myrtle, cemetery+church signs,
  steeple/cross-window/shrubs 13, stop bar + double-yellow, stop sign, poles 2+wires.
- Lurleen: porch, stone skirt, clay drive, mailbox 1, trash 1, stop bar/sign,
  delineators 3, turn arrow. College×Cherry: DEAD END+STOP, yard fence, pickup,
  garage, pad, double-yellow 144 m, poles 2.
- Turner×Hannah: diamond+HANNAH blade, manholes 2, myrtle, pole row 3+1, carport,
  double-yellow 70 m, marker post, antenna tower. Lamoray×Thornton: pole row 6+wires,
  THORNTON blade, deck, tent, picnic table, vehicles 2, porch, garage, trampoline/swings, mailbox 1.
- TLBend/TLNorth (outside rect): canopy ~20 trees, pull-off, tar patches 4; pasture
  fence, barn, shed, masts 2, CO92 blade, pole row ~10.
- Trees: loop hardcoded Lee+College only (:7610), 18 m alternating @8.5 m, ~236 placed.
- Tier1 landmarks: tier1 footprints as buildings; skate templates (bench, picnic
  table, light pole, ledge, rails, stairs, parking blocks) only at Library,
  HS-on-Cedar, UMC, 4 US-72 lots, parks (1 bench+2 picnic+1 rail per park).

## Driveways downtown today

`DRIVE_CORRIDORS` (:556) = **38 entries, all Turner Lindsey/Coleman**
(y −548…+1636); roads doc's "12" is stale. The 48 town service ways get **no
corridor grading, no `_add_drive_ribbon`** — stage 1 treats them as ordinary
roads (4.5 m, graded width 6.0/3.0): tier1 sidewalk mesh for 36/48 pieces
(all-points-in-box rule, `geo.py:383`), plain tier2 ribbon for 12. Only
5 hand slabs downtown (Spring pad, Wheeler gravel, Lurleen clay, Bank pad,
CherryColl pad). Drive mouths on Cedar (8)/College (9)/US-72 (32) frontages
sit on raw DEM under 24 m triangles — the failure DRIVE_CORRIDORS fixes on TL.

## Missing prop types (absent downtown)

1. Fire hydrants — 0 in file. 2. Systematic streetlights (2 lamps + 2 floodlights
+ 2 HS light poles total). 3. Systematic mailboxes (3 hand in downtown_props;
TL stages have `_mailbox()` pattern :2448 never reused downtown).
4. Systematic trash/recycling/dumpsters (2 bins + 1 dumpster).
5. Benches on streets (parks only), bike racks, bus stops, parking meters — 0.
6. Storm drains/catch basins/curb ramps — 0 (curb taper at endpoints only).
7. Storefront awnings downtown — 0 (porch/carport roofs only; stepped awning
is in wheeler_hero :5431). 8. Parked vehicles systematic — 3 hand total.
9. Utility poles on interior streets — hero rows only, none on Cedar/Park/
Taylor/Dement/Mackey/Pine Ridge/Rolling Brook.
10. Crosswalks/stop bars/centreline beyond hero junctions.
11. Residential lot fences/hedges/shrubs — hero spots only.
12. Street trees on any street except Lee/College.

## Prioritized fixes (cheapest first, function to extend)

1. Mailbox+trash+hydrant loop at service-way mouths (3-box patterns exist;
   hydrant = stacked boxes) — `build_stage_downtown_props`, seat via `_sv_top_z`.
2. Widen tree loop `rname` tuple (:7610) to Cedar/Dement/Mackey/Pine Ridge/
   Taylor/Park/Rolling Brook/Church/Rose — guards already generic.
3. Pole rows on interior streets: loop Lamoray/Civitan pole triple + `_cv_beam`
   wires (:6153, :7028) at 35–40 m along those ways, in downtown_props.
4. Junction markings kit: generalize Bank×Lee crosswalk/stop-bar (:5674) and
   College double-yellow chunk (:6716) loops to remaining junctions.
5. Corner lamps: loop tier1 `Prop_LightPole` (:1317) or Bank×Lee 3-box lamp (:5763).
6. Dora/Optimist/AL-207 sidewalk: NAIP/SV check first, then force tier1 at the
   stage-1 call site (:872) — mesh already exists, no new geometry system.
7. Grade + ribbon the 48 service ways: generalize `_drive_base_z` from TL profile
   to frontage profile, feed pieces into `graded_roads_for_terrain` +
   `_add_drive_ribbon` at the DRIVE_CORRIDORS block (:939). Biggest payoff/metre.
8. Benches/picnic tables at HS/library/park frontages — existing placement loop
   in `build_stage_tier1_landmarks`. 9. Storefront awnings via wheeler_hero
   stepped pattern (:5431), per-building evidence needed — last.
10. Storm grates: flat dark boxes at curb ~30 m spacing, trivial loop.

Skipped: full read of non-downtown hero stages (us72/wheeler/roseadams/leemid/
swwest/us72tails/tl_*) — only downtown junction contributions via grep; no
NAIP/SV re-check of awning/vehicle evidence. Risk: later per-area road stages
rebuild some ribbons (Lee/Rose/US-72/Civitan/Comer), so check their windows
before forcing tier changes in fix 6.

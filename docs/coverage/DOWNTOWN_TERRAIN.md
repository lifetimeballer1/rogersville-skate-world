# Downtown Rogersville — terrain / vegetation ground truth

Source: `data/rogersville_elevation.json` (`ElevationSampler`, 20 m terrarium DEM z14,
origin 34.848307,-87.319506, datum `abs_elevation_m` 204.72) + `data/rogersville_osm.json`.
Street z uses `terrain_math.smooth_road_profile` scene defaults (`min_road_z = -31.75`,
25 m resample, 14 passes) — the graded deck, not raw DEM. Re-run with
`ElevationSampler.sample(x, y)` in project metres (`geo.latlon_to_meters`).

## Rect

| rect | xmin | xmax | ymin | ymax |
|---|---|---|---|---|
| `FOCUS_RECT` (scene, `blender_scene.py:94`) | -700 | 3900 | -3500 | 1900 |
| downtown (this doc, town grid only) | 600 | 2750 | -2800 | -800 |

Downtown relief: **z -28.8 .. +7.5 m** (10 m grid, 43 416 samples; mean -7.9).
Higher ground is the NE ridge (x 2400+, y > -1300); the low SW/SE valleys run to
-25..-29 m along Weaver Branch.

## z table — 10 m grid, per 100 m y band (min / mean / max)

| y band | min | mean | max |
|---|---|---|---|
| -2800 | -28.8 | -19.0 | -9.6 |
| -2700 | -28.0 | -17.3 | -8.6 |
| -2600 | -26.8 | -16.1 | -6.5 |
| -2500 | -25.8 | -14.7 | -4.8 |
| -2400 | -24.3 | -12.9 | -3.2 |
| -2300 | -23.5 | -11.9 | -1.2 |
| -2200 | -22.7 | -10.3 | -0.2 |
| -2100 | -21.5 | -9.6 | 0.0 |
| -2000 | -20.2 | -9.0 | 0.1 |
| -1900 | -18.8 | -8.6 | 0.3 |
| -1800 | -17.9 | -7.6 | 1.5 |
| -1700 | -17.1 | -6.1 | 1.7 |
| -1600 | -16.1 | -4.7 | 1.5 |
| -1500 | -15.4 | -4.4 | 2.3 |
| -1400 | -14.7 | -3.3 | 4.2 |
| -1300 | -13.6 | -1.4 | 4.0 |
| -1200 | -12.3 | -0.6 | 5.4 |
| -1100 | -10.5 | -0.8 | 7.2 |
| -1000 | -9.3 | -0.1 | 7.5 |
| -900 | -8.4 | -0.1 | 7.0 |

10 m transect along Rose St (y = -1680, x 700 → 2650, every 100 m shown of the 10 m grid): -2.4 -3.8 -5.0 -5.2 -7.9 -4.5 -3.1 -3.4 -5.0 -4.7 -5.2 -6.0 -8.8 -12.1 -16.0 -15.2 -11.3 -13.0 -8.4 -5.5 -5.3 -5.1 -5.6 -5.3 -3.4 -0.7.

## Per-street grades (50 m windows, clipped to the downtown rect)

| street | hw | id | L m | z min..max | grade % (min/max/mean) | max cross-slope % |
|---|---|---|---|---|---|---|
| Lee Street | res | 7785033 | 2392 | -19.2..-2.5 | -3.3 / 6.7 / -0.3 | 12.0 |
| Rose Street | res | 7775805 | 1185 | -15.0..-3.5 | -5.3 / 4.8 / 0.2 | 15.2 |
| Church Street | res | 7777255 | 900 | -9.3..0.7 | -0.9 / 4.3 / 1.1 | 8.4 |
| Hickory Drive | res | 7779495 | 322 | -14.5..-10.6 | -3.0 / 4.3 / 0.3 | 16.8 |
| Patton Street | res | 7778141 | 158 | -12.5..-7.9 | 2.0 / 3.3 / 2.7 | 4.9 |
| Adams Lane | res | 7773643 | 498 | -10.9..-2.5 | 1.2 / 3.0 / 1.7 | 7.8 |
| Meadow Lane | res | 7779690 | 370 | -4.2..3.5 | 1.6 / 3.0 / 2.1 | 10.6 |
| Cedar Street | res | 7781415 | 344 | -9.3..-3.1 | -0.1 / 2.9 / 2.0 | 10.1 |
| Wheeler Hills Rd | res | 7780508 | 389 | -16.5..-11.0 | -1.8 / 2.8 / 0.7 | 9.4 |
| Spring Street | res | 7774645 | 106 | -16.8..-14.2 | 2.4 / 2.7 / 2.6 | 4.5 |
| Turner Lane | res | 7785105 | 957 | -6.2..3.8 | -1.9 / 2.7 / 0.9 | 8.3 |
| College Street | res | 7778571 | 573 | -10.8..-5.7 | -2.5 / 2.5 / -0.5 | 10.4 |
| Magnolia Lane | res | 7776254 | 148 | 1.5..2.7 | -0.2 / 2.1 / 1.0 | 8.5 |
| Turner Lindsey Rd | res | 7774667 | 543 | 1.0..3.8 | -1.9 / 1.9 / -0.1 | 18.0 |
| Rose Street | res | 7779331 | 368 | -6.6..-3.3 | -3.1 / 1.8 / 0.0 | 12.9 |
| Pine Ridge Place | res | 1540069856 | 449 | -18.3..-12.3 | -2.9 / 1.8 / -1.1 | 12.0 |
| Dement Street | res | 7779351 | 114 | -8.2..-6.6 | 1.0 / 1.3 / 1.2 | 5.0 |
| Lamoray Drive | res | 7775492 | 474 | -10.9..-5.6 | -2.3 / 1.3 / -1.0 | 10.2 |
| Bank Street | res | 7752395 | 163 | -14.1..-12.6 | 0.7 / 1.2 / 0.8 | 5.0 |
| (unnamed) | res | 7772911 | 393 | -14.7..-12.4 | -0.1 / 0.9 / 0.5 | 5.8 |
| Thornton Terrace | res | 7776190 | 214 | -7.1..-6.3 | -0.9 / 0.6 / 0.0 | 8.0 |
| Dement Street | res | 7779349 | 212 | -10.2..-6.6 | -2.9 / -0.3 / -1.6 | 7.5 |
| Rose Street | ter | 7779330 | 465 | -6.3..1.4 | -3.1 / -0.3 / -1.7 | 6.3 |
| Hannah Drive | res | 7782951 | 169 | -1.2..1.1 | -2.3 / -0.5 / -1.2 | 6.2 |

Steepest: **Lee Street 6.7 % max** (50 m window ending near (1775,-2149), crossing
Weaver Branch; raw DEM grade there 8.5 %). Longest sustained: Lee St -2.8 % for 100 m,
Rose St -3.9 % then +4.1 %, Church St +3.1 %. Cross-slope column = max
|Δz| / offset at 10-20 m off the centreline, both sides, to the block interior.

## Parks / woods / water inside the rect

| feature | id | area m² | extent (x, y) |
|---|---|---|---|
| Heritage Park | 440095006 | 2 168 | 2230..2289, -2528..-2480 |
| Graceland Park | 727843891 | 4 798 | 2628..2695, -2595..-2502 |
| woods (unnamed) | 808828447 | 115 652 | 286..709, -1586..-1240 (only a ~110 m sliver crosses x=600) |

Lovers Lane Park (455320121) and the remaining 11 woods polygons are outside the rect.
Water: pond polygon 646465574 (3 189 m², 1621..1685 x, -2417..-2342 y, DEM z ≈ -23.1) sits
inside the rect; Weaver Branch (772959936 / 954403428-31) plus 12 unnamed streams cross it
(z -3.9 at (2271,-1401) down to -22.9 at (1680,-2474)). Nearest named water outside the
edge: Neeley Branch 107 m, unnamed stream 87 m. The Tennessee River relation polygon has no
point inside the rect.

## Building-pad z rules

1. `pad_z = graded street z + 0.15` (curb). Take the street z with
   `GroundGrader.ground_z(frontage point, sampler)`, not `sampler.sample` — the corridor
   cut/fill moves the ground 0.5-3 m beside a road.
2. Seat at the **max** ground over the footprint corners, not the centre (median
   |DEM centre − street grade| = 0.63 m, p90 1.57, 104/393 lots > 1 m, 19 > 2 m).
3. Frontage point = ribbon half-width + 1.2 m (e.g. 6.0 m from centreline on 6.2 m roads,
   4.5 m on 4.8 m roads).
4. Flat pad only where cross-slope ≤ 10 % (≤ 15 % of lots on Lee, Rose, Hickory, Turner
   Lindsey exceed this); otherwise step the pad at 1.5 m intervals or add a downhill plinth.
5. Keep 4 m clear of stream centrelines and the pond rim; keep 0.3 m air gap to the street
   ribbon edge so the ribbon skirt never cuts through a wall.
6. Turner Lindsey special case: existing seating caps at `min(DEM, road_z - 0.2)`
   (`blender_scene.py:3836`); keep new pads at `road_z + 0.15` outside the drive corridors.

## Risks

- The rect drops 36 m corner to corner (SW valley -28.8, NE ridge +7.5): a single centre z for a 20 m block is 2-4 m out on the downhill side (19 street-adjacent lots already deviate > 2 m).
- Street grades look gentle but the valleys are sharp: Lee St 6.7 % (raw DEM 8.5 %) at the Weaver Branch crossing, Rose St 5.3 %, Church St 4.3 % — downhill frontage pads clip the ribbon shoulder unless stepped.
- Cross-slope to the block interior reaches 18 % on Turner Lindsey, 16.8 % on Hickory, 15.2 % on Rose (10 m off a centreline): 1.8-3.6 m over a 20 m lot, so flat +0.15 pads float and 24-32 m terrain triangles can poke through an unsubdivided pad.
- `RAISE_ZONES` never touch the rect (zone 1 is 460 m south, zone 2 520 m west), so `raised_ground_z` must not be applied inside it — but ground west of x = 600 already sits in the zone-2 border ramp down to the lake-plane ditch.
- The 3 189 m² pond polygon is a closed DEM bowl at z ≈ -23.1, ~9 m above the -32.1 water plane (no water renders: a "shoreline" placement reads as dry grass), and Weaver Branch plus 12 unnamed streams cross block interiors with ditches 2-6 m deep, 2-5 m below adjacent street grade.

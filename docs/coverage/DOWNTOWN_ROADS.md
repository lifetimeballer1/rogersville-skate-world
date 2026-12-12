# Downtown roads / driveways inventory

Definition used here (the whole point of this doc):

- **yes** — has a dedicated audited stage (markings, sidewalk tier, driveway treatment) driven by its OSM id.
- **partial** — only the generic stage-1 ribbon from `build_stage_terrain_and_roads`; pavement exists, street-level detail does not.
- **no** — no geometry inside `FOCUS_RECT`.

Stage 1 emits a ribbon for **every** clipped way, so no road inside the rect is missing
pavement. "Unbuilt" below always means *undetailed*.

## Rect

`FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)` project metres (`blender_scene.py:94`),
origin 34.848307, -87.319506.

| corner | lat | lon |
|---|---|---|
| SW | 34.816813 | -87.327168 |
| SE | 34.816813 | -87.276816 |
| NW | 34.865404 | -87.327168 |
| NE | 34.865404 | -87.276816 |

Coverage: 803 OSM ways total, **249 have geometry inside the rect** (106 `service`,
143 non-service). Only **26 non-service ways are referenced by id** in
`blender_scene.py` / `build_in_blender.py`; 57 intersect the town sub-rect
(600..2750, -2800..-800).

## Dedicated (yes)

Lee 7785033 · Turner Lindsey 7774667 · McLean 7781266 · Co.55 7779002 ·
Co.559 7778696 · Comer 7779309 · College 7778578 · Rose 7779331 · Adams 7773643 ·
Civitan 7778948 · Ezell 7781304 · Jimmy Sims 1272206938 (+ path 1272206939) ·
US-72 7778466, 52254506, 7778439, 562517730, 562517728, 562517740, 562517744,
1540106919, 1540106921, 1540106923, 1540106924, 1543251863, 954403432, 954403433,
1540106927.

## Partial — town streets with only the generic ribbon

| way id | name | class | notes |
|---|---|---|---|
| 96663508 | AL-207 | secondary | appears only in audit/props stages, no road stage |
| 7783606 | Wheeler St | residential | junction with AL-207 is a hero spot; the street itself is ribbon-only |
| 7775805 | Church St | residential | |
| 7777255 | ? (Church/College block) | residential | |
| 7779495 | Hickory Dr | residential | 16.8 % cross-slope |
| 7778141 | Patton St | residential | |
| 607799628 | Co.92 | tertiary | 2,439 m |
| 1540085623 | Co.92 | tertiary | 1,705 m |
| 1272206939 | Samuel Harden Sr. Loop | path | 1,100 m |

## Driveways (service ways)

106 inside the rect, 11,127 m total, median 88.6 m; 48 inside the town sub-rect.
Per nearest street: US-72 32 (2,651 m), College 9, Cedar 8, Civitan 7, AL-207 6
(1,113 m), McLean 6, Co.91 4, Turner Lindsey 3, Church 3, Co.55 3, Rose 2,
Cherry 2, Lee 1, Grisham 1, unnamed 7, isolated 1.
Only 12 hand-authored `DRIVE_CORRIDORS` (Turner Lindsey frontage, y -580..-832) are graded.

## Build order (cheapest total new geometry first)

1. Downtown grid streets: give the ribbon-only residential streets a tier-1 sidewalk
   detail pass (reuse `classify_road_tier` + the existing sidewalk builder; no new geometry
   system).
2. Driveway grading for the 48 town driveways: reuse `DRIVE_CORRIDORS` machinery with the
   OSM service ways instead of the hand-authored list.
3. Wheeler St full detail (it is already a hero junction, the street is the cheap add).
4. AL-207 south of Wheeler and Co.92 are long rural tails: rural shoulder rule, ditch only,
   lowest visual return per metre; do them after the town grid is done.

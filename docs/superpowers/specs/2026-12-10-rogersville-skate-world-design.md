# Rogersville, AL — 5-Mile Skateboard Game World Design

**Date:** 2026-12-10  
**Target File:** Live Blender scene (saved to `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\rogersville_skate_world.blend`)  
**Approach Selected:** Approach 1 — Two-Tier Real-Map World (Skateable 5-Mile Radius + Detailed Skate-Flow Core)

---

## 1. Intent & Why

Build a playable 3D environment in Blender for a **skateboard game** set in **Rogersville, Alabama** and a **5-mile radius around Turner Lindsey Road** (`~16.1 km` diameter, `~78.5 sq mi`).  
The world must maximize **skateable detail and visual richness** while keeping the `.blend` / game export file **as small as possible** (target: `~10–15 MB` compressed `.blend`) and export-ready for standard game engines (`.glb` / `.fbx`).

---

## 2. Goals, Non-Goals & Anti-Goals

### Goals
- **Real geography & proportions:** Center `(0, 0, 0)` at **Turner Lindsey Rd** (`~34.82° N, -87.28° W`) in metric scale (`1 Blender unit = 1 meter`, radius `8,047 m`).
- **Google Maps + real vector/elevation accuracy:** Cross-check Google Maps (for landmarks, parking lots, curb layouts, awnings, building massing, and road markings) with OpenStreetMap road/water/building vectors and real elevation contours across the full 5-mile radius.
- **Playable & skateable everywhere:**
  - **Tier 1 (High-Detail Skate Core):** Downtown Rogersville, US-72 town corridor, and Turner Lindsey Rd neighborhood built with **skate-flow tuned** geometry (`0.15 m` curbs with curb cuts, `0.40–0.55 m` ledges/planters, `0.70–0.80 m` grind rails, 4–8 step stair sets, parking blocks, banks, and wide `2.5–3.5 m` sidewalks).
  - **Tier 2 (Skateable Outer 5-Mile Radius):** All remaining roads and park/lake corridors out to `8,047 m` built as smooth, continuous, terrain-graded road ribbons with vertical curves, clean shoulder-to-terrain skirts (zero terrain triangle clipping), and modeled bridge decks/guardrails across **Elk River / Wheeler Lake / creek crossings**.
- **Detailed yet tiny file size:** Use **shared compact trim/decal textures (`<1 MB` total)** for road lines, crosswalks, parking stalls, brick/siding, windows, and signage, plus **instanced mesh data-blocks** for buildings, skate props, and trees (including `dark_cypress`, `dead_tree`, and `gothic_oak`).

### Non-Goals
- Building interiors.
- Importing raw Google 3D Photorealistic Tiles (bloats file size and produces jagged triangle soup that breaks skateboard physics).
- Writing game-engine physics/player controller scripts (deliverable is the Blender world model).

### Anti-Goals
- Terrain triangles poking through Tier 2 road ribbons or abrupt vertical kinks on hills/bridges.
- Non-exportable Blender procedural shader nodes (`Noise`, `Brick`, etc.) or Geometry Nodes scatter that break `.glb`/`.fbx` exports.
- Heavy uncompressed image textures (2K/4K per building) or un-instanced repeated geometry across 78.5 sq mi.

---

## 3. Constraints & Current Scene State

- **Blender:** Live Blender `5.2.2 LTS` via `blender_mcp` (`execute_blender_code`, `look`, `get_scene_info`).
- **Current Scene:** Unsaved `.blend` containing `Camera`, `Light`, default `Cube`, and three lightweight low-poly trees (`dark_cypress`: 60 verts, `dead_tree`: 62 verts, `gothic_oak`: 100 verts).
- **No GIS Add-ons Installed:** Only `blender_mcp` is active. Real-world map vectors (roads, water polygons, footprints) and elevation will be gathered into local JSON data and cross-checked with Google Maps before generating clean Blender geometry.
- **Units & Origin:** Metric (`1 BU = 1 m`), Z-up, origin `(0, 0, 0)` near `51 Turner Lindsey Rd` so floating-point precision stays sharp across `±8,047 m`.

---

## 4. Architecture & Approaches Considered

### Considered Approaches
1. **Two-Tier Real-Map World (Selected):** Skateable terrain-graded 5-mile road & bridge network + instanced outer buildings/woods + skate-flow tuned high-detail Tier 1 core with `<1 MB` shared trim textures.
2. **Uniform Map Blockout Only (Rejected):** Tiny file, but bare extruded boxes without stairs, rails, curbs, or skateable plazas.
3. **Uniform High-Poly / 3D Tiles Everywhere (Rejected):** Massive file size and un-skateable raw triangle collision.

### Tier 1 Boundaries (Full Sidewalks, Curbs, Plazas & Skate Props)
- **Turner Lindsey Rd Corridor:** Turner Lindsey Rd from Rose St / Lee St past `51 Turner Lindsey Rd` (Rogersville UMC) and Hannah Dr / Magnolia Trace.
- **Downtown Rogersville Core:** Wheeler St, Bank St, Cedar St, College St, Rose St, Lee St, and connecting cross-streets around Town Hall (`50 Wheeler St`), Library (`74 Bank St`), and Lauderdale County High School (`201 Cedar St`).
- **US-72 (Lee Hwy) Town Strip:** The `~2.5 km` corridor passing north of downtown through Rogersville's main commercial strip, intersections, and parking lots.

### World Collection Structure

- **`00_Terrain_And_Water`**
  - Adaptive terrain mesh (`8,047 m` radius): finer grid (`~15–25 m`) inside Tier 1, coarser grid (`~60–120 m`) in Tier 2, **vertically conformed beneath every Tier 1 & Tier 2 road corridor** with road-to-terrain grading skirts so terrain never pokes through any road.
  - Water planes for **Wheeler Lake / Tennessee River**, **Elk River**, and local creeks, with bridge openings/decks cleanly spanning water crossings.
- **`01_Road_Network`**
  - **Tier 1 Roads:** Smooth asphalt ribbons with lane markings (via trim UVs), `2.5–3.5 m` sidewalks, `0.15 m` curbs, curb-cut ramps at intersections/driveways, and crosswalks.
  - **Tier 2 Roads:** Smooth continuous road ribbons (`~6–8 m` wide with `~1.5 m` graded shoulders and center/edge line UVs), smoothed elevation profiles, and low-poly **bridge decks + guardrails** at river/creek crossings (e.g., US-72, county roads, Joe Wheeler park access).
- **`02_Skate_Core_Landmarks` (Tier 1 — High Detail, Skate-Flow Tuned)**
  - **Rogersville United Methodist Church (`51 Turner Lindsey Rd`):** Sanctuary + fellowship hall, paved parking lot with parking blocks, 5-step front stair set + `0.75 m` handrails, planter ledges, and curb-cut driveway.
  - **Magnolia Trace / Turner Lindsey Neighborhood:** Residential houses (instanced variants), driveways, cul-de-sac skateable transitions/curbs, mailboxes/fences.
  - **Downtown Wheeler St & Town Hall (`50 Wheeler St`):** Municipal building, town fountain plaza (multi-tier `0.45 m` skateable ledges, 6-step plaza stairs, `0.75 m` rails, benches), Main Street brick storefronts with awnings, loading bays, and gap/ledge lines.
  - **Bank St & Rogersville Public Library (`74 Bank St`):** Library massing, entry stairs/ramp + rail, parking lot, street planters.
  - **Cedar St & Lauderdale County High School (`201 Cedar St`):** Main school wings, athletic bleachers/track/court, long 6–8 step stair sets with `0.75 m` grindable rails, bus-loop curbs and ledges.
  - **Rogersville Park / Heritage Park / Lovers Lane Park:** Pavilions, smooth concrete skate paths, picnic tables/benches, banked transitions.
  - **US-72 Commercial Strip:** Gas station canopies, strip-mall plazas, loading docks, parking stops, highway medians/barriers.
- **`03_Outer_5Mile_Instances` (Tier 2 — Lightweight Instanced)**
  - **Buildings:** `~6–8` low-poly architectural archetypes (ranch house, farmhouse, metal barn, church/hall, commercial box, lakeside cabin) instanced via shared mesh data-blocks and mapped to the shared building trim sheet.
  - **Vegetation:** Existing `dark_cypress` (60 verts), `dead_tree` (62 verts), and `gothic_oak` (100 verts) instanced sparsely along roadsides, yards, and parks; **merged low-poly forest canopy strips/masses** for dense distant woodlands (Joe Wheeler State Park, creek valleys) so woods look lush while keeping object count low and `.glb`/`.fbx` export clean.
  - **Shared Skate Prop Kit:** Reusable instanced meshes (`Bench`, `Handrail_Straight`, `Handrail_Stair`, `ParkingBlock`, `LightPole`, `PicnicTable`, `Dumpster`, `PlanterBox`).
- **`04_Materials_And_Trim_Atlas`**
  - Compact generated & packed PNG trim/decal textures (`<1 MB` total, e.g., `512×512` Road/Asphalt/Markings trim, `512×512` Architecture Brick/Siding/Window/Roof trim, `256×256` Signage/Detail decal sheet) wired directly to Principled BSDF Base Color/Roughness — zero heavy bitmaps, zero non-exportable procedural nodes.

---

## 5. Decisions & Designer Calls (For Approval)

### User Decisions Confirmed
- **World Scope:** Whole town of Rogersville, AL + 5-mile radius centered on Turner Lindsey Rd.
- **Approach:** Two-Tier Real-Map World (Approach 1).
- **Tier 2 Playability:** Outer 5-mile radius roads and bridges are **skateable** (smooth terrain-graded ribbons + bridge decks/guardrails).
- **Materials & Detail:** Use **tiny shared trim/decal textures (`<1 MB` total)** rather than zero-texture flat shading or heavy textures.
- **Proportions:** **Skate-flow tuned** in Tier 1 (real layout/landmarks with tuned rail heights `0.70–0.80 m`, ledges `0.40–0.55 m`, wider curb-cut sidewalks).

### Designer Calls Made (Check These)
- **Origin & Scale:** Metric (`1 BU = 1 m`), Z-up, origin `(0, 0, 0)` at Turner Lindsey Rd (`51 Turner Lindsey Rd`).
- **Outer Forest Strategy:** Sparse `Object` instances (`dark_cypress`, `dead_tree`, `gothic_oak`) near roads, neighborhoods, and parks + merged low-poly canopy masses for deep distant woods (avoiding Geometry Nodes scatter so `.glb`/`.fbx` exports cleanly and `.blend` stays under `~10–15 MB`).
- **Export-Safe Materials:** Standard Principled BSDF with packed `<1 MB` PNG trim sheets (no Blender-only procedural shader graphs).
- **Output Location & Compression:** Save the compressed `.blend` to `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\rogersville_skate_world.blend` (and keep naming clean for `.glb`/`.fbx` export).

### Left to Implementation Plan / Builder
- Exact Overpass/OSM query bounds & elevation sampling pipeline to extract real coordinates cleanly.
- Exact UV coordinates on the shared trim sheets and modular prop kit dimensions.
- Concrete staged build order (terrain/water -> Tier 2 & Tier 1 roads/bridges -> Tier 1 landmarks & skate props -> Tier 2 instanced buildings/forests -> verification via `look` and `.blend` file size check).

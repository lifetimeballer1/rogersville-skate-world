# prop-floodlight

- **Ref:** `night_raid_sheet.webp` 03 — Fence + Gate / Floodlight (and 01 Hero view, 09 lighting mood). **Id:** `prop-floodlight` — wired in base `web/model_pack.js` (`nightProps.floodlight: 'prop-floodlight'`), not placed by game code yet. **File:** `models/prop-floodlight/prop-floodlight.glb`.
- **One line:** 4 m steel mast on a small base with twin warm floodlight heads, aimed down-forward over the yard gate.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 0.60 × 0.60 × 4.00 m
- **Bounds (x, y, z):** x -0.30..0.30, y 0.00..4.00, z -0.30..0.30 m
- **Collision box:** x -0.30..0.30, y 0.00..4.00, z -0.30..0.30 m

## Size, grid, origin

- W × D × H: 0.60 × 0.60 × 4.00 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (prop mast; place on the yard edge by the gate).
- Origin: ground centre, front -Z (lamp heads point down-forward to -Z; +Y up; Blender front +Y). Root node `PropFloodlight_Root`.
- Base plate 0.60 × 0.60 m, twin lamp heads at y 3.86 m aimed -Z, visors top at 3.96 m, mast cap top at 4.00 m; cable drops vertically from the lamp/mast to the base plate (y 0.05..1.95) and the conduit box clamps it at y 0.60 m.

## Parts (painted meshes `PropFloodlight_Paint`, one atlas `mat_prop-floodlight`, 1024 px; hull rule in Ink)

### PropFloodlight_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Base_Plate | base plate, chamfered | 0.6 × 0.06 × 0.6 | 0, 0.03, 0 | #4C5A60 | 60 | hull |
| Base_Bolt_FL | anchor bolt | 0.04 × 0.04 × 0.04 | -0.22, 0.08, -0.22 | #56606A | 20 | hull |
| Base_Bolt_FR | anchor bolt | 0.04 × 0.04 × 0.04 | 0.22, 0.08, -0.22 | #56606A | 20 | hull |
| Base_Bolt_RL | anchor bolt | 0.04 × 0.04 × 0.04 | -0.22, 0.08, 0.22 | #56606A | 20 | hull |
| Base_Bolt_RR | anchor bolt | 0.04 × 0.04 × 0.04 | 0.22, 0.08, 0.22 | #56606A | 20 | hull |
| Gusset_L | mast gusset plate | 0.06 × 0.24 × 0.3 | -0.05, 0.18, 0 | #4C5A60 | 44 | hull |
| Gusset_R | mast gusset plate | 0.06 × 0.24 × 0.3 | 0.05, 0.18, 0 | #4C5A60 | 44 | hull |
| Mast_Lower | mast, 8-sided | 0.08 × 1.985 × 0.08 | 0, 1.0525, 0 | #56606A | 80 | hull |
| Mast_Upper | mast, 8-sided | 0.06 × 1.94 × 0.06 | 0, 2.97, 0 | #7F8580 | 80 | hull |
| Mast_Collar | mast collar, 8-sided | 0.1 × 0.12 × 0.1 | 0, 2, 0 | #4C5A60 | 48 | hull |
| Mast_Cap | mast cap, bevelled | 0.1 × 0.06 × 0.1 | 0, 3.97, 0 | #4C5A60 | 44 | hull |
| Yoke_Bar | yoke bar | 0.5 × 0.05 × 0.05 | 0, 3.88, -0.007 | #4C5A60 | 48 | hull |
| Yoke_Neck | yoke neck | 0.044 × 0.1 × 0.044 | 0, 3.82, -0.054 | #4C5A60 | 32 | hull |
| Lamp_Case_L | lamp housing, bevelled | 0.22 × 0.12 × 0.14 | -0.14, 3.86, -0.095 | #8C7A64 + #A6512A rust paint | 56 | hull |
| Lamp_Case_R | lamp housing, bevelled | 0.22 × 0.12 × 0.14 | 0.14, 3.86, -0.095 | #8C7A64 + #A6512A rust paint | 56 | hull |
| Lamp_Lens_L | lamp lens, thick | 0.19 × 0.09 × 0.03 | -0.14, 3.86, -0.18 | #F5D9A0 | 40 | hull |
| Lamp_Lens_R | lamp lens, thick | 0.19 × 0.09 × 0.03 | 0.14, 3.86, -0.18 | #F5D9A0 | 40 | hull |
| Lamp_Visor_L | lamp visor | 0.24 × 0.04 × 0.12 | -0.14, 3.94, -0.2 | #4C5A60 | 48 | hull |
| Lamp_Visor_R | lamp visor | 0.24 × 0.04 × 0.12 | 0.14, 3.94, -0.2 | #4C5A60 | 48 | hull |
| Cable | drop cable, 6-sided | 0.024 × 1.9 × 0.024 | 0, 1, 0.052 | #4B4D4B | 48 | hull |
| Conduit_Box | conduit box | 0.14 × 0.22 × 0.08 | 0.1, 0.6, -0.08 | #56606A | 60 | hull |

## Atlas (fix pass 3)

- One 1024 px sRGB atlas, 21 rectangular face-band tiles (width 64..384 px, height = width * face-band ratio, 2 px pad, packed max y 755, tile area 536,576 px, no filler waste).
- Every tile is painted clean: 3 hard value bands, crisp seams and detail, no hatching, blobs or wear; no lettering. Lamp cases keep 2 crisp hard rust patches.
- PIL convert("L") min 46, max 241 (floor 44+). Palette lifted: wet asphalt #4C5A60, upper mast #7F8580, cable #4B4D4B.
- Lamp lens is warm paint #F5D9A0 only, 3 warm bands + crisp frame + simple glint, no emission.

## Contacts and fit (fix pass 3)

- Yoke_Bar z -0.007 spans z -0.032..0.018; it passes through Mast_Upper (mast z +-0.03) as the welded cross-yoke. This is documented; the bar is not notched.
- Yoke_Neck z -0.054 spans z -0.076..-0.032: 2 mm clear of the Mast_Upper front face (z -0.030) and its back face is seated on the Yoke_Bar front face at z -0.032 (y overlap 3.855..3.87).
- Lamp_Case_L/R span z -0.165..-0.025 and are seated 7 mm into Yoke_Bar (z -0.032..0.018, y overlap 3.855..3.905).
- Lamp_Lens_L/R back faces touch the case fronts at z -0.165. Lamp_Visor top at y 3.96.
- Conduit_Box z -0.08 spans z -0.12..-0.04 and butts the Mast_Lower front face at z -0.04 with no intrusion.
- Cable at x 0, z 0.052 spans z 0.04..0.064 and touches the Mast_Lower back face at z +0.04.

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropFloodlight_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 21 hull, 0 detail parts (21 rows). Hull: Base_Plate, Base_Bolt_FL, Base_Bolt_FR, Base_Bolt_RL, Base_Bolt_RR, Gusset_L, Gusset_R, Mast_Lower, Mast_Upper, Mast_Collar, Mast_Cap, Yoke_Bar, Yoke_Neck, Lamp_Case_L, Lamp_Case_R, Lamp_Lens_L, Lamp_Lens_R, Lamp_Visor_L, Lamp_Visor_R, Cable, Conduit_Box. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-floodlight`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.30..0.30, y 0.00..4.00, z -0.30..0.30 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.60 × 0.60 × 4.00 m centred on the origin; solid mast, base plate on the ground.
- Player use: yard floodlight prop; lens is paint colour only (no emission); the game's night lighting is a separate light source.

## Sheet traps

- "FLOODLIGHT — WARM 3000K POOL, HARD SHADOW" is a lighting description, not mesh emission or baked light geometry. No cone/beam mesh, no lens glow.
- The sheet's floodlight leans off a chain-link fence post; this is a **standalone mast**, because the chain-link fence/gate in section 03 is a separate, not-yet-specced model (see `QUEUE.md`).
- Palette hexes in section 08: cream house #E8DFC8, ink night #1E2A32, sage fog #8A9B8B, rust #B15E3A, weathered wood #8C7A64, wet asphalt #3A4448, floodlight warm #F5D9A0. The lamp lens uses #F5D9A0 as paint only.
- "SCALE 1:1" on the sheet is chrome; the sheet gives no floodlight height — 4.00 m is the spec value.
- Section labels ("03 — FENCE + GATE FLOODLIGHT", arrows, notes) are sheet chrome, not mesh text.
- Cable is vertical along the mast (0.024 × 1.90 × 0.024 m), not the old horizontal 1.90 m bar; visor top is 3.96 m and mast cap top is 4.00 m (nothing above 4.00 m).

## Done when

- [ ] Bounds: x -0.30..0.30, y 0.00..4.00, z -0.30..0.30 m
- [ ] Collision box matches Bounds: x -0.30..0.30, y 0.00..4.00, z -0.30..0.30 m
- [ ] Budget: paint tris 956 / cap 4000; ink tris 956; total 1912 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 21 hull, 0 detail parts (see Ink)

<!-- fixpass2-prop-floodlight-yoke-neck -->

## fix pass 3 (judge FAIL)

- All 21 tiles repainted clean: 3 hard value bands, crisp seams, frames, vents, ribs, rivets and bolts; no hatching, blobs or wear. Filler dropped; atlas repacked into 21 rectangular face-band tiles (max y 755, tile area 536,576 px).
- Luma floor set to 46.0 (PIL min 46, Rec601 min 46.23); Base_Plate, Mast_Upper, Lamp_Visor_L/R, Yoke_Bar, Gusset_L/R, Mast_Cap, Mast_Collar, Yoke_Neck and Cable palettes lifted.
- Geometry: Yoke_Bar z -0.007 (passes through Mast_Upper, documented); Yoke_Neck z -0.054 (2 mm clear of mast, seated on bar front); lamp cases seated 7 mm on bar; Conduit_Box z -0.08 butts mast front (no 0.02 m intrusion).
- Counts unchanged: 21 parts, 956 paint + 956 ink = 1912 tris, 2 draws, 2 materials; paint mesh bounds x -0.30..0.30, y 0.00..4.00, z -0.30..0.30; lens not emissive.
- GLB 161,196 B, SHA-256 `973c4bcdc21c77c630a7dda7eb17bd0a787319adcffc680e098f23593a31c284`; precheck_layout.py PRECHECK_OK; built live in the open Blender window on Air12_Lite (MCP); GLB not rebuilt for docs.

<!-- fixpass3-prop-floodlight -->

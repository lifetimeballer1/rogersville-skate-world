# Prune old assets (2026-12-17)

New `models/<id>/<id>.glb` pack only. Old spawns removed, not hidden behind fallbacks:

| Old layer | Before | After |
|---|---:|---:|
| Procedural town buildings | up to 2,557 town records (2,536 covered by Layout A) | 0 spawn; new Layout A/override models only, colliders kept |
| Blender-map old building/car/prop layers | baked into `rogersville_blender.glb`, only cut inside placement boxes | `web/prune_old_assets.js` hides Tier1/Tier2/Downtown/Lot/Dressing/Arch/Imp_Car layers before instancing; terrain, actual roads, water, bridges, vegetation protected |
| Kenney parked/traffic car fallback | `assets/imported/{sedan,truck,suv,suv-luxury,van,hatchback-sports}.glb` loaded when new missing | never loaded; van→new suv, hatch→new sedan; missing new = no spawn |
| Placement parked cars | 196 three-box cars | 196 instanced new sedan/pickup/suv (hash-picked, scaled to recorded length, collider = footprint, only when model loaded) |
| Entrance old props | old sign/barricade/burned-car/bridge shown if new GLB missing; quarantine board always old | old groups always hidden, quarantine board hidden |

Not deleted from repo in this PR: old GLB files under `assets/imported/` and
`assets/archetypes/` (snapshot push cannot delete; Blender source still
references some). They no longer load in the web game except
`rogersville_blender.glb`, which now contributes terrain/roads/water/vegetation
only after pruning. File deletion is a follow-up once Blender source stops
referencing them. Player procedural rig fallback and base-piece box fallback
remain as animation/gameplay scaffolding, not town dressing.

Verify: `node tests/js/prune_old_assets_test.mjs`, `python -m pytest tests/test_prune_old_assets.py -q`.
Phone ride still decides visuals.

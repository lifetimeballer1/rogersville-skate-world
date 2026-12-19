# base-house colour reskin (paint pass by Buffy)

Source: the reskin sheet jesce generated (sage walls, cream trim, slate roof, pale tin carport, pale concrete, olive tarp, red door accent, dark blue-grey glass).

Files to commit:
- `models/base-house/base-house.glb` = replace with `base-house-reskin.glb` (same mesh, same 15 node names, same tris 2,888 paint + 2,728 ink, same 2 materials, only the texture picture and the baked vertex tints changed)
- `models/base-house/base-house-paint-reskin.png` = the new 1024 atlas (source picture)

What changed:
- atlas: walls cream -> sage (#8B9A84), roof beige shingles -> slate blue-grey (#6B7985), carport tin -> pale tin (#C2C0B1, rust streaks kept), foundation -> warm pale concrete (#D3CAB4), window glass -> dark blue-grey, X boards -> pale pine (#CDB88F), tarp -> olive (#646F4D), timber, trim and lantern kept in family
- vertices: the brown baked shading tints (0.60,0.52,0.42) and (0.27,0.18,0.12) became neutral warm greys (0.74,0.72,0.68) and (0.50,0.48,0.45) so the new colours read true
- atlas mean luma 144.2, min 51.9 (above the 44 gate)
- GLB 503,788 bytes (old 492,468), limit 1.5 MB
- not done: red front door (door leaf shares the trim atlas tile), plus the porch roof and new shingle shapes from the sheet need a Blender geometry pass.

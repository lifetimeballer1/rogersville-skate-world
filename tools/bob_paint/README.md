# Bob paint helper

Shared tools for the Bob lane: **Bob builds the shape, the open Blender window paints, inks and exports it.**
Use this for new model shapes. Do not rebuild a shape by hand in Blender.

## Steps

1. **Write the Bob pipe** (`<asset>.pipe`, z up, metres). One named line per part you want as its own
   object in the GLB; `_name` lines stay helpers. Keep the tri budget in mind:

   | Asset | Paint + ink total | Paint only | Note |
   |---|---|---|---|
   | Prop | <= 6,000 and <= 1.5 x the old prop (paint + ink) | - | reduce `segs` first (cyl 24, torus rings 16, sphere rings 16) |
   | Building | <= 16,000 | <= 5,500 | same bar as the ledger |

2. **Build the GLB** (WSL, Bob 1.0):
   ```bash
   wsl.exe -d Ubuntu-24.04 -- bash -lc "cd /mnt/c/.../<dir> && /root/.local/bin/bob eval --out <asset>.glb <asset>.pipe"
   ```
   Bob prints per-part `WT=ok NM=0 B=0` (watertight, non-manifold, boundary) and a bbox. Fix those before paint.

3. **Import into the open Blender window** through Blender MCP (`execute_blender_code`, never headless):
   ```python
   import importlib.util
   s = importlib.util.spec_from_file_location("bob_paint", r"<repo>/tools/bob_paint/bob_paint.py")
   bp = importlib.util.module_from_spec(s); s.loader.exec_module(bp)
   parts, secs, stats = bp.import_bob(r"<asset>.glb")      # timed, welded checks included
   ```
   `import_bob` reports scale, origin, welded non-manifold edges, boundary edges and an outward-normal
   check (signed volume must stay the same after a normal recalc). Weld before you trust a surface.

4. **Paint**: write the 1024 atlas with `atlas.py` helpers (3 value bands per tile, ordered 45 deg hatch
   on the dark band only, PIL L min >= 44, whole-atlas mean 100..110), then per part:
   ```python
   bp.box_uv(obj, rect, atlas_size=1024)   # boxes, doors, trim: face fit, v follows world up
   bp.cyl3_uv(obj, side, top, bottom)      # round props: side wrap + planar lid + planar base
   bp.add_col_steps(obj)                   # 3-step Col attribute (light / mid / dark)
   bp.make_painted_material(name, image, roughness=0.90, specular=0.10)
   ```
   Keep tiles inside `TILES` so `measure.py` and the painter agree.

5. **Ink**: `bp.build_ink(parts, "<Prefix>_ink", thickness, cap, ink_mat, zmin=0.0, zmax=None)`.
   It joins copies, welds, clears custom normals, applies a flipped Solidify shell, clamps growth to
   `cap` (`<= 0.035 m` is the hard gate), keeps the shell on/above the ground and deletes the inner faces.
   Ink material is `#2A1C14`, roughness 1.0, metallic 0, specular 0, single-sided, no `COLOR_0`.

6. **Export + strip**: `bp.export_glb([root, paint, ink], path, extras={...})` selects only these objects,
   writes a GLB with the atlas packed, strips the `blendermcp*` scene extras and returns bytes + sha256.
   Save the editable copy with `bp.save_blend_copy(path)` (`copy=True`, so the open file is not changed).

7. **Measure gates**: `python tools/bob_paint/measure.py <file.glb> --atlas <atlas.png> [budget flags]`.
   Exit 0 = all gates pass. Log the numbers in the asset README/report.

## Files

| File | Runs in | Use |
|---|---|---|
| `bob_paint.py` | open Blender (MCP) | import, UV, `Col`, ink shell, export, strip, blend copy |
| `atlas.py` | system Python + PIL/numpy | tile canvas, bands, hatch, luma stats |
| `measure.py` | system Python + PIL/numpy | GLB gates: materials, draws, tris, atlas, ink, extras |
| `time_old_lane.py` | open Blender (MCP) | old-lane shape build timing for the side-by-side report |
| `strip_glb_extras.py` | system Python | removes `blendermcp*` keys from a GLB (called by `bob_paint.py`) |

## Reference test (measured on Air12_Lite, 2026-12-20)

| Step | Seconds |
|---|---|
| Bob build (`bob eval drum.pipe`, WSL) | 0.179 |
| Blender import (`drum.glb`, 5,564 tris) | 0.075 |
| Paint + ink + export (live Blender, atlas done separately) | 0.533 |
| Old live Blender shape build of the same prop (956 tris, old script compute) | 0.044 |

Bob is not faster in machine seconds. The win is authoring time and detail: a short pipe script
instead of a hand-built part table. Keep the pipe light: the 48-seg test drum hit 5,564 tris and
was too heavy for a 956-tri prop, so cut `segs` to 24 / rings 16 and stay inside the budget.

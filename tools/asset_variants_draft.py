"""DRAFT (not wired in): procedural low-poly asset variants for Rogersville.

Standalone bpy builders to paste/integrate later. Importable/compilable
outside Blender (bpy import guarded; builders raise if bpy is missing).
Style mirrors blender_scene.py: get-or-create solid Principled materials
like _make_solid_material, Mat_* names, linear-space colors from the
Mat_Lot_* palette, box archetypes like skate_kit.build_tier2_archetypes,
front = -Y. Windows are intentionally omitted: on integration, swap the
solid mats for trim_arch tiles (brick_red/siding_white/siding_gray/
roof_shingle/roof_metal) already used by the Tier 2 builders.

Integration notes:
- Trees: register new prototype names in PRESERVE_OBJECT_NAMES +
  ensure_collections() hidden-template list, and add tree_jobs entries.
  Linked duplicates (.copy()) share mesh data for a SINGLE mesh object;
  these builders return an Empty root with child meshes, so join the
  children (Object > Join) before registering a tree as a prototype, or
  copy every child. Joining also keeps the GLB dedup win noted at the
  downtown tree placement sites.
- Flat shading everywhere; origin at ground centre of the root Empty.
"""

from __future__ import annotations

import math
import random

try:
    import bpy
    from mathutils import Vector
except Exception:  # outside Blender: py_compile / import only
    bpy = None
    Vector = None

__all__ = [
    "make_tree_oak_variant",
    "make_tree_pine_variant",
    "make_tree_dead",
    "make_bush_variant",
    "make_brick_wall_segment",
    "make_house_variant",
]


def _require_bpy() -> None:
    if bpy is None:
        raise RuntimeError("asset_variants_draft requires bpy (run inside Blender)")


def _solid_mat(name: str, rgba, roughness: float, metallic: float = 0.0):
    """Mirror of blender_scene._make_solid_material (get-or-create)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _mats() -> dict:
    """Mat_Variant_* palette (linear values, Mat_Lot_*-consistent)."""
    return {
        "bark": _solid_mat("Mat_Variant_Bark", (0.16, 0.10, 0.06, 1.0), 0.95),
        "canopy_dark": _solid_mat("Mat_Variant_CanopyDark", (0.05, 0.12, 0.04, 1.0), 0.95),
        "canopy_mid": _solid_mat("Mat_Variant_CanopyMid", (0.11, 0.24, 0.10, 1.0), 0.92),
        "canopy_light": _solid_mat("Mat_Variant_CanopyLight", (0.20, 0.34, 0.12, 1.0), 0.92),
        "pine": _solid_mat("Mat_Variant_Pine", (0.04, 0.10, 0.05, 1.0), 0.95),
        "dead_wood": _solid_mat("Mat_Variant_DeadWood", (0.38, 0.33, 0.28, 1.0), 0.95),
        "brick_red": _solid_mat("Mat_Variant_BrickRed", (0.35, 0.10, 0.07, 1.0), 0.9),
        "brownstone": _solid_mat("Mat_Variant_Brownstone", (0.45, 0.36, 0.26, 1.0), 0.9),
        "roof_brown": _solid_mat("Mat_Variant_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        "roof_dark": _solid_mat("Mat_Variant_RoofDark", (0.10, 0.09, 0.09, 1.0), 0.85),
        "metal_grey": _solid_mat("Mat_Variant_MetalGrey", (0.42, 0.45, 0.48, 1.0), 0.7, metallic=0.35),
        "metal_roof": _solid_mat("Mat_Variant_MetalRoof", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        "white": _solid_mat("Mat_Variant_WhiteFrame", (0.78, 0.77, 0.72, 1.0), 0.85),
        "concrete": _solid_mat("Mat_Variant_Concrete", (0.55, 0.54, 0.50, 1.0), 0.95),
        "wood": _solid_mat("Mat_Variant_WoodDeck", (0.32, 0.20, 0.10, 1.0), 0.9),
    }


def _root(collection, name: str, location=(0.0, 0.0, 0.0)):
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.3
    collection.objects.link(root)
    root.location = location
    return root


def _flat(obj) -> None:
    for poly in obj.data.polygons:
        poly.use_smooth = False


def _finish(obj, collection, parent, mat) -> object:
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection.objects.link(obj)
    obj.parent = parent
    if mat is not None and hasattr(obj.data, "materials"):
        obj.data.materials.append(mat)
    _flat(obj)
    return obj


_BOX_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def _box(name, collection, parent, center, dims, mat, rot=(0.0, 0.0, 0.0)):
    """Box mesh mirroring skate_kit._add_box verts/faces, as a bpy object."""
    hx, hy, hz = dims[0] * 0.5, dims[1] * 0.5, dims[2] * 0.5
    verts = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
             (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(verts, [], _BOX_FACES)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    obj.rotation_euler = rot
    return _finish(obj, collection, parent, mat)


def _gable_prism(name, collection, parent, sx, sy, ridge_h, z_eave, mat):
    """Triangular gable infill, face order as skate_kit._add_gable_roof."""
    hx, hy = sx * 0.5, sy * 0.5
    verts = [(-hx, -hy, 0.0), (hx, -hy, 0.0), (hx, hy, 0.0), (-hx, hy, 0.0),
             (-hx, 0.0, ridge_h), (hx, 0.0, ridge_h)]
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)]
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (0.0, 0.0, z_eave)
    return _finish(obj, collection, parent, mat)


def _gable_roof_slabs(name, collection, parent, sx, sy, wall_h, ridge_h, mat, overhang=0.3):
    half_dy = sy * 0.5 + overhang
    slope_len = math.hypot(half_dy, ridge_h) + 0.1
    ang = math.atan2(ridge_h, half_dy)
    for tag, sign in (("Front", -1.0), ("Back", 1.0)):
        _box(f"{name}_Roof{tag}", collection, parent,
             (0.0, sign * half_dy * 0.5, wall_h + ridge_h * 0.5 + 0.04),
             (sx + overhang * 2, slope_len, 0.12), mat,
             rot=(-sign * ang, 0.0, 0.0))


def _tube(name, collection, parent, p1, p2, r1, r2, mat, sides=6):
    """Tapered cylinder segment between two points (cone primitive)."""
    d = Vector(p2) - Vector(p1)
    length = d.length
    bpy.ops.mesh.primitive_cone_add(
        vertices=sides, radius1=r1, radius2=r2, depth=length,
        location=(Vector(p1) + Vector(p2)) * 0.5)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = d.normalized().to_track_quat("Z", "Y").to_euler()
    return _finish(obj, collection, parent, mat)


def _blob(name, collection, parent, center, radius, scale_z, mat, rng, jitter=0.12):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (1.0, 1.0, scale_z)
    for v in obj.data.vertices:
        k = 1.0 + rng.uniform(-jitter, jitter)
        v.co = (v.co.x * k, v.co.y * k, v.co.z * k)
    return _finish(obj, collection, parent, mat)


def make_tree_oak_variant(collection, seed: int = 0, height: float = 4.5, location=(0.0, 0.0, 0.0)):
    """Bent tapered-segment trunk + 3-5 jittered canopy blobs, 3 greens."""
    _require_bpy()
    rng = random.Random(seed)
    m = _mats()
    root = _root(collection, f"oak_variant_{seed}", location)
    k = height / 4.5
    bend1 = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), height * 0.35)
    bend2 = (bend1[0] + rng.uniform(-0.3, 0.3), bend1[1] + rng.uniform(-0.3, 0.3), height * 0.65)
    top = (bend2[0] + rng.uniform(-0.2, 0.2), bend2[1] + rng.uniform(-0.2, 0.2), height * 0.85)
    pts = [(0.0, 0.0, -0.1), bend1, bend2, top]
    radii = [0.30 * k, 0.22 * k, 0.15 * k, 0.09 * k]
    for i in range(3):
        _tube(f"{root.name}_Trunk{i}", collection, root, pts[i], pts[i + 1],
              radii[i], radii[i + 1], m["bark"], sides=6)
    greens = [m["canopy_dark"], m["canopy_mid"], m["canopy_light"]]
    for i in range(rng.randint(3, 5)):
        c = (top[0] + rng.uniform(-0.9, 0.9) * k,
             top[1] + rng.uniform(-0.9, 0.9) * k,
             top[2] + rng.uniform(-0.1, 0.7) * k)
        _blob(f"{root.name}_Canopy{i}", collection, root, c,
              rng.uniform(0.85, 1.45) * k, rng.uniform(0.6, 0.78),
              greens[i % 3], rng)
    return root


def make_tree_pine_variant(collection, seed: int = 0, height: float = 5.0, location=(0.0, 0.0, 0.0)):
    """Straight trunk + 3 stacked cones, dark green."""
    _require_bpy()
    rng = random.Random(seed)
    m = _mats()
    root = _root(collection, f"pine_variant_{seed}", location)
    lean = rng.uniform(-0.08, 0.08)
    _tube(f"{root.name}_Trunk", collection, root,
          (0.0, 0.0, -0.1), (lean, 0.0, height * 0.55), 0.20, 0.10, m["bark"], sides=7)
    radii = [1.35, 1.0, 0.62]
    for i in range(3):
        bpy.ops.mesh.primitive_cone_add(
            vertices=8, radius1=radii[i], radius2=0.0, depth=height * 0.34,
            location=(lean * (i + 1) * 0.4, 0.0,
                      height * (0.42 + i * 0.19)))
        obj = bpy.context.object
        obj.name = f"{root.name}_Cone{i}"
        obj.rotation_euler = (0.0, lean * 0.3, rng.uniform(0.0, 3.14))
        _finish(obj, collection, root, m["pine"])
    return root


def make_tree_dead(collection, seed: int = 0, height: float = 4.0, location=(0.0, 0.0, 0.0)):
    """Bare branching grey-brown snag (SV dead trees), no canopy."""
    _require_bpy()
    rng = random.Random(seed)
    m = _mats()
    root = _root(collection, f"dead_variant_{seed}", location)
    p1 = (rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), height * 0.4)
    p2 = (p1[0] + rng.uniform(-0.25, 0.25), p1[1] + rng.uniform(-0.25, 0.25), height * 0.7)
    p3 = (p2[0] + rng.uniform(-0.15, 0.15), p2[1] + rng.uniform(-0.15, 0.15), height)
    pts = [(0.0, 0.0, -0.1), p1, p2, p3]
    radii = [0.26, 0.18, 0.11, 0.05]
    for i in range(3):
        _tube(f"{root.name}_Trunk{i}", collection, root, pts[i], pts[i + 1],
              radii[i], radii[i + 1], m["dead_wood"], sides=5)
    anchors = [p1, p2, p2, p3]
    for i, a in enumerate(anchors):
        az = rng.uniform(0.0, math.tau)
        run = rng.uniform(0.6, 1.3)
        end = (a[0] + math.cos(az) * run, a[1] + math.sin(az) * run,
               a[2] + rng.uniform(0.4, 0.9))
        _tube(f"{root.name}_Branch{i}", collection, root, a, end, 0.06, 0.015,
              m["dead_wood"], sides=5)
        if i % 2 == 0:  # stub twig off the branch end
            twig = (end[0] + rng.uniform(-0.4, 0.4), end[1] + rng.uniform(-0.4, 0.4),
                    end[2] + rng.uniform(0.25, 0.5))
            _tube(f"{root.name}_Twig{i}", collection, root, end, twig, 0.02, 0.006,
                  m["dead_wood"], sides=4)
    return root


def make_bush_variant(collection, seed: int = 0, scale: float = 1.0, location=(0.0, 0.0, 0.0)):
    """Squashed icosphere cluster, 2 greens."""
    _require_bpy()
    rng = random.Random(seed)
    m = _mats()
    root = _root(collection, f"bush_variant_{seed}", location)
    greens = [m["canopy_dark"], m["canopy_mid"]]
    for i in range(rng.randint(3, 4)):
        r = rng.uniform(0.45, 0.8) * scale
        c = (rng.uniform(-0.5, 0.5) * scale, rng.uniform(-0.5, 0.5) * scale, r * 0.55)
        _blob(f"{root.name}_Blob{i}", collection, root, c, r,
              rng.uniform(0.5, 0.65), greens[i % 2], rng, jitter=0.15)
    return root


def make_brick_wall_segment(collection, length: float = 6.0, height: float = 1.2,
                            gate_gap: float = 0.0, thickness: float = 0.35,
                            location=(0.0, 0.0, 0.0)):
    """Brick-red wall along X: base box(es) + brownstone cap + pillar ends.

    gate_gap > 0 leaves a centred opening; pillars also flank the gap.
    Brick pattern comes from the trim_arch brick_red tile on integration;
    solid mat here keeps the draft self-contained.
    """
    _require_bpy()
    m = _mats()
    root = _root(collection, "brick_wall_variant", location)
    if gate_gap > 0.0:
        seg_len = (length - gate_gap) * 0.5
        spans = [(-length * 0.5, -gate_gap * 0.5), (gate_gap * 0.5, length * 0.5)]
        pillar_xs = [-length * 0.5, -gate_gap * 0.5, gate_gap * 0.5, length * 0.5]
    else:
        seg_len = length
        spans = [(-length * 0.5, length * 0.5)]
        pillar_xs = [-length * 0.5, length * 0.5]
    for i, (x0, x1) in enumerate(spans):
        cx = (x0 + x1) * 0.5
        _box(f"{root.name}_Wall{i}", collection, root, (cx, 0.0, height * 0.5),
             (seg_len, thickness, height), m["brick_red"])
        _box(f"{root.name}_Cap{i}", collection, root, (cx, 0.0, height + 0.06),
             (seg_len + 0.06, thickness + 0.14, 0.12), m["brownstone"])
    for i, px in enumerate(pillar_xs):
        _box(f"{root.name}_Pillar{i}", collection, root, (px, 0.0, (height + 0.3) * 0.5),
             (0.5, 0.5, height + 0.3), m["brick_red"])
        _box(f"{root.name}_PillarCap{i}", collection, root, (px, 0.0, height + 0.36),
             (0.66, 0.66, 0.12), m["brownstone"])
    return root


def _house_brick_ranch_porch(collection, root, m, w, d, wall_h, ridge_h):
    _box(f"{root.name}_Walls", collection, root, (0.0, 0.0, wall_h * 0.5),
         (w, d, wall_h), m["brick_red"])
    _gable_prism(f"{root.name}_Gable", collection, root, w, d, ridge_h, wall_h, m["brick_red"])
    _gable_roof_slabs(root.name, collection, root, w, d, wall_h, ridge_h, m["roof_brown"])
    porch_d = 1.8
    _box(f"{root.name}_PorchFloor", collection, root,
         (0.0, -d * 0.5 - porch_d * 0.5, 0.15), (w * 0.55, porch_d, 0.3), m["concrete"])
    _box(f"{root.name}_PorchRoof", collection, root,
         (0.0, -d * 0.5 - porch_d * 0.5, wall_h - 0.35), (w * 0.55 + 0.3, porch_d + 0.3, 0.12),
         m["roof_brown"], rot=(0.10, 0.0, 0.0))
    for i, px in enumerate((-w * 0.24, w * 0.24)):
        _box(f"{root.name}_PorchPost{i}", collection, root,
             (px, -d * 0.5 - porch_d + 0.15, (wall_h - 0.4) * 0.5),
             (0.16, 0.16, wall_h - 0.4), m["wood"])
    for i in range(2):
        _box(f"{root.name}_Step{i}", collection, root,
             (0.0, -d * 0.5 - porch_d - 0.25 - i * 0.4, 0.20 - i * 0.12),
             (1.6, 0.4, 0.24 - i * 0.08), m["concrete"])


def _house_metal_shed(collection, root, m, w, d, wall_h, ridge_h):
    _box(f"{root.name}_Walls", collection, root, (0.0, 0.0, wall_h * 0.5),
         (w, d, wall_h), m["metal_grey"])
    # Corrugated look: thin vertical ribs on front (-Y) and back faces.
    n = max(3, int(w // 1.2))
    for i in range(n):
        x = -w * 0.5 + (i + 0.5) * (w / n)
        for tag, sy in (("F", -1.0), ("B", 1.0)):
            _box(f"{root.name}_Rib{tag}{i}", collection, root,
                 (x, sy * (d * 0.5 + 0.03), wall_h * 0.5), (0.09, 0.06, wall_h), m["metal_roof"])
    _box(f"{root.name}_Roof", collection, root,
         (0.0, 0.0, wall_h + ridge_h * 0.5), (w + 0.5, d + 0.6, 0.1), m["metal_roof"],
         rot=(math.atan2(ridge_h, d), 0.0, 0.0))  # mono-pitch, high side +Y
    _box(f"{root.name}_Door", collection, root,
         (-w * 0.25, -d * 0.5 - 0.04, wall_h * 0.38), (1.1, 0.08, wall_h * 0.72),
         m["roof_dark"])


def _house_white_frame_cottage(collection, root, m, w, d, wall_h, ridge_h):
    _box(f"{root.name}_Walls", collection, root, (0.0, 0.0, wall_h * 0.5),
         (w, d, wall_h), m["white"])
    _gable_prism(f"{root.name}_Gable", collection, root, w, d, ridge_h, wall_h, m["white"])
    _gable_roof_slabs(root.name, collection, root, w, d, wall_h, ridge_h, m["roof_dark"])
    _box(f"{root.name}_Chimney", collection, root,
         (w * 0.28, 0.0, wall_h + ridge_h * 0.75), (0.6, 0.6, ridge_h + 0.9), m["brick_red"])
    _box(f"{root.name}_ChimneyCap", collection, root,
         (w * 0.28, 0.0, wall_h + ridge_h * 0.75 + (ridge_h + 0.9) * 0.5 + 0.06),
         (0.78, 0.78, 0.12), m["brownstone"])
    _box(f"{root.name}_Stoop", collection, root,
         (0.0, -d * 0.5 - 0.5, 0.12), (1.8, 1.0, 0.24), m["concrete"])


_HOUSE_BUILDERS = {
    "brick_ranch_porch": _house_brick_ranch_porch,
    "metal_shed": _house_metal_shed,
    "white_frame_cottage": _house_white_frame_cottage,
}


def make_house_variant(collection, kind: str = "brick_ranch_porch", seed: int = 0,
                       width: float = 12.0, depth: float = 9.0, wall_h: float = 3.2,
                       ridge_h: float = 2.0, location=(0.0, 0.0, 0.0)):
    """Box-based house variant; origin at ground centre, front = -Y.

    kind: 'brick_ranch_porch' | 'metal_shed' (mono-pitch) |
    'white_frame_cottage' (chimney). seed reserved for future jitter;
    current kinds are deterministic (matches Tier 2 archetypes).
    """
    _require_bpy()
    if kind not in _HOUSE_BUILDERS:
        raise ValueError(f"unknown house kind {kind!r}; expected {sorted(_HOUSE_BUILDERS)}")
    random.Random(seed)  # seeded entry point kept for parity with tree variants
    m = _mats()
    root = _root(collection, f"house_{kind}_{seed}", location)
    _HOUSE_BUILDERS[kind](collection, root, m, width, depth, wall_h, ridge_h)
    return root

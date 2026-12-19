"""audit_model.py - automatic numeric audit for Rogersville 3D models.

Runs inside Blender (no images, no internet, no other scripts needed):

    blender --background --python models/_lib/audit_model.py -- path/to/model.blend

Optional flags (override scene custom properties in the .blend):
    --glb path.glb      exported GLB to check for R10/R11
                        (default: same folder + same name as the .blend, .glb)
    --class CLASS       model class (hero_rider, rider, board, bike, car,
                        item, prop, building, landmark + aliases)
    --size X,Y,Z        expected sheet size in metres (0 skips an axis)
    --expected a,b,c    expected part names, comma separated

Scene custom properties read when flags are absent:
    scene["audit_class"]            text
    scene["audit_size_m"]           3 numbers (X width, Y length, Z height)
    scene["audit_expected_parts"]   list or comma-separated text

Output: one PASS/FAIL line per rule with numbers, then a summary.
Exit code: 0 all pass, 1 any fail, 2 blocked (file missing / bad arguments /
not run inside Blender).

Rules (see models/AUDIT.md for the full rule text):
    R01_symmetry_sides           _L on -X, _R on +X, mirrored twins, no pair
                                 on the same side
    R02_no_duplicate_parts       no duplicate part on one side / arm / leg
    R03_expected_parts           every expected part present
    R04_no_floating_parts        every part touches or overlaps the body
    R05_no_zero_area_faces       no zero-area faces (body + ink)
    R06_triangle_cap             triangles <= class hard cap (body + ink)
    R07_size_within_10pct        size within 10% of the sheet size
    R08_ground_contact_zero      lowest body vertex at Z = 0
    R09_materials_max_2          materials used <= 2, no materialless faces
                                 (car class with scene['audit_vehicle_hook_waiver']:
                                  <= 4 for ink, mat_<name>, glass, taillight)
    R10_glb_file_size            exported GLB <= class file cap
    R11_plain_glb_no_draco       valid GLB, no Draco/meshopt, no external file
"""

import argparse
import json
import math
import os
import struct
import sys

# ----------------------------------------------------------------- numbers --

TOL_MIRROR = 0.010        # m, mirrored bbox error allowed
TOL_DUPLICATE = 0.010     # m, identical-copy bbox error allowed
TOL_FLOAT = 0.020         # m, AABB gap that still counts as touching
TOL_GROUND = 0.010        # m, allowed distance of lowest vertex from Z=0
SIZE_TOL = 0.10           # 10% of the sheet size, each checked axis
ZERO_AREA = 1e-8          # m^2, face area at or below this is zero area
MAX_MATERIALS = 2

KB = 1024
MB = 1024 * 1024

# class key -> (label, target triangles, hard cap triangles, GLB byte cap)
CLASS_TABLE = {
    "hero_rider": ("Hero rider (Rider A)", 12000, 16000, int(1.5 * MB)),
    "rider": ("Other riders, Hollow, Raider", 9000, 12000, int(1.5 * MB)),
    "board": ("Skateboard, longboard", 2000, 3000, int(1.5 * MB)),
    "bike": ("Bicycle, e-bike, ATV", 6000, 8000, int(1.5 * MB)),
    "car": ("Cars, taxi, cruiser, SUVs, pickups", 9000, 12000, int(1.5 * MB)),
    "item": ("Small items, loot, base pieces", 2000, 3000, 400 * KB),
    "prop": ("Entrance props", 6000, 8000, 1 * MB),
    "building": ("Ordinary buildings", 10000, 15000, int(2.5 * MB)),
    "landmark": ("Large / landmark buildings", 20000, 30000, int(2.5 * MB)),
}

CLASS_ALIASES = {
    "hero": "hero_rider", "rider_a": "hero_rider", "rider-a": "hero_rider",
    "riders": "rider", "character": "rider", "characters": "rider",
    "rider_b": "rider", "rider_c": "rider", "rider_d": "rider",
    "rider_e": "rider", "hollow": "rider", "hollow-swarm": "rider",
    "raider": "rider", "raider-night": "rider",
    "skateboard": "board", "longboard": "board",
    "bicycle": "bike", "ebike": "bike", "e-bike": "bike", "atv": "bike",
    "vehicle": "car", "vehicles": "car", "sedan": "car", "taxi": "car",
    "police-cruiser": "car", "cruiser": "car", "suv": "car",
    "trail-suv": "car", "pickup": "car", "farm-pickup": "car",
    "loot": "item", "base": "item", "small_item": "item",
    "entrance": "prop", "entrance_prop": "prop",
    "buildings": "building", "high-school": "landmark", "school": "landmark",
    "town-hall": "landmark", "landmarks": "landmark",
}

FORBIDDEN_EXTENSIONS = {
    "KHR_draco_mesh_compression",
    "EXT_meshopt_compression",
}


# ------------------------------------------------------------------ helpers --

def short_list(items, limit=6):
    items = [str(i) for i in items]
    if len(items) <= limit:
        return ", ".join(items)
    return ", ".join(items[:limit]) + " (+%d more)" % (len(items) - limit)


def resolve_class(raw):
    """Return (key, label, target, cap_tris, cap_bytes) or None."""
    if raw is None:
        return None
    key = str(raw).strip().lower().replace(" ", "_")
    key = CLASS_ALIASES.get(key, key)
    if key not in CLASS_TABLE:
        return None
    label, target, cap, cap_bytes = CLASS_TABLE[key]
    return key, label, target, cap, cap_bytes


def prop_str(value):
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def prop_list(value):
    if value is None:
        return None
    if isinstance(value, str):
        parts = [s.strip() for s in value.replace(";", ",").split(",")]
        return [p for p in parts if p] or None
    try:
        parts = [str(v).strip() for v in value]
    except TypeError:
        parts = [str(value).strip()]
    parts = [p for p in parts if p]
    return parts or None


def prop_vec3(value):
    if value is None:
        return None
    if isinstance(value, str):
        text = value.replace("x", ",").replace("X", ",").replace(" ", ",")
        parts = [s.strip() for s in text.split(",") if s.strip()]
    else:
        try:
            parts = list(value)
        except TypeError:
            return None
    if len(parts) != 3:
        return None
    out = []
    for p in parts:
        try:
            out.append(float(p))
        except (TypeError, ValueError):
            return None
    return out


def norm_name(name):
    """Strip Blender numeric copy suffix (.001, .002, ...) from the end."""
    base = str(name).strip()
    while True:
        dot = base.rfind(".")
        if dot > 0 and base[dot + 1:].isdigit() and len(base[dot + 1:]) == 3:
            base = base[:dot]
        else:
            break
    return base


def split_side(normalised_name):
    """Return (core, 'L' | 'R' | None) for a normalised part name."""
    if normalised_name.endswith("_L"):
        return normalised_name[:-2], "L"
    if normalised_name.endswith("_R"):
        return normalised_name[:-2], "R"
    return normalised_name, None


def is_mesh(obj):
    return obj is not None and obj.type == "MESH" and obj.data is not None


def is_ink(obj):
    if obj.get("audit_role") == "ink":
        return True
    return str(obj.name).lower().endswith("_ink")


# ---------------------------------------------------------- geometry helpers --

def world_bbox(obj):
    """World-space AABB (minx, miny, minz, maxx, maxy, maxz) or None."""
    mw = obj.matrix_world
    verts = obj.data.vertices
    if len(verts) == 0:
        return None
    first = mw @ verts[0].co
    x0 = x1 = first.x
    y0 = y1 = first.y
    z0 = z1 = first.z
    for i in range(1, len(verts)):
        p = mw @ verts[i].co
        if p.x < x0:
            x0 = p.x
        elif p.x > x1:
            x1 = p.x
        if p.y < y0:
            y0 = p.y
        elif p.y > y1:
            y1 = p.y
        if p.z < z0:
            z0 = p.z
        elif p.z > z1:
            z1 = p.z
    return (x0, y0, z0, x1, y1, z1)


def bbox_gap(a, b):
    """Distance between two AABBs (0 when they touch or overlap)."""
    total = 0.0
    for k in (0, 1, 2):
        if a[k] > b[k + 3]:
            g = a[k] - b[k + 3]
        elif b[k] > a[k + 3]:
            g = b[k] - a[k + 3]
        else:
            g = 0.0
        total += g * g
    return math.sqrt(total)


def tri_count(obj):
    me = obj.data
    try:
        me.calc_loop_triangles()
        return len(me.loop_triangles)
    except Exception:
        return sum(max(0, len(p.vertices) - 2) for p in me.polygons)


def tri_area(a, b, c):
    ab = b - a
    ac = c - a
    return 0.5 * ab.cross(ac).length


def zero_area_faces(obj):
    """Return (degenerate_faces, total_faces) using world-space face area."""
    me = obj.data
    mw = obj.matrix_world
    verts = me.vertices
    cache = {}
    bad = 0
    total = 0
    for poly in me.polygons:
        total += 1
        idx = poly.vertices
        if len(idx) < 3:
            bad += 1
            continue
        coords = []
        for vi in idx:
            co = cache.get(vi)
            if co is None:
                co = mw @ verts[vi].co
                cache[vi] = co
            coords.append(co)
        area = 0.0
        v0 = coords[0]
        for k in range(1, len(coords) - 1):
            area += tri_area(v0, coords[k], coords[k + 1])
        if area <= ZERO_AREA:
            bad += 1
    return bad, total


def read_glb(glb_path):
    """Parse a GLB file. Return (json_dict, file_bytes, error_text)."""
    try:
        size = os.path.getsize(glb_path)
        with open(glb_path, "rb") as fh:
            head = fh.read(20)
            if len(head) < 20:
                return None, size, "file too short for a GLB header"
            magic, version, length = struct.unpack_from("<4sII", head, 0)
            if magic != b"glTF":
                return None, size, "bad magic (not a GLB file)"
            if version != 2:
                return None, size, "glTF version %d (need 2)" % version
            chunk_len, chunk_type = struct.unpack_from("<II", head, 12)
            if chunk_type != 0x4E4F534A:
                return None, size, "first chunk is not JSON"
            if chunk_len > 64 * MB:
                return None, size, "JSON chunk too large (%d bytes)" % chunk_len
            fh.seek(20)
            raw = fh.read(chunk_len)
            if len(raw) < chunk_len:
                return None, size, "truncated JSON chunk"
            try:
                doc = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                return None, size, "JSON parse error: %s" % exc
            if not isinstance(doc, dict):
                return None, size, "JSON chunk is not an object"
            return doc, size, None
    except OSError as exc:
        return None, 0, "cannot read file: %s" % exc


# ------------------------------------------------------------------- rules ---

def rule_symmetry(body, stats):
    by_norm = {}
    duplicate_norm = []
    for o in body:
        nm = stats[o.name]["norm"]
        if nm in by_norm:
            duplicate_norm.append(nm)
        else:
            by_norm[nm] = o

    parts_l = [o for o in body if split_side(stats[o.name]["norm"])[1] == "L"]
    parts_r = [o for o in body if split_side(stats[o.name]["norm"])[1] == "R"]
    issues = []
    pairs_ok = 0
    max_err = 0.0

    checked_bases = set()
    for o in parts_l + parts_r:
        nm = stats[o.name]["norm"]
        core, side = split_side(nm)
        if core in checked_bases:
            continue
        checked_bases.add(core)
        lname, rname = core + "_L", core + "_R"
        lo = by_norm.get(lname)
        ro = by_norm.get(rname)
        if lo is None and ro is None:
            continue
        if lo is None or ro is None:
            issues.append("%s: missing %s" % (core, rname if lo else lname))
            continue
        lb = stats[lo.name]["bb"]
        rb = stats[ro.name]["bb"]
        if lb is None or rb is None:
            issues.append("%s: empty mesh" % core)
            continue
        lcx = 0.5 * (lb[0] + lb[3])
        rcx = 0.5 * (rb[0] + rb[3])
        pair_bad = False
        if lcx > 0.0:
            issues.append("%s: _L centroid x=%+.3f is on +X" % (lname, lcx))
            pair_bad = True
        if rcx < 0.0:
            issues.append("%s: _R centroid x=%+.3f is on -X" % (rname, rcx))
            pair_bad = True
        mirror = (-lb[3], lb[1], lb[2], -lb[0], lb[4], lb[5])
        err = max(abs(mirror[k] - rb[k]) for k in range(6))
        max_err = max(max_err, err)
        if err > TOL_MIRROR:
            issues.append("%s/%s: mirror bbox off by %.3f m" % (lname, rname, err))
            pair_bad = True
        tl = stats[lo.name]["tris"]
        tr = stats[ro.name]["tris"]
        if tl != tr:
            issues.append("%s/%s: triangles %d vs %d" % (lname, rname, tl, tr))
            pair_bad = True
        if not pair_bad:
            pairs_ok += 1

    if duplicate_norm:
        issues.append("duplicate name(s): %s" % short_list(sorted(set(duplicate_norm))))
    for nm in [n for n in by_norm if split_side(n)[1] is None]:
        pos = [o for o in body if stats[o.name]["norm"] == nm]
        if len(pos) > 1:
            issues.append("%s: %d copies without side suffix" % (nm, len(pos)))

    ok = not issues
    detail = ("L parts=%d R parts=%d pairs_ok=%d max_mirror_err=%.4f m "
              "tol=%.3f m wrong_side_or_missing=%d"
              % (len(parts_l), len(parts_r), pairs_ok, max_err, TOL_MIRROR,
                 sum(1 for i in issues if "centroid" in i or "missing" in i)))
    if issues:
        detail += " issues: " + short_list(issues, 5)
    return ok, detail


def rule_duplicates(body, stats):
    issues = []
    seen = {}
    for o in body:
        nm = stats[o.name]["norm"]
        if nm in seen:
            issues.append("same name: %s + %s" % (seen[nm], o.name))
        else:
            seen[nm] = o.name

    items = [(o, stats[o.name]) for o in body if stats[o.name]["bb"] is not None]
    for i in range(len(items)):
        oa, a = items[i]
        side_a = split_side(a["norm"])[1]
        for j in range(i + 1, len(items)):
            ob, b = items[j]
            if split_side(b["norm"])[1] != side_a:
                continue
            if a["tris"] != b["tris"] or a["tris"] < 1:
                continue
            diff = max(abs(a["bb"][k] - b["bb"][k]) for k in range(6))
            if diff <= TOL_DUPLICATE:
                issues.append("copy: %s = %s (%d tris, bbox diff %.4f m)"
                              % (oa.name, ob.name, a["tris"], diff))

    ok = not issues
    detail = "parts=%d duplicates=%d tol=%.3f m" % (len(body), len(issues), TOL_DUPLICATE)
    if issues:
        detail += " issues: " + short_list(issues, 5)
    return ok, detail


def rule_expected(body, stats, expected):
    if not expected:
        return False, ("no expected parts list (set scene['audit_expected_parts'] "
                       "or pass --expected a,b,c)")
    norms = set()
    cores = set()
    for o in body:
        nm = stats[o.name]["norm"]
        norms.add(nm)
        cores.add(split_side(nm)[0])

    missing = []
    for raw in expected:
        en = norm_name(raw)
        ecore, eside = split_side(en)
        if eside:
            ok = en in norms
        else:
            ok = ecore in cores
        if not ok:
            missing.append(str(raw))

    ok = not missing
    detail = "expected=%d present=%d missing=%d" % (
        len(expected), len(expected) - len(missing), len(missing))
    if missing:
        detail += " missing_parts: " + short_list(missing)
    return ok, detail


def rule_floating(body, stats):
    parts = [o for o in body if stats[o.name]["bb"] is not None]
    n = len(parts)
    if n == 0:
        return False, "no body mesh parts found"
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    for i in range(n):
        bi = stats[parts[i].name]["bb"]
        for j in range(i + 1, n):
            bj = stats[parts[j].name]["bb"]
            if bbox_gap(bi, bj) <= TOL_FLOAT:
                union(i, j)

    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    main_group = max(
        groups.values(),
        key=lambda idx: sum(stats[parts[k].name]["tris"] for k in idx))
    main_set = set(main_group)
    floating = [parts[i].name for i in range(n) if i not in main_set]

    ok = not floating
    detail = ("parts=%d connected_to_body=%d floating=%d gap_tol=%.3f m"
              % (n, len(main_set), len(floating), TOL_FLOAT))
    if floating:
        detail += " floating_parts: " + short_list(sorted(floating))
    return ok, detail


def rule_zero_area(meshes, stats):
    total_bad = 0
    total_faces = 0
    bad_parts = []
    for o in meshes:
        bad, total = zero_area_faces(o)
        total_faces += total
        total_bad += bad
        if bad:
            bad_parts.append("%s: %d" % (o.name, bad))
    ok = total_bad == 0
    detail = ("zero_area_faces=%d faces_total=%d threshold=%.0e m2"
              % (total_bad, total_faces, ZERO_AREA))
    if bad_parts:
        detail += " objects: " + short_list(bad_parts)
    return ok, detail


def rule_triangles(meshes, stats, klass):
    total = sum(stats[o.name]["tris"] for o in meshes)
    body_tris = sum(stats[o.name]["tris"] for o in meshes if not stats[o.name]["ink"])
    ink_tris = total - body_tris
    if klass is None:
        return False, ("tris=%d (body %d + ink %d); no valid class "
                       "(set scene['audit_class'] or --class)" % (total, body_tris, ink_tris))
    key, label, target, cap, _cap_bytes = klass
    over = max(0, total - cap)
    ok = total <= cap
    detail = ("tris=%d cap=%d over=%d target=%d body=%d ink=%d class=%s (%s)"
              % (total, cap, over, target, body_tris, ink_tris, key, label))
    return ok, detail


def rule_size(body, stats, expected_size):
    if not expected_size:
        return False, "no expected size (set scene['audit_size_m'] or --size X,Y,Z)"
    xs, ys, zs = [], [], []
    for o in body:
        bb = stats[o.name]["bb"]
        if bb is None:
            continue
        xs.extend((bb[0], bb[3]))
        ys.extend((bb[1], bb[4]))
        zs.extend((bb[2], bb[5]))
    if not xs:
        return False, "no body mesh vertices to measure"
    measured = [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]
    names = ("X_width", "Y_length", "Z_height")
    bad = []
    parts = []
    max_dev = 0.0
    for k in range(3):
        exp = expected_size[k]
        if exp is None or exp <= 0.0:
            parts.append("%s skip" % names[k])
            continue
        dev = abs(measured[k] - exp) / exp
        max_dev = max(max_dev, dev)
        parts.append("%s %.3f/%.3f (%+.1f%%)"
                     % (names[k], measured[k], exp, 100.0 * (measured[k] - exp) / exp))
        if dev > SIZE_TOL:
            bad.append("%s off %.1f%%" % (names[k], 100.0 * dev))
    if all((e is None or e <= 0.0) for e in expected_size):
        return False, "expected size has no checked axis (all 0)"
    ok = not bad
    detail = " ".join(parts) + " max_dev=%.1f%% tol=%.0f%%" % (100.0 * max_dev, 100.0 * SIZE_TOL)
    if bad:
        detail += " FAIL: " + short_list(bad)
    return ok, detail


def rule_ground(body, stats):
    zmin = None
    for o in body:
        bb = stats[o.name]["bb"]
        if bb is None:
            continue
        zmin = bb[2] if zmin is None else min(zmin, bb[2])
    if zmin is None:
        return False, "no body mesh vertices to measure"
    ok = abs(zmin) <= TOL_GROUND
    detail = ("min_z=%+.4f m tol=+/-%.3f m body_only=yes"
              % (zmin, TOL_GROUND))
    return ok, detail


def rule_materials(meshes, scene=None, klass=None):
    names = []
    missing = 0
    for o in meshes:
        me = o.data
        mats = me.materials
        for poly in me.polygons:
            mi = poly.material_index
            mat = None
            try:
                if mi < len(mats):
                    mat = mats[mi]
            except Exception:
                mat = None
            if mat is None:
                missing += 1
                continue
            key = mat.name
            if key not in names:
                names.append(key)
    count = len(names)
    limit = MAX_MATERIALS
    hook = False
    waiver = None
    if klass is not None and klass[0] == "car" and scene is not None:
        waiver = prop_str(scene.get("audit_vehicle_hook_waiver"))
        if waiver:
            base = [n for n in names if n == "ink" or (
                n.startswith("mat_") and "glass" not in n.lower() and "taillight" not in n.lower())]
            glass = [n for n in names if "glass" in n.lower()]
            tail = [n for n in names if "taillight" in n.lower()]
            if len(base) == 2 and len(glass) == 1 and len(tail) == 1 and count == 4:
                hook = True
                limit = 4
    ok = count <= limit and missing == 0
    detail = ("materials=%d max=%d names=[%s] faces_without_material=%d"
              % (count, limit, ", ".join(names), missing))
    if hook:
        detail += " hook_waiver=vehicle"
    elif waiver:
        detail += " hook_waiver=invalid"
    return ok, detail


def glb_path_for(args, blend_path):
    if args.glb:
        return os.path.abspath(args.glb)
    stem = os.path.splitext(os.path.abspath(blend_path))[0]
    return stem + ".glb"


def rule_glb_size(glb_path, klass, glb_info):
    doc, size, err = glb_info
    if err is not None and doc is None and size == 0:
        return False, "GLB not found: %s" % glb_path
    if size <= 0:
        return False, "GLB empty or missing: %s" % glb_path
    if klass is None:
        return False, ("glb_bytes=%d; no valid class for file cap "
                       "(set scene['audit_class'] or --class)" % size)
    key, label, _target, _cap, cap_bytes = klass
    ok = size <= cap_bytes
    detail = ("glb_bytes=%d cap=%d (%.2f MB) over=%d file=%s class=%s"
              % (size, cap_bytes, cap_bytes / float(MB), max(0, size - cap_bytes),
                 os.path.basename(glb_path), key))
    return ok, detail


def glass_expectation(meshes, stats):
    """Return total tris of blend meshes using a glass material (parts -> merged GLB glass node)."""
    return sum(stats[o.name]["tris"] for o in meshes
               if any(m is not None and "glass" in str(m.name).lower() for m in o.data.materials))


def glb_glass_nodes(doc):
    """Return {node name: (material names, tris)} for GLB mesh nodes using a glass material."""
    mats = doc.get("materials") or []
    meshes = doc.get("meshes") or []
    accs = doc.get("accessors") or []
    out = {}
    for node in doc.get("nodes") or []:
        if "mesh" not in node:
            continue
        mnames = []
        tris = 0
        for pr in meshes[node["mesh"]].get("primitives") or []:
            if "indices" in pr:
                tris += int(accs[pr["indices"]]["count"]) // 3
            if "material" in pr:
                mnames.append(mats[pr["material"]].get("name", ""))
        if any("glass" in m.lower() for m in mnames):
            out[node.get("name")] = (mnames, tris)
    return out


def rule_plain_glb(glb_path, glb_info, glass_expect=None):
    doc, size, err = glb_info
    if err is not None and doc is None:
        return False, "GLB not readable (%s): %s" % (err, glb_path)
    used = list(doc.get("extensionsUsed") or [])
    required = list(doc.get("extensionsRequired") or [])
    bad_ext = sorted(set(used + required) & FORBIDDEN_EXTENSIONS)
    external = []
    for key in ("buffers", "images"):
        for item in doc.get(key) or []:
            uri = item.get("uri") if isinstance(item, dict) else None
            if isinstance(uri, str) and uri and not uri.startswith("data:"):
                external.append("%s:%s" % (key, uri))
    glass_ok = True
    glass_notes = []
    if glass_expect is not None:
        gnodes = glb_glass_nodes(doc)
        gtotal = sum(v[1] for v in gnodes.values())
        if gtotal != glass_expect:
            glass_ok = False
            glass_notes.append("blend glass tris %d != GLB glass tris %d" % (glass_expect, gtotal))
        for name, (mnames, gtris) in sorted(gnodes.items()):
            if not any("glass" in m.lower() for m in mnames):
                glass_ok = False
                glass_notes.append("%s material lacks glass" % name)
            glass_notes.append("%s=%d tris mat=%s" % (name, gtris, ",".join(mnames)))
        if glass_expect and not gnodes:
            glass_ok = False
            glass_notes.append("blend has %d glass tris but GLB has no glass node" % glass_expect)
    ok = not bad_ext and not external and glass_ok
    detail = ("gltf=%s used=[%s] required=[%s] forbidden=[%s] external_uris=%d"
              % (doc.get("asset", {}).get("version", "?"),
                 ", ".join(used), ", ".join(required), ", ".join(bad_ext),
                 len(external)))
    if external:
        detail += " external: " + short_list(external)
    if glass_expect is not None:
        detail += " glass_tris=%d glb=[%s] glass_match=%s" % (
            glass_expect, "; ".join(glass_notes), "yes" if glass_ok else "NO")
    return ok, detail


# -------------------------------------------------------------------- main ---

def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="audit_model.py",
        description="Numeric model audit. Run inside Blender: "
                    "blender --background --python audit_model.py -- model.blend")
    parser.add_argument("blend", help="path to the .blend file to audit")
    parser.add_argument("--glb", default=None, help="exported .glb path")
    parser.add_argument("--class", dest="cls", default=None, help="model class")
    parser.add_argument("--size", default=None, help="X,Y,Z metres, 0 skips axis")
    parser.add_argument("--expected", default=None, help="part names, comma separated")
    return parser.parse_args(argv)


def print_report(header, results):
    print("=" * 78)
    print(header)
    print("=" * 78)
    width = max(len(r[0]) for r in results)
    for rid, ok, detail in results:
        print("%s  %-*s  %s" % ("PASS" if ok else "FAIL", width, rid, detail))
    print("-" * 78)
    failed = [r for r in results if not r[1]]
    if failed:
        print("SUMMARY: FAIL - %d of %d rules failed: %s"
              % (len(failed), len(results), ", ".join(r[0] for r in failed)))
        for rid, _ok, detail in failed:
            print("  FAILED %s: %s" % (rid, detail))
    else:
        print("SUMMARY: PASS - %d of %d rules passed"
              % (len(results), len(results)))
    print("=" * 78)
    return 0 if not failed else 1


def main(argv):
    try:
        args = parse_args(argv)
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 2
        return 2 if code != 0 else 0

    blend_path = os.path.abspath(args.blend)
    if not os.path.isfile(blend_path):
        print("AUDIT BLOCKED: blend file not found: %s" % blend_path)
        return 2

    try:
        import bpy
    except ImportError:
        print("AUDIT BLOCKED: this script must run inside Blender "
              "(blender --background --python models/_lib/audit_model.py -- model.blend)")
        return 2

    try:
        bpy.ops.wm.open_mainfile(filepath=blend_path)
    except Exception as exc:
        print("AUDIT BLOCKED: cannot open %s: %s" % (blend_path, exc))
        return 2

    scene = bpy.context.scene

    # Metadata: flags override scene custom properties.
    raw_class = args.cls if args.cls is not None else prop_str(scene.get("audit_class"))
    klass = resolve_class(raw_class)
    klass_error = ""
    if klass is None:
        klass_error = "unknown class %r" % (raw_class,) if raw_class else "class not set"

    raw_size = args.size if args.size is not None else scene.get("audit_size_m")
    expected_size = prop_vec3(raw_size)
    raw_expected = args.expected if args.expected is not None else scene.get("audit_expected_parts")
    expected_parts = prop_list(raw_expected)

    meshes = [o for o in scene.objects if is_mesh(o)]
    inks = [o for o in meshes if is_ink(o)]
    body = [o for o in meshes if not is_ink(o)]

    stats = {}
    for o in meshes:
        stats[o.name] = {
            "obj": o,
            "bb": world_bbox(o),
            "tris": tri_count(o),
            "ink": is_ink(o),
            "norm": norm_name(o.name),
        }

    glb_path = glb_path_for(args, blend_path)
    if os.path.isfile(glb_path):
        glb_info = read_glb(glb_path)
    else:
        glb_info = (None, 0, "GLB not found")

    header = ("MODEL AUDIT  file=%s  meshes=%d (body=%d ink=%d)  class=%s  glb=%s"
              % (os.path.basename(blend_path), len(meshes), len(body), len(inks),
                 (klass[0] if klass else "MISSING (%s)" % klass_error),
                 glb_path if os.path.isfile(glb_path) else "MISSING (%s)" % glb_path))

    results = []

    def run(rid, fn):
        try:
            ok, detail = fn()
        except Exception as exc:
            ok, detail = False, "check error: %s: %s" % (type(exc).__name__, exc)
        results.append((rid, bool(ok), str(detail)))

    run("R01_symmetry_sides",
        lambda: rule_symmetry(body, stats))
    run("R02_no_duplicate_parts",
        lambda: rule_duplicates(body, stats))
    run("R03_expected_parts",
        lambda: rule_expected(body, stats, expected_parts))
    run("R04_no_floating_parts",
        lambda: rule_floating(body, stats))
    run("R05_no_zero_area_faces",
        lambda: rule_zero_area(meshes, stats))
    run("R06_triangle_cap",
        lambda: rule_triangles(meshes, stats, klass))
    run("R07_size_within_10pct",
        lambda: rule_size(body, stats, expected_size))
    run("R08_ground_contact_zero",
        lambda: rule_ground(body, stats))
    run("R09_materials_max_2",
        lambda: rule_materials(meshes, scene, klass))
    run("R10_glb_file_size",
        lambda: rule_glb_size(glb_path, klass, glb_info))
    run("R11_plain_glb_no_draco",
        lambda: rule_plain_glb(glb_path, glb_info, glass_expectation(meshes, stats)))

    return print_report(header, results)


if __name__ == "__main__":
    script_args = sys.argv
    if "--" in script_args:
        script_args = script_args[script_args.index("--") + 1:]
    else:
        script_args = script_args[1:]
    sys.exit(main(script_args))

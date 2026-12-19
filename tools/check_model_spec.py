#!/usr/bin/env python3
"""Contract checker for models/specs/*.md.

Parses every model spec (one markdown file per model, `QUEUE.md` skipped) and
fails when the spec is not build-ready:

- missing required sections or header fields
- ink thickness below the class minimum in models/STYLE_BLENDER.md
- a hulled part smaller than 2 x ink + 0.004 m painted core
- a detail part that is too big or not thin
- floating parts (gap > 0.020 m) or a part that no other part touches
- a part fully hidden inside another part's bounding box
- header Size/Bounds, part-table bounds, collision box and Done-when Bounds disagree
- paint/ink/total triangle budgets outside the class gate
- draw / material count over the gate without an explicit Waiver line
- missing explicit Hull manifest, missing Done-when checks

Stdlib only. Usage: python3 tools/check_model_spec.py [spec.md ...]
"""

from __future__ import annotations

import json
import math
import re
import struct
import sys
from pathlib import Path

# Class table (matches models/STYLE_BLENDER.md ink table and
# models/_lib/audit_model.py caps).
#   ink        ink thickness (m) from STYLE_BLENDER.md
#   paint_min  paint-triangle floor (real hand-painted level, see critic T3)
#   paint_cap  paint-triangle ceiling
#   total_cap  paint + ink ceiling (audit_model.py)
#   glb_kb     GLB size ceiling (KB)
#   draws      maximum mesh draws (paint meshes + one ink mesh)
#   mats       maximum materials
#   z_centred  bbox must be centred on Z (false for characters, whose pack
#              or hunched pose sits behind the feet origin)
CLASSES = {
    "item": {
        "ink": 0.004, "paint_min": 300, "paint_cap": 1500, "total_cap": 3000,
        "glb_kb": 400, "draws": 2, "mats": 2, "z_centred": True,
    },
    "base": {
        "ink": 0.008, "paint_min": 600, "paint_cap": 1500, "total_cap": 3000,
        "glb_kb": 400, "draws": 2, "mats": 2, "z_centred": True,
    },
    "prop": {
        "ink": 0.008, "paint_min": 900, "paint_cap": 4000, "total_cap": 8000,
        "glb_kb": 1024, "draws": 2, "mats": 2, "z_centred": True,
    },
    "bike": {
        "ink": 0.014, "paint_min": 2500, "paint_cap": 4000, "total_cap": 8000,
        "glb_kb": 1024, "draws": 6, "mats": 2, "z_centred": True,
    },
    "vehicle": {
        "ink": 0.014, "paint_min": 3000, "paint_cap": 6000, "total_cap": 12000,
        "glb_kb": 1536, "draws": 8, "mats": 4, "z_centred": True,
    },
    "rider": {
        "ink": 0.012, "paint_min": 3000, "paint_cap": 6000, "total_cap": 12000,
        "glb_kb": 1400, "draws": 5, "mats": 2, "z_centred": False,
    },
    "hero": {
        "ink": 0.012, "paint_min": 3500, "paint_cap": 8000, "total_cap": 16000,
        "glb_kb": 1400, "draws": 5, "mats": 2, "z_centred": False,
    },
    "building": {
        "ink": 0.030, "paint_min": 2500, "paint_cap": 6000, "total_cap": 20000,
        "glb_kb": 1536, "draws": 3, "mats": 2, "z_centred": True,
    },
}

# Spec Class word matches audit_model.py (`car`); vehicle is the same cap row.
CLASS_ALIASES = {"car": "vehicle"}

ATLAS_PX = 1024
MIN_CORE = 0.004          # painted core between the two ink walls (m)
MAX_GAP = 0.020           # largest allowed gap between connected parts (m)
TOL = 0.002               # numeric tolerance for bounds / sizes (m)
MIN_Y_TOL = 0.002
GLASS_PANE_TOL = 0.03     # glass row AABB vs GLB pane AABB tolerance (m)
GLASS_WELD = 1e-4         # weld step for GLB glass vertices (m)

NUM = r"-?\d+(?:\.\d+)?"
RANGE_RE = re.compile(
    rf"x\s*({NUM})\.\.({NUM})\s*,\s*y\s*({NUM})\.\.({NUM})\s*,\s*z\s*({NUM})\.\.({NUM})\s*m"
)
SIZE_RE = re.compile(rf"^\s*({NUM})\s*×\s*({NUM})\s*×\s*({NUM})\s*$")
POS_RE = re.compile(rf"^\s*({NUM})\s*,\s*({NUM})\s*,\s*({NUM})\s*$")

REQUIRED_SECTIONS = [
    ("Size, ", "Size, grid, origin"),
    ("Parts (", "Parts ("),
    ("Ink (", "Ink ("),
    ("Collision and use", "Collision and use"),
    ("Sheet traps", "Sheet traps"),
    ("Done when", "Done when"),
]


def _num(s: str) -> float:
    return float(s)


def _split_sections(text: str) -> tuple[str, dict[str, str]]:
    """Return (header, {section title: body}) for H2 sections."""
    lines = text.splitlines()
    header_lines: list[str] = []
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is None:
            header_lines.append(line)
        else:
            sections[current].append(line)
    return "\n".join(header_lines), {k: "\n".join(v) for k, v in sections.items()}


def _find_section(sections: dict[str, str], prefix: str) -> tuple[str | None, str]:
    for title, body in sections.items():
        if title.startswith(prefix):
            return title, body
    return None, ""


def _glb_mesh_nodes(glb_path: Path) -> dict[str, dict]:
    """Return {node name: {tris, materials}} for every mesh node in a GLB."""
    data = glb_path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("not a GLB file")
    clen = struct.unpack_from("<I", data, 12)[0]
    if 20 + clen > len(data):
        raise ValueError("truncated JSON chunk")
    doc = json.loads(data[20:20 + clen].decode("utf-8").rstrip("\x00 "))
    meshes = doc.get("meshes", [])
    mats = doc.get("materials", [])
    accs = doc.get("accessors", [])
    out: dict[str, dict] = {}
    for node in doc.get("nodes", []):
        if "mesh" not in node:
            continue
        name = node.get("name")
        tris = 0
        mat_names = []
        for pr in meshes[node["mesh"]].get("primitives", []):
            if "indices" in pr:
                tris += int(accs[pr["indices"]]["count"]) // 3
            if "material" in pr:
                mat_names.append(mats[pr["material"]].get("name", ""))
        out[name] = {"tris": tris, "materials": mat_names}
    return out


def _read_glb(doc_path: Path) -> tuple[dict, bytes]:
    data = doc_path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("not a GLB file")
    clen = struct.unpack_from("<I", data, 12)[0]
    if 20 + clen > len(data):
        raise ValueError("truncated JSON chunk")
    doc = json.loads(data[20:20 + clen].decode("utf-8").rstrip("\x00 "))
    boff = 20 + clen
    if boff + 8 > len(data):
        raise ValueError("missing BIN chunk")
    blen, btype = struct.unpack_from("<I4s", data, boff)
    if btype != b"BIN\x00":
        raise ValueError("missing BIN chunk")
    binc = data[boff + 8:boff + 8 + blen]
    return doc, binc


_GLB_FMT = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2),
            5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
_GLB_NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _glb_accessor(doc: dict, binc: bytes, idx: int) -> list[tuple]:
    acc = doc["accessors"][idx]
    bv = doc["bufferViews"][acc["bufferView"]]
    fmt, size = _GLB_FMT[acc["componentType"]]
    ncomp = _GLB_NCOMP[acc["type"]]
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", size * ncomp)
    unpack = struct.Struct("<" + fmt * ncomp).unpack_from
    out = []
    for i in range(acc["count"]):
        vals = unpack(binc, base + i * stride)
        if acc.get("normalized") and acc["componentType"] != 5126:
            if acc["componentType"] == 5121:
                vals = tuple(v / 255.0 for v in vals)
            elif acc["componentType"] == 5123:
                vals = tuple(v / 65535.0 for v in vals)
        out.append(vals)
    return out


def _mat_mul(a: list[float], b: list[float]) -> list[float]:
    out = [0.0] * 16
    for col in range(4):
        for row in range(4):
            out[4 * col + row] = sum(a[4 * k + row] * b[4 * col + k] for k in range(4))
    return out


def _node_local_matrix(node: dict) -> list[float]:
    if "matrix" in node:
        return [float(x) for x in node["matrix"]]
    tx, ty, tz = (float(x) for x in node.get("translation", (0.0, 0.0, 0.0)))
    sx, sy, sz = (float(x) for x in node.get("scale", (1.0, 1.0, 1.0)))
    x, y, z, w = (float(v) for v in node.get("rotation", (0.0, 0.0, 0.0, 1.0)))
    xx, yy, zz = x * x, y * y, z * z
    xy, xz, yz = x * y, x * z, y * z
    xw, yw, zw = x * w, y * w, z * w
    return [
        (1 - 2 * (yy + zz)) * sx, 2 * (xy + zw) * sx, 2 * (xz - yw) * sx, 0.0,
        2 * (xy - zw) * sy, (1 - 2 * (xx + zz)) * sy, 2 * (yz + xw) * sy, 0.0,
        2 * (xz + yw) * sz, 2 * (yz - xw) * sz, (1 - 2 * (xx + yy)) * sz, 0.0,
        tx, ty, tz, 1.0,
    ]


def _glb_world_matrices(doc: dict) -> dict[int, list[float]]:
    nodes = doc.get("nodes", [])
    parent: dict[int, int] = {}
    for i, node in enumerate(nodes):
        for child in node.get("children", []):
            parent[child] = i
    world: dict[int, list[float]] = {}

    def get(i: int) -> list[float]:
        if i not in world:
            local = _node_local_matrix(nodes[i])
            world[i] = _mat_mul(get(parent[i]), local) if i in parent else local
        return world[i]

    for i in range(len(nodes)):
        get(i)
    return world


def _apply_mat(m: list[float], p: tuple) -> tuple[float, float, float]:
    x, y, z = p
    return (
        m[0] * x + m[4] * y + m[8] * z + m[12],
        m[1] * x + m[5] * y + m[9] * z + m[13],
        m[2] * x + m[6] * y + m[10] * z + m[14],
    )


def _glb_glass_panes(glb_path: Path) -> dict[str, list[dict]]:
    """Weld each GLB glass node by position (1e-4 m) and split it into panes.

    Returns {node name: [{"tris": int, "bounds": (xmin, xmax, ymin, ymax, zmin, zmax)}]}.
    """
    doc, binc = _read_glb(glb_path)
    mats = doc.get("materials", [])
    meshes = doc.get("meshes", [])
    nodes = doc.get("nodes", [])
    world = _glb_world_matrices(doc)
    out: dict[str, list[dict]] = {}
    for ni, node in enumerate(nodes):
        if "mesh" not in node:
            continue
        name = node.get("name")
        prims = meshes[node["mesh"]].get("primitives", [])
        glass_prims = []
        for pr in prims:
            if "material" in pr and "glass" in mats[pr["material"]].get("name", "").lower():
                glass_prims.append(pr)
        if not glass_prims:
            continue
        verts: list[tuple[float, float, float]] = []
        tris: list[tuple[int, int, int]] = []
        for pr in glass_prims:
            pos = _glb_accessor(doc, binc, pr["attributes"]["POSITION"])
            off = len(verts)
            verts.extend(_apply_mat(world[ni], p) for p in pos)
            if "indices" in pr:
                idx = [int(v[0]) for v in _glb_accessor(doc, binc, pr["indices"])]
            else:
                idx = list(range(len(pos)))
            for k in range(0, len(idx) - 2, 3):
                tris.append((off + idx[k], off + idx[k + 1], off + idx[k + 2]))
        if not tris:
            out[name] = []
            continue
        weld: dict[tuple[int, int, int], int] = {}
        wid: list[int] = []
        for x, y, z in verts:
            key = (round(x / GLASS_WELD), round(y / GLASS_WELD), round(z / GLASS_WELD))
            if key not in weld:
                weld[key] = len(weld)
            wid.append(weld[key])
        par = list(range(len(weld)))

        def find(a: int) -> int:
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                par[rb] = ra

        for a, b, c in tris:
            union(wid[a], wid[b])
            union(wid[b], wid[c])
        groups: dict[int, list[tuple[int, int, int]]] = {}
        for tri in tris:
            groups.setdefault(find(wid[tri[0]]), []).append(tri)
        panes = []
        for group in groups.values():
            vs = {v for tri in group for v in tri}
            xs = [verts[v][0] for v in vs]
            ys = [verts[v][1] for v in vs]
            zs = [verts[v][2] for v in vs]
            panes.append({
                "tris": len(group),
                "bounds": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
            })
        panes.sort(key=lambda p: p["bounds"])
        out[name] = panes
    return out


def _fmt_pane_size(bounds) -> str:
    return "%.2f x %.2f x %.2f m" % (bounds[1] - bounds[0], bounds[3] - bounds[2], bounds[5] - bounds[4])


def _parse_bounds(body: str) -> tuple[float, float, float, float, float, float] | None:
    m = RANGE_RE.search(body)
    if not m:
        return None
    return tuple(_num(g) for g in m.groups())  # type: ignore[return-value]


def _fmt_bounds(b: tuple[float, float, float, float, float, float]) -> str:
    return f"x {b[0]:.2f}..{b[1]:.2f}, y {b[2]:.2f}..{b[3]:.2f}, z {b[4]:.2f}..{b[5]:.2f} m"


def _same_bounds(a, b, tol: float = TOL) -> bool:
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def _parse_parts(parts_body: str) -> tuple[list[dict], list[str]]:
    """Parse `### mesh` groups and their tables. Returns (rows, errors)."""
    rows: list[dict] = []
    errors: list[str] = []
    current_mesh: str | None = None
    header: list[str] | None = None
    mesh_names: list[str] = []
    for raw in parts_body.splitlines():
        line = raw.strip()
        if line.startswith("### "):
            current_mesh = line[4:].strip().strip("`").strip()
            mesh_names.append(current_mesh)
            header = None
            continue
        if not line.startswith("|"):
            if line == "":
                continue
            header = None
            continue
        if set(line.replace("|", "").replace("-", "").replace(":", "").strip()) == set():
            continue  # separator row
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and cells[0] == "Node / part":
            header = cells
            continue
        if header is None:
            errors.append(f"table row without a header: {line[:80]}")
            continue
        if len(cells) != len(header):
            errors.append(f"row has {len(cells)} cells, table has {len(header)}: {line[:80]}")
            continue
        rec = dict(zip(header, cells))
        name = rec.get("Node / part", "").strip().strip("`")
        if not name:
            errors.append(f"row without a part name: {line[:80]}")
            continue
        if current_mesh is None:
            errors.append(f"part {name} is in a table with no `### <mesh node>` heading")
            continue
        sm = SIZE_RE.match(rec.get("Size X×Y×Z (m)", ""))
        pm = POS_RE.match(rec.get("Pos x, y, z (m)", ""))
        if not sm:
            errors.append(f"{name}: bad size '{rec.get('Size X×Y×Z (m)', '')}' (want 'X × Y × Z')")
            continue
        if not pm:
            errors.append(f"{name}: bad position '{rec.get('Pos x, y, z (m)', '')}' (want 'x, y, z')")
            continue
        tris_raw = rec.get("Tris", "").replace(",", "").strip()
        if not tris_raw.isdigit():
            errors.append(f"{name}: bad tris '{rec.get('Tris', '')}'")
            continue
        hull = rec.get("Hull", "").strip().lower()
        if hull not in ("hull", "detail", "wheel", "glass"):
            errors.append(f"{name}: Hull must be 'hull', 'detail', 'wheel' or 'glass', got '{rec.get('Hull', '')}'")
            continue
        if hull == "wheel" and not current_mesh.startswith("wheel_"):
            errors.append(f"{name}: Hull 'wheel' is only allowed under a `### wheel_*` mesh heading")
            continue
        if hull == "glass" and "glass" not in current_mesh.lower():
            errors.append(f"{name}: Hull 'glass' is only allowed under a `### *Glass*` mesh heading")
            continue
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            errors.append(f"part name '{name}' must be a single token (letters, digits, _ . -)")
            continue
        sx, sy, sz = (_num(g) for g in sm.groups())
        px, py, pz = (_num(g) for g in pm.groups())
        if min(sx, sy, sz) <= 0:
            errors.append(f"{name}: size must be positive")
            continue
        rows.append({
            "name": name, "mesh": current_mesh, "size": (sx, sy, sz),
            "pos": (px, py, pz), "tris": int(tris_raw), "hull": hull,
            "color": rec.get("Colour", ""),
        })
    if not mesh_names:
        errors.append("Parts section has no `### <mesh node>` heading")
    return rows, errors, mesh_names


def _aabb(row: dict) -> tuple[float, float, float, float, float, float]:
    px, py, pz = row["pos"]
    sx, sy, sz = row["size"]
    return (px - sx / 2, px + sx / 2, py - sy / 2, py + sy / 2, pz - sz / 2, pz + sz / 2)


def _gap(a, b) -> float:
    """Euclidean gap between two AABBs (0 when they touch/overlap)."""
    d = []
    for amin, amax, bmin, bmax in ((a[0], a[1], b[0], b[1]), (a[2], a[3], b[2], b[3]),
                                   (a[4], a[5], b[4], b[5])):
        d.append(max(bmin - amax, amin - bmax, 0.0))
    return math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)


def check_spec_text(text: str, name: str = "spec", root: Path | None = None) -> list[str]:
    errors: list[str] = []
    root = Path(root) if root is not None else Path(__file__).resolve().parent.parent
    header, sections = _split_sections(text)

    # --- header fields -------------------------------------------------------
    def field(label: str) -> str | None:
        m = re.search(rf"^- \*\*{re.escape(label)}:\*\* (.+)$", header, re.M)
        return m.group(1).strip() if m else None

    cls_raw = field("Class")
    if cls_raw is None:
        errors.append("header: missing `- **Class:**`")
        return errors
    cls = cls_raw.split()[0].strip().lower()
    cls = CLASS_ALIASES.get(cls, cls)
    if cls not in CLASSES:
        errors.append(f"header: unknown class '{cls_raw}' (known: {', '.join(CLASSES)})")
        return errors
    spec = CLASSES[cls]

    ink_raw = field("Ink thickness")
    if ink_raw is None:
        errors.append("header: missing `- **Ink thickness:**`")
        ink = None
    else:
        m = re.fullmatch(rf"({NUM})\s*m", ink_raw)
        if not m:
            errors.append(f"header: bad Ink thickness '{ink_raw}'")
            ink = None
        else:
            ink = _num(m.group(1))
            if abs(ink - spec["ink"]) > 1e-6:
                errors.append(
                    f"header: ink thickness {ink:.3f} m is below/wrong for class {cls} "
                    f"(STYLE_BLENDER.md class table: {spec['ink']:.3f} m)"
                )

    size_raw = field("Size (W × D × H)")
    if size_raw is None:
        errors.append("header: missing `- **Size (W × D × H):**`")
        hdr_size = None
    else:
        m = re.search(rf"({NUM})\s*×\s*({NUM})\s*×\s*({NUM})\s*m", size_raw)
        if not m:
            errors.append(f"header: bad Size '{size_raw}'")
            hdr_size = None
        else:
            hdr_size = tuple(_num(g) for g in m.groups())

    bounds_raw = field("Bounds (x, y, z)")
    hdr_bounds = _parse_bounds(bounds_raw) if bounds_raw else None
    if bounds_raw is None:
        errors.append("header: missing `- **Bounds (x, y, z):**`")
    elif hdr_bounds is None:
        errors.append(f"header: bad Bounds '{bounds_raw}'")

    coll_raw = field("Collision box")
    coll_bounds = _parse_bounds(coll_raw) if coll_raw else None
    if coll_raw is None:
        errors.append("header: missing `- **Collision box:**`")
    elif coll_bounds is None:
        errors.append(f"header: bad Collision box '{coll_raw}'")

    waiver = field("Waiver")

    # forbidden override language from the old template
    if re.search(r"overrides?\s+`?STYLE_BLENDER\.md`?", text, re.I):
        errors.append("text still says the spec overrides STYLE_BLENDER.md (class table must be used)")

    # --- required sections ---------------------------------------------------
    for prefix, label in REQUIRED_SECTIONS:
        title, body = _find_section(sections, prefix)
        if title is None:
            errors.append(f"missing section `## {label}...`")
        elif not body.strip():
            errors.append(f"section `## {title}` is empty")

    # --- Size section agrees with header -------------------------------------
    _, size_body = _find_section(sections, "Size, ")
    m = re.search(rf"W × D × H:?\**\s*({NUM})\s*×\s*({NUM})\s*×\s*({NUM})\s*m", size_body)
    if not m:
        errors.append("Size section: missing `W × D × H: W × D × H m` line")
    elif hdr_size is not None:
        s = tuple(_num(g) for g in m.groups())
        if any(abs(a - b) > TOL for a, b in zip(s, hdr_size)):
            errors.append(f"Size section W × D × H {s} != header Size {hdr_size}")

    # --- Parts tables --------------------------------------------------------
    _, parts_body = _find_section(sections, "Parts (")
    rows, perr, mesh_names = _parse_parts(parts_body) if parts_body else ([], ["missing Parts section"], [])
    errors.extend(perr)
    if not rows:
        errors.append("Parts section: no parseable part rows")
        return errors

    seen: set[str] = set()
    for r in rows:
        key = r["name"].lower()
        if key in seen:
            errors.append(f"duplicate part name '{r['name']}'")
        seen.add(key)
    if len(set(n.lower() for n in mesh_names)) != len(mesh_names):
        errors.append("duplicate `###` mesh node heading in Parts")

    # --- glass tie to the model's GLB ---------------------------------------
    glass_rows = [r for r in rows if r["hull"] == "glass"]
    for r in glass_rows:
        if r["tris"] <= 0:
            errors.append(f"glass row {r['name']}: Tris must be > 0, got {r['tris']}")
    if glass_rows:
        fm = re.search(r"\*\*File:\*\*\s*`([^`]+)`", header)
        glb_rel = fm.group(1).strip() if fm else ""
        if not glb_rel:
            errors.append("glass rows: header has no `**File:**` GLB path to tie `glass` rows to")
        else:
            glb_path = (root / glb_rel) if not Path(glb_rel).is_absolute() else Path(glb_rel)
            nodes: dict[str, dict] | None = None
            panes_by_node: dict[str, list[dict]] | None = None
            if not glb_path.is_file():
                errors.append(f"glass rows: GLB file not found: {glb_rel}")
            else:
                try:
                    nodes = _glb_mesh_nodes(glb_path)
                    panes_by_node = _glb_glass_panes(glb_path)
                except Exception as exc:
                    errors.append(f"glass rows: cannot read GLB {glb_rel}: {exc}")
            if nodes is not None:
                glass_headings = sorted({r["mesh"] for r in glass_rows})
                for h in glass_headings:
                    if not h.endswith("_Glass"):
                        errors.append(
                            f"glass rows under `### {h}`: heading must be a real `*_Glass` node name"
                        )
                    node = nodes.get(h)
                    if node is None:
                        errors.append(f"glass heading `### {h}` is not a mesh node in {glb_rel}")
                        continue
                    if not any("glass" in m.lower() for m in node["materials"]):
                        errors.append(
                            f"glass heading `### {h}`: GLB material(s) {node['materials']} do not include 'glass'"
                        )
                    row_tris = sum(r["tris"] for r in glass_rows if r["mesh"] == h)
                    if row_tris != node["tris"]:
                        errors.append(
                            f"glass heading `### {h}`: glass row tris {row_tris} != GLB glass mesh {node['tris']} tris"
                        )
                    # 1:1 pane matching: one glass row per welded GLB pane,
                    # same AABB (+/- 0.03 m) and same triangle count.
                    rows_h = [r for r in glass_rows if r["mesh"] == h]
                    panes = (panes_by_node or {}).get(h, [])
                    used: set[int] = set()
                    for r in rows_h:
                        rb = _aabb(r)
                        matches = [
                            i for i, pane in enumerate(panes)
                            if max(abs(rb[k] - pane["bounds"][k]) for k in range(6))
                            <= GLASS_PANE_TOL + 1e-6
                        ]
                        if r["tris"] <= 0:
                            continue
                        if not matches:
                            errors.append(
                                f"glass row {r['name']}: AABB {_fmt_bounds(rb)} matches no GLB glass pane "
                                f"in `{h}` within +/-{GLASS_PANE_TOL:.2f} m"
                            )
                            continue
                        if len(matches) > 1:
                            errors.append(
                                f"glass row {r['name']}: AABB matches {len(matches)} GLB glass panes in `{h}`, "
                                "must match exactly one"
                            )
                            continue
                        idx = matches[0]
                        pane = panes[idx]
                        if idx in used:
                            errors.append(
                                f"glass row {r['name']}: GLB pane {idx + 1} in `{h}` is already matched by another row"
                            )
                            continue
                        used.add(idx)
                        if r["tris"] != pane["tris"]:
                            errors.append(
                                f"glass row {r['name']}: tris {r['tris']} != GLB pane {idx + 1} tris {pane['tris']}"
                            )
                    for idx, pane in enumerate(panes):
                        if idx not in used:
                            errors.append(
                                f"GLB glass node `{h}` pane {idx + 1} ({pane['tris']} tris, "
                                f"{_fmt_pane_size(pane['bounds'])}) has no matching glass row"
                            )
                for nname, node in nodes.items():
                    if any("glass" in m.lower() for m in node["materials"]) and nname not in glass_headings:
                        errors.append(
                            f"GLB glass node `{nname}` ({node['tris']} tris) has no `### {nname}` glass rows in Parts"
                        )

    # --- budgets -------------------------------------------------------------
    paint_tris = sum(r["tris"] for r in rows)
    ink_tris = sum(r["tris"] for r in rows if r["hull"] == "hull")
    total_tris = paint_tris + ink_tris
    draws = len(mesh_names) + 1  # paint meshes + one merged ink mesh

    if paint_tris < spec["paint_min"]:
        errors.append(
            f"paint tris {paint_tris} below class {cls} floor {spec['paint_min']} (placeholder density)"
        )
    if paint_tris > spec["paint_cap"]:
        errors.append(f"paint tris {paint_tris} over class {cls} paint gate {spec['paint_cap']}")
    if total_tris > spec["total_cap"]:
        errors.append(f"total tris {total_tris} (paint {paint_tris} + ink {ink_tris}) over class {cls} gate {spec['total_cap']}")
    if draws > spec["draws"]:
        errors.append(f"draws {draws} ({len(mesh_names)} paint meshes + ink) over class {cls} gate {spec['draws']}")

    # --- hull rules ----------------------------------------------------------
    min_hull = 2 * spec["ink"] + MIN_CORE
    for r in rows:
        mn = min(r["size"])
        mx = max(r["size"])
        if r["hull"] == "hull":
            if mn < min_hull - 1e-6:
                errors.append(
                    f"{r['name']}: hulled part min dim {mn:.3f} m < 2 x ink + 4 mm = {min_hull:.3f} m "
                    f"(make it thicker or mark it `detail`)"
                )
        elif r["hull"] == "detail":  # detail
            if mx > 0.20 + 1e-6:
                errors.append(f"{r['name']}: detail part max dim {mx:.3f} m > 0.20 m (must be hulled or redesigned)")
            if mn >= min_hull - 1e-6:
                errors.append(
                    f"{r['name']}: marked detail but min dim {mn:.3f} m >= {min_hull:.3f} m (must be hulled)"
                )
        # wheel rows are separate spinning wheel meshes: no ink hull (painted ring in tyre tile);
        # glass rows are separate glass panes: no ink hull (no opaque ink box over the window)

    # --- Ink section ---------------------------------------------------------
    _, ink_body = _find_section(sections, "Ink (")
    if ink_body:
        m = re.search(rf"Solidify\s+({NUM})\s*m", ink_body)
        if not m:
            errors.append("Ink section: missing `Solidify <thickness> m`")
        elif abs(_num(m.group(1)) - spec["ink"]) > 1e-6:
            errors.append(
                f"Ink section: Solidify {m.group(1)} m != class {cls} ink {spec['ink']:.3f} m"
            )
        if not re.search(r"^- \*\*Ink mesh:\*\*\s*`?[A-Za-z0-9_.-]+`?\s*$", ink_body, re.M):
            errors.append("Ink section: missing `- **Ink mesh:** <Name>` line")
        hm = re.search(r"^- \*\*Hull manifest:\*\* (.+)$", ink_body, re.M)
        if not hm:
            errors.append("Ink section: missing explicit `- **Hull manifest:**` line")
        else:
            manifest = hm.group(1)
            mm = re.fullmatch(
                r"(\d+)\s+hull,\s*(\d+)\s+detail\s+parts?\s*\((\d+)\s+rows\)\.\s*"
                r"Hull:\s*(.+?)\.\s*Detail:\s*(.+?)\.?",
                manifest.strip(),
            )
            if not mm:
                errors.append(
                    "Ink section: Hull manifest format must be "
                    "`N hull, M detail parts (T rows). Hull: a, b. Detail: c.`"
                )
            else:
                n_hull, n_detail, n_rows = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
                hull_list = [] if mm.group(4).strip().lower() == "none" else [x.strip() for x in mm.group(4).split(",")]
                detail_list = [] if mm.group(5).strip().lower() == "none" else [x.strip() for x in mm.group(5).split(",")]
                table_hull = [r["name"] for r in rows if r["hull"] == "hull"]
                table_detail = [r["name"] for r in rows if r["hull"] == "detail"]
                if n_rows != len(rows):
                    errors.append(f"Hull manifest says {n_rows} rows, table has {len(rows)}")
                if n_hull != len(table_hull) or n_detail != len(table_detail):
                    errors.append(
                        f"Hull manifest counts {n_hull} hull / {n_detail} detail != table "
                        f"{len(table_hull)} hull / {len(table_detail)} detail"
                    )
                if set(hull_list) != set(table_hull):
                    errors.append(
                        "Hull manifest hull list != table hull rows "
                        f"(missing: {sorted(set(table_hull) - set(hull_list))}, "
                        f"extra: {sorted(set(hull_list) - set(table_hull))})"
                    )
                if set(detail_list) != set(table_detail):
                    errors.append(
                        "Hull manifest detail list != table detail rows "
                        f"(missing: {sorted(set(table_detail) - set(detail_list))}, "
                        f"extra: {sorted(set(detail_list) - set(table_detail))})"
                    )

    # --- bounds / origin / collision ----------------------------------------
    boxes = [_aabb(r) for r in rows]
    bmin = [min(b[i] for b in boxes) for i in (0, 2, 4)]
    bmax = [max(b[i] for b in boxes) for i in (1, 3, 5)]
    comp_bounds = (round(bmin[0], 3), round(bmax[0], 3), round(bmin[1], 3),
                   round(bmax[1], 3), round(bmin[2], 3), round(bmax[2], 3))
    comp_size = (round(bmax[0] - bmin[0], 3), round(bmax[2] - bmin[2], 3), round(bmax[1] - bmin[1], 3))

    if hdr_bounds is not None and not _same_bounds(hdr_bounds, comp_bounds):
        errors.append(
            f"header Bounds {_fmt_bounds(hdr_bounds)} != part-table AABB {_fmt_bounds(comp_bounds)}"
        )
    if hdr_size is not None and any(abs(a - b) > TOL for a, b in zip(hdr_size, comp_size)):
        errors.append(f"header Size {hdr_size} != part-table bounds size {comp_size} (W, D, H)")
    if hdr_bounds is not None and hdr_size is not None:
        hs = (hdr_bounds[1] - hdr_bounds[0], hdr_bounds[5] - hdr_bounds[4], hdr_bounds[3] - hdr_bounds[2])
        if any(abs(a - b) > TOL for a, b in zip(hs, hdr_size)):
            errors.append(f"header Bounds {hs} does not add up to header Size {hdr_size}")
    if coll_bounds is not None:
        if hdr_bounds is not None and not _same_bounds(coll_bounds, hdr_bounds):
            errors.append(f"header Collision box {_fmt_bounds(coll_bounds)} != header Bounds")
        if not _same_bounds(coll_bounds, comp_bounds):
            errors.append(f"header Collision box {_fmt_bounds(coll_bounds)} != part-table AABB {_fmt_bounds(comp_bounds)}")

    if abs(bmin[1]) > MIN_Y_TOL:
        errors.append(f"model ground contact: min y {bmin[1]:.3f} m != 0.000 m")
    cx = (bmin[0] + bmax[0]) / 2
    if abs(cx) > TOL:
        errors.append(f"origin: bbox centre x {cx:.3f} != 0 (must be centred in X)")
    if spec["z_centred"]:
        cz = (bmin[2] + bmax[2]) / 2
        if abs(cz) > TOL:
            errors.append(f"origin: bbox centre z {cz:.3f} != 0 (must be centred in Z)")

    # --- connectivity (gap <= 0.020 m) --------------------------------------
    n = len(rows)
    adj: list[list[int]] = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if _gap(boxes[i], boxes[j]) <= MAX_GAP + 0.0005:
                adj[i].append(j)
                adj[j].append(i)
    seen_idx = {0}
    stack = [0]
    while stack:
        k = stack.pop()
        for nb in adj[k]:
            if nb not in seen_idx:
                seen_idx.add(nb)
                stack.append(nb)
    floating = [rows[i]["name"] for i in range(n) if i not in seen_idx]
    if floating:
        errors.append(
            f"floating parts (gap > {MAX_GAP:.3f} m from the connected model): {', '.join(floating)}"
        )

    # --- hidden parts (AABB fully inside another AABB) ----------------------
    for i in range(n):
        a = boxes[i]
        for j in range(n):
            if i == j:
                continue
            b = boxes[j]
            if (a[0] > b[0] + 0.001 and a[1] < b[1] - 0.001 and
                    a[2] > b[2] + 0.001 and a[3] < b[3] - 0.001 and
                    a[4] > b[4] + 0.001 and a[5] < b[5] - 0.001):
                errors.append(f"hidden part: {rows[i]['name']} is fully inside {rows[j]['name']} AABB")
                break

    # --- Collision and use section ------------------------------------------
    _, cu_body = _find_section(sections, "Collision and use")
    if cu_body:
        cb = _parse_bounds(cu_body)
        if cb is None:
            errors.append("Collision and use: missing `Collision box: x .., y .., z .. m` line")
        elif comp_bounds and not _same_bounds(cb, comp_bounds):
            errors.append(f"Collision and use box {_fmt_bounds(cb)} != part-table AABB {_fmt_bounds(comp_bounds)}")

    # --- Sheet traps ---------------------------------------------------------
    _, traps_body = _find_section(sections, "Sheet traps")
    if traps_body and not re.search(r"^\s*[-*] ", traps_body, re.M):
        errors.append("Sheet traps section has no bullet list")

    # --- Done when -----------------------------------------------------------
    _, done_body = _find_section(sections, "Done when")
    if done_body:
        db = re.search(r"^- \[ \] Bounds: (.+)$", done_body, re.M)
        if not db:
            errors.append("Done when: missing `- [ ] Bounds: x .., y .., z .. m`")
        else:
            dbv = _parse_bounds(db.group(1))
            if dbv is None or not _same_bounds(dbv, comp_bounds):
                errors.append(f"Done when Bounds does not equal part-table AABB {_fmt_bounds(comp_bounds)}")

        dc = re.search(r"^- \[ \] Collision box matches Bounds: (.+)$", done_body, re.M)
        if not dc:
            errors.append("Done when: missing `- [ ] Collision box matches Bounds: x .., y .., z .. m`")
        else:
            dcv = _parse_bounds(dc.group(1))
            if dcv is None or not _same_bounds(dcv, comp_bounds):
                errors.append("Done when Collision box line does not equal part-table AABB")

        dbu = re.search(r"^- \[ \] Budget: (.+)$", done_body, re.M)
        if not dbu:
            errors.append(
                "Done when: missing `- [ ] Budget: paint tris N / cap C; ink tris M; total T / cap TC; "
                "draws D / max DM; materials X / max XM; atlas 1024 px; GLB < K KB`"
            )
        else:
            btxt = dbu.group(1)
            pat = (
                rf"paint tris (\d+) / cap (\d+); ink tris (\d+); total (\d+) / cap (\d+); "
                rf"draws (\d+) / max (\d+); materials (\d+) / max (\d+); atlas (\d+) px; GLB < (\d+) KB"
            )
            mb = re.fullmatch(pat, btxt.strip())
            if not mb:
                errors.append("Done when: Budget line format is wrong")
            else:
                (b_paint, b_pcap, b_ink, b_tot, b_tcap, b_draws, b_dmax,
                 b_mats, b_mmax, b_atlas, b_glb) = (int(x) for x in mb.groups())
                if b_paint != paint_tris:
                    errors.append(f"Done when Budget paint tris {b_paint} != table sum {paint_tris}")
                if b_pcap != spec["paint_cap"]:
                    errors.append(f"Done when Budget paint cap {b_pcap} != class {cls} cap {spec['paint_cap']}")
                if b_ink != ink_tris:
                    errors.append(f"Done when Budget ink tris {b_ink} != hull-row sum {ink_tris}")
                if b_tot != total_tris or b_tot != b_paint + b_ink:
                    errors.append(f"Done when Budget total {b_tot} != paint+ink {total_tris}")
                if b_tcap != spec["total_cap"]:
                    errors.append(f"Done when Budget total cap {b_tcap} != class {cls} cap {spec['total_cap']}")
                if b_draws != draws:
                    errors.append(f"Done when Budget draws {b_draws} != mesh nodes + ink = {draws}")
                if b_dmax != spec["draws"]:
                    errors.append(f"Done when Budget draw max {b_dmax} != class {cls} gate {spec['draws']}")
                if b_mats > spec["mats"] or b_mmax != spec["mats"]:
                    errors.append(f"Done when Budget materials {b_mats}/{b_mmax} over class {cls} gate {spec['mats']}")
                if b_mats < 2:
                    errors.append("Done when Budget materials must be at least 2 (paint + ink)")
                if b_atlas != ATLAS_PX:
                    errors.append(f"Done when Budget atlas {b_atlas} px != {ATLAS_PX} px")
                if b_glb <= 0 or b_glb > spec["glb_kb"]:
                    errors.append(f"Done when Budget GLB < {b_glb} KB over class {cls} gate {spec['glb_kb']} KB")
                if (b_mats > 2 or draws > 3) and not waiver:
                    errors.append(
                        f"over the default 2-material / 3-draw style gate (materials {b_mats}, draws {draws}) "
                        "but the header has no `- **Waiver:**` line"
                    )

        dh = re.search(
            r"^- \[ \] Hull manifest: (\d+) hull, (\d+) detail(?:, (\d+) glass)? parts(?: \((\d+) rows\))?",
            done_body, re.M,
        )
        if not dh:
            errors.append(
                "Done when: missing `- [ ] Hull manifest: N hull, M detail, G glass parts (T rows)`"
            )
        else:
            th = sum(1 for r in rows if r["hull"] == "hull")
            td = sum(1 for r in rows if r["hull"] == "detail")
            tg = sum(1 for r in rows if r["hull"] == "glass")
            if (int(dh.group(1)), int(dh.group(2))) != (th, td):
                errors.append(
                    f"Done when Hull manifest {dh.group(1)} hull / {dh.group(2)} detail != table {th} / {td}"
                )
            if dh.group(3) is not None:
                if int(dh.group(3)) != tg:
                    errors.append(
                        f"Done when Hull manifest glass parts {dh.group(3)} != table {tg}"
                    )
            elif tg > 0:
                errors.append(
                    "Done when Hull manifest: glass rows exist, must give ', G glass parts'"
                )
            if dh.group(4) is not None:
                if int(dh.group(4)) != len(rows):
                    errors.append(
                        f"Done when Hull manifest rows {dh.group(4)} != table {len(rows)}"
                    )
            elif tg > 0:
                errors.append(
                    "Done when Hull manifest: glass rows exist, must give '(T rows)'"
                )

    # dedupe while keeping order
    out: list[str] = []
    for e in errors:
        if e not in out:
            out.append(e)
    return out


def spec_files(root: Path) -> list[Path]:
    specs = root / "models" / "specs"
    return sorted(p for p in specs.glob("*.md") if p.name != "QUEUE.md")


def check_repo(root: Path | None = None) -> tuple[int, int, dict[str, list[str]]]:
    """Check every spec in models/specs. Returns (passed, total, {spec: errors})."""
    root = Path(root) if root is not None else Path(__file__).resolve().parent.parent
    results: dict[str, list[str]] = {}
    for p in spec_files(root):
        text = p.read_text(encoding="utf-8")
        results[p.stem] = check_spec_text(text, p.stem, root)
    passed = sum(1 for e in results.values() if not e)
    return passed, len(results), results


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(__file__).resolve().parent.parent
    if argv:
        paths = [Path(a) for a in argv]
    else:
        paths = spec_files(root)
    failed = 0
    total = 0
    for p in paths:
        total += 1
        errs = check_spec_text(p.read_text(encoding="utf-8"), p.stem, root)
        if errs:
            failed += 1
            print(f"FAIL {p.stem}")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"PASS {p.stem}")
    print(f"\n{total - failed}/{total} specs pass")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

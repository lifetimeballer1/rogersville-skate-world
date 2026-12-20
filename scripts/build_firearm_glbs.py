#!/usr/bin/env python3
"""Procedural stand-in builder for the three firearm GLBs.

The shipped models are the Blender 4.2.3 ink-and-watercolor v2 GLBs
(`models/gun-*/gun-*.glb`). This script remains as a lean fallback
generator and must not overwrite those v2 files.

    python3 scripts/build_firearm_glbs.py
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

STEEL = (0.227, 0.255, 0.275)       # worn blued steel
STEEL_DARK = (0.145, 0.157, 0.165)
WOOD = (0.545, 0.353, 0.196)        # warm oiled wood
WOOD_DARK = (0.420, 0.255, 0.133)
INK = (0.165, 0.110, 0.078)         # #2A1C14
INK_THICKNESS = 0.0024


def _norm(v):
    l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


class Mesh:
    def __init__(self):
        self.positions = []
        self.normals = []
        self.colors = []
        self.indices = []

    def _add_tri(self, a, b, c, color):
        n = _norm(_cross(_sub(b, a), _sub(c, a)))
        base = len(self.positions)
        wash = 0.92 + 0.08 * ((base * 17) % 7) / 6.0
        col = (min(1.0, color[0] * wash), min(1.0, color[1] * wash), min(1.0, color[2] * wash))
        for p in (a, b, c):
            self.positions.append(p)
            self.normals.append(n)
            self.colors.append(col)
        self.indices.extend((base, base + 1, base + 2))

    def add_quad(self, a, b, c, d, color):
        self._add_tri(a, b, c, color)
        self._add_tri(a, c, d, color)

    def add_box(self, cx, cy, cz, sx, sy, sz, color):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        p = [
            (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
            (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
            (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
            (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
        ]
        faces = (
            (0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7),
            (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0),
        )
        for i0, i1, i2, i3 in faces:
            self.add_quad(p[i0], p[i1], p[i2], p[i3], color)

    def add_cylinder(self, cx, cy, cz, radius, length, axis, segs, color):
        segs = max(6, int(segs))
        hz = length * 0.5
        rings = []
        for end in (-hz, hz):
            ring = []
            for i in range(segs):
                a = (i / segs) * math.tau
                c, s = math.cos(a) * radius, math.sin(a) * radius
                if axis == "z":
                    ring.append((cx + c, cy + s, cz + end))
                elif axis == "y":
                    ring.append((cx + c, cy + end, cz + s))
                else:
                    ring.append((cx + end, cy + c, cz + s))
            rings.append(ring)
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(rings[0][i], rings[0][j], rings[1][j], rings[1][i], color)
        # Caps
        if axis == "z":
            c0, c1 = (cx, cy, cz - hz), (cx, cy, cz + hz)
        elif axis == "y":
            c0, c1 = (cx, cy - hz, cz), (cx, cy + hz, cz)
        else:
            c0, c1 = (cx - hz, cy, cz), (cx + hz, cy, cz)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_tri(c0, rings[0][j], rings[0][i], color)
            self._add_tri(c1, rings[1][i], rings[1][j], color)

    def welded_outline(self, thickness):
        """Inverted-hull ink: unique positions pushed along averaged normals."""
        key_index = {}
        uniq = []
        acc_n = []
        remap = []
        for p, n in zip(self.positions, self.normals):
            key = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            idx = key_index.get(key)
            if idx is None:
                idx = len(uniq)
                key_index[key] = idx
                uniq.append(p)
                acc_n.append([n[0], n[1], n[2]])
            else:
                acc_n[idx][0] += n[0]
                acc_n[idx][1] += n[1]
                acc_n[idx][2] += n[2]
            remap.append(idx)
        out = Mesh()
        pushed = []
        pushed_n = []
        for p, n in zip(uniq, acc_n):
            nn = _norm(n)
            pushed.append((p[0] + nn[0] * thickness, p[1] + nn[1] * thickness, p[2] + nn[2] * thickness))
            pushed_n.append((-nn[0], -nn[1], -nn[2]))
        # Rebuild with original triangle winding reversed so the hull reads outside-in.
        for i in range(0, len(self.indices), 3):
            ia, ib, ic = remap[self.indices[i]], remap[self.indices[i + 1]], remap[self.indices[i + 2]]
            base = len(out.positions)
            for idx in (ia, ic, ib):
                out.positions.append(pushed[idx])
                out.normals.append(pushed_n[idx])
                out.colors.append(INK)
            out.indices.extend((base, base + 1, base + 2))
        return out

    def bounds(self):
        xs = [p[0] for p in self.positions]
        ys = [p[1] for p in self.positions]
        zs = [p[2] for p in self.positions]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def tri_count(self):
        return len(self.indices) // 3


def build_pistol():
    steel, wood = Mesh(), Mesh()
    # Grip hangs below the origin so the palm sits at (0,0,0).
    wood.add_box(0.0, -0.046, 0.014, 0.030, 0.090, 0.038, WOOD)
    wood.add_box(0.0, -0.084, 0.018, 0.032, 0.016, 0.042, WOOD_DARK)
    wood.add_box(0.0, -0.020, 0.028, 0.028, 0.036, 0.018, WOOD)
    # Frame / dust cover
    steel.add_box(0.0, 0.012, -0.030, 0.028, 0.024, 0.124, STEEL)
    # Slide with a readable rear serration block
    steel.add_box(0.0, 0.032, -0.058, 0.026, 0.022, 0.182, STEEL_DARK)
    steel.add_box(0.0, 0.032, 0.028, 0.026, 0.022, 0.028, STEEL)
    steel.add_box(0.0, 0.032, -0.150, 0.020, 0.018, 0.020, STEEL)
    # Barrel stub
    steel.add_cylinder(0.0, 0.030, -0.164, 0.007, 0.038, "z", 10, STEEL)
    # Trigger guard + trigger
    steel.add_box(0.0, -0.010, -0.008, 0.018, 0.020, 0.032, STEEL)
    steel.add_box(0.0, -0.008, -0.006, 0.007, 0.018, 0.010, STEEL_DARK)
    # Sights
    steel.add_box(0.0, 0.048, -0.140, 0.007, 0.010, 0.010, STEEL_DARK)
    steel.add_box(0.0, 0.048, 0.022, 0.014, 0.008, 0.010, STEEL_DARK)
    # Mag base
    steel.add_box(0.0, -0.092, 0.014, 0.024, 0.008, 0.030, STEEL)
    return steel, wood, "GunPistol"


def build_shotgun():
    steel, wood = Mesh(), Mesh()
    # Grip / wrist at origin, stock runs +Z, barrel -Z. Overall ~0.95 m.
    wood.add_box(0.0, -0.030, 0.020, 0.032, 0.076, 0.050, WOOD)
    wood.add_box(0.0, 0.012, 0.168, 0.040, 0.084, 0.250, WOOD)
    wood.add_box(0.0, 0.018, 0.300, 0.044, 0.098, 0.030, WOOD_DARK)  # butt
    wood.add_box(0.0, 0.004, -0.168, 0.044, 0.054, 0.156, WOOD)      # pump forend
    wood.add_box(0.0, 0.004, -0.168, 0.048, 0.020, 0.030, WOOD_DARK)  # pump ridge
    steel.add_box(0.0, 0.030, -0.020, 0.036, 0.050, 0.156, STEEL)    # receiver
    steel.add_cylinder(0.0, 0.042, -0.368, 0.012, 0.516, "z", 10, STEEL_DARK)  # barrel
    steel.add_cylinder(0.0, 0.018, -0.300, 0.010, 0.380, "z", 10, STEEL)       # mag tube
    steel.add_box(0.0, 0.042, -0.628, 0.026, 0.026, 0.024, STEEL)    # muzzle
    steel.add_box(0.0, 0.002, -0.010, 0.020, 0.024, 0.038, STEEL)    # trigger guard
    steel.add_box(0.0, 0.060, -0.090, 0.008, 0.012, 0.012, STEEL_DARK)  # bead
    return steel, wood, "GunShotgun"


def build_rifle():
    steel, wood = Mesh(), Mesh()
    # Hunting rifle ~1.05 m, compact scope, grip at origin.
    wood.add_box(0.0, -0.028, 0.018, 0.030, 0.072, 0.048, WOOD)
    wood.add_box(0.0, 0.010, 0.175, 0.038, 0.080, 0.270, WOOD)
    wood.add_box(0.0, 0.016, 0.318, 0.042, 0.094, 0.028, WOOD_DARK)
    wood.add_box(0.0, 0.008, -0.175, 0.038, 0.046, 0.210, WOOD)      # fore-end
    steel.add_box(0.0, 0.032, -0.010, 0.034, 0.048, 0.166, STEEL)    # receiver
    steel.add_cylinder(0.0, 0.040, -0.408, 0.010, 0.596, "z", 10, STEEL_DARK)
    steel.add_box(0.0, 0.040, -0.714, 0.022, 0.022, 0.022, STEEL)
    steel.add_box(0.022, 0.044, 0.028, 0.018, 0.014, 0.018, STEEL)   # bolt handle
    steel.add_box(0.0, 0.002, -0.006, 0.018, 0.022, 0.036, STEEL)
    # Compact scope
    steel.add_cylinder(0.0, 0.084, -0.020, 0.015, 0.158, "z", 10, STEEL_DARK)
    steel.add_cylinder(0.0, 0.084, -0.104, 0.020, 0.032, "z", 10, STEEL)
    steel.add_cylinder(0.0, 0.084, 0.062, 0.018, 0.024, "z", 10, STEEL)
    steel.add_box(0.0, 0.062, -0.050, 0.014, 0.024, 0.018, STEEL)
    steel.add_box(0.0, 0.062, 0.020, 0.014, 0.024, 0.018, STEEL)
    return steel, wood, "GunRifle"


def _pad4(n):
    return (4 - (n % 4)) % 4


def write_glb(path: Path, root_name: str, steel: Mesh, wood: Mesh):
    paint = Mesh()
    # Merge steel+wood into one paint mesh with vertex colours to keep draws tiny.
    def absorb(src):
        base = len(paint.positions)
        paint.positions.extend(src.positions)
        paint.normals.extend(src.normals)
        paint.colors.extend(src.colors)
        paint.indices.extend(i + base for i in src.indices)
    absorb(steel)
    absorb(wood)
    ink = paint.welded_outline(INK_THICKNESS)

    blobs = []
    views = []
    accessors = []

    def add_view(data: bytes, target=None):
        pad = _pad4(len(b"".join(blobs)))
        if pad:
            blobs.append(b"\x00" * pad)
        offset = len(b"".join(blobs))
        blobs.append(data)
        view = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target:
            view["target"] = target
        views.append(view)
        return len(views) - 1

    def add_accessor(view, ctype, atype, count, mn=None, mx=None):
        acc = {"bufferView": view, "componentType": ctype, "count": count, "type": atype}
        if mn is not None:
            acc["min"] = mn
            acc["max"] = mx
        accessors.append(acc)
        return len(accessors) - 1

    def pack_mesh(mesh: Mesh, with_color: bool):
        pos = b"".join(struct.pack("<fff", *p) for p in mesh.positions)
        nrm = b"".join(struct.pack("<fff", *n) for n in mesh.normals)
        (minx, miny, minz), (maxx, maxy, maxz) = mesh.bounds()
        pv = add_view(pos, 34962)
        nv = add_view(nrm, 34962)
        pa = add_accessor(pv, 5126, "VEC3", len(mesh.positions), [minx, miny, minz], [maxx, maxy, maxz])
        na = add_accessor(nv, 5126, "VEC3", len(mesh.normals))
        attrs = {"POSITION": pa, "NORMAL": na}
        if with_color:
            col = b"".join(struct.pack("<fff", *c) for c in mesh.colors)
            cv = add_view(col, 34962)
            attrs["COLOR_0"] = add_accessor(cv, 5126, "VEC3", len(mesh.colors))
        idx = mesh.indices
        if max(idx) < 65535:
            raw = b"".join(struct.pack("<H", i) for i in idx)
            ctype = 5123
        else:
            raw = b"".join(struct.pack("<I", i) for i in idx)
            ctype = 5125
        iv = add_view(raw, 34963)
        ia = add_accessor(iv, ctype, "SCALAR", len(idx))
        return attrs, ia

    paint_attrs, paint_idx = pack_mesh(paint, True)
    ink_attrs, ink_idx = pack_mesh(ink, False)

    bin_blob = b"".join(blobs)
    bin_blob += b"\x00" * _pad4(len(bin_blob))

    gltf = {
        "asset": {"version": "2.0", "generator": "rogersville-firearm-builder"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [
            {"name": root_name + "_Root", "children": [1, 2]},
            {"name": root_name + "_Paint", "mesh": 0},
            {"name": root_name + "_ink", "mesh": 1},
        ],
        "meshes": [
            {"name": root_name + "_Paint", "primitives": [{
                "attributes": paint_attrs, "indices": paint_idx, "material": 0,
            }]},
            {"name": root_name + "_ink", "primitives": [{
                "attributes": ink_attrs, "indices": ink_idx, "material": 1,
            }]},
        ],
        "materials": [
            {
                "name": "mat_worn_blued",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [1, 1, 1, 1],
                    "metallicFactor": 0.28,
                    "roughnessFactor": 0.86,
                },
            },
            {
                "name": "ink",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [INK[0], INK[1], INK[2], 1],
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.95,
                },
            },
        ],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": views,
        "accessors": accessors,
    }
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    json_bytes += b" " * _pad4(len(json_bytes))
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<4sII", b"glTF", 2, total)
    json_chunk = struct.pack("<I4s", len(json_bytes), b"JSON") + json_bytes
    bin_chunk = struct.pack("<I4s", len(bin_blob), b"BIN\x00") + bin_blob
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + json_chunk + bin_chunk)
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "paint_tris": paint.tri_count(),
        "ink_tris": ink.tri_count(),
        "tris": paint.tri_count() + ink.tri_count(),
        "bounds": paint.bounds(),
    }


def main():
    reports = []
    for builder, folder in (
        (build_pistol, "gun-pistol"),
        (build_shotgun, "gun-shotgun"),
        (build_rifle, "gun-rifle"),
    ):
        steel, wood, root = builder()
        out = MODELS / folder / f"{folder}.glb"
        if out.is_file() and out.stat().st_size > 80 * 1024:
            print(f"{folder}: keeping shipped v2 GLB ({out.stat().st_size} B)")
            continue
        info = write_glb(out, root, steel, wood)
        reports.append(info)
        (mn, mx) = info["bounds"]
        length = mx[2] - mn[2]
        print(
            f"{folder}: {info['bytes']} B, {info['tris']} tris "
            f"(paint {info['paint_tris']} + ink {info['ink_tris']}), "
            f"length {length:.3f} m, z {mn[2]:.3f}..{mx[2]:.3f}"
        )
        if info["tris"] > 1500:
            raise SystemExit(f"{folder} exceeds 1500 tris")
        if info["bytes"] > 80 * 1024:
            raise SystemExit(f"{folder} exceeds 80 KB")
    return reports


if __name__ == "__main__":
    main()

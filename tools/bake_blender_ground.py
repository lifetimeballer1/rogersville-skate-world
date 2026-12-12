#!/usr/bin/env python3
"""Bake Terrain_Rogersville_5Mi heights from rogersville_skate_world.glb
into a compact 3 m grid (web/ground.bin + web/ground.json) for the web game.

Scene frame: x = gltf x, y = -gltf z, z_up = gltf y.
Grid: step 3.0 m over x[-712,3912), y[-3512,1912); cell centres at
min + (i+0.5)*step. int16 little-endian centimetres, sentinel -32768,
row-major with row 0 = ymin.
"""
import json
import math
import struct
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
GLB_PATH = ROOT / "rogersville_skate_world.glb"
OUT_DIR = ROOT / "web"
NODE_NAME = "Terrain_Rogersville_5Mi"

MINX, MINY = -712.0, -3512.0
MAXX, MAXY = 3912.0, 1912.0
STEP = 3.0
SENTINEL = -32768

ROAD_POINTS = [(684.3, -834.5), (1603.0, -2087.0), (-310.6, -1678.7)]

_DTYPE = {
    5120: np.int8, 5121: np.uint8, 5122: np.int16,
    5123: np.uint16, 5125: np.uint32, 5126: np.float32,
}
_NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4,
          "MAT2": 4, "MAT3": 9, "MAT4": 16}


def parse_glb(path):
    data = Path(path).read_bytes()
    magic, version, _length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:  # 'glTF'
        raise ValueError("not a GLB file")
    if version != 2:
        raise ValueError(f"unsupported GLB version {version}")
    off = 12
    gltf, bin_data = None, b""
    while off < len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:  # JSON
            gltf = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:  # BIN\0
            bin_data = chunk
        off += 8 + clen
    if gltf is None:
        raise ValueError("GLB has no JSON chunk")
    return gltf, bin_data


def read_accessor(gltf, bin_data, idx):
    acc = gltf["accessors"][idx]
    if "sparse" in acc:
        raise ValueError("sparse accessors not supported")
    bv = gltf["bufferViews"][acc["bufferView"]]
    if bv.get("buffer", 0) != 0 or "uri" in gltf["buffers"][0]:
        raise ValueError("only embedded BIN buffer (buffer 0) supported")
    dtype = np.dtype(_DTYPE[acc["componentType"]])
    ncomp = _NCOMP[acc["type"]]
    count = acc["count"]
    itemsize = dtype.itemsize * ncomp
    offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", itemsize)
    if stride == itemsize:
        arr = np.frombuffer(bin_data, dtype=dtype,
                            count=count * ncomp, offset=offset)
        arr = arr.reshape(count, ncomp).copy()
    else:  # interleaved bufferView
        total = (count - 1) * stride + itemsize
        raw = np.frombuffer(bin_data, dtype=np.uint8, count=total, offset=offset)
        strided = np.lib.stride_tricks.as_strided(
            raw, shape=(count, stride), strides=(stride, 1))[:, :itemsize]
        arr = strided.view(dtype).reshape(count, ncomp).copy()
    if acc.get("normalized"):
        arr = arr.astype(np.float32)
        if dtype.kind == "i":
            arr /= float(max(-np.iinfo(dtype).min, np.iinfo(dtype).max))
        else:
            arr /= float(np.iinfo(dtype).max)
    return arr


def terrain_mesh(gltf, bin_data):
    """Concatenated (positions Nx3 float, indices Mx3 int) for NODE_NAME."""
    node = next((n for n in gltf["nodes"] if n.get("name") == NODE_NAME), None)
    if node is None or "mesh" not in node:
        raise ValueError(f"node {NODE_NAME!r} with mesh not found")
    mesh = gltf["meshes"][node["mesh"]]
    pos_parts, idx_parts, voff = [], [], 0
    for prim in mesh["primitives"]:
        if prim.get("mode", 4) != 4:
            continue
        pos = read_accessor(gltf, bin_data, prim["attributes"]["POSITION"])
        pos_parts.append(pos.astype(np.float64))
        n = len(pos)
        if "indices" in prim:
            idx = read_accessor(gltf, bin_data, prim["indices"]).reshape(-1)
        else:
            idx = np.arange(n, dtype=np.int64)
        idx_parts.append(idx.reshape(-1, 3) + voff)
        voff += n
    return np.concatenate(pos_parts), np.concatenate(idx_parts)


def rasterize(pos, tris, cols, rows):
    # Scene frame: x = gltf x, y = -gltf z, z = gltf y.
    xs = pos[:, 0].tolist()
    ys = (-pos[:, 2]).tolist()
    zs = pos[:, 1].tolist()
    tri_list = tris.tolist()
    grid = np.full((rows, cols), np.nan, dtype=np.float32)
    centres_x = MINX + (np.arange(cols) + 0.5) * STEP
    centres_y = MINY + (np.arange(rows) + 0.5) * STEP
    eps = -1e-9
    t0 = time.time()
    for ti, (i0, i1, i2) in enumerate(tri_list):
        x0, y0, z0 = xs[i0], ys[i0], zs[i0]
        x1, y1, z1 = xs[i1], ys[i1], zs[i1]
        x2, y2, z2 = xs[i2], ys[i2], zs[i2]
        c_lo = max(0, math.ceil((min(x0, x1, x2) - MINX) / STEP - 0.5))
        c_hi = min(cols - 1, math.floor((max(x0, x1, x2) - MINX) / STEP - 0.5))
        r_lo = max(0, math.ceil((min(y0, y1, y2) - MINY) / STEP - 0.5))
        r_hi = min(rows - 1, math.floor((max(y0, y1, y2) - MINY) / STEP - 0.5))
        if c_lo > c_hi or r_lo > r_hi:
            continue
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-12:
            continue
        X = centres_x[c_lo:c_hi + 1][None, :]
        Y = centres_y[r_lo:r_hi + 1][:, None]
        w0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / d
        w1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / d
        w2 = 1.0 - w0 - w1
        mask = (w0 >= eps) & (w1 >= eps) & (w2 >= eps)
        if mask.any():
            z = w0 * z0 + w1 * z1 + w2 * z2
            sub = grid[r_lo:r_hi + 1, c_lo:c_hi + 1]
            sub[mask] = z[mask].astype(np.float32)
        if (ti + 1) % 50000 == 0:
            print(f"  {ti + 1}/{len(tri_list)} tris "
                  f"({time.time() - t0:.1f}s)", flush=True)
    print(f"  rasterized {len(tri_list)} tris in {time.time() - t0:.1f}s")
    return grid


def bilinear(int_grid, x, y):
    """Bilinear sample (metres) of int16-cm grid at scene (x, y); NaN if
    outside the cell-centre domain or any corner is sentinel."""
    rows, cols = int_grid.shape
    fx = (np.asarray(x, dtype=np.float64) - MINX) / STEP - 0.5
    fy = (np.asarray(y, dtype=np.float64) - MINY) / STEP - 0.5
    c0 = np.floor(fx).astype(int)
    r0 = np.floor(fy).astype(int)
    tx, ty = fx - c0, fy - r0
    ok = (c0 >= 0) & (r0 >= 0) & (c0 + 1 < cols) & (r0 + 1 < rows)
    out = np.full(np.shape(fx), np.nan)
    if not ok.any():
        return out
    c0 = np.clip(c0, 0, cols - 2)
    r0 = np.clip(r0, 0, rows - 2)
    v00 = int_grid[r0, c0].astype(np.float64)
    v10 = int_grid[r0, c0 + 1].astype(np.float64)
    v01 = int_grid[r0 + 1, c0].astype(np.float64)
    v11 = int_grid[r0 + 1, c0 + 1].astype(np.float64)
    valid = ok & (v00 != SENTINEL) & (v10 != SENTINEL) \
        & (v01 != SENTINEL) & (v11 != SENTINEL)
    sampled = ((v00 * (1 - tx) + v10 * tx) * (1 - ty)
               + (v01 * (1 - tx) + v11 * tx) * ty) / 100.0
    out = np.where(valid, sampled, np.nan)
    return out


def main():
    glb = Path(sys.argv[1]) if len(sys.argv) > 1 else GLB_PATH
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT_DIR
    cols = math.ceil((MAXX - MINX) / STEP)
    rows = math.ceil((MAXY - MINY) / STEP)
    print(f"GLB: {glb} ({glb.stat().st_size / 1e6:.1f} MB)")
    print(f"grid: cols={cols} rows={rows} step={STEP} "
          f"x[{MINX},{MAXX}) y[{MINY},{MAXY})")

    gltf, bin_data = parse_glb(glb)
    pos, tris = terrain_mesh(gltf, bin_data)
    print(f"terrain: {len(pos)} verts, {len(tris)} tris; "
          f"gltf x[{pos[:,0].min():.1f},{pos[:,0].max():.1f}] "
          f"y[{pos[:,1].min():.2f},{pos[:,1].max():.2f}] "
          f"z[{pos[:,2].min():.1f},{pos[:,2].max():.1f}]")

    grid = rasterize(pos, tris, cols, rows)
    valid = ~np.isnan(grid)
    print(f"coverage: {valid.sum()}/{valid.size} cells "
          f"({100.0 * valid.mean():.2f}%)")

    int_grid = np.full(grid.shape, SENTINEL, dtype="<i2")
    int_grid[valid] = np.clip(np.rint(grid[valid] * 100.0),
                              -32767, 32767).astype("<i2")

    out_dir.mkdir(parents=True, exist_ok=True)
    bin_path = out_dir / "ground.bin"
    json_path = out_dir / "ground.json"
    int_grid.tofile(bin_path)
    meta = {"minx": -712, "miny": -3512, "step": 3.0,
            "cols": cols, "rows": rows, "file": "ground.bin"}
    json_path.write_text(json.dumps(meta) + "\n", encoding="utf-8")
    print(f"wrote {bin_path} ({bin_path.stat().st_size} bytes), "
          f"{json_path} ({json_path.stat().st_size} bytes)")

    # Validation 1: 300 random terrain vertices vs baked bilinear.
    rng = np.random.default_rng(0)
    sx, sy, sz, tries = [], [], [], 0
    while len(sx) < 300 and tries < 100000:
        tries += 1
        i = int(rng.integers(0, len(pos)))
        px, py, pz = float(pos[i, 0]), float(-pos[i, 2]), float(pos[i, 1])
        b = float(bilinear(int_grid, px, py))
        if math.isnan(b):
            continue
        sx.append(px); sy.append(py); sz.append(pz)
    baked = bilinear(int_grid, np.array(sx), np.array(sy))
    err = np.abs(baked - np.array(sz))
    print(f"validation vertices: n={len(sz)} sampling tries={tries} "
          f"max_abs_err={err.max():.4f} m mean_abs_err={err.mean():.4f} m")

    # Validation 2: road points.
    for (px, py) in ROAD_POINTS:
        b = float(bilinear(int_grid, px, py))
        if math.isnan(b):
            c = min(cols - 1, max(0, int(math.floor((px - MINX) / STEP))))
            r = min(rows - 1, max(0, int(math.floor((py - MINY) / STEP))))
            cell = int(int_grid[r, c])
            print(f"road point ({px}, {py}): bilinear=sentinel, "
                  f"nearest cell={cell / 100.0 if cell != SENTINEL else 'sentinel'} m")
        else:
            print(f"road point ({px}, {py}): baked height={b:.3f} m")


if __name__ == "__main__":
    main()

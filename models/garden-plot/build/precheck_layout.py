"""Precheck for garden-plot layout, atlas packing and saved-PNG luma.

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/garden-plot/build/precheck_layout.py
Prints PRECHECK_OK when every check passes.
"""
import math
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

PNG = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "garden-plot-paint.png")
CAN_PARTS = [p[0] for p in L.PARTS if p[0].startswith("Watering_Can_")]


def aabb(p):
    name, grp, size, pos = p[0], p[1], p[2], p[3]
    return (pos[0] - size[0] * 0.5, pos[0] + size[0] * 0.5,
            pos[1] - size[1] * 0.5, pos[1] + size[1] * 0.5,
            pos[2] - size[2] * 0.5, pos[2] + size[2] * 0.5)


def overlap(a, b, eps=1e-9):
    return (min(a[1], b[1]) - max(a[0], b[0]) > eps and
            min(a[3], b[3]) - max(a[2], b[2]) > eps and
            min(a[5], b[5]) - max(a[4], b[4]) > eps)


def luma601(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


def luma709(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def main():
    # ---- parts / tris / bounds ----
    assert len(L.PARTS) == 26, len(L.PARTS)
    assert len(L.HULL_PARTS) == 26, len(L.HULL_PARTS)
    assert len(L.DETAIL_PARTS) == 0, len(L.DETAIL_PARTS)
    tris = sum(p[5] for p in L.PARTS)
    assert tris == 1580, tris
    boxes = {p[0]: aabb(p) for p in L.PARTS}
    xmin = min(b[0] for b in boxes.values()); xmax = max(b[1] for b in boxes.values())
    ymin = min(b[2] for b in boxes.values()); ymax = max(b[3] for b in boxes.values())
    zmin = min(b[4] for b in boxes.values()); zmax = max(b[5] for b in boxes.values())
    assert abs(xmin + 1.45) < 1e-6 and abs(xmax - 1.45) < 1e-6, (xmin, xmax)
    assert abs(ymin - 0.0) < 1e-6 and abs(ymax - 0.95) < 1e-6, (ymin, ymax)
    assert abs(zmin + 0.60) < 1e-6 and abs(zmax - 0.60) < 1e-6, (zmin, zmax)

    # ---- ref layout: can front-left, rose + side handle, 3 columns, no overlap ----
    for nm in ("Watering_Can_Body", "Watering_Can_Rose", "Watering_Can_Spout",
               "Watering_Can_Side_Handle", "Watering_Can_Side_Handle_Post_A",
               "Watering_Can_Side_Handle_Post_B"):
        assert nm in boxes, nm
    cb = boxes["Watering_Can_Body"]
    assert cb[1] < 0.0 and cb[5] < 0.0, ("can not front-left", cb)
    for tn in ("Tomato_Plant_1", "Tomato_Plant_2"):
        assert not overlap(boxes["Herbs_Row"], boxes[tn]), ("herbs overlaps", tn)
        assert not overlap(boxes["Greens_Row"], boxes[tn]), ("greens overlaps", tn)
    assert not overlap(boxes["Herbs_Row"], boxes["Greens_Row"]), "herbs overlaps greens"
    # three side-by-side columns along x: tomato < greens < herbs
    assert boxes["Tomato_Plant_1"][1] < boxes["Greens_Row"][0], "tomato/greens column order"
    assert boxes["Greens_Row"][1] < boxes["Herbs_Row"][0], "greens/herbs column order"
    # contacts
    assert abs(boxes["Soil"][3] - 0.40) < 1e-6, boxes["Soil"]
    assert abs(boxes["Tomato_Plant_1"][2] - 0.40) < 1e-6, boxes["Tomato_Plant_1"]
    assert abs(boxes["Greens_Row"][2] - 0.40) < 1e-6, boxes["Greens_Row"]
    assert abs(boxes["Herbs_Row"][2] - 0.40) < 1e-6, boxes["Herbs_Row"]
    assert abs(boxes["Watering_Can_Body"][2] - 0.0) < 1e-6, boxes["Watering_Can_Body"]
    # spout -> rose -> left bed board (x -0.95)
    assert abs(boxes["Watering_Can_Spout"][1] - boxes["Watering_Can_Rose"][0]) < 1e-6
    assert abs(boxes["Watering_Can_Rose"][1] - (-0.95)) < 1e-6
    # side handle posts touch body and bar
    for pn in ("Watering_Can_Side_Handle_Post_A", "Watering_Can_Side_Handle_Post_B"):
        assert boxes[pn][5] >= boxes["Watering_Can_Body"][5] - 1e-6, pn
        assert boxes[pn][4] <= boxes["Watering_Can_Side_Handle"][5] + 1e-6, pn

    # ---- atlas packing ----
    rects = L.tile_rects()
    assert len(rects) == 26, len(rects)
    assert set(rects) == set(L.PART_BY_NAME), "tile set mismatch"
    for name, (x0, y0, x1, y1) in rects.items():
        assert 2 <= x0 < x1 <= L.ATLAS - 2, (name, x0, x1)
        assert 2 <= y0 < y1 <= L.ATLAS - 2, (name, y0, y1)
        assert x1 - x0 == L.TILE_PX[name], (name, x1 - x0, L.TILE_PX[name])
        want_h = L.STRIP_H.get(name, int(round(L.TILE_PX[name] * L.UV_BAND[name])))
        assert y1 - y0 == want_h == L.TILE_H[name], (name, y1 - y0, want_h, L.TILE_H[name])
        if name.startswith("Stake_"):
            assert (x1 - x0, y1 - y0) == (64, 24), (name, x1 - x0, y1 - y0)
            assert abs(L.UV_BAND[name] - round(0.06 / 0.95, 5)) < 1e-9, (name, L.UV_BAND[name])
    names = sorted(rects)
    for i in range(len(names)):
        a = rects[names[i]]
        for j in range(i + 1, len(names)):
            b = rects[names[j]]
            sep = (a[2] + 2 <= b[0] or b[2] + 2 <= a[0] or
                   a[3] + 2 <= b[1] or b[3] + 2 <= a[1])
            assert sep, ("tile pad/overlap", names[i], names[j], a, b)

    # ---- saved PNG luma ----
    assert os.path.exists(PNG), PNG
    im = Image.open(PNG).convert("RGB")
    assert im.size == (L.ATLAS, L.ATLAS), im.size
    pil_min = im.convert("L").getextrema()[0]
    px = im.load()
    rec_min = 255.0
    for y in range(L.ATLAS):
        for x in range(L.ATLAS):
            r, g, b = px[x, y]
            v = luma709(r, g, b)
            if v < rec_min:
                rec_min = v
    assert pil_min >= 44.5, ("PIL luma min", pil_min)
    assert rec_min >= 44.0, ("Rec.709 luma min", rec_min)
    worst = (255.0, 255.0, "")
    for name, rect in rects.items():
        tile = im.crop(rect)
        tp = tile.convert("L").getextrema()[0]
        tpx = tile.load()
        tr = 255.0
        for y in range(tile.size[1]):
            for x in range(tile.size[0]):
                r, g, b = tpx[x, y]
                v = luma709(r, g, b)
                if v < tr:
                    tr = v
        assert tp >= 44.5, ("tile PIL luma min", name, tp)
        assert tr >= 44.0, ("tile Rec.709 luma min", name, tr)
        if name in CAN_PARTS:
            assert tp >= 48.0, ("can tile PIL luma min", name, tp)
        if tp < worst[0]:
            worst = (tp, tr, name)
    print("parts 26 tris %d bounds x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" %
          (tris, xmin, xmax, ymin, ymax, zmin, zmax))
    print("tiles 26 max_y %d PIL_min %d Rec709_min %.2f worst %s %.2f/%.2f" %
          (max(r[3] for r in rects.values()), pil_min, rec_min, worst[2], worst[0], worst[1]))
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()

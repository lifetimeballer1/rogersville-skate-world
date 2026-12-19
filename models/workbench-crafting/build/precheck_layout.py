"""Precheck for workbench-crafting layout, atlas packing and saved-PNG luma.

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/workbench-crafting/build/precheck_layout.py
Prints PRECHECK_OK when every check passes.
"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

PNG = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "workbench-crafting-paint.png")
DARK_PARTS = ["Vise_Body", "Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR", "Peg_Post_L", "Peg_Post_R"]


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
    assert len(L.PARTS) == 35, len(L.PARTS)
    assert len(L.HULL_PARTS) == 35, len(L.HULL_PARTS)
    assert len(L.DETAIL_PARTS) == 0, len(L.DETAIL_PARTS)
    tris = sum(p[5] for p in L.PARTS)
    assert tris == 1680, tris
    boxes = {p[0]: aabb(p) for p in L.PARTS}
    xmin = min(b[0] for b in boxes.values()); xmax = max(b[1] for b in boxes.values())
    ymin = min(b[2] for b in boxes.values()); ymax = max(b[3] for b in boxes.values())
    zmin = min(b[4] for b in boxes.values()); zmax = max(b[5] for b in boxes.values())
    assert abs(xmin + 0.90) < 1e-6 and abs(xmax - 0.90) < 1e-6, (xmin, xmax)
    assert abs(ymin - 0.0) < 1e-6 and abs(ymax - 2.00) < 1e-6, (ymin, ymax)
    assert abs(zmin + 0.425) < 1e-6 and abs(zmax - 0.425) < 1e-6, (zmin, zmax)

    # ref layout: lamp moved left, hanging apron back-right, taller skateboard, extra tools
    for nm in ("Lamp_Base", "Lamp_Arm", "Lamp_Joint", "Lamp_Shade"):
        assert nm in boxes, nm
        assert boxes[nm][1] < 0.0, ("lamp not on left", nm, boxes[nm])
    assert boxes["Lamp_Base"][0] < -0.60, boxes["Lamp_Base"]
    for nm in ("Hanging_Apron", "Peg_Chisel", "Peg_File", "Peg_Small_Wrench"):
        assert nm in boxes, nm
    # back view from +Z looks -Z: +X is screen right, z > 0 is back
    assert boxes["Hanging_Apron"][0] > 0.0 and boxes["Hanging_Apron"][4] > 0.35, boxes["Hanging_Apron"]
    sb = boxes["Skateboard"]
    assert abs((sb[3] - sb[2]) - 0.88) < 1e-6, sb
    assert abs(sb[3] - 0.88) < 1e-6, sb
    assert abs(sb[2] - 0.0) < 1e-6, sb
    assert not overlap(sb, boxes["Bench_Top"]), "taller skateboard intersects bench top"
    assert abs(sb[3] - boxes["Bench_Top"][2]) < 1e-6, "skateboard does not meet bench top underside"
    # extra pegboard tools are on the pegboard front and clear of existing tools
    for nm in ("Peg_Chisel", "Peg_File", "Peg_Small_Wrench"):
        b = boxes[nm]
        assert abs(b[5] - 0.375) < 1e-6 and abs(b[4] - 0.335) < 1e-6, (nm, b)
        assert b[2] >= 0.995 and b[3] <= 1.645, (nm, b)
        for other in ("Hammer_Head", "Hammer_Handle", "Wrench_1", "Wrench_2", "Saw",
                      "Pliers", "Screwdriver", "Tape_Measure", "Peg_Post_L", "Peg_Post_R"):
            assert not overlap(b, boxes[other]), (nm, "overlaps", other)
    # contacts
    assert abs(boxes["Bench_Top"][2] - 0.88) < 1e-6, boxes["Bench_Top"]
    assert abs(boxes["Skateboard"][2] - 0.0) < 1e-6, boxes["Skateboard"]
    assert abs(boxes["Lamp_Base"][2] - 0.96) < 1e-6, boxes["Lamp_Base"]
    assert abs(boxes["Hanging_Apron"][3] - boxes["Bench_Top"][2]) < 1e-6, boxes["Hanging_Apron"]
    for nm in ("Vise_Body", "Vise_Jaw", "Lamp_Base", "Lamp_Arm", "Lamp_Joint", "Lamp_Shade",
               "Hammer_Head", "Hammer_Handle", "Wrench_1", "Wrench_2", "Saw", "Pliers",
               "Screwdriver", "Tape_Measure", "Peg_Chisel", "Peg_File", "Peg_Small_Wrench"):
        assert nm in boxes, nm

    # atlas packing
    rects = L.tile_rects()
    assert len(rects) == 35, len(rects)
    assert set(rects) == set(L.PART_BY_NAME), "tile set mismatch"
    for name, (x0, y0, x1, y1) in rects.items():
        assert 2 <= x0 < x1 <= L.ATLAS - 2, (name, x0, x1)
        assert 2 <= y0 < y1 <= L.ATLAS - 2, (name, y0, y1)
        assert x1 - x0 == L.TILE_PX[name], (name, x1 - x0, L.TILE_PX[name])
        want_h = max(24, int(round(L.TILE_PX[name] * L.UV_BAND[name])))
        assert y1 - y0 == want_h == L.TILE_H[name], (name, y1 - y0, want_h, L.TILE_H[name])
    names = sorted(rects)
    for i in range(len(names)):
        a = rects[names[i]]
        for j in range(i + 1, len(names)):
            b = rects[names[j]]
            sep = (a[2] + 2 <= b[0] or b[2] + 2 <= a[0] or
                   a[3] + 2 <= b[1] or b[3] + 2 <= a[1])
            assert sep, ("tile pad/overlap", names[i], names[j], a, b)

    # saved PNG luma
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
        if name in DARK_PARTS:
            assert tp >= 48.0, ("dark tile PIL luma min", name, tp)
        if tp < worst[0]:
            worst = (tp, tr, name)
    print("parts 35 tris %d bounds x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" %
          (tris, xmin, xmax, ymin, ymax, zmin, zmax))
    print("tiles 35 max_y %d PIL_min %d Rec709_min %.2f worst %s %.2f/%.2f" %
          (max(r[3] for r in rects.values()), pil_min, rec_min, worst[2], worst[0], worst[1]))
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()

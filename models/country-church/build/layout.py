"""# fixpass2-country-church-move-rear-window
Shared layout for country-church (spec models/specs/country-church.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_country_church.py (inside Blender).

15.0 x 22.0 x 12.0 m white clapboard country church, footprint re-centred on
x +-7.5, z +-11.0: cinder-block skirting y 0..0.6, flat-sided clapboard nave
10 x 5 x 16 (y 0.6..5.6), solid grey metal gable roof 11 x 3 x 17 resting on
the nave top (y 5.6..8.6, flat soffit, standing seams), white steeple on the
ridge at z -6.4 (tower base y 5.6..9.2, louvered belfry 9.2..10.6, octagonal
spire 10.6..11.5, cross finial 11.5..12.0), 3 solid stone steps (front
z -11.0..-7.5), shared-arch double door leaves butted at x 0 + threshold, 10
tall narrow windows (PosX_2 and Rear_1 boarded; Front/Rear across x, PosX/NegX
across z), blank sign board in front of 2 posts, and 2 kudzu masses hugging
the outside wall planes (rear +X/Z, front -X).
All 28 parts hull, 0 detail; building class ink 0.030 m; 5656 paint tris.

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct fan = 16k, oct flat = 16k - 4,
gable fan (n=10) = 20k, pent fan (n=5) = 10k.
  Base_Piers 180 (rect flat k=23), Nave_Body 920 (rect fan k=100, 12 mm laps + 4 door-frame + 6 corner/band boxes),
  Roof 736 (gable fan k=35 + 3 cap/gutter boxes), Steeple_Base 260 (rect flat k=33),
  Steeple_Belfry 240 (rect fan k=30), Steeple_Spire 140 (oct flat k=9),
  Steeple_Cross 36 (rect flat k=5), Steps_Lower 36 (rect flat k=5),
  Steps_Upper 36 (rect flat k=5), Steps_Landing 48 (rect fan k=6),
  Door_Leaf_L/R 150 each (pent fan k=15), Door_Threshold 28 (rect flat k=4),
  4 front/rear windows 224 each + 6 side windows 212 each = 2168 (rect fan k=25 + sill/lintel boxes), Sign_Board 60 (rect flat k=8),
  Sign_Post_L/R 28 each (rect flat k=4), Kudzu_Rear 380 (oct flat k=24),
  Kudzu_Front 320 (oct fan k=20). Total 5980 = spec budget exactly.
"""
import math

ATLAS = 1024
INK_T = 0.018
CLASS = "building"
PREFIX = "CountryChurch"
ROOT_NAME = "country-church"


def _pier_rings():
    r = [(0.0, 0.0)]
    for b in (0.075, 0.15, 0.225, 0.30, 0.375, 0.45, 0.525):
        r += [(b - 0.012, 0.0), (b, 0.04), (b + 0.012, 0.0)]
    r.append((0.60, 0.0))
    return r


R_PIERS = _pier_rings()
R_NAVE = [(round(0.6 + 5.0 * i / 99.0, 5), 0.012 if i % 2 else 0.0) for i in range(100)]


def _roof_rings():
    r = [(-8.0, 0.0)]
    for i in range(11):
        s = -6.4 + 1.4 * i
        r += [(round(s - 0.035, 4), 0.0), (round(s, 4), 0.012), (round(s + 0.035, 4), 0.0)]
    r.append((9.0, 0.0))
    return r


R_ROOF = _roof_rings()
R_STEEPLE_BASE = [(round(5.6 + 3.6 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.032) for i in range(33)]
R_BELFRY = [(round(9.2 + 1.4 * i / 29.0, 5), 0.0 if i % 2 == 0 else 0.045) for i in range(30)]
R_SPIRE = [(round(10.6 + 0.9 * f, 5), 0.0) for f in (0.0, 0.07, 0.18, 0.32, 0.48, 0.64, 0.79, 0.92, 1.0)]
S_SPIRE = [(s, s) for s in (1.0, 0.94, 0.84, 0.72, 0.60, 0.47, 0.34, 0.20, 0.10)]
R_CROSS = [(11.5, 0.0), (11.56, 0.0), (11.62, 0.02), (11.94, 0.02), (12.0, 0.0)]
R_STEP_LOWER = [(-2.3, 0.0), (-2.2, 0.03), (0.0, 0.0), (2.2, 0.03), (2.3, 0.0)]
R_STEP_UPPER = [(-2.1, 0.0), (-2.0, 0.03), (0.0, 0.0), (2.0, 0.03), (2.1, 0.0)]
R_LANDING = [(-2.0, 0.0), (-1.9, 0.03), (-0.7, 0.0), (0.7, 0.0), (1.9, 0.03), (2.0, 0.0)]
R_DOOR = [(-7.960, 0.085), (-7.948, 0.085), (-7.936, 0.072), (-7.924, 0.058),
          (-7.918, 0.0), (-7.900, 0.0), (-7.900, 0.012), (-7.860, 0.012),
          (-7.820, 0.012), (-7.820, 0.0), (-7.802, 0.0), (-7.796, 0.058),
          (-7.784, 0.072), (-7.772, 0.085), (-7.760, 0.085)]
R_THRESHOLD = [(-1.3, 0.0), (-1.2, 0.015), (1.2, 0.015), (1.3, 0.0)]


def _window_rings():
    """25 rings along y 1.90..4.70: rails, 6 glass panes and 5 muntin bars."""
    rings = [(1.90, 0.0), (2.00, 0.0), (2.02, 0.055)]
    y = 2.02
    for i in range(6):
        ytop = round(y + 0.35, 4)
        rings.append((ytop, 0.055))
        if i < 5:
            if i < 4:
                rings.append((round(ytop + 0.02, 4), 0.0))
                rings.append((round(ytop + 0.08, 4), 0.0))
                y = round(ytop + 0.10, 4)
            else:
                rings.append((round(ytop + 0.02, 4), 0.0))
                y = round(ytop + 0.04, 4)
            rings.append((y, 0.055))
    rings.append((4.58, 0.0))
    rings.append((4.70, 0.0))
    assert len(rings) == 25, len(rings)
    assert all(rings[j][0] <= rings[j + 1][0] for j in range(len(rings) - 1))
    return rings


R_WINDOW = _window_rings()
R_SIGN_BOARD = [(-3.32, 0.0), (-3.24, 0.0), (-3.22, 0.022), (-3.18, 0.028),
                (-2.06, 0.028), (-2.02, 0.022), (-2.00, 0.0), (-1.92, 0.0)]
R_SIGN_POST = [(0.0, 0.0), (0.04, 0.016), (0.96, 0.016), (1.0, 0.0)]


def _kudzu_rings(y0, y1, k, base, amp, full_i):
    rings, scales = [], []
    for i in range(k):
        t = round(y0 + (y1 - y0) * i / (k - 1.0), 5)
        f = i / (k - 1.0)
        s = base + amp * (math.sin(math.pi * f) ** 0.75)
        if i % 2 == 1:
            s *= 0.94
        if i == full_i:
            s = 1.0
        s = min(1.0, round(s, 4))
        rings.append((t, 0.0))
        scales.append((s, s))
    return rings, scales


R_KUDZU_REAR, S_KUDZU_REAR = _kudzu_rings(0.0, 4.0, 24, 0.90, 0.10, 11)
R_KUDZU_FRONT, S_KUDZU_FRONT = _kudzu_rings(0.0, 3.0, 20, 0.90, 0.10, 10)

WIN_R = (1.56, 3.06, 0.30)
WIN_S = (0.30, 2.90, 1.52)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ------------- CountryChurch_Paint (28 parts, 5620 tris; all hull) -------------
    ("Base_Piers", "Paint", (10.0, 0.6, 16.0), (0.0, 0.3, 0.5), "#8C7A64", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PIERS)),
    ("Nave_Body", "Paint", (10.16, 5.0, 16.79), (0.0, 3.1, 0.345), "#D6C3A3", 920, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_NAVE)),
    ("Roof", "Paint", (11.12, 3.18, 17.0), (0.0, 7.09, 0.5), "#8B939C", 736, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_ROOF)),
    ("Steeple_Base", "Paint", (3.2, 3.6, 3.2), (0.0, 7.4, -6.4), "#D6C3A3", 260, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEEPLE_BASE)),
    ("Steeple_Belfry", "Paint", (2.6, 1.4, 2.6), (0.0, 9.9, -6.4), "#D6C3A3", 240, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_BELFRY)),
    ("Steeple_Spire", "Paint", (1.8, 0.9, 1.8), (0.0, 11.05, -6.4), "#8B939C", 140, "prism",
     dict(axis="y", prof="oct", c=0.14, cap="flat", style="box", rings=R_SPIRE, scale=S_SPIRE)),
    ("Steeple_Cross", "Paint", (0.14, 0.5, 0.14), (0.0, 11.75, -6.4), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_CROSS)),
    ("Steps_Lower", "Paint", (4.6, 0.22, 1.0), (0.0, 0.11, -10.5), "#B4B2A6", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEP_LOWER)),
    ("Steps_Upper", "Paint", (4.2, 0.45, 1.04), (0.0, 0.225, -9.72), "#B4B2A6", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEP_UPPER)),
    ("Steps_Landing", "Paint", (4.0, 0.65, 1.74), (0.0, 0.325, -8.37), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_LANDING)),
    ("Door_Leaf_L", "Paint", (1.1, 2.6, 0.2), (-0.55, 1.98, -7.86), "#6A5040", 150, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", style="box", rings=R_DOOR)),
    ("Door_Leaf_R", "Paint", (1.1, 2.6, 0.2), (0.55, 1.98, -7.86), "#6A5040", 150, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", style="box", rings=R_DOOR, mirror=True)),
    ("Door_Threshold", "Paint", (2.6, 0.08, 0.25), (0.0, 0.64, -7.945), "#907060", 28, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_THRESHOLD)),
    ("Window_Front_L", "Paint", WIN_R, (-3.2, 3.33, -7.90), "#3B4A5A", 224, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_Front_R", "Paint", WIN_R, (3.2, 3.33, -7.90), "#3B4A5A", 224, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_NegX_1", "Paint", WIN_S, (-5.15, 3.25, -4.0), "#3B4A5A", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_NegX_2", "Paint", WIN_S, (-5.15, 3.25, 0.5), "#3B4A5A", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_NegX_3", "Paint", WIN_S, (-5.15, 3.25, 5.0), "#3B4A5A", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_PosX_1", "Paint", WIN_S, (5.15, 3.25, -4.0), "#3B4A5A", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_PosX_2", "Paint", WIN_S, (5.15, 3.25, 0.5), "#6A5040", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_PosX_3", "Paint", WIN_S, (5.15, 3.25, 5.0), "#3B4A5A", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_Rear_1", "Paint", WIN_R, (-2.4, 3.33, 8.65), "#6A5040", 224, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Window_Rear_2", "Paint", WIN_R, (1.0, 3.33, 8.65), "#3B4A5A", 224, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINDOW)),
    ("Sign_Board", "Paint", (1.4, 0.8, 0.14), (-2.62, 1.0, -8.35), "#6A5040", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SIGN_BOARD)),
    ("Sign_Post_L", "Paint", (0.14, 1.0, 0.14), (-3.15, 0.5, -8.21), "#6A5040", 28, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_SIGN_POST)),
    ("Sign_Post_R", "Paint", (0.14, 1.0, 0.14), (-2.1, 0.5, -8.21), "#6A5040", 28, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_SIGN_POST)),
    ("Kudzu_Rear", "Paint", (5.0, 4.0, 2.5), (5.0, 2.0, 9.75), "#5A7830", 380, "prism",
     dict(axis="y", prof="oct", c=0.42, cap="flat", style="box", rings=R_KUDZU_REAR, scale=S_KUDZU_REAR)),
    ("Kudzu_Front", "Paint", (2.5, 3.0, 3.0), (-6.25, 1.5, -2.0), "#5A7830", 320, "prism",
     dict(axis="y", prof="oct", c=0.42, cap="fan", style="box", rings=R_KUDZU_FRONT, scale=S_KUDZU_FRONT)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "CountryChurch_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]

TILE_PX = {
    "Base_Piers": 256, "Nave_Body": 256, "Roof": 256, "Kudzu_Rear": 256,
    "Steeple_Base": 192, "Steeple_Belfry": 192, "Steeple_Spire": 192, "Kudzu_Front": 192,
    "Window_Front_L": 192, "Window_Front_R": 192,
    "Sign_Board": 160, "Steps_Landing": 160,
    "Window_NegX_1": 128, "Window_NegX_2": 128, "Window_NegX_3": 128,
    "Window_PosX_1": 128, "Window_PosX_2": 128, "Window_PosX_3": 128,
    "Window_Rear_1": 128, "Window_Rear_2": 128,
    "Door_Leaf_L": 96, "Door_Leaf_R": 96, "Door_Threshold": 96, "Steeple_Cross": 96,
    "Steps_Lower": 96, "Steps_Upper": 96, "Sign_Post_L": 96, "Sign_Post_R": 96,
}


def tile_rects():
    """Shelf-pack the 28 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        s = TILE_PX[p[0]]
        if x + s > ATLAS - 2:
            x = 2
            y += row_h + 4
            row_h = 0
        rects[p[0]] = (x, y, x + s, y + s)
        x += s + 4
        row_h = max(row_h, s)
    if y + row_h > ATLAS:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    assert len(PARTS) == 28 and tot == 5980 and len(HULL_PARTS) == 28 and not DETAIL_PARTS
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))

"""# fixpass3-workbench-crafting-clean-atlas
Hand-painted 1024 px atlas for workbench-crafting (system Python + PIL).

35 rectangular face-band tiles (width = TILE_PX, height = max(24, round(width
x UV_BAND)), 2 px pad, no filler, no bleed strips, background mid tone
(112, 98, 80)). Clean paint only: 3 hard value bands plus crisp lines,
square nails/fasteners, flat concentric rings, crisp saw teeth and 1 rust
patch where needed. No hatching, wear, blob fields, scratches, smear marks or
concrete/wood grain dashes. Palette from the spec: timber #8B6B4A / #6A5040 /
#43332A, pale wood #907060 / #B98854, steel #56606A / #8B939C, sage #6E7048
/ #4E5434, cream #D6C3A3, warm lens #C9AA56, rust #A6512A, rope #B59E78,
canvas #7A8468. No readable text. Box UV v is normalised by UV_BAND in
build_workbench_crafting.py so the face band fills the rectangular tile.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "workbench-crafting-paint.png")

BG = (112, 98, 80)
DARK_PARTS = ["Vise_Body", "Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR", "Peg_Post_L", "Peg_Post_R"]


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.k = min(self.w, self.h) / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * max(0.6, self.k)))))

    def rect(self, u0, v0, u1, v1, c):
        xa, ya = self.P(min(u0, u1), min(v0, v1))
        xb, yb = self.P(max(u0, u1), max(v0, v1))
        xa = min(max(xa, self.x0), self.x1 - 1)
        ya = min(max(ya, self.y0), self.y1 - 1)
        xb = min(max(xb, self.x0), self.x1 - 1)
        yb = min(max(yb, self.y0), self.y1 - 1)
        self.d.rectangle([xa, ya, xb, yb], fill=c)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)


def bands_v(t, col, light, dark):
    """3 hard value bands stacked along v: light top, base mid, dark bottom."""
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)


def edge_lines(t, col, light, deep, lw=0.04):
    t.rect(0.0, 0.0, 1.0, lw, mix(col, light, 0.50))
    t.rect(0.0, 1.0 - lw, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, lw * 0.45, 1.0, deep)
    t.rect(1.0 - lw * 0.45, 0.0, 1.0, 1.0, deep)


def sq(t, cu, cv, ru, rv, c):
    t.rect(cu - ru, cv - rv, cu + ru, cv + rv, c)


def paint_bench_top(t, col):
    light = mix(col, H("#907060"), 0.55)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    rust = H("#A6512A")
    bands_v(t, col, light, dark)
    # 2 crisp plank joint lines along u
    for vv in (0.34, 0.67):
        t.rect(0.0, vv - 0.014, 1.0, vv + 0.014, deep)
        t.rect(0.0, vv + 0.014, 1.0, vv + 0.032, mix(col, light, 0.35))
    edge_lines(t, col, light, deep)
    # 4 square nail heads
    for (uu, vv) in ((0.12, 0.15), (0.88, 0.15), (0.12, 0.85), (0.88, 0.85)):
        sq(t, uu, vv, 0.016, 0.020, deep)
        sq(t, uu, vv, 0.007, 0.009, mix(col, (206, 190, 166), 0.50))
    # 1 crisp rust patch
    t.poly([(0.60, 0.50), (0.72, 0.48), (0.74, 0.64), (0.64, 0.72), (0.58, 0.62)], rust)
    t.line([(0.60, 0.50), (0.58, 0.62), (0.64, 0.72), (0.74, 0.64)], deep, 1.5)
    # 1 crisp saw cut
    t.line([(0.20, 0.50), (0.31, 0.52)], deep, 2.0)


def paint_pegboard(t, col):
    light = mix(col, H("#907060"), 0.40)
    dark = mix(col, H("#6A5040"), 0.50)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    bands_v(t, col, light, dark)
    # crisp frame lines (outer + one inner frame line)
    t.rect(0.0, 0.0, 1.0, 0.05, deep)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    t.rect(0.055, 0.11, 0.945, 0.13, deep)
    t.rect(0.055, 0.87, 0.945, 0.89, deep)
    t.rect(0.055, 0.11, 0.070, 0.89, deep)
    t.rect(0.930, 0.11, 0.945, 0.89, deep)
    # regular grid of small square hole dots
    for j in range(5):
        vv = 0.18 + j * 0.155
        for i in range(11):
            uu = 0.11 + i * 0.078
            t.rect(uu - 0.008, vv - 0.020, uu + 0.008, vv + 0.020, deep)
    # 2 square fasteners
    for uu in (0.12, 0.88):
        sq(t, uu, 0.075, 0.020, 0.040, mix(col, light, 0.35))
        sq(t, uu, 0.075, 0.010, 0.020, deep)


def paint_skateboard(t, col):
    light = H("#A8946F")
    dark = H("#6A5040")
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    grip = H("#43332A")
    truck = H("#56606A")
    wheel = H("#B59E78")
    bands_v(t, col, light, dark)
    # crisp grip band along one deck edge
    t.rect(0.0, 0.86, 1.0, 1.0, grip)
    t.rect(0.0, 0.86, 1.0, 0.885, mix(grip, light, 0.25))
    # crisp deck edge lines
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.012, 1.0, deep)
    t.rect(0.988, 0.0, 1.0, 1.0, deep)
    # 2 crisp truck bars with 4 flat wheels
    for tu in (0.27, 0.73):
        t.rect(tu - 0.018, 0.16, tu + 0.018, 0.84, truck)
        t.rect(tu - 0.008, 0.16, tu + 0.008, 0.84, mix(truck, (214, 220, 224), 0.35))
        for wu in (tu - 0.075, tu + 0.075):
            for wv in (0.10, 0.78):
                t.rect(wu - 0.035, wv, wu + 0.035, wv + 0.12, deep)
                t.rect(wu - 0.025, wv + 0.012, wu + 0.025, wv + 0.108, wheel)
    # 1 crisp grip band line
    t.rect(0.0, 0.84, 1.0, 0.86, deep)


def paint_lamp_shade(t, col):
    light = mix(col, (206, 212, 164), 0.42)
    dark = H("#4E5434")
    deep = mix(dark, (18, 24, 14), 0.55)
    warm = H("#C9AA56")
    cream = H("#D6C3A3")
    bands_v(t, col, light, dark)
    # 1 crisp warm lens band
    t.rect(0.0, 0.0, 1.0, 0.17, warm)
    t.rect(0.0, 0.0, 1.0, 0.055, mix(warm, cream, 0.55))
    # crisp rim line
    t.rect(0.0, 0.17, 1.0, 0.22, deep)
    t.rect(0.0, 0.22, 1.0, 0.245, mix(col, light, 0.35))
    # crisp vertical rib lines
    for uu in (0.12, 0.28, 0.44, 0.60, 0.76, 0.92):
        t.rect(uu - 0.009, 0.26, uu + 0.009, 0.95, mix(col, deep, 0.55))
        t.rect(uu + 0.009, 0.26, uu + 0.020, 0.95, mix(col, light, 0.35))
    edge_lines(t, col, light, deep)


def paint_lower_shelf(t, col):
    light = mix(col, H("#907060"), 0.45)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    dust = mix(H("#B59E78"), col, 0.35)
    bands_v(t, col, light, dark)
    # 2 crisp joint lines
    for vv in (0.34, 0.67):
        t.rect(0.0, vv - 0.022, 1.0, vv + 0.022, deep)
        t.rect(0.0, vv + 0.022, 1.0, vv + 0.050, mix(col, light, 0.30))
    edge_lines(t, col, light, deep)
    # 2 square fasteners
    for uu in (0.14, 0.86):
        sq(t, uu, 0.50, 0.030, 0.065, deep)
        sq(t, uu, 0.50, 0.015, 0.032, mix(col, (206, 190, 166), 0.50))
    # at most 1 crisp dust band
    t.rect(0.0, 0.89, 1.0, 1.0, dust)
    t.rect(0.0, 0.89, 1.0, 0.91, mix(dust, light, 0.35))


def paint_parts_bin(t, col):
    light = mix(col, H("#B59E78"), 0.45)
    dark = mix(col, H("#6A5040"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    cream = H("#D6C3A3")
    bands_v(t, col, light, dark)
    # 2 crisp plank joint lines along u
    for vv in (0.34, 0.67):
        t.rect(0.0, vv - 0.016, 1.0, vv + 0.016, deep)
        t.rect(0.0, vv + 0.016, 1.0, vv + 0.034, mix(col, light, 0.35))
    edge_lines(t, col, light, deep)
    # 1 crisp blank label rectangle (no text)
    t.rect(0.26, 0.36, 0.74, 0.66, cream)
    t.rect(0.26, 0.36, 0.74, 0.40, deep)
    t.rect(0.26, 0.62, 0.74, 0.66, deep)
    t.rect(0.26, 0.36, 0.29, 0.66, deep)
    t.rect(0.71, 0.36, 0.74, 0.66, deep)
    # 2 square nails
    for uu in (0.12, 0.88):
        sq(t, uu, 0.18, 0.022, 0.035, deep)
        sq(t, uu, 0.18, 0.010, 0.016, mix(col, cream, 0.50))


def paint_toolbox(t, col):
    light = mix(col, (206, 212, 164), 0.42)
    dark = H("#4E5434")
    deep = mix(dark, (18, 24, 14), 0.55)
    steel = H("#56606A")
    steel_l = mix(steel, (214, 220, 224), 0.45)
    rust = H("#A6512A")
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)
    # crisp lid seam line along u
    t.rect(0.0, 0.28, 1.0, 0.32, deep)
    t.rect(0.0, 0.32, 1.0, 0.345, mix(col, light, 0.35))
    # 2 crisp square latches
    for uu in (0.24, 0.76):
        sq(t, uu, 0.25, 0.035, 0.075, deep)
        sq(t, uu, 0.25, 0.022, 0.050, steel_l)
    # at most 1 crisp rust patch
    t.poly([(0.10, 0.62), (0.20, 0.58), (0.24, 0.74), (0.15, 0.82), (0.08, 0.74)], rust)
    t.line([(0.10, 0.62), (0.08, 0.74), (0.15, 0.82), (0.24, 0.74)], deep, 1.5)


def paint_apron(t, col):
    light = mix(col, H("#907060"), 0.45)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    steel_l = mix(H("#56606A"), (214, 220, 224), 0.45)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)
    # 1 crisp joint line
    t.rect(0.495, 0.0, 0.505, 1.0, deep)
    # 2 square fasteners
    for uu in (0.25, 0.75):
        sq(t, uu, 0.50, 0.035, 0.16, deep)
        sq(t, uu, 0.50, 0.020, 0.09, steel_l)


def paint_vise_body(t, col):
    light = mix(col, H("#907060"), 0.45)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    rust = H("#A6512A")
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)
    # crisp jaw/body seam lines
    for uu in (0.38, 0.64):
        t.rect(uu - 0.012, 0.0, uu + 0.012, 1.0, deep)
        t.rect(uu + 0.012, 0.0, uu + 0.030, 1.0, mix(col, light, 0.35))
    # at most 1 crisp rust patch
    t.poly([(0.72, 0.18), (0.86, 0.16), (0.88, 0.38), (0.78, 0.46), (0.70, 0.34)], rust)
    t.line([(0.72, 0.18), (0.70, 0.34), (0.78, 0.46), (0.88, 0.38)], deep, 1.5)


def paint_plans(t, col):
    light = mix(col, (240, 228, 204), 0.45)
    dark = mix(col, H("#A8946F"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep, 0.05)
    # 3 crisp straight palette lines
    for vv, cc in ((0.28, deep), (0.50, H("#A6512A")), (0.72, H("#6E7048"))):
        t.rect(0.08, vv - 0.018, 0.92, vv + 0.018, cc)
    # 1 crisp fold line
    t.rect(0.495, 0.0, 0.505, 1.0, deep)


def paint_rope(t, col):
    light = mix(col, (220, 200, 164), 0.45)
    dark = mix(col, H("#7C6A4E"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    bands_v(t, col, light, dark)
    # crisp flat concentric coil rings
    for rr, cc in ((0.38, deep), (0.32, light), (0.26, dark), (0.20, light),
                   (0.14, dark), (0.08, light), (0.035, deep)):
        t.ell(0.48, 0.50, rr, rr, cc)
    # 1 crisp end line
    t.rect(0.82, 0.14, 0.84, 0.86, deep)
    edge_lines(t, col, light, deep)


def paint_saw(t, col):
    light = mix(col, (214, 220, 224), 0.45)
    dark = H("#56606A")
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    handle = H("#43332A")
    rust = H("#A6512A")
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)
    # crisp blade edge
    t.rect(0.0, 0.30, 1.0, 0.35, deep)
    t.rect(0.0, 0.35, 1.0, 0.38, light)
    # crisp tooth row along one edge
    t.rect(0.28, 0.76, 1.0, 0.92, deep)
    for k in range(8):
        u0 = 0.30 + k * 0.085
        t.poly([(u0, 0.90), (u0 + 0.040, 0.72), (u0 + 0.075, 0.90)], deep)
    # crisp handle shape
    t.poly([(0.02, 0.22), (0.26, 0.22), (0.30, 0.42), (0.26, 0.78), (0.04, 0.78), (0.01, 0.52)], handle)
    t.rect(0.10, 0.36, 0.18, 0.64, mix(handle, (206, 190, 166), 0.35))
    # at most 1 crisp rust patch
    t.poly([(0.44, 0.38), (0.58, 0.36), (0.60, 0.54), (0.48, 0.60)], rust)
    t.line([(0.44, 0.38), (0.48, 0.60), (0.60, 0.54)], deep, 1.4)


def paint_tool(t, col, light, deep, band_col=None, band_u0=0.65, band_u1=1.0, face_col=None, face_u1=0.0):
    bands_v(t, col, light, deep)
    edge_lines(t, col, light, deep, 0.07)
    if face_col is not None:
        t.rect(0.0, 0.0, face_u1, 1.0, face_col)
        t.rect(face_u1 - 0.02, 0.0, face_u1, 1.0, deep)
    if band_col is not None:
        t.rect(band_u0, 0.0, band_u1, 1.0, band_col)
        t.rect(band_u0, 0.0, band_u0 + 0.025, 1.0, deep)


def paint_tool_steel(t, col, grip_col=None, face=False, face_col=None, band_col=None):
    light = mix(col, (214, 220, 224), 0.45)
    deep = mix(col, (18, 24, 28), 0.55)
    if face:
        paint_tool(t, col, light, deep, band_col=band_col, face_col=face_col, face_u1=0.22)
    else:
        paint_tool(t, col, light, deep, band_col=grip_col)


def paint_leg(t, col):
    light = mix(col, H("#907060"), 0.50)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep, 0.10)
    # 1 crisp joint line
    t.rect(0.45, 0.0, 0.48, 1.0, deep)
    # 1 crisp base band
    t.rect(0.0, 0.0, 0.12, 1.0, deep)
    t.rect(0.12, 0.0, 0.15, 1.0, mix(col, light, 0.35))


def paint_pegpost(t, col):
    light = mix(col, H("#907060"), 0.50)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep, 0.10)
    # 1 crisp joint line
    t.rect(0.50, 0.0, 0.53, 1.0, deep)
    # 1 crisp base band
    t.rect(0.0, 0.0, 0.14, 1.0, deep)
    t.rect(0.14, 0.0, 0.17, 1.0, mix(col, light, 0.35))


def paint_sage(t, col):
    light = mix(col, (206, 212, 164), 0.42)
    dark = H("#4E5434")
    deep = mix(dark, (18, 24, 14), 0.55)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)


def paint_steel(t, col):
    light = mix(col, (214, 220, 224), 0.45)
    dark = mix(col, (18, 24, 28), 0.55)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, dark)


def paint_lamp_base(t, col):
    paint_sage(t, col)
    deep = H("#2A1C14")
    t.rect(0.0, 0.86, 1.0, 1.0, deep)


def paint_lamp_arm(t, col):
    paint_sage(t, col)
    deep = mix(H("#4E5434"), (18, 24, 14), 0.55)
    t.rect(0.46, 0.0, 0.54, 1.0, deep)


def paint_lamp_joint(t, col):
    paint_steel(t, col)
    deep = mix(H("#56606A"), (18, 24, 28), 0.55)
    light = mix(H("#56606A"), (214, 220, 224), 0.45)
    t.ell(0.50, 0.50, 0.30, 0.30, deep)
    t.ell(0.50, 0.50, 0.21, 0.21, light)
    t.ell(0.50, 0.50, 0.10, 0.10, deep)


def paint_mug(t, col):
    light = mix(col, (248, 238, 218), 0.45)
    dark = mix(col, H("#A8946F"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    steel = mix(H("#56606A"), (214, 220, 224), 0.35)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)
    # 1 crisp rim line
    t.rect(0.0, 0.0, 0.14, 1.0, steel)
    t.rect(0.14, 0.0, 0.19, 1.0, deep)


def paint_toolbox_handle(t, col):
    paint_steel(t, col)
    deep = mix(H("#56606A"), (18, 24, 28), 0.55)
    t.rect(0.32, 0.0, 0.36, 1.0, deep)
    t.rect(0.64, 0.0, 0.68, 1.0, deep)


def paint_vise_jaw(t, col):
    paint_steel(t, col)
    deep = mix(H("#56606A"), (18, 24, 28), 0.55)
    light = mix(H("#56606A"), (214, 220, 224), 0.45)
    # crisp jaw line
    t.rect(0.44, 0.0, 0.48, 1.0, deep)
    t.rect(0.48, 0.0, 0.52, 1.0, light)
    # screw circle
    t.ell(0.69, 0.50, 0.17, 0.17, deep)
    t.ell(0.69, 0.50, 0.10, 0.10, light)


def paint_tape(t, col):
    light = mix(col, (244, 226, 164), 0.45)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    steel = mix(H("#56606A"), (214, 220, 224), 0.35)
    bands_v(t, col, light, deep)
    edge_lines(t, col, light, deep)
    # 1 crisp face band
    t.rect(0.34, 0.16, 0.66, 0.84, mix(col, (255, 246, 210), 0.35))
    t.rect(0.34, 0.16, 0.36, 0.84, deep)
    t.rect(0.64, 0.16, 0.66, 0.84, deep)
    # 2 square fasteners
    for uu in (0.20, 0.80):
        sq(t, uu, 0.50, 0.045, 0.15, deep)
        sq(t, uu, 0.50, 0.022, 0.075, steel)


def paint_hanging_apron(t, col):
    light = mix(col, (196, 204, 164), 0.40)
    dark = mix(col, H("#4E5434"), 0.45)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    bands_v(t, col, light, dark)
    edge_lines(t, col, light, deep)
    # 1 crisp pocket band
    t.rect(0.55, 0.14, 0.86, 0.86, mix(col, (206, 204, 164), 0.35))
    t.rect(0.55, 0.14, 0.86, 0.18, deep)
    t.rect(0.55, 0.82, 0.86, 0.86, deep)
    t.rect(0.55, 0.14, 0.585, 0.86, deep)
    t.rect(0.825, 0.14, 0.86, 0.86, deep)
    # crisp strap lines
    t.rect(0.0, 0.28, 0.20, 0.34, deep)
    t.rect(0.0, 0.66, 0.20, 0.72, deep)
    # 2 square fasteners
    for vv in (0.31, 0.69):
        sq(t, 0.17, vv, 0.035, 0.035, mix(H("#56606A"), (214, 220, 224), 0.45))
        sq(t, 0.17, vv, 0.016, 0.016, deep)


def paint_tile(name, rect):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect)
    if name == "Bench_Top":
        paint_bench_top(t, col)
    elif name == "Pegboard":
        paint_pegboard(t, col)
    elif name == "Skateboard":
        paint_skateboard(t, col)
    elif name == "Lamp_Shade":
        paint_lamp_shade(t, col)
    elif name == "Lower_Shelf":
        paint_lower_shelf(t, col)
    elif name == "Parts_Bin":
        paint_parts_bin(t, col)
    elif name == "Toolbox":
        paint_toolbox(t, col)
    elif name == "Apron_Front":
        paint_apron(t, col)
    elif name == "Hanging_Apron":
        paint_hanging_apron(t, col)
    elif name == "Vise_Body":
        paint_vise_body(t, col)
    elif name == "Plans_Paper":
        paint_plans(t, col)
    elif name == "Rope_Coil":
        paint_rope(t, col)
    elif name == "Saw":
        paint_saw(t, col)
    elif name == "Hammer_Head":
        paint_tool_steel(t, col, face=True, face_col=mix(col, (214, 220, 224), 0.45))
    elif name == "Hammer_Handle":
        paint_tool(t, col, mix(col, (238, 216, 172), 0.45), mix(col, (44, 30, 18), 0.62),
                   band_col=H("#6B4630"), band_u0=0.62, band_u1=1.0)
    elif name == "Wrench_1":
        paint_tool_steel(t, col, face=True, face_col=mix(col, (214, 220, 224), 0.45))
    elif name == "Wrench_2":
        paint_tool_steel(t, col, face=True, face_col=mix(col, (214, 220, 224), 0.45))
    elif name == "Pliers":
        paint_tool_steel(t, col, grip_col=H("#A6512A"))
    elif name == "Screwdriver":
        paint_tool(t, col, mix(col, (244, 226, 164), 0.45), mix(col, (44, 30, 18), 0.62),
                   band_col=mix(H("#8B939C"), (214, 220, 224), 0.45), band_u0=0.0, band_u1=0.45)
    elif name == "Tape_Measure":
        paint_tape(t, col)
    elif name in ("Peg_Chisel", "Peg_File"):
        paint_tool_steel(t, col, face=True, face_col=mix(col, (214, 220, 224), 0.45),
                         band_col=H("#907060"))
    elif name == "Peg_Small_Wrench":
        paint_tool_steel(t, col, face=True, face_col=mix(col, (214, 220, 224), 0.45))
    elif name in ("Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR"):
        paint_leg(t, col)
    elif name in ("Peg_Post_L", "Peg_Post_R"):
        paint_pegpost(t, col)
    elif name == "Lamp_Base":
        paint_lamp_base(t, col)
    elif name == "Lamp_Arm":
        paint_lamp_arm(t, col)
    elif name == "Lamp_Joint":
        paint_lamp_joint(t, col)
    elif name == "Mug":
        paint_mug(t, col)
    elif name == "Toolbox_Handle":
        paint_toolbox_handle(t, col)
    elif name == "Vise_Jaw":
        paint_vise_jaw(t, col)
    else:
        raise RuntimeError("no painter for " + name)


def luma601(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


def luma709(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def lift_rect(img, rect, floor):
    px = img.load()
    x0, y0, x1, y1 = rect
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y][:3]
            need = max(floor - luma601(r, g, b), floor - luma709(r, g, b))
            if need > 0:
                k = int(math.ceil(need))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def check_saved(path, rects):
    im = Image.open(path).convert("RGB")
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
    assert pil_min >= 44.5, ("saved PNG PIL luma min", pil_min)
    assert rec_min >= 44.0, ("saved PNG Rec.709 luma min", rec_min)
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
    return pil_min, rec_min, worst


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), BG)
    rects = L.tile_rects()
    assert len(rects) == 35, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name])
    n = lift_rect(IMG, (0, 0, L.ATLAS, L.ATLAS), 46.5)
    for name in DARK_PARTS:
        n += lift_rect(IMG, rects[name], 49.0)
    IMG.save(OUT, optimize=True)
    pil_min, rec_min, worst = check_saved(OUT, rects)
    print("LUMA_FLOOR lifted", n, "PIL min", pil_min, "Rec.709 min", round(rec_min, 2),
          "worst tile", worst[2], round(worst[0], 2), round(worst[1], 2))
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects),
          "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()

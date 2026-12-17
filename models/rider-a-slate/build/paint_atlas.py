"""# fixpass1-rider-a-slate-atlas
Paint the rider-a-slate 1024 px atlas (hand-painted Telltale-style tiles).

Run: python models/rider-a-slate-build/paint_atlas.py
Writes rider-a-slate-paint.png next to this file. Tiles are painted on their own
sub-image and pasted into the atlas, so no brush can bleed into a neighbour tile.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "rider-a-slate-paint.png"))

# ----------------------------------------------------------------- palette --
def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

P = dict(
    bg=H("6E6254"),
    cream=H("E8DFC8"), cream_l=H("F2EDE0"), cream_d=H("C4B899"), cream_dd=H("9E9278"),
    rust=H("C05A32"), rust_l=H("DC7C4E"), rust_d=H("8E3E22"), rust_dd=H("6B2D19"),
    sage=H("7A8565"), sage_l=H("9BA686"), sage_d=H("5B6650"), sage_dd=H("434C3B"),
    denim=H("5B6B7A"), denim_l=H("7F8F9E"), denim_d=H("3E4B58"), denim_dd=H("2C3742"),
    coal=H("2E2E2C"), coal_l=H("4C4C48"), coal_d=H("2A2A27"), coal_m=H("3A3A37"),
    hair=H("3B2E24"), hair_l=H("54412F"), hair_d=H("33271D"),
    skin=H("C99A72"), skin_l=H("E0B58C"), skin_d=H("A87A55"), skin_dd=H("7C5840"),
    eye=H("EFE8D6"), iris=H("3A2A1E"), mouth=H("8B5A44"),
    leather=H("8B6F4E"), leather_l=H("AE8E66"), leather_d=H("665038"), leather_dd=H("46351F"),
    gold=H("CC9B5B"), gold_d=H("94703C"), grey=H("6B6F6A"), grey_l=H("9A9E96"),
    offw=H("F2EDE0"), sole=H("2E2E2C"), sole_l=H("CFC8B6"), ink=H("3A2B21"),
)


def clampi(v, a, b):
    return a if v < a else b if v > b else v


class R:
    """Rect painter: coordinates are 0..1 inside the rect (v=0 top)."""

    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = [float(v) for v in rect]
        self.w = max(1.0, self.x1 - self.x0)
        self.h = max(1.0, self.y1 - self.y0)
        self.k = max(1.0, self.w / 110.0)
        self.rng = rng

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, col):
        self.d.rectangle([self.x0, self.y0, self.x1, self.y1], fill=col)

    def poly(self, pts, col):
        self.d.polygon([self.P(clampi(u, -0.02, 1.02), clampi(v, -0.02, 1.02)) for u, v in pts], fill=col)

    def rect(self, u0, v0, u1, v1, col):
        self.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], col)

    def line(self, pts, col, width=1.5):
        self.d.line([self.P(u, v) for u, v in pts], fill=col,
                    width=max(1, int(round(width * self.k))), joint="curve")

    def ell(self, cu, cv, ru, rv, col):
        x0, y0 = self.P(cu - ru, cv - rv)
        x1, y1 = self.P(cu + ru, cv + rv)
        self.d.ellipse([x0, y0, x1, y1], fill=col)

    def blob(self, cu, cv, ru, rv, col, n=9, jit=0.28):
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n + self.rng.uniform(-0.2, 0.2)
            q = 1.0 + self.rng.uniform(-jit, jit)
            pts.append((cu + math.cos(a) * ru * q, cv + math.sin(a) * rv * q))
        self.poly(pts, col)

    def brush(self, u, v, length, col, ang=0.0, width=2.0, bend=0.0, vscale=1.0):
        c, s = math.cos(ang), math.sin(ang)
        p0 = (u - c * length / 2, v - s * length / 2 * vscale)
        p1 = (u + bend * -s * 0.25, v + bend * c * 0.25)
        p2 = (u + c * length / 2, v + s * length / 2 * vscale)
        self.line([p0, p1, p2], col, width)

    def hatch(self, u0, v0, u1, v1, col, n, length=0.07, ang=-0.7, width=1.2, jitter=0.3):
        for _ in range(n):
            u = self.rng.uniform(u0, u1)
            v = self.rng.uniform(v0, v1)
            a = ang + self.rng.uniform(-jitter, jitter)
            ln = length * self.rng.uniform(0.6, 1.15)
            self.line([(u - math.cos(a) * ln / 2, v - math.sin(a) * ln / 2),
                       (u + math.cos(a) * ln / 2, v + math.sin(a) * ln / 2)], col, width)

    def stitch(self, p0, p1, col, dash=0.035, gap=0.03, width=1.2):
        u0, v0 = p0
        u1, v1 = p1
        du, dv = u1 - u0, v1 - v0
        dist = math.hypot(du, dv)
        if dist < 1e-6:
            return
        n = max(1, int(dist / (dash + gap)))
        for i in range(n + 1):
            a = i * (dash + gap) / dist
            b = min(1.0, a + dash / dist)
            if a >= 1.0:
                break
            self.line([(u0 + du * a, v0 + dv * a), (u0 + du * b, v0 + dv * b)], col, width)

    def wear(self, col, edges="tl", n=5, length=0.10, width=1.8):
        for e in edges:
            for _ in range(n):
                if e == "t":
                    self.brush(self.rng.uniform(0.05, 0.9), self.rng.uniform(0.01, 0.04),
                               length * self.rng.uniform(0.5, 1.1), col,
                               ang=self.rng.uniform(-0.15, 0.15), width=width)
                elif e == "l":
                    self.brush(self.rng.uniform(0.02, 0.05), self.rng.uniform(0.08, 0.9),
                               length * self.rng.uniform(0.5, 1.1), col,
                               ang=self.rng.uniform(1.3, 1.7), width=width)
                elif e == "b":
                    self.brush(self.rng.uniform(0.08, 0.92), self.rng.uniform(0.96, 0.99),
                               length * self.rng.uniform(0.5, 1.0), col,
                               ang=self.rng.uniform(-0.12, 0.12), width=width)
                elif e == "r":
                    self.brush(self.rng.uniform(0.95, 0.98), self.rng.uniform(0.08, 0.9),
                               length * self.rng.uniform(0.5, 1.0), col,
                               ang=self.rng.uniform(1.35, 1.75), width=width)


def fabric(r, base, light, dark, nl=3, nd=3, strokes=7, ang_spread=0.5):
    rng = r.rng
    r.fill(base)
    for _ in range(nl):
        r.blob(rng.uniform(0.15, 0.85), rng.uniform(0.12, 0.88),
               rng.uniform(0.10, 0.26), rng.uniform(0.05, 0.14), light, n=8, jit=0.35)
    for _ in range(nd):
        r.blob(rng.uniform(0.12, 0.88), rng.uniform(0.18, 0.92),
               rng.uniform(0.07, 0.20), rng.uniform(0.04, 0.11), dark, n=8, jit=0.35)
    for _ in range(strokes):
        u, v = rng.uniform(0.08, 0.86), rng.uniform(0.08, 0.9)
        ang = rng.uniform(-ang_spread, ang_spread) if rng.random() < 0.72 else rng.uniform(1.2, 1.9)
        col = rng.choice([light, dark, base, light if rng.random() < 0.5 else dark])
        r.brush(u, v, rng.uniform(0.07, 0.17), col, ang=ang, width=rng.uniform(1.4, 2.6))


# ============================================================== part art ====
def paint_head(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["skin"], P["skin_l"], P["skin_d"], nl=3, nd=2, strokes=5)
    # jaw shadow and cheek light
    r.poly([(0.12, 0.80), (0.5, 0.74), (0.88, 0.80), (0.86, 0.99), (0.14, 0.99)], P["skin_d"])
    r.blob(0.28, 0.52, 0.13, 0.07, P["skin_l"], n=7)
    r.blob(0.72, 0.52, 0.13, 0.07, P["skin_l"], n=7)
    # ears hint at the sides
    r.ell(0.03, 0.50, 0.03, 0.08, P["skin_d"])
    r.ell(0.97, 0.50, 0.03, 0.08, P["skin_d"])
    # brows
    r.brush(0.34, 0.355, 0.17, P["hair"], ang=-0.10, width=3.0)
    r.brush(0.66, 0.355, 0.17, P["hair"], ang=0.10, width=3.0)
    # eyes: whites, iris, upper lid
    for cu in (0.35, 0.65):
        r.blob(cu, 0.425, 0.085, 0.045, P["eye"], n=8, jit=0.12)
        r.ell(cu + 0.008, 0.428, 0.034, 0.036, P["iris"])
        r.ell(cu - 0.004, 0.418, 0.010, 0.010, P["eye"])
        r.line([(cu - 0.085, 0.405), (cu, 0.386), (cu + 0.085, 0.405)], P["ink"], 2.4)
    # nose: bridge light + shadow
    r.line([(0.51, 0.44), (0.50, 0.56), (0.47, 0.60)], P["skin_d"], 1.8)
    r.brush(0.50, 0.50, 0.10, P["skin_l"], ang=1.5, width=2.0)
    r.ell(0.47, 0.605, 0.022, 0.014, P["skin_dd"])
    r.ell(0.55, 0.605, 0.022, 0.014, P["skin_dd"])
    # mouth: slight smile
    r.line([(0.38, 0.715), (0.50, 0.735), (0.62, 0.715)], P["mouth"], 2.6)
    r.line([(0.40, 0.748), (0.50, 0.758), (0.60, 0.748)], P["skin_d"], 1.6)
    r.hatch(0.1, 0.80, 0.9, 0.97, P["skin_dd"], 9, length=0.08, ang=0.15, width=1.2)
    r.wear(P["skin_l"], "tl", n=4)
    # side rects: ear + sideburn
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["skin"])
        s.blob(0.5, 0.36, 0.30, 0.10, P["skin_l"], n=7)
        s.ell(0.52, 0.48, 0.22, 0.24, P["skin_d"])
        s.ell(0.52, 0.50, 0.10, 0.14, P["skin_dd"])
        s.poly([(0.3, 0.0), (0.72, 0.0), (0.62, 0.25), (0.36, 0.22)], P["hair"])
        s.hatch(0.1, 0.72, 0.9, 0.98, P["skin_dd"], 4, length=0.3)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["skin_d"])
    b.blob(0.5, 0.4, 0.3, 0.2, P["hair"])
    b.hatch(0.1, 0.5, 0.9, 0.95, P["skin_dd"], 10, length=0.2, ang=1.5)
    t = R(ImageDraw.Draw(tile), rects["top"], rng)
    t.fill(P["hair"])
    t.hatch(0.1, 0.2, 0.9, 0.8, P["hair_l"], 5, length=0.3, ang=0.1)


def paint_hair(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["hair"], P["hair_l"], P["hair_d"], nl=4, nd=4, strokes=10, ang_spread=0.9)
    for _ in range(7):  # lock strokes
        u = rng.uniform(0.1, 0.85)
        r.brush(u, rng.uniform(0.15, 0.8), rng.uniform(0.10, 0.22), P["hair_l"] if rng.random() < 0.5 else P["hair_d"],
                ang=1.45 + rng.uniform(-0.25, 0.25), width=2.4, bend=rng.uniform(-0.1, 0.1))
    r.wear(P["hair_l"], "t", n=4, width=2.4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["hair"], P["hair_l"], P["hair_d"], nl=3, nd=3, strokes=8, ang_spread=0.9)
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["hair"], P["hair_l"], P["hair_d"], nl=2, nd=2, strokes=4, ang_spread=0.9)


def paint_neck(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["skin"], P["skin_l"], P["skin_d"], nl=2, nd=2, strokes=4)
    r.rect(0.0, 0.0, 1.0, 0.22, P["skin_d"])  # shadow under jaw
    r.hatch(0.08, 0.05, 0.92, 0.24, P["skin_dd"], 6, length=0.2, ang=0.1)
    r.hatch(0.1, 0.72, 0.9, 0.95, P["skin_d"], 5, length=0.2, ang=0.0)
    for key in ("back", "left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["skin_d"] if key != "top" else P["skin"])
        s.hatch(0.1, 0.2, 0.9, 0.8, P["skin_dd"], 4, length=0.3, ang=0.2)


def paint_torso_shirt(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["cream"], P["cream_l"], P["cream_d"], nl=3, nd=2, strokes=8)
    # open jacket lapel bands on both sides (rust trim + shadow)
    r.poly([(0.0, 0.0), (0.15, 0.0), (0.11, 0.5), (0.15, 1.0), (0.0, 1.0)], P["cream_d"])
    r.poly([(0.85, 0.0), (1.0, 0.0), (1.0, 1.0), (0.85, 1.0), (0.89, 0.5)], P["cream_d"])
    r.line([(0.15, 0.0), (0.11, 0.5), (0.15, 1.0)], P["rust"], 3.2)
    r.line([(0.85, 0.0), (0.89, 0.5), (0.85, 1.0)], P["rust"], 3.2)
    r.line([(0.162, 0.02), (0.124, 0.5), (0.162, 0.98)], P["ink"], 1.4)
    r.line([(0.862, 0.02), (0.876, 0.5), (0.862, 0.98)], P["ink"], 1.4)
    r.stitch((0.165, 0.04), (0.132, 0.48), P["cream_l"], dash=0.02, gap=0.03, width=1.4)
    # tee folds
    for cu, cv, ln, ang in ((0.42, 0.62, 0.20, 0.35), (0.55, 0.78, 0.18, -0.3), (0.66, 0.55, 0.15, 0.2)):
        r.brush(cu, cv, ln, P["cream_d"], ang=ang, width=2.2)
        r.brush(cu + 0.02, cv - 0.03, ln * 0.8, P["cream_l"], ang=ang, width=2.0)
    # chest sling: character's left shoulder (-X = u 0.15) to right hip (u 0.82)
    r.line([(0.16, 0.0), (0.36, 0.36), (0.60, 0.70), (0.82, 1.0)], P["ink"], 7.5)
    r.line([(0.17, 0.0), (0.37, 0.36), (0.61, 0.70), (0.83, 1.0)], P["coal_l"], 2.0)
    r.stitch((0.21, 0.10), (0.70, 0.86), P["grey"], dash=0.02, gap=0.05, width=1.4)
    # sling buckle mid-chest
    r.poly([(0.40, 0.40), (0.47, 0.47), (0.43, 0.53), (0.36, 0.46)], P["gold"])
    r.poly([(0.41, 0.43), (0.44, 0.47), (0.42, 0.50), (0.39, 0.46)], P["gold_d"])
    # tee hem shadow
    r.rect(0.0, 0.94, 1.0, 1.0, P["cream_dd"])
    r.hatch(0.1, 0.86, 0.9, 0.97, P["cream_dd"], 6, length=0.12, ang=0.05)
    r.hatch(0.55, 0.62, 0.95, 0.9, P["cream_d"], 7, length=0.07, ang=-0.7)
    r.wear(P["cream_l"], "t", n=4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["cream_d"], P["cream"], P["cream_dd"], nl=2, nd=3, strokes=6)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["cream"], P["cream_l"], P["cream_d"], nl=1, nd=2, strokes=3)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["cream_d"])


def paint_jacket_body(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["cream"], P["cream_l"], P["cream_d"], nl=4, nd=3, strokes=10)
    # rust shoulder yoke on both shoulders (front)
    r.poly([(0.0, 0.0), (0.34, 0.0), (0.26, 0.13), (0.0, 0.24)], P["rust"])
    r.poly([(1.0, 0.0), (0.66, 0.0), (0.74, 0.13), (1.0, 0.24)], P["rust"])
    r.line([(0.0, 0.25), (0.27, 0.14), (0.35, 0.0)], P["ink"], 2.2)
    r.line([(1.0, 0.25), (0.73, 0.14), (0.65, 0.0)], P["ink"], 2.2)
    r.hatch(0.02, 0.02, 0.25, 0.2, P["rust_d"], 7, length=0.06, ang=0.4)
    r.hatch(0.75, 0.02, 0.98, 0.2, P["rust_d"], 7, length=0.06, ang=-0.4)
    # sage collar hint at the top centre
    r.poly([(0.36, 0.0), (0.64, 0.0), (0.58, 0.09), (0.42, 0.09)], P["sage"])
    r.line([(0.36, 0.0), (0.42, 0.09), (0.5, 0.05), (0.58, 0.09), (0.64, 0.0)], P["sage_dd"], 1.8)
    # centre opening seam + zip edge
    r.line([(0.50, 0.10), (0.50, 1.0)], P["cream_dd"], 2.4)
    r.stitch((0.47, 0.12), (0.47, 0.97), P["rust"], dash=0.015, gap=0.045, width=1.6)
    # pocket slashes low front
    r.line([(0.16, 0.72), (0.36, 0.82)], P["ink"], 2.6)
    r.line([(0.84, 0.72), (0.64, 0.82)], P["ink"], 2.6)
    r.stitch((0.17, 0.76), (0.35, 0.85), P["cream_l"], dash=0.03, gap=0.03, width=1.4)
    r.stitch((0.83, 0.76), (0.65, 0.85), P["cream_l"], dash=0.03, gap=0.03, width=1.4)
    # worn patch + crease folds
    r.poly([(0.20, 0.34), (0.33, 0.32), (0.34, 0.47), (0.21, 0.49)], P["cream_l"])
    r.stitch((0.20, 0.34), (0.33, 0.32), P["cream_dd"], dash=0.02, gap=0.025)
    for cu, cv, ln, ang in ((0.62, 0.40, 0.22, 0.25), (0.68, 0.62, 0.22, -0.25), (0.4, 0.6, 0.18, 0.1)):
        r.brush(cu, cv, ln, P["cream_d"], ang=ang, width=2.6)
    r.rect(0.0, 0.93, 1.0, 1.0, P["cream_dd"])
    r.hatch(0.55, 0.2, 0.98, 0.9, P["cream_d"], 10, length=0.08, ang=-0.65)
    r.wear(P["cream_l"], "tlb", n=4)
    # back: big rust yoke, centre seam, patches
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["cream"], P["cream_l"], P["cream_d"], nl=3, nd=3, strokes=8)
    b.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.20), (0.78, 0.26), (0.5, 0.22), (0.22, 0.26), (0.0, 0.20)], P["rust"])
    b.line([(0.0, 0.21), (0.22, 0.27), (0.5, 0.23), (0.78, 0.27), (1.0, 0.21)], P["ink"], 2.4)
    b.line([(0.5, 0.23), (0.5, 1.0)], P["cream_dd"], 2.2)
    b.hatch(0.04, 0.02, 0.96, 0.2, P["rust_d"], 12, length=0.07, ang=0.25)
    b.poly([(0.14, 0.62), (0.30, 0.60), (0.32, 0.76), (0.16, 0.78)], P["sage"])
    b.stitch((0.14, 0.62), (0.30, 0.60), P["sage_dd"], dash=0.02, gap=0.03)
    b.stitch((0.30, 0.60), (0.32, 0.76), P["sage_dd"], dash=0.02, gap=0.03)
    b.hatch(0.08, 0.32, 0.95, 0.95, P["cream_d"], 10, length=0.08, ang=0.6)
    b.wear(P["cream_l"], "t", n=4)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["cream"], P["cream_l"], P["cream_d"], nl=2, nd=2, strokes=4)
        s.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.24), (0.0, 0.24)], P["rust"])
        s.line([(0.0, 0.25), (1.0, 0.25)], P["ink"], 1.8)
        s.hatch(0.05, 0.5, 0.95, 0.95, P["cream_d"], 5, length=0.07)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["rust"] if key == "top" else P["cream_dd"])


def paint_jacket_collar(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["rust"], P["rust_l"], P["rust_d"], nl=3, nd=3, strokes=7)
    r.line([(0.0, 0.12), (1.0, 0.12)], P["ink"], 2.4)
    r.stitch((0.05, 0.20), (0.95, 0.20), P["cream_l"], dash=0.04, gap=0.035, width=1.4)
    r.line([(0.5, 0.12), (0.5, 1.0)], P["rust_dd"], 2.2)
    r.hatch(0.05, 0.5, 0.95, 0.95, P["rust_dd"], 8, length=0.12, ang=0.2)
    r.wear(P["cream_l"], "t", n=4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["rust_d"], P["rust"], P["rust_dd"], nl=2, nd=3, strokes=6)
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["rust_d"], P["rust"], P["rust_dd"], nl=1, nd=2, strokes=3)


def paint_rust_panel(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["rust"], P["rust_l"], P["rust_d"], nl=2, nd=2, strokes=4)
    r.stitch((0.10, 0.10), (0.90, 0.10), P["cream_l"], dash=0.05, gap=0.04, width=1.6)
    r.stitch((0.10, 0.90), (0.90, 0.90), P["cream_l"], dash=0.05, gap=0.04, width=1.6)
    r.stitch((0.10, 0.10), (0.10, 0.90), P["cream_l"], dash=0.05, gap=0.04, width=1.6)
    r.stitch((0.90, 0.10), (0.90, 0.90), P["cream_l"], dash=0.05, gap=0.04, width=1.6)
    r.ell(0.5, 0.5, 0.09, 0.20, P["gold"])
    r.ell(0.5, 0.5, 0.045, 0.10, P["gold_d"])
    r.hatch(0.12, 0.2, 0.9, 0.88, P["rust_dd"], 6, length=0.12, ang=0.6)
    r.wear(P["cream_l"], "t", n=3, width=2.2)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["rust_d"], P["rust"], P["rust_dd"], nl=1, nd=2, strokes=3)
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["rust_d"])
        s.hatch(0.1, 0.1, 0.9, 0.9, P["rust_dd"], 3, length=0.4, ang=0.2)


def paint_sleeve_upper(tile, rects, rng):
    # L sleeve: u=0 elbow end, u=1 shoulder end
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["cream"], P["cream_l"], P["cream_d"], nl=3, nd=2, strokes=9, ang_spread=0.35)
    r.poly([(0.76, 0.0), (1.0, 0.0), (1.0, 1.0), (0.76, 1.0)], P["rust"])
    r.line([(0.76, 0.0), (0.76, 1.0)], P["ink"], 2.6)
    r.hatch(0.78, 0.04, 0.99, 0.96, P["rust_d"], 10, length=0.10, ang=1.4)
    r.stitch((0.80, 0.04), (0.80, 0.96), P["cream_l"], dash=0.04, gap=0.04, width=1.4)
    # elbow wear + crease folds
    r.hatch(0.02, 0.1, 0.26, 0.92, P["cream_dd"], 8, length=0.10, ang=1.2)
    for cu, ang in ((0.36, 0.5), (0.52, -0.4), (0.64, 0.3)):
        r.brush(cu, rng.uniform(0.3, 0.7), 0.24, P["cream_d"], ang=ang + 1.3, width=2.4)
        r.brush(cu + 0.03, rng.uniform(0.3, 0.6), 0.18, P["cream_l"], ang=ang + 1.3, width=2.0)
    r.wear(P["cream_l"], "tb", n=5)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["cream_d"], P["cream"], P["cream_dd"], nl=2, nd=3, strokes=7, ang_spread=0.35)
    b.poly([(0.76, 0.0), (1.0, 0.0), (1.0, 1.0), (0.76, 1.0)], P["rust_d"])
    b.line([(0.76, 0.0), (0.76, 1.0)], P["ink"], 2.4)
    t = R(ImageDraw.Draw(tile), rects["top"], rng)
    fabric(t, P["cream"], P["cream_l"], P["cream_d"], nl=1, nd=2, strokes=4, ang_spread=0.3)
    t.poly([(0.76, 0.0), (1.0, 0.0), (1.0, 1.0), (0.76, 1.0)], P["rust"])
    bo = R(ImageDraw.Draw(tile), rects["bottom"], rng)
    fabric(bo, P["cream_d"], P["cream"], P["cream_dd"], nl=1, nd=2, strokes=4, ang_spread=0.3)
    bo.poly([(0.76, 0.0), (1.0, 0.0), (1.0, 1.0), (0.76, 1.0)], P["rust_d"])
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["cream_d"])
        s.hatch(0.1, 0.1, 0.9, 0.9, P["cream_dd"], 4, length=0.3)


def paint_sleeve_fore(tile, rects, rng):
    # L forearm: u=0 wrist end (cuff), u=1 elbow end
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["cream"], P["cream_l"], P["cream_d"], nl=3, nd=2, strokes=8, ang_spread=0.35)
    r.poly([(0.0, 0.0), (0.20, 0.0), (0.20, 1.0), (0.0, 1.0)], P["rust"])
    r.line([(0.20, 0.0), (0.20, 1.0)], P["ink"], 2.6)
    r.hatch(0.01, 0.06, 0.19, 0.94, P["rust_d"], 7, length=0.09, ang=1.4)
    r.stitch((0.165, 0.04), (0.165, 0.96), P["cream_l"], dash=0.035, gap=0.035, width=1.4)
    # sage elbow patch + stitches
    r.poly([(0.66, 0.30), (0.90, 0.32), (0.88, 0.56), (0.64, 0.54)], P["sage"])
    r.stitch((0.66, 0.30), (0.90, 0.32), P["sage_dd"], dash=0.03, gap=0.025, width=1.4)
    r.stitch((0.90, 0.32), (0.88, 0.56), P["sage_dd"], dash=0.03, gap=0.025, width=1.4)
    r.stitch((0.88, 0.56), (0.64, 0.54), P["sage_dd"], dash=0.03, gap=0.025, width=1.4)
    r.stitch((0.64, 0.54), (0.66, 0.30), P["sage_dd"], dash=0.03, gap=0.025, width=1.4)
    r.hatch(0.66, 0.32, 0.89, 0.55, P["sage_d"], 5, length=0.07, ang=0.5)
    for cu, ang in ((0.36, 0.4), (0.50, -0.3)):
        r.brush(cu, rng.uniform(0.3, 0.7), 0.22, P["cream_d"], ang=ang + 1.35, width=2.4)
    r.wear(P["cream_l"], "tb", n=5)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["cream_d"], P["cream"], P["cream_dd"], nl=2, nd=3, strokes=7, ang_spread=0.35)
    b.poly([(0.0, 0.0), (0.20, 0.0), (0.20, 1.0), (0.0, 1.0)], P["rust_d"])
    b.line([(0.20, 0.0), (0.20, 1.0)], P["ink"], 2.4)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["cream"], P["cream_l"], P["cream_d"], nl=1, nd=2, strokes=4, ang_spread=0.3)
        s.poly([(0.0, 0.0), (0.20, 0.0), (0.20, 1.0), (0.0, 1.0)], P["rust"])
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["cream_d"])
        s.hatch(0.1, 0.1, 0.9, 0.9, P["cream_dd"], 4, length=0.3)


def paint_glove(tile, rects, rng):
    # L glove: u=0 fingertips, u=1 wrist
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["coal"], P["coal_m"], P["coal_d"], nl=2, nd=2, strokes=5)
    # bare fingers at the outer end
    r.poly([(0.0, 0.10), (0.30, 0.16), (0.30, 0.84), (0.0, 0.90)], P["skin"])
    for v in (0.28, 0.50, 0.72):
        r.line([(0.01, v), (0.29, v + 0.02)], P["skin_dd"], 2.0)
    r.line([(0.30, 0.14), (0.30, 0.86)], P["ink"], 2.4)
    r.poly([(0.30, 0.16), (0.33, 0.16), (0.33, 0.84), (0.30, 0.84)], P["coal_l"])
    # knuckle guard + tan leather cuff
    r.poly([(0.40, 0.18), (0.52, 0.14), (0.52, 0.86), (0.40, 0.82)], P["coal_m"])
    r.stitch((0.40, 0.20), (0.40, 0.80), P["grey"], dash=0.05, gap=0.04, width=1.4)
    r.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 1.0), (0.80, 1.0)], P["leather"])
    r.line([(0.80, 0.0), (0.80, 1.0)], P["ink"], 2.2)
    r.stitch((0.86, 0.06), (0.86, 0.94), P["leather_l"], dash=0.06, gap=0.04, width=1.4)
    r.hatch(0.32, 0.2, 0.78, 0.9, P["coal_d"], 8, length=0.10, ang=1.3)
    t = R(ImageDraw.Draw(tile), rects["top"], rng)
    fabric(t, P["coal"], P["coal_m"], P["coal_d"], nl=1, nd=2, strokes=4)
    t.poly([(0.0, 0.12), (0.30, 0.16), (0.30, 0.84), (0.0, 0.88)], P["skin"])
    for v in (0.32, 0.52, 0.72):
        t.line([(0.01, v), (0.29, v + 0.02)], P["skin_dd"], 2.0)
    t.line([(0.30, 0.14), (0.30, 0.86)], P["ink"], 2.2)
    t.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 1.0), (0.80, 1.0)], P["leather"])
    for key in ("bottom", "back"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["coal_d"], P["coal_m"], P["coal_d"], nl=1, nd=2, strokes=3)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["skin_d"] if key == "left" else P["coal_d"])
        s.hatch(0.1, 0.1, 0.9, 0.9, P["coal"], 3, length=0.3)


def paint_jeans_waist(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["denim"], P["denim_l"], P["denim_d"], nl=3, nd=3, strokes=8)
    # waistband + belt loops
    r.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.13), (0.0, 0.13)], P["denim_d"])
    r.line([(0.0, 0.13), (1.0, 0.13)], P["ink"], 2.2)
    for u in (0.14, 0.36, 0.64, 0.86):
        r.rect(u - 0.03, 0.0, u + 0.03, 0.17, P["denim"])
        r.line([(u - 0.03, 0.0), (u - 0.03, 0.17)], P["ink"], 1.6)
        r.line([(u + 0.03, 0.0), (u + 0.03, 0.17)], P["ink"], 1.6)
    # fly + front pocket arcs + rivets
    r.line([(0.50, 0.14), (0.48, 0.55), (0.52, 0.80)], P["denim_dd"], 2.4)
    r.stitch((0.55, 0.16), (0.53, 0.66), P["denim_l"], dash=0.03, gap=0.035, width=1.4)
    r.line([(0.06, 0.14), (0.20, 0.34), (0.42, 0.20)], P["ink"], 2.4)
    r.line([(0.94, 0.14), (0.80, 0.34), (0.58, 0.20)], P["ink"], 2.4)
    r.stitch((0.08, 0.17), (0.21, 0.31), P["denim_l"], dash=0.025, gap=0.03, width=1.3)
    r.stitch((0.92, 0.17), (0.79, 0.31), P["denim_l"], dash=0.025, gap=0.03, width=1.3)
    r.ell(0.21, 0.32, 0.025, 0.025, P["gold"])
    r.ell(0.79, 0.32, 0.025, 0.025, P["gold"])
    r.hatch(0.08, 0.5, 0.95, 0.95, P["denim_dd"], 9, length=0.10, ang=0.25)
    r.wear(P["denim_l"], "t", n=4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["denim"], P["denim_l"], P["denim_d"], nl=2, nd=3, strokes=7)
    b.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.11), (0.0, 0.11)], P["denim_d"])
    b.line([(0.0, 0.11), (1.0, 0.11)], P["ink"], 2.0)
    for u in (0.22, 0.78):
        b.poly([(u - 0.16, 0.30), (u + 0.16, 0.30), (u + 0.16, 0.56), (u, 0.64), (u - 0.16, 0.56)], P["denim_d"])
        b.stitch((u - 0.16, 0.30), (u + 0.16, 0.30), P["denim_l"], dash=0.025, gap=0.03, width=1.3)
        b.stitch((u + 0.16, 0.30), (u + 0.16, 0.56), P["denim_l"], dash=0.025, gap=0.03, width=1.3)
    b.line([(0.5, 0.11), (0.5, 1.0)], P["denim_dd"], 2.2)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["denim"], P["denim_l"], P["denim_d"], nl=1, nd=2, strokes=3)
        s.line([(0.5, 0.1), (0.5, 0.9)], P["denim_dd"], 1.8)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["denim_d"] if key == "bottom" else P["denim"])


def paint_jeans_thigh(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["denim"], P["denim_l"], P["denim_d"], nl=4, nd=3, strokes=10, ang_spread=0.3)
    # side seam + top crease folds
    r.line([(0.92, 0.0), (0.90, 0.5), (0.93, 1.0)], P["denim_dd"], 2.4)
    r.stitch((0.88, 0.02), (0.87, 0.4), P["denim_l"], dash=0.025, gap=0.035, width=1.4)
    for cu, ang in ((0.34, 0.7), (0.58, 0.6)):
        r.brush(cu, 0.14, 0.26, P["denim_d"], ang=ang * 0.4, width=2.6)
        r.brush(cu + 0.02, 0.18, 0.20, P["denim_l"], ang=ang * 0.4, width=2.0)
    # faded wash patch upper thigh + scuffs
    r.blob(0.44, 0.42, 0.22, 0.13, P["denim_l"], n=9, jit=0.3)
    r.hatch(0.2, 0.34, 0.66, 0.50, P["denim_d"], 6, length=0.07, ang=0.5)
    # sage knee patch low front with dark stitches
    r.poly([(0.28, 0.70), (0.66, 0.68), (0.68, 0.90), (0.30, 0.92)], P["sage"])
    r.hatch(0.30, 0.71, 0.66, 0.90, P["sage_d"], 7, length=0.07, ang=0.4)
    r.stitch((0.28, 0.70), (0.66, 0.68), P["sage_dd"], dash=0.035, gap=0.03, width=1.6)
    r.stitch((0.66, 0.68), (0.68, 0.90), P["sage_dd"], dash=0.035, gap=0.03, width=1.6)
    r.stitch((0.68, 0.90), (0.30, 0.92), P["sage_dd"], dash=0.035, gap=0.03, width=1.6)
    r.stitch((0.30, 0.92), (0.28, 0.70), P["sage_dd"], dash=0.035, gap=0.03, width=1.6)
    r.line([(0.46, 0.70), (0.47, 0.90)], P["sage_l"], 2.0)
    r.hatch(0.1, 0.9, 0.9, 0.98, P["denim_dd"], 6, length=0.08, ang=0.1)
    r.wear(P["denim_l"], "tl", n=4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["denim_d"], P["denim"], P["denim_dd"], nl=2, nd=3, strokes=8, ang_spread=0.3)
    b.line([(0.5, 0.69), (0.5, 0.92)], P["denim_dd"], 2.2)  # knee crease
    b.hatch(0.12, 0.68, 0.9, 0.95, P["denim_dd"], 8, length=0.09, ang=0.2)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["denim"], P["denim_l"], P["denim_d"], nl=1, nd=3, strokes=4, ang_spread=0.3)
        s.line([(0.5, 0.05), (0.5, 0.95)], P["denim_dd"], 2.0)
        s.hatch(0.1, 0.6, 0.9, 0.95, P["denim_dd"], 5, length=0.1)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["denim_d"])


def paint_jeans_shin(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["denim"], P["denim_l"], P["denim_d"], nl=3, nd=3, strokes=9, ang_spread=0.3)
    r.line([(0.90, 0.0), (0.88, 0.5), (0.91, 1.0)], P["denim_dd"], 2.2)
    # knee crease + calf wash + bunched hem cuff
    for cu in (0.30, 0.62):
        r.brush(cu, 0.07, 0.28, P["denim_d"], ang=0.15, width=2.6)
        r.brush(cu, 0.10, 0.22, P["denim_l"], ang=0.15, width=2.0)
    r.blob(0.46, 0.42, 0.2, 0.14, P["denim_l"], n=9, jit=0.3)
    # worn tear with cream weft threads (unique mark)
    r.poly([(0.22, 0.44), (0.46, 0.41), (0.48, 0.52), (0.25, 0.55)], P["denim_dd"])
    for v in (0.455, 0.48, 0.505, 0.53):
        r.line([(0.24, v), (0.46, v - 0.015)], P["cream_l"], 1.6)
    r.poly([(0.0, 0.84), (1.0, 0.84), (1.0, 1.0), (0.0, 1.0)], P["denim_l"])
    r.line([(0.0, 0.84), (1.0, 0.84)], P["ink"], 2.4)
    r.hatch(0.04, 0.87, 0.96, 0.98, P["denim_d"], 8, length=0.10, ang=0.05)
    r.stitch((0.04, 0.90), (0.96, 0.90), P["denim_dd"], dash=0.03, gap=0.035, width=1.4)
    r.hatch(0.08, 0.6, 0.7, 0.8, P["denim_d"], 6, length=0.08, ang=0.8)
    r.wear(P["denim_l"], "tl", n=4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["denim_d"], P["denim"], P["denim_dd"], nl=2, nd=3, strokes=8, ang_spread=0.3)
    b.hatch(0.12, 0.08, 0.9, 0.3, P["denim_dd"], 7, length=0.09, ang=0.25)
    b.poly([(0.0, 0.84), (1.0, 0.84), (1.0, 1.0), (0.0, 1.0)], P["denim"])
    b.line([(0.0, 0.84), (1.0, 0.84)], P["ink"], 2.2)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["denim"], P["denim_l"], P["denim_d"], nl=1, nd=3, strokes=4, ang_spread=0.3)
        s.line([(0.5, 0.05), (0.5, 0.95)], P["denim_dd"], 2.0)
        s.rect(0.0, 0.84, 1.0, 1.0, P["denim_l"])
        s.line([(0.0, 0.84), (1.0, 0.84)], P["ink"], 2.0)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["denim_d"])


def _shoe_side(r, rng):
    """Side view (u toe->heel? no: side rect horiz = y_blender from heel(-0.105) to toe(+0.165),
    so u=0 heel, u=1 toe). Front of shoe = u 1."""
    fabric(r, P["offw"], P["cream_l"], P["cream_d"], nl=2, nd=2, strokes=6, ang_spread=0.3)
    # rubber sole along the bottom 24%
    r.poly([(0.0, 0.76), (1.0, 0.76), (1.0, 1.0), (0.0, 1.0)], P["sole"])
    r.poly([(0.0, 0.72), (1.0, 0.72), (1.0, 0.80), (0.0, 0.80)], P["sole_l"])
    r.line([(0.0, 0.80), (1.0, 0.80)], P["ink"], 2.0)
    r.line([(0.0, 0.72), (1.0, 0.72)], P["ink"], 2.2)
    # toe cap (rust) and heel panel (rust)
    r.poly([(0.80, 0.30), (0.96, 0.24), (1.0, 0.40), (1.0, 0.72), (0.84, 0.72)], P["rust"])
    r.line([(0.80, 0.30), (0.84, 0.72)], P["ink"], 2.2)
    r.poly([(0.0, 0.28), (0.21, 0.26), (0.23, 0.72), (0.0, 0.72)], P["rust"])
    r.line([(0.21, 0.26), (0.23, 0.72)], P["ink"], 2.2)
    r.hatch(0.01, 0.3, 0.2, 0.7, P["rust_d"], 6, length=0.10, ang=1.4)
    r.hatch(0.82, 0.3, 0.99, 0.7, P["rust_d"], 6, length=0.10, ang=1.4)
    # side stripe (rust) sweeping low
    r.poly([(0.30, 0.52), (0.52, 0.62), (0.78, 0.50), (0.78, 0.60), (0.52, 0.72), (0.30, 0.62)], P["rust"])
    r.line([(0.30, 0.63), (0.52, 0.73), (0.78, 0.61)], P["ink"], 1.8)
    # laces: criss-cross strokes and eyelets
    for i, u in enumerate((0.42, 0.50, 0.58, 0.66)):
        r.line([(u - 0.04, 0.26 + i * 0.03), (u + 0.05, 0.42 + i * 0.02)], P["cream_l"], 2.8)
        r.line([(u + 0.05, 0.26 + i * 0.03), (u - 0.04, 0.42 + i * 0.02)], P["cream_d"], 2.0)
        r.ell(u - 0.05, 0.27 + i * 0.03, 0.015, 0.02, P["ink"])
    # stitches + scuffs + heel tab
    r.stitch((0.24, 0.30), (0.80, 0.30), P["cream_dd"], dash=0.025, gap=0.03, width=1.4)
    r.rect(0.02, 0.16, 0.12, 0.30, P["rust_d"])
    r.brush(0.62, 0.80, 0.16, P["cream_d"], ang=0.05, width=2.0)
    r.hatch(0.25, 0.55, 0.85, 0.72, P["cream_d"], 8, length=0.07, ang=0.4)
    r.hatch(0.02, 0.84, 0.98, 0.96, P["sole_l"], 6, length=0.05, ang=0.0, width=1.0)
    r.wear(P["cream_l"], "t", n=4)


def paint_sneaker(tile, rects, rng):
    s = R(ImageDraw.Draw(tile), rects["left"], rng)
    _shoe_side(s, rng)
    s = R(ImageDraw.Draw(tile), rects["right"], rng)
    _shoe_side(s, rng)
    t = R(ImageDraw.Draw(tile), rects["top"], rng)
    fabric(t, P["offw"], P["cream_l"], P["cream_d"], nl=2, nd=2, strokes=5, ang_spread=0.3)
    # top view: u heel->toe? top rect horiz = x_blender (width), vert = y_blender (0 top = heel? v=0 at rect top = +y = toe). Keep symmetric.
    t.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.20), (0.0, 0.20)], P["rust"])  # toe cap
    t.poly([(0.0, 0.82), (1.0, 0.82), (1.0, 1.0), (0.0, 1.0)], P["rust_d"])  # heel
    t.line([(0.0, 0.20), (1.0, 0.20)], P["ink"], 2.0)
    t.poly([(0.36, 0.22), (0.64, 0.22), (0.64, 0.78), (0.36, 0.78)], P["cream"])
    for i in range(5):
        v = 0.26 + i * 0.10
        t.line([(0.38, v), (0.62, v + 0.06)], P["cream_l"], 2.8)
        t.line([(0.62, v), (0.38, v + 0.06)], P["offw"], 2.2)
        t.ell(0.37, v + 0.01, 0.02, 0.02, P["ink"])
        t.ell(0.63, v + 0.01, 0.02, 0.02, P["ink"])
    b = R(ImageDraw.Draw(tile), rects["bottom"], rng)
    b.fill(P["sole"])
    for i in range(6):
        b.brush(0.1 + i * 0.14, 0.5, 0.30, P["coal_m"], ang=1.4, width=4.0)
    b.rect(0.0, 0.0, 1.0, 0.12, P["sole_l"])
    f = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(f, P["rust"], P["rust_l"], P["rust_d"], nl=1, nd=2, strokes=3)
    f.poly([(0.0, 0.76), (1.0, 0.76), (1.0, 1.0), (0.0, 1.0)], P["sole"])
    f.poly([(0.0, 0.68), (1.0, 0.68), (1.0, 0.78), (0.0, 0.78)], P["sole_l"])
    bk = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(bk, P["rust_d"], P["rust"], P["rust_dd"], nl=1, nd=2, strokes=3)
    bk.rect(0.0, 0.76, 1.0, 1.0, P["sole"])
    bk.rect(0.35, 0.10, 0.65, 0.40, P["cream_l"])


def paint_cap_crown(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["sage"], P["sage_l"], P["sage_d"], nl=3, nd=3, strokes=8)
    # rust front panel
    r.poly([(0.24, 0.0), (0.76, 0.0), (0.70, 0.52), (0.50, 0.62), (0.30, 0.52)], P["rust"])
    r.line([(0.24, 0.0), (0.30, 0.52), (0.50, 0.62), (0.70, 0.52), (0.76, 0.0)], P["ink"], 2.2)
    r.hatch(0.28, 0.04, 0.72, 0.5, P["rust_d"], 8, length=0.08, ang=0.32)
    # 5-panel seams
    r.line([(0.5, 0.0), (0.5, 0.62)], P["sage_dd"], 2.0)
    r.line([(0.12, 0.06), (0.20, 0.50), (0.34, 0.70)], P["sage_dd"], 2.0)
    r.line([(0.88, 0.06), (0.80, 0.50), (0.66, 0.70)], P["sage_dd"], 2.0)
    # cream front patch + rust badge (courier mark, no text)
    r.poly([(0.40, 0.16), (0.60, 0.16), (0.60, 0.34), (0.40, 0.34)], P["cream"])
    r.line([(0.40, 0.16), (0.60, 0.16), (0.60, 0.34), (0.40, 0.34), (0.40, 0.16)], P["ink"], 1.6)
    r.poly([(0.44, 0.21), (0.56, 0.21), (0.55, 0.29), (0.45, 0.29)], P["rust"])
    r.line([(0.47, 0.24), (0.53, 0.24)], P["cream_l"], 2.0)
    # top button + sweat band
    r.ell(0.5, 0.05, 0.06, 0.035, P["gold"])
    r.rect(0.0, 0.92, 1.0, 1.0, P["sage_dd"])
    r.hatch(0.05, 0.6, 0.95, 0.9, P["sage_d"], 8, length=0.08, ang=0.3)
    r.wear(P["sage_l"], "tl", n=4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["sage_d"], P["sage"], P["sage_dd"], nl=2, nd=3, strokes=7)
    b.line([(0.5, 0.0), (0.5, 0.62)], P["sage_dd"], 2.0)
    b.rect(0.0, 0.90, 1.0, 1.0, P["sage_dd"])
    b.poly([(0.34, 0.62), (0.66, 0.62), (0.66, 0.82), (0.34, 0.82)], P["cream_d"])
    b.stitch((0.36, 0.66), (0.64, 0.66), P["sage_dd"], dash=0.04, gap=0.03, width=1.4)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["sage"], P["sage_l"], P["sage_d"], nl=1, nd=2, strokes=3)
        s.line([(0.5, 0.05), (0.5, 0.95)], P["sage_dd"], 2.0)
        s.rect(0.0, 0.90, 1.0, 1.0, P["sage_dd"])
    t = R(ImageDraw.Draw(tile), rects["top"], rng)
    t.fill(P["sage"])
    t.ell(0.5, 0.5, 0.25, 0.3, P["sage_l"])
    t.rect(0.0, 0.7, 1.0, 1.0, P["rust"])


def paint_cap_brim(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["sage_d"], P["sage"], P["sage_dd"], nl=2, nd=3, strokes=8, ang_spread=0.25)
    r.poly([(0.0, 0.80), (1.0, 0.80), (1.0, 1.0), (0.0, 1.0)], P["sage_dd"])  # front edge (bottom of tile = front)
    r.line([(0.0, 0.80), (1.0, 0.80)], P["ink"], 2.4)
    r.hatch(0.05, 0.82, 0.95, 0.97, P["sage"], 10, length=0.06, ang=0.0)
    r.stitch((0.08, 0.12), (0.92, 0.12), P["sage_l"], dash=0.05, gap=0.04, width=1.4)
    r.wear(P["sage_l"], "b", n=6)
    r.hatch(0.05, 0.2, 0.95, 0.75, P["sage_dd"], 10, length=0.07, ang=0.15)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["sage_dd"])
    b.hatch(0.05, 0.15, 0.95, 0.85, P["ink"], 8, length=0.08, ang=0.1)
    b.rect(0.0, 0.78, 1.0, 1.0, P["sage_d"])


def paint_pack_body(tile, rects, rng):
    # front rect = the face against the character's back; back rect = outside face seen from behind
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["sage_d"], P["sage"], P["sage_dd"], nl=2, nd=3, strokes=8)
    r.hatch(0.06, 0.1, 0.94, 0.92, P["sage_dd"], 12, length=0.09, ang=0.4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["sage"], P["sage_l"], P["sage_d"], nl=4, nd=3, strokes=10, ang_spread=0.35)
    # cream top flap with rust trim
    b.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.26), (0.5, 0.31), (0.0, 0.26)], P["cream"])
    b.line([(0.0, 0.27), (0.5, 0.32), (1.0, 0.27)], P["ink"], 2.4)
    b.line([(0.0, 0.21), (0.5, 0.26), (1.0, 0.21)], P["rust"], 2.4)
    b.stitch((0.04, 0.14), (0.96, 0.14), P["cream_dd"], dash=0.035, gap=0.03, width=1.4)
    # two vertical rust straps with gold buckles
    for u in (0.26, 0.74):
        b.poly([(u - 0.055, 0.0), (u + 0.055, 0.0), (u + 0.055, 0.62), (u - 0.055, 0.62)], P["rust"])
        b.line([(u - 0.055, 0.0), (u - 0.055, 0.62)], P["ink"], 1.8)
        b.line([(u + 0.055, 0.0), (u + 0.055, 0.62)], P["ink"], 1.8)
        b.stitch((u - 0.03, 0.04), (u - 0.03, 0.58), P["cream_l"], dash=0.025, gap=0.035, width=1.3)
        b.poly([(u - 0.07, 0.34), (u + 0.07, 0.34), (u + 0.07, 0.42), (u - 0.07, 0.42)], P["gold"])
        b.poly([(u - 0.035, 0.36), (u + 0.035, 0.36), (u + 0.035, 0.40), (u - 0.035, 0.40)], P["gold_d"])
    # side pockets low
    b.poly([(0.03, 0.62), (0.26, 0.60), (0.26, 0.90), (0.05, 0.92)], P["sage_d"])
    b.poly([(0.97, 0.62), (0.74, 0.60), (0.74, 0.90), (0.95, 0.92)], P["sage_d"])
    b.line([(0.03, 0.63), (0.26, 0.61)], P["ink"], 2.0)
    b.line([(0.97, 0.63), (0.74, 0.61)], P["ink"], 2.0)
    b.stitch((0.06, 0.66), (0.23, 0.65), P["sage_l"], dash=0.025, gap=0.03, width=1.3)
    b.stitch((0.94, 0.66), (0.77, 0.65), P["sage_l"], dash=0.025, gap=0.03, width=1.3)
    # courier slash mark (unique) + worn patch
    b.line([(0.44, 0.74), (0.50, 0.82), (0.56, 0.72)], P["cream_l"], 3.0)
    b.poly([(0.60, 0.66), (0.72, 0.65), (0.72, 0.78), (0.61, 0.79)], P["cream_d"])
    b.stitch((0.60, 0.66), (0.72, 0.65), P["sage_dd"], dash=0.025, gap=0.025, width=1.3)
    b.hatch(0.08, 0.48, 0.95, 0.95, P["sage_d"], 10, length=0.08, ang=0.5)
    b.wear(P["sage_l"], "tl", n=4)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        fabric(s, P["sage_d"], P["sage"], P["sage_dd"], nl=2, nd=3, strokes=5)
        s.poly([(0.1, 0.58), (0.9, 0.58), (0.9, 0.92), (0.1, 0.92)], P["sage"])
        s.line([(0.1, 0.58), (0.9, 0.58)], P["ink"], 2.0)
        s.poly([(0.1, 0.0), (0.9, 0.0), (0.9, 0.16), (0.1, 0.16)], P["cream_d"])
        s.rect(0.38, 0.16, 0.62, 0.56, P["rust"])
    t = R(ImageDraw.Draw(tile), rects["top"], rng)
    t.fill(P["cream_d"])
    t.hatch(0.1, 0.2, 0.9, 0.8, P["cream_dd"], 5, length=0.2, ang=0.2)
    bo = R(ImageDraw.Draw(tile), rects["bottom"], rng)
    bo.fill(P["sage_dd"])
    bo.hatch(0.1, 0.1, 0.9, 0.9, P["ink"], 5, length=0.25)


def paint_pack_pocket(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["sage_d"], P["sage"], P["sage_dd"], nl=2, nd=2, strokes=6)
    r.rect(0.0, 0.0, 1.0, 0.20, P["sage"])
    r.line([(0.0, 0.20), (1.0, 0.20)], P["ink"], 2.2)
    r.line([(0.10, 0.12), (0.90, 0.12)], P["ink"], 3.0)  # zip
    r.ell(0.86, 0.12, 0.05, 0.06, P["gold"])
    r.stitch((0.05, 0.28), (0.95, 0.28), P["sage_l"], dash=0.04, gap=0.035, width=1.4)
    r.hatch(0.06, 0.4, 0.94, 0.92, P["sage_dd"], 9, length=0.10, ang=0.4)
    r.wear(P["sage_l"], "tl", n=3)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    fabric(b, P["sage_dd"], P["sage_d"], P["ink"], nl=1, nd=2, strokes=4)
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["sage_dd"])
        s.hatch(0.1, 0.1, 0.9, 0.9, P["ink"], 3, length=0.3)


def paint_pack_webbing(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["leather"], P["leather_l"], P["leather_d"], nl=2, nd=2, strokes=4, ang_spread=0.15)
    r.line([(0.10, 0.0), (0.10, 1.0)], P["leather_dd"], 2.2)
    r.line([(0.90, 0.0), (0.90, 1.0)], P["leather_dd"], 2.2)
    r.stitch((0.20, 0.03), (0.20, 0.97), P["cream_l"], dash=0.04, gap=0.035, width=1.4)
    r.stitch((0.80, 0.03), (0.80, 0.97), P["cream_l"], dash=0.04, gap=0.035, width=1.4)
    r.poly([(0.22, 0.42), (0.78, 0.42), (0.78, 0.58), (0.22, 0.58)], P["gold"])
    r.poly([(0.38, 0.46), (0.62, 0.46), (0.62, 0.54), (0.38, 0.54)], P["gold_d"])
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["leather_d"])
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["leather_d"])


def paint_pack_strap(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["rust"], P["rust_l"], P["rust_d"], nl=2, nd=2, strokes=4, ang_spread=0.15)
    r.line([(0.08, 0.0), (0.08, 1.0)], P["rust_dd"], 2.0)
    r.line([(0.92, 0.0), (0.92, 1.0)], P["rust_dd"], 2.0)
    r.stitch((0.20, 0.02), (0.20, 0.98), P["cream_l"], dash=0.04, gap=0.035, width=1.3)
    r.stitch((0.80, 0.02), (0.80, 0.98), P["cream_l"], dash=0.04, gap=0.035, width=1.3)
    r.poly([(0.16, 0.26), (0.84, 0.26), (0.84, 0.40), (0.16, 0.40)], P["gold"])
    r.poly([(0.32, 0.30), (0.68, 0.30), (0.68, 0.36), (0.32, 0.36)], P["gold_d"])
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["rust_d"])
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["rust_d"])


def paint_blanket(tile, rects, rng):
    # roll: left/right rects are the two roll ends (spiral), front/back/top/bottom wrap around
    for key, col in (("left", P["cream_d"]), ("right", P["cream"])):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(col)
        s.ell(0.5, 0.5, 0.48, 0.48, P["cream_d"] if key == "left" else P["cream_l"])
        # spiral
        for i, rad in enumerate((0.42, 0.33, 0.24, 0.15, 0.06)):
            cu, cv = 0.5 + 0.02 * i, 0.5 - 0.02 * i
            x0, y0 = s.P(cu - rad, cv - rad)
            x1, y1 = s.P(cu + rad, cv + rad)
            s.d.ellipse([x0, y0, x1, y1], outline=P["cream_dd"] if i % 2 == 0 else P["ink"], width=max(1, int(round(2.2 * s.k))))
        s.ell(0.5, 0.5, 0.04, 0.04, P["ink"])
        s.blob(0.3, 0.3, 0.12, 0.1, P["rust"], n=7)  # wool stripe visible on the roll end
        s.hatch(0.1, 0.1, 0.9, 0.9, P["cream_dd"], 5, length=0.1, ang=0.6)
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["cream"], P["cream_l"], P["cream_d"], nl=3, nd=3, strokes=10, ang_spread=0.25)
    # wool fold bands + sage stripe
    for v in (0.28, 0.62):
        r.brush(0.5, v, 0.9, P["cream_dd"], ang=0.0, width=2.2)
    r.poly([(0.0, 0.46), (1.0, 0.42), (1.0, 0.50), (0.0, 0.54)], P["sage"])
    r.line([(0.0, 0.46), (1.0, 0.42)], P["sage_dd"], 1.8)
    r.line([(0.0, 0.54), (1.0, 0.50)], P["sage_dd"], 1.8)
    # two leather ties with gold buckles around the roll
    for u in (0.22, 0.78):
        r.poly([(u - 0.05, 0.0), (u + 0.05, 0.0), (u + 0.05, 1.0), (u - 0.05, 1.0)], P["leather"])
        r.line([(u - 0.05, 0.0), (u - 0.05, 1.0)], P["ink"], 2.0)
        r.line([(u + 0.05, 0.0), (u + 0.05, 1.0)], P["ink"], 2.0)
        r.stitch((u, 0.04), (u, 0.40), P["cream_l"], dash=0.035, gap=0.04, width=1.3)
        r.poly([(u - 0.04, 0.58), (u + 0.04, 0.58), (u + 0.04, 0.70), (u - 0.04, 0.70)], P["gold"])
    r.hatch(0.06, 0.04, 0.94, 0.96, P["cream_dd"], 10, length=0.07, ang=0.6)
    r.wear(P["cream_l"], "tb", n=4)


def paint_radio_body(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["coal"], P["coal_m"], P["coal_d"], nl=2, nd=2, strokes=4)
    r.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.10), (0.0, 0.10)], P["coal_l"])
    # speaker grille dots
    for iy in range(4):
        for ix in range(4):
            r.ell(0.22 + ix * 0.13, 0.42 + iy * 0.11, 0.045, 0.035, P["grey"])
            r.ell(0.22 + ix * 0.13, 0.42 + iy * 0.11, 0.02, 0.016, P["ink"])
    # knobs + label + antenna base
    r.ell(0.72, 0.16, 0.07, 0.06, P["gold"])
    r.ell(0.72, 0.16, 0.03, 0.025, P["gold_d"])
    r.ell(0.86, 0.16, 0.06, 0.06, P["grey"])
    r.poly([(0.66, 0.86), (0.92, 0.86), (0.92, 0.96), (0.66, 0.96)], P["cream"])
    r.line([(0.69, 0.91), (0.89, 0.91)], P["rust"], 2.2)
    r.ell(0.86, 0.06, 0.05, 0.03, P["gold_d"])
    r.line([(0.06, 0.14), (0.06, 0.82)], P["coal_l"], 2.2)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["coal_d"])
    b.poly([(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)], P["coal_m"])
    b.hatch(0.1, 0.1, 0.9, 0.9, P["ink"], 5, length=0.2)
    for key in ("left", "right"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["coal_d"])
        s.line([(0.5, 0.1), (0.5, 0.9)], P["coal_l"], 2.0)
    for key in ("top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["coal_l"] if key == "top" else P["coal_d"])


def paint_radio_antenna(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    r.fill(P["coal"])
    r.line([(0.3, 0.0), (0.3, 1.0)], P["coal_l"], 3.0)
    r.line([(0.66, 0.0), (0.66, 1.0)], P["coal_d"], 2.4)
    r.ell(0.5, 0.06, 0.3, 0.05, P["gold_d"])
    r.hatch(0.1, 0.2, 0.9, 0.9, P["coal_l"], 4, length=0.12, ang=1.4)
    for key in ("back", "left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["coal_d"])


def paint_radio_speaker(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    r.fill(P["grey"])
    for i in range(6):
        v = 0.10 + i * 0.16
        r.line([(0.06, v), (0.94, v)], P["coal"], 2.6)
        r.line([(0.06, v + 0.05), (0.94, v + 0.05)], P["grey_l"], 1.4)
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["coal"])
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["coal"])


def paint_radio_clip(tile, rects, rng):
    r = R(ImageDraw.Draw(tile), rects["front"], rng)
    fabric(r, P["leather"], P["leather_l"], P["leather_d"], nl=1, nd=2, strokes=3, ang_spread=0.2)
    r.stitch((0.12, 0.16), (0.88, 0.16), P["cream_l"], dash=0.06, gap=0.05, width=1.6)
    r.stitch((0.12, 0.84), (0.88, 0.84), P["cream_l"], dash=0.06, gap=0.05, width=1.6)
    r.poly([(0.40, 0.36), (0.60, 0.36), (0.60, 0.64), (0.40, 0.64)], P["gold"])
    b = R(ImageDraw.Draw(tile), rects["back"], rng)
    b.fill(P["leather_d"])
    for key in ("left", "right", "top", "bottom"):
        s = R(ImageDraw.Draw(tile), rects[key], rng)
        s.fill(P["leather_d"])


PAINTERS = {
    "Head": paint_head, "Hair": paint_hair, "Neck": paint_neck,
    "Torso_Shirt": paint_torso_shirt, "Jacket_Body": paint_jacket_body,
    "Jacket_Collar": paint_jacket_collar, "Jacket_Rust_Panel_L": paint_rust_panel,
    "Sleeve_Upper_L": paint_sleeve_upper, "Sleeve_Fore_L": paint_sleeve_fore,
    "Glove_L": paint_glove, "Jeans_Waist": paint_jeans_waist,
    "Jeans_Thigh_L": paint_jeans_thigh, "Jeans_Shin_L": paint_jeans_shin,
    "Sneaker_L": paint_sneaker, "Cap_Crown": paint_cap_crown, "Cap_Brim": paint_cap_brim,
    "Pack_Body": paint_pack_body, "Pack_Pocket": paint_pack_pocket,
    "Pack_Webbing": paint_pack_webbing, "Pack_Straps_L": paint_pack_strap,
    "Blanket_Roll": paint_blanket, "Radio_Body": paint_radio_body,
    "Radio_Antenna": paint_radio_antenna, "Radio_Speaker": paint_radio_speaker,
    "Radio_Clip": paint_radio_clip,
}


def local_rects(name):
    s = L.TILES[name][2]
    preset = L.PRESET_BY_NAME[name]
    rects = {}
    for k, v in L.PRESETS[preset].items():
        if isinstance(v, str):
            v = L.PRESETS[preset][v]
        u0, v0, u1, v1 = v
        rects[k] = (u0 * s, v0 * s, u1 * s, v1 * s)
    return rects


def mirror_tile(tile, preset, s):
    """Mirror each face rect horizontally in place (keeps the same layout)."""
    out = tile.transpose(Image.FLIP_LEFT_RIGHT)
    seen = set()
    for key, v in L.PRESETS[preset].items():
        if isinstance(v, str):
            v = L.PRESETS[preset][v]
        u0, v0, u1, v1 = v
        box = (int(round(u0 * s)), int(round(v0 * s)), int(round(u1 * s)), int(round(v1 * s)))
        if box in seen:
            continue
        seen.add(box)
        out.paste(tile.crop(box).transpose(Image.FLIP_LEFT_RIGHT), box[:2])
    return out


def main():
    random.seed(20261217)
    atlas = Image.new("RGB", (L.ATLAS, L.ATLAS), P["bg"])
    # paint a subtle warm wash over the background so unused atlas space has no flat tile look
    dr = ImageDraw.Draw(atlas)
    rng0 = random.Random(7)
    for _ in range(140):
        x, y = rng0.uniform(0, L.ATLAS), rng0.uniform(0, L.ATLAS)
        dr.line([(x, y), (x + rng0.uniform(-30, 30), y + rng0.uniform(-30, 30))],
                fill=P["bg"], width=rng0.randint(2, 5))
    done = {}
    for p in L.PARTS:
        name, tile_px = p[0], p[6]
        if p[8] is not None:  # mirrored twin, painted after its source
            continue
        s = tile_px
        tile = Image.new("RGB", (s, s), P["bg"])
        rng = random.Random(sum(ord(c) * (i + 3) for i, c in enumerate(name)))
        rects = local_rects(name)
        fn = PAINTERS.get(name)
        if fn is None:
            drt = ImageDraw.Draw(tile)
            drt.rectangle([0, 0, s - 1, s - 1], fill=P["bg"])
        else:
            fn(tile, rects, rng)
        tx, ty, _ = L.TILES[name]
        atlas.paste(tile, (tx, ty))
        done[name] = tile
    for p in L.PARTS:
        name, mirror = p[0], p[8]
        if mirror is None:
            continue
        src = done[mirror]
        s = p[6]
        mt = mirror_tile(src, L.PRESET_BY_NAME[mirror], s)
        tx, ty, _ = L.TILES[name]
        atlas.paste(mt, (tx, ty))
        done[name] = mt
    # paint luma floor 40 (no pixel below 40 in the atlas)
    px = atlas.load()
    for yy in range(atlas.height):
        for xx in range(atlas.width):
            r0, g0, b0 = px[xx, yy]
            lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            if lum < 40.0:
                add = int(math.ceil(40.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
    atlas.save(OUT)
    cols = len(set(atlas.getdata()))
    print("atlas", OUT, atlas.size, "tiles", len(L.PARTS), "height used", L.ATLAS_USED_H, "colours", cols)


if __name__ == "__main__":
    main()

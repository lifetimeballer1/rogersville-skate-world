"""Paint the hollow-swarm 1024 px atlas (hand-painted ink-and-paint tiles).

Run: python models/hollow-swarm-build/paint_atlas.py
Writes hollow-swarm-paint.png next to this file. Each part gets its own tile
painted on a sub-image and pasted at L.TILES, so nothing bleeds between tiles.
Every tile/face region gets 3 hard value bands + hatching, plus the palette
marks from models/specs/hollow-swarm.md (eye sockets, plaid, plaid cuffs, torn
knee skin patch, soil, boot soles/laces, ID stripe).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(HERE, "hollow-swarm-paint.png")
WHITE = (255, 255, 255)


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3))


INK = H("2A1C14")
PAL = dict(
    skin=H("C8C4B0"), dark=H("6E6658"), neck=H("BEB9A3"), shirt=H("8A9A7B"),
    rust=H("A65A3A"), vest=H("4A463E"), lapel=H("3B3F3D"), pants=H("5C5A54"),
    soil=H("5C4A3A"), boot=H("5C4A3A"), sole=H("3B3F3D"), belt=H("3B3F3D"),
    buckle=H("6E3320"), key=H("56606A"), lanyard=H("A65A3A"), idc=H("E8E0CC"),
)

BASE = {
    "Head": PAL["skin"], "Hair": PAL["dark"], "Neck": PAL["neck"],
    "Shirt_Torso": PAL["shirt"], "Shirt_Tatter_Hem": PAL["shirt"],
    "Vest_Body": PAL["vest"], "Vest_Lapel_L": PAL["lapel"], "Vest_Lapel_R": PAL["lapel"],
    "UpperArm_L": PAL["shirt"], "UpperArm_R": PAL["shirt"],
    "ForeArm_L": PAL["shirt"], "ForeArm_R": PAL["shirt"],
    "Hand_L": PAL["skin"], "Hand_R": PAL["skin"],
    "Trousers_Waist": PAL["pants"], "Thigh_L": PAL["pants"], "Thigh_R": PAL["pants"],
    "Shin_L": PAL["pants"], "Shin_R": PAL["pants"],
    "Boot_L": PAL["boot"], "Boot_R": PAL["boot"],
    "Belt": PAL["belt"], "Buckle": PAL["buckle"], "Key_Ring": PAL["key"],
    "Lanyard_Cord_L": PAL["lanyard"], "Lanyard_Cord_R": PAL["lanyard"],
    "ID_Card": PAL["idc"],
}


def clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


class Reg:
    """Region painter: coordinates are 0..1 inside the region rect (v=0 top)."""

    def __init__(self, dr, rect, k):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = [float(v) for v in rect]
        self.w = max(1.0, self.x1 - self.x0)
        self.h = max(1.0, self.y1 - self.y0)
        self.k = k

    def P(self, u, v):
        u = clamp01(u)
        v = clamp01(v)
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, col):
        self.d.rectangle([self.x0, self.y0, self.x1, self.y1], fill=col)

    def rect(self, u0, v0, u1, v1, col):
        xa, ya = self.P(min(u0, u1), min(v0, v1))
        xb, yb = self.P(max(u0, u1), max(v0, v1))
        self.d.rectangle([xa, ya, xb, yb], fill=col)

    def line(self, pts, col, width=1):
        self.d.line([self.P(u, v) for u, v in pts], fill=col,
                    width=max(1, int(round(width * self.k))), joint="curve")

    def ell(self, cu, cv, ru, rv, col):
        xa, ya = self.P(cu - ru, cv - rv)
        xb, yb = self.P(cu + ru, cv + rv)
        if xb - xa < 1.0 or yb - ya < 1.0:
            return
        self.d.ellipse([xa, ya, xb, yb], fill=col)

    def outline(self, u0, v0, u1, v1, col, width=1):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], col, width)

    def hatch(self, col, spacing=4.0, direction=1, width=1, box=(0.0, 0.0, 1.0, 1.0)):
        bu0, bv0, bu1, bv1 = box
        px0, py0 = self.P(min(bu0, bu1), min(bv0, bv1))
        px1, py1 = self.P(max(bu0, bu1), max(bv0, bv1))
        if px1 - px0 < 1.0 or py1 - py0 < 1.0:
            return
        sp = max(2.0, spacing)
        wd = max(1, int(round(width * self.k)))
        if direction >= 0:
            c = px0 + py0 + sp * 0.5
            cmax = px1 + py1
            while c < cmax:
                xa = max(px0, c - py1)
                xb = min(px1, c - py0)
                if xb - xa > 0.6:
                    self.d.line([(xa, c - xa), (xb, c - xb)], fill=col, width=wd)
                c += sp
        else:
            c = px0 - py1 + sp * 0.5
            cmax = px1 - py0
            while c < cmax:
                xa = max(px0, c + py0)
                xb = min(px1, c + py1)
                if xb - xa > 0.6:
                    self.d.line([(xa, xa - c), (xb, xb - c)], fill=col, width=wd)
                c += sp


def bands(r, base, light=0.16, dark=0.30, cuts=(0.34, 0.68)):
    r.fill(base)
    r.rect(0.0, 0.0, 1.0, cuts[0], mix(base, WHITE, light))
    r.rect(0.0, cuts[1], 1.0, 1.0, mix(base, INK, dark))


def hatch_over(r, base, dense=1.0, box=(0.0, 0.0, 1.0, 1.0)):
    w_px = r.w * (box[2] - box[0])
    h_px = r.h * (box[3] - box[1])
    sp = max(2.2, min(w_px, h_px) / (9.0 * dense))
    r.hatch(mix(base, INK, 0.42), spacing=sp, direction=1, width=1, box=box)
    r.hatch(mix(base, WHITE, 0.32), spacing=sp * 1.8, direction=-1, width=1, box=box)


def plaid(r, base, front=False):
    for u in (0.16, 0.40, 0.64, 0.88):
        r.rect(u - 0.022, 0.0, u + 0.022, 1.0, mix(PAL["rust"], base, 0.28))
        r.rect(u - 0.008, 0.0, u + 0.008, 1.0, mix(PAL["rust"], INK, 0.10))
    for v in (0.18, 0.44, 0.70, 0.90):
        r.rect(0.0, v - 0.022, 1.0, v + 0.022, mix(PAL["rust"], base, 0.28))
        r.rect(0.0, v - 0.008, 1.0, v + 0.008, mix(PAL["rust"], INK, 0.10))
    if front:
        r.ell(0.50, 0.02, 0.20, 0.12, mix(base, INK, 0.30))


def head_region(r, key):
    skin = PAL["skin"]
    if key == "front":
        bands(r, skin, light=0.14, dark=0.26, cuts=(0.30, 0.64))
        # pale grey-green mottling
        for cu, cv, ru, rv in ((0.20, 0.24, 0.13, 0.07), (0.79, 0.66, 0.15, 0.09),
                               (0.26, 0.80, 0.14, 0.07), (0.72, 0.18, 0.10, 0.05),
                               (0.50, 0.88, 0.16, 0.07)):
            r.ell(cu, cv, ru, rv, mix(skin, PAL["shirt"], 0.55))
        # eye sockets (paint only)
        for cu in (0.33, 0.67):
            r.ell(cu, 0.45, 0.115, 0.080, PAL["dark"])
            r.ell(cu, 0.46, 0.078, 0.048, mix(PAL["dark"], INK, 0.55))
            r.ell(cu, 0.49, 0.050, 0.026, mix(PAL["dark"], WHITE, 0.20))
        # brows, nose shadow, mouth
        r.line([(0.19, 0.35), (0.44, 0.38)], mix(PAL["dark"], INK, 0.30), 2)
        r.line([(0.81, 0.35), (0.56, 0.38)], mix(PAL["dark"], INK, 0.30), 2)
        r.line([(0.50, 0.48), (0.475, 0.595), (0.535, 0.60)], mix(skin, PAL["dark"], 0.55), 1)
        r.rect(0.375, 0.665, 0.625, 0.695, mix(PAL["dark"], INK, 0.40))
        r.ell(0.22, 0.64, 0.10, 0.10, mix(skin, INK, 0.14))
        r.ell(0.78, 0.64, 0.10, 0.10, mix(skin, INK, 0.14))
        hatch_over(r, skin, box=(0.0, 0.0, 1.0, 0.20))
        hatch_over(r, skin, box=(0.0, 0.74, 1.0, 1.0))
    else:
        b2 = mix(skin, PAL["dark"], 0.58 if key == "back" else 0.42 if key == "top" else 0.20)
        bands(r, b2, light=0.14, dark=0.28)
        if key == "back":
            r.rect(0.0, 0.0, 1.0, 0.22, mix(PAL["dark"], INK, 0.15))
        hatch_over(r, b2)


def hair_region(r, key):
    base = PAL["dark"]
    bands(r, base, light=0.20, dark=0.26, cuts=(0.30, 0.62))
    r.hatch(mix(base, INK, 0.45), spacing=max(2.0, r.w / 24.0), direction=1, width=1)
    r.hatch(mix(base, WHITE, 0.30), spacing=max(3.0, r.w / 11.0), direction=-1, width=1)
    if key == "front":
        r.rect(0.0, 0.03, 1.0, 0.18, mix(base, WHITE, 0.26))
        r.ell(0.10, 0.92, 0.14, 0.12, mix(base, INK, 0.40))
        r.ell(0.90, 0.92, 0.14, 0.12, mix(base, INK, 0.40))
        r.line([(0.30, 0.15), (0.24, 0.55), (0.30, 0.90)], mix(base, WHITE, 0.24), 1)
    elif key == "top":
        r.rect(0.0, 0.0, 1.0, 0.40, mix(base, WHITE, 0.22))


def neck_region(r, key):
    base = PAL["neck"]
    bands(r, base, light=0.12, dark=0.26)
    if key == "front":
        for v in (0.32, 0.56, 0.80):
            r.line([(0.08, v), (0.92, v + 0.02)], mix(base, PAL["dark"], 0.55), 1)
        r.ell(0.50, 0.90, 0.30, 0.08, mix(base, PAL["dark"], 0.35))
    hatch_over(r, base)


def shirt_region(name, r, key, base):
    bands(r, base)
    if key in ("front", "back"):
        plaid(r, base, front=(key == "front" and name == "Shirt_Torso"))
    elif key in ("left", "right"):
        for v in (0.24, 0.52, 0.80):
            r.rect(0.0, v - 0.03, 1.0, v + 0.03, mix(PAL["rust"], base, 0.30))
    if name == "Shirt_Torso" and key == "front":
        for i in range(5):
            r.rect(i * 0.20 + 0.02, 0.955, i * 0.20 + 0.10, 1.0, mix(base, INK, 0.45))
        r.rect(0.0, 0.93, 1.0, 0.955, mix(base, INK, 0.25))
    if name == "Shirt_Tatter_Hem":
        # jagged hem teeth along the bottom of every region
        for i in range(4):
            r.rect(i * 0.25 + 0.02, 0.66, i * 0.25 + 0.14, 1.0, mix(base, INK, 0.40))
            r.rect(i * 0.25 + 0.14, 0.80, i * 0.25 + 0.23, 1.0, mix(base, INK, 0.22))
        r.rect(0.0, 0.0, 1.0, 0.10, mix(base, WHITE, 0.18))
    if name.startswith("UpperArm"):
        r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.28))
        r.rect(0.0, 0.0, 1.0, 0.07, mix(base, WHITE, 0.20))
    hatch_over(r, base, dense=0.8)


def forearm_region(r, key):
    sleeve = PAL["shirt"]
    skin = PAL["skin"]
    cuff = mix(sleeve, WHITE, 0.30)
    r.fill(sleeve)
    r.rect(0.0, 0.0, 1.0, 0.26, mix(sleeve, WHITE, 0.16))
    for u in (0.22, 0.62):
        r.rect(u, 0.0, u + 0.10, 0.40, mix(PAL["rust"], sleeve, 0.32))
    for v in (0.12, 0.30):
        r.rect(0.0, v, 1.0, v + 0.05, mix(PAL["rust"], sleeve, 0.32))
    r.rect(0.0, 0.40, 1.0, 0.52, cuff)
    r.rect(0.0, 0.40, 1.0, 0.43, mix(sleeve, INK, 0.38))
    r.rect(0.0, 0.495, 1.0, 0.52, mix(sleeve, INK, 0.42))
    r.rect(0.0, 0.52, 1.0, 1.0, skin)
    r.rect(0.0, 0.52, 1.0, 0.66, mix(skin, WHITE, 0.16))
    r.rect(0.0, 0.82, 1.0, 1.0, mix(skin, INK, 0.28))
    r.rect(0.0, 0.93, 1.0, 1.0, mix(skin, PAL["soil"], 0.55))
    if key == "front":
        r.ell(0.30, 0.70, 0.12, 0.06, mix(skin, PAL["shirt"], 0.50))
        r.ell(0.72, 0.76, 0.10, 0.05, mix(skin, PAL["shirt"], 0.45))
    hatch_over(r, sleeve, box=(0.0, 0.0, 1.0, 0.40))
    hatch_over(r, skin, box=(0.0, 0.52, 1.0, 1.0))


def vest_region(r, key, base, lapel=False):
    if lapel:
        bands(r, base, light=0.22, dark=0.30)
        r.line([(0.82, 0.02), (0.82, 0.98)], mix(base, WHITE, 0.28), 2)
        r.line([(0.66, 0.04), (0.66, 0.96)], mix(base, INK, 0.40), 1)
        if key == "front":
            r.ell(0.50, 0.16, 0.10, 0.04, mix(base, WHITE, 0.30))
            r.ell(0.50, 0.84, 0.10, 0.04, mix(base, INK, 0.45))
        hatch_over(r, base)
        return
    bands(r, base, light=0.20, dark=0.34)
    if key == "front":
        r.rect(0.47, 0.0, 0.53, 1.0, mix(base, INK, 0.55))
        for u0, u1 in ((0.14, 0.40), (0.60, 0.86)):
            r.outline(u0, 0.56, u1, 0.84, mix(base, INK, 0.48), 2)
            r.line([(u0 + 0.03, 0.59), (u0 + 0.03, 0.81)], mix(base, WHITE, 0.22), 1)
        for v in (0.16, 0.34, 0.70, 0.88):
            r.ell(0.565, v, 0.028, 0.016, mix(base, WHITE, 0.28))
        r.line([(0.08, 0.01), (0.08, 0.99)], mix(base, INK, 0.38), 1)
        r.line([(0.92, 0.01), (0.92, 0.99)], mix(base, INK, 0.38), 1)
    elif key == "back":
        r.line([(0.50, 0.0), (0.50, 1.0)], mix(base, INK, 0.42), 2)
        r.rect(0.20, 0.30, 0.80, 0.34, mix(base, INK, 0.32))
        r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.26))
    hatch_over(r, base)


def hand_region(r, key, base):
    bands(r, base, light=0.14, dark=0.26)
    if key == "front":
        for u in (0.30, 0.42, 0.58, 0.70):
            r.line([(u, 0.50), (u + (u - 0.50) * 0.14, 0.94)], mix(base, INK, 0.42), 1)
        for u in (0.20, 0.38, 0.60, 0.78):
            r.ell(u, 0.86, 0.055, 0.055, PAL["dark"])
            r.ell(u, 0.85, 0.032, 0.032, mix(PAL["dark"], WHITE, 0.20))
        r.line([(0.10, 0.52), (0.90, 0.50)], mix(base, INK, 0.34), 1)
        r.ell(0.50, 0.24, 0.18, 0.07, mix(base, PAL["shirt"], 0.45))
    else:
        r.rect(0.0, 0.84, 1.0, 1.0, mix(base, INK, 0.30))
    hatch_over(r, base)


def pants_region(name, r, key, base):
    bands(r, base, light=0.16, dark=0.30)
    soil = PAL["soil"]
    if name == "Trousers_Waist":
        if key == "front":
            r.rect(0.0, 0.0, 1.0, 0.14, mix(base, INK, 0.38))
            r.line([(0.50, 0.14), (0.50, 0.46)], mix(base, INK, 0.40), 1)
            r.outline(0.08, 0.24, 0.30, 0.34, mix(base, INK, 0.42), 1)
            r.outline(0.70, 0.24, 0.92, 0.34, mix(base, INK, 0.42), 1)
            r.ell(0.24, 0.74, 0.17, 0.11, soil)
            r.ell(0.74, 0.82, 0.14, 0.09, soil)
            r.ell(0.52, 0.66, 0.08, 0.05, mix(soil, base, 0.30))
        else:
            r.rect(0.0, 0.0, 1.0, 0.14, mix(base, INK, 0.30))
            r.ell(0.40, 0.78, 0.20, 0.12, soil)
    elif name.startswith("Thigh"):
        r.line([(0.16, 0.06), (0.22, 0.46), (0.14, 0.86)], mix(base, INK, 0.30), 1)
        r.line([(0.84, 0.06), (0.78, 0.46), (0.86, 0.86)], mix(base, INK, 0.30), 1)
        if key == "front":
            r.ell(0.50, 0.84, 0.29, 0.13, mix(base, INK, 0.55))
            r.ell(0.50, 0.84, 0.23, 0.095, PAL["skin"])
            r.ell(0.44, 0.82, 0.05, 0.028, mix(PAL["skin"], PAL["shirt"], 0.5))
            for du in (-0.24, -0.10, 0.08, 0.22):
                r.ell(0.5 + du, 0.735, 0.035, 0.022, mix(base, INK, 0.5))
        else:
            r.ell(0.50, 0.14, 0.30, 0.10, soil)
    else:  # Shin
        r.rect(0.0, 0.0, 1.0, 0.08, mix(base, INK, 0.28))
        for i in range(4):
            u = i * 0.25
            r.rect(u + 0.01, 0.82, u + 0.14, 1.0, mix(base, INK, 0.44))
            r.rect(u + 0.14, 0.90, u + 0.24, 1.0, mix(base, INK, 0.24))
        if key == "front":
            r.line([(0.30, 0.10), (0.42, 0.40), (0.34, 0.74)], mix(base, INK, 0.32), 1)
            r.line([(0.66, 0.12), (0.58, 0.42), (0.70, 0.72)], mix(base, INK, 0.32), 1)
            r.ell(0.28, 0.88, 0.14, 0.07, soil)
            r.ell(0.74, 0.80, 0.12, 0.06, soil)
        else:
            r.ell(0.50, 0.88, 0.28, 0.08, soil)
    hatch_over(r, base, dense=0.8)


def boot_region(r, key, base):
    sole = PAL["sole"]
    r.fill(base)
    r.rect(0.0, 0.0, 1.0, 0.24, mix(base, WHITE, 0.18))
    r.rect(0.0, 0.24, 1.0, 0.44, base)
    r.rect(0.0, 0.44, 1.0, 0.70, mix(base, INK, 0.28))
    r.rect(0.0, 0.70, 1.0, 0.74, mix(sole, WHITE, 0.24))
    r.rect(0.0, 0.74, 1.0, 1.0, sole)
    r.rect(0.0, 0.86, 1.0, 1.0, mix(sole, INK, 0.36))
    for u in (0.08, 0.26, 0.44, 0.62, 0.80):
        r.rect(u, 0.88, u + 0.07, 0.98, mix(sole, WHITE, 0.18))
    if key == "front":
        for v in (0.14, 0.27, 0.40, 0.53):
            r.rect(0.30, v, 0.70, v + 0.045, mix(base, INK, 0.48))
            r.ell(0.23, v + 0.022, 0.065, 0.028, mix(base, WHITE, 0.36))
            r.ell(0.77, v + 0.022, 0.065, 0.028, mix(base, WHITE, 0.36))
        r.line([(0.23, 0.14), (0.77, 0.58)], mix(base, WHITE, 0.30), 1)
        r.ell(0.50, 0.66, 0.24, 0.04, mix(base, INK, 0.45))
    elif key == "top":
        r.rect(0.0, 0.0, 1.0, 0.20, mix(base, WHITE, 0.14))
        r.line([(0.10, 0.42), (0.90, 0.42)], mix(base, INK, 0.38), 1)
    else:
        r.ell(0.50, 0.66, 0.30, 0.06, mix(base, INK, 0.35))
    sp = max(2.2, min(r.w, r.h * 0.55) / 8.0)
    r.hatch(mix(base, INK, 0.42), spacing=sp, direction=1, width=1, box=(0.0, 0.0, 1.0, 0.70))
    r.hatch(mix(base, WHITE, 0.30), spacing=sp * 1.8, direction=-1, width=1, box=(0.0, 0.0, 1.0, 0.70))


def paint_region(name, key, r, base):
    if name == "Head":
        head_region(r, key)
    elif name == "Hair":
        hair_region(r, key)
    elif name == "Neck":
        neck_region(r, key)
    elif name in ("Shirt_Torso", "Shirt_Tatter_Hem") or name.startswith("UpperArm"):
        shirt_region(name, r, key, base)
    elif name.startswith("ForeArm"):
        forearm_region(r, key)
    elif name == "Vest_Body":
        vest_region(r, key, base)
    elif name.startswith("Vest_Lapel"):
        vest_region(r, key, base, lapel=True)
    elif name.startswith("Hand"):
        hand_region(r, key, base)
    elif name in ("Trousers_Waist",) or name.startswith("Thigh") or name.startswith("Shin"):
        pants_region(name, r, key, base)
    elif name.startswith("Boot"):
        boot_region(r, key, base)
    elif name == "Belt":
        bands(r, base, light=0.20, dark=0.25)
        for u in (0.05, 0.17, 0.29, 0.41, 0.53, 0.65, 0.77, 0.89):
            r.rect(u, 0.12, u + 0.06, 0.18, mix(base, WHITE, 0.32))
            r.rect(u, 0.82, u + 0.06, 0.88, mix(base, WHITE, 0.32))
        if key == "front":
            r.ell(0.10, 0.50, 0.04, 0.07, mix(base, INK, 0.55))
            r.ell(0.90, 0.50, 0.04, 0.07, mix(base, INK, 0.55))
        hatch_over(r, base)
    elif name == "Buckle":
        bands(r, base, light=0.24, dark=0.28)
        r.outline(0.16, 0.18, 0.84, 0.82, mix(base, WHITE, 0.36), 2)
        r.rect(0.26, 0.30, 0.74, 0.70, mix(base, INK, 0.35))
        r.line([(0.50, 0.30), (0.50, 0.70)], mix(base, WHITE, 0.30), 1)
        hatch_over(r, base, dense=0.8)
    elif name == "Key_Ring":
        bands(r, base, light=0.26, dark=0.30)
        r.ell(0.50, 0.22, 0.20, 0.12, mix(base, INK, 0.55))
        r.ell(0.50, 0.22, 0.10, 0.06, mix(base, INK, 0.85))
        for u in (0.30, 0.46, 0.62):
            r.rect(u, 0.48, u + 0.08, 0.92, mix(base, WHITE, 0.30))
        r.rect(0.22, 0.48, 0.78, 0.58, mix(base, INK, 0.35))
        hatch_over(r, base, dense=0.8)
    elif name.startswith("Lanyard_Cord"):
        bands(r, base, light=0.18, dark=0.28)
        r.rect(0.0, 0.0, 0.08, 1.0, mix(base, INK, 0.38))
        r.rect(0.92, 0.0, 1.0, 1.0, mix(base, INK, 0.38))
        sp = max(2.0, min(r.w, r.h) / 11.0)
        r.hatch(mix(base, INK, 0.42), spacing=sp, direction=1, width=1)
        r.hatch(mix(base, WHITE, 0.30), spacing=sp * 1.6, direction=-1, width=1)
    elif name == "ID_Card":
        bands(r, base, light=0.05, dark=0.18)
        r.rect(0.0, 0.40, 1.0, 0.55, PAL["shirt"])
        r.rect(0.0, 0.40, 1.0, 0.43, mix(PAL["shirt"], INK, 0.35))
        r.rect(0.0, 0.52, 1.0, 0.55, mix(PAL["shirt"], INK, 0.35))
        r.outline(0.12, 0.13, 0.46, 0.36, mix(base, INK, 0.42), 1)
        r.ell(0.50, 0.07, 0.05, 0.06, mix(base, INK, 0.55))
        r.line([(0.60, 0.16), (0.88, 0.16)], mix(base, INK, 0.35), 1)
        r.line([(0.60, 0.24), (0.84, 0.24)], mix(base, INK, 0.28), 1)
        sp = max(2.2, min(r.w, r.h) / 12.0)
        r.hatch(mix(base, INK, 0.30), spacing=sp, direction=1, width=1)
    else:
        bands(r, base)
        hatch_over(r, base)


def paint_tile(name, base):
    s = L.PART_BY_NAME[name][6]
    tile = Image.new("RGB", (s, s), mix(base, INK, 0.55))
    dr = ImageDraw.Draw(tile)
    k = max(1.0, s / 128.0)
    for key, (u0, v0, u1, v1) in L.PRESETS["default"].items():
        rect = (u0 * s, v0 * s, u1 * s, v1 * s)
        paint_region(name, key, Reg(dr, rect, k), base)
    return tile


def main():
    canvas = Image.new("RGB", (L.ATLAS, L.ATLAS), INK)
    for p in L.PARTS:
        name = p[0]
        tx, ty, s = L.TILES[name]
        tile = paint_tile(name, BASE[name])
        canvas.paste(tile, (tx, ty))
        assert 0 <= tx and tx + s <= L.ATLAS and 0 <= ty and ty + s <= L.ATLAS, name
    canvas.save(OUT, "PNG")
    print("ATLAS %s %d bytes, %d tiles, used height %d" % (
        OUT, os.path.getsize(OUT), len(L.PARTS), L.ATLAS_USED_H))


if __name__ == "__main__":
    main()

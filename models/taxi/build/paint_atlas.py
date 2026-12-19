"""Clean hand-painted 1024 px atlas for taxi (system Python + PIL).

One square tile per part (85 tiles), 3 hard horizontal value bands plus crisp
seams, hardware marks and clean rust chips only. No diagonal wedges, no
per-tile ink frames, no hatching, blobs, smears, cracks, lettering or
near-black pixels. Palette from concept_art/vehicles/taxi.jpg (faded yellow,
black-and-cream checker band, grey primer door, dark rack, olive duffel,
grey-tan case), inside the new-set luma band. No lettering on any tile; the
roof sign is a blank yellow box with a crisp inset frame.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "taxi-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def shade(c, f):
    return tuple(max(48, min(230, int(round(v * f)))) for v in c)


PAL = dict(
    # taxi yellow: #A88334 base / #BD9646 light / #8C6C2A dark (tile mean 124-134)
    taxi=H(L.TAXI), taxi_lt=H("BD9646"), taxi_dk=H("8C6C2A"),
    # slightly brighter yellow for the two checker-band tiles (body, primer door)
    taxi2=H("B08B3A"), taxi2_lt=H("C8A04E"), taxi2_dk=H("97762F"),
    primer2=H("98958A"), primer2_lt=H("AAA79C"), primer2_dk=H("807D72"),
    # bare grey primer for the left rear door
    primer=H(L.PRIMER), primer_lt=H("9C998E"), primer_dk=H("747166"),
    # checker band: cream and dark brown squares
    cream=H("C6B898"), chk_dk=H("4C4438"),
    bag=H(L.BAG), bag_lt=H("A39C7C"), bag_dk=H("6E6850"),
    case=H(L.CASE), case_lt=H("A8A090"), case_dk=H("77705F"),
    steel=H(L.STEEL), steel_lt=H("A5A8A0"), steel_dk=H("5A5E5C"),
    dust=H("8A7A64"),
    trim=H(L.TRIM), trim_lt=H("8A8174"), trim_dk=H("524B43"),
    rubber=H(L.RUBBER), rubber_lt=H("7A756C"), rubber_dk=H("4A4640"),
    glass=H(L.GLASS), glass_lt=H("8A9794"), glass_dk=H("465454"),
    ochre=H(L.OCHRE), ochre_lt=H("D0A65C"), ochre_dk=H("866530"),
    brick=H(L.BRICK), brick_lt=H("AD5E4C"), brick_dk=H("6A332A"),
    grille=H(L.GRILLE), grille_lt=H("837D72"), grille_dk=H("55504A"),
    plate=H(L.PLATE), plate_lt=H("D8CEB6"), plate_dk=H("A0957E"),
    rust=H("9A5636"), rust_dk=H("703A26"), rust_lt=H("B86E48"),
    rim=H("6E6658"), rim_lt=H("8A8272"), rim_dk=H("4E463C"),
    mirror_glass=H("9FA8A4"), mirror_lt=H("B4BDB8"), mirror_dk=H("7C8884"),
    seam=H("3E3628"),
    ink=H("3B3028"), bg=H("5E574E"),
)

# Door seam z positions shared by the body and belt tiles (0.04 m wide).
SEAM_Z = (-0.94, 0.03, 0.92)
SEAM_W = 0.04
BODY_Z = (-2.18, 2.18)
BELT_Z = (-0.94, 1.12)
DOOR_Z = (0.06, 0.90)
DOOR_Y = (0.30, 0.74)
BODY_Y = (0.28, 0.74)
CHK_W = 0.10
CHK_Y = (0.64, 0.74)


def seam_u(z, z0, z1):
    return (z - z0) / (z1 - z0), SEAM_W / (z1 - z0)


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=0.025):
        self.d.line([self.P(u, v) for u, v in pts], fill=c, width=max(1, int(round(w * self.w))))

    def ell(self, cu, cv, ru, c, rv=None):
        x, y = self.P(cu, cv)
        rx = ru * self.w
        ry = (rv if rv is not None else ru) * self.h
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)

    def bands(self, base, light, dark, tall=False):
        """Three flat horizontal bands with crisp 2 px edges (no diagonal)."""
        self.rect(0, 0, 1, 1, base)
        lh = 0.28 if tall else 0.20
        d0 = 0.64 if tall else 0.60
        self.rect(0, 0, 1, lh, light)
        self.rect(0, d0, 1, 1, dark)
        self.d.line([self.P(0, lh), self.P(1, lh)], fill=shade(light, 0.90), width=2)
        self.d.line([self.P(0, d0), self.P(1, d0)], fill=shade(dark, 1.08), width=2)

    def chip(self, u0, v0, u1, v1):
        """Hard-edged rust chip: light upper facet, dark lower bevel."""
        self.poly([(u0, v0), (u1, v0), (u1 - 0.014, v1), (u0 + 0.008, v1)], PAL["rust"])
        vm = v0 + (v1 - v0) * 0.40
        self.poly([(u0, v0), (u1, v0), (u1 - 0.006, vm), (u0 + 0.004, vm)], PAL["rust_lt"])
        self.line([(u0 + 0.008, v1), (u1 - 0.014, v1)], PAL["rust_dk"], 0.022)

    def checker(self, z0, z1, y0, y1, v0, v1):
        """Black-and-cream checker band in world z/y mapped to tile u/v."""
        rows = 2
        for i in range(int(round((BODY_Z[1] - BODY_Z[0]) / CHK_W))):
            za = BODY_Z[0] + i * CHK_W
            zb = za + CHK_W
            a, b = max(za, z0), min(zb, z1)
            if b - a < 1e-6:
                continue
            ua = (a - z0) / (z1 - z0)
            ub = (b - z0) / (z1 - z0)
            for j in range(rows):
                va = v0 + (v1 - v0) * (j / rows)
                vb = v0 + (v1 - v0) * ((j + 1) / rows)
                c = PAL["cream"] if (i + j) % 2 == 0 else PAL["chk_dk"]
                self.rect(ua, va, ub, vb, c)
        self.rect(0, v1, 1, min(1.0, v1 + 0.010), PAL["chk_dk"])


def paint_tile(name, rect):
    p = L.PART_BY_NAME[name]
    style = p[7].get("style", "body")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    yb, yl, yd = PAL["taxi"], PAL["taxi_lt"], PAL["taxi_dk"]
    stb, stl, std = PAL["steel"], PAL["steel_lt"], PAL["steel_dk"]
    tb, tl, td = PAL["trim"], PAL["trim_lt"], PAL["trim_dk"]
    rb, rl, rd = PAL["rubber"], PAL["rubber_lt"], PAL["rubber_dk"]
    ink = PAL["ink"]

    if style == "body":
        # faded yellow 4-door lower body: checker band on the top strip (y
        # 0.64..0.74 = bbox top), broken rust sill blocks with gaps at the
        # seams, crease, 3 full-height door seams, a few clean chips
        t.bands(PAL["taxi2"], PAL["taxi2_lt"], PAL["taxi2_dk"])
        t.checker(BODY_Z[0], BODY_Z[1], BODY_Y[0], BODY_Y[1],
                  (BODY_Y[1] - CHK_Y[1]) / (BODY_Y[1] - BODY_Y[0]),
                  (BODY_Y[1] - CHK_Y[0]) / (BODY_Y[1] - BODY_Y[0]))
        # rust sill blocks (v 0.80..1.00): stepped tops, gaps at the seams
        sill = [
            [(0.03, 0.86), (0.10, 0.86), (0.10, 0.82), (0.26, 0.82), (0.26, 1.0), (0.03, 1.0)],
            [(0.33, 0.91), (0.37, 0.91), (0.37, 0.85), (0.49, 0.85), (0.49, 1.0), (0.33, 1.0)],
            [(0.55, 0.88), (0.62, 0.88), (0.62, 0.84), (0.67, 0.84), (0.67, 1.0), (0.55, 1.0)],
            [(0.75, 0.86), (0.83, 0.86), (0.83, 0.91), (0.95, 0.91), (0.95, 1.0), (0.75, 1.0)],
        ]
        for poly in sill:
            t.poly(poly, PAL["rust"])
        t.poly([(0.03, 0.82), (0.26, 0.82), (0.26, 0.85), (0.03, 0.88)], PAL["rust_lt"])
        t.poly([(0.37, 0.85), (0.49, 0.85), (0.49, 0.89), (0.37, 0.90)], PAL["rust_lt"])
        t.poly([(0.55, 0.91), (0.67, 0.91), (0.67, 0.96), (0.55, 0.98)], PAL["rust_dk"])
        t.poly([(0.75, 0.91), (0.95, 0.91), (0.95, 0.96), (0.75, 0.95)], PAL["rust_dk"])
        # body crease on the mid door
        t.rect(0.0, 0.455, 1.0, 0.480, yd)
        t.rect(0.0, 0.480, 1.0, 0.496, yl)
        # 3 full-height door seams at z -0.94 / 0.03 / 0.92
        for z in SEAM_Z:
            u, w = seam_u(z, BODY_Z[0], BODY_Z[1])
            t.rect(u - w * 0.5, 0.0, u + w * 0.5, 1.0, PAL["seam"])
            t.rect(u + w * 0.5, 0.0, u + w * 0.5 + 0.012, 1.0, yl)
        t.chip(0.36, 0.52, 0.46, 0.59)
        t.chip(0.70, 0.68, 0.82, 0.76)
        t.chip(0.88, 0.90, 0.96, 0.97)
    elif style == "primer_door":
        # bare grey primer left rear door: primer bands, the same checker band
        # at the top aligned with the body grid, seam edges, rust chips low
        pb, pl, pd = PAL["primer2"], PAL["primer2_lt"], PAL["primer2_dk"]
        t.bands(pb, pl, pd)
        t.rect(0, 0, 1, (DOOR_Y[1] - CHK_Y[1]) / (DOOR_Y[1] - DOOR_Y[0]), PAL["taxi2_lt"])
        t.checker(DOOR_Z[0], DOOR_Z[1], DOOR_Y[0], DOOR_Y[1],
                  (DOOR_Y[1] - CHK_Y[1]) / (DOOR_Y[1] - DOOR_Y[0]),
                  (DOOR_Y[1] - CHK_Y[0]) / (DOOR_Y[1] - DOOR_Y[0]))
        t.rect(0.0, 0.0, 0.022, 1.0, PAL["seam"])
        t.rect(0.978, 0.0, 1.0, 1.0, PAL["seam"])
        t.rect(0.022, 0.0, 0.030, 1.0, pl)
        t.chip(0.14, 0.90, 0.30, 0.98)
        t.chip(0.58, 0.88, 0.72, 0.97)
    elif style == "belt":
        # yellow cabin beltline with a thin bright window-sill trim strip and 3 seams
        t.bands(yb, yl, yd, tall=True)
        t.rect(0.0, 0.06, 1.0, 0.12, stl)
        t.rect(0.0, 0.12, 1.0, 0.15, std)
        t.chip(0.60, 0.80, 0.70, 0.92)
        for z in SEAM_Z:
            u, w = seam_u(z, BELT_Z[0], BELT_Z[1])
            u0 = max(0.0, u - w * 0.5)
            u1 = min(1.0, u + w * 0.5)
            t.rect(u0, 0.0, u1, 1.0, PAL["seam"])
            if u1 + 0.016 <= 1.0:
                t.rect(u1, 0.0, u1 + 0.016, 1.0, yl)
    elif style == "hood":
        t.bands(yb, yl, yd)
        # hood centre crease: one crisp dark line with a light lip
        t.rect(0.488, 0.0, 0.512, 1.0, yd)
        t.rect(0.512, 0.0, 0.520, 1.0, yl)
        # rust on the hood front edge (top of tile), 2 clean chips
        t.chip(0.10, 0.03, 0.24, 0.12)
        t.chip(0.66, 0.04, 0.78, 0.11)
    elif style == "trunk":
        t.bands(yb, yl, yd)
        # rust chips along the trunk rear/lower edge
        t.chip(0.08, 0.86, 0.20, 0.96)
        t.chip(0.72, 0.88, 0.86, 0.96)
    elif style == "deck":
        t.bands(yb, yl, yd)
        # small round boot lock on the boot face (rear face at z 2.32, above the trim bar): steel disc with ring
        t.ell(0.50, 0.26, 0.040, td, rv=0.20)
        t.ell(0.50, 0.26, 0.026, stl, rv=0.13)
        t.ell(0.50, 0.27, 0.012, std, rv=0.06)
        t.chip(0.74, 0.62, 0.86, 0.74)
        t.chip(0.12, 0.68, 0.22, 0.78)
    elif style == "quarter":
        t.bands(yb, yl, yd)
        t.chip(0.10, 0.84, 0.24, 0.95)
        t.chip(0.62, 0.86, 0.78, 0.96)
    elif style == "roof":
        t.bands(yb, yl, yd)
        t.chip(0.10, 0.84, 0.22, 0.94)
        t.chip(0.74, 0.86, 0.88, 0.95)
    elif style == "pillar":
        t.bands(yb, yl, yd)
    elif style == "fascia":
        t.bands(yb, yl, yd, tall=True)
        t.chip(0.08, 0.88, 0.18, 0.96)
        t.chip(0.74, 0.87, 0.84, 0.95)
    elif style == "fender":
        t.bands(yb, yl, yd)
        t.chip(0.08, 0.82, 0.20, 0.94)
        t.chip(0.44, 0.86, 0.58, 0.96)
        t.chip(0.76, 0.84, 0.90, 0.95)
    elif style == "roof_sign":
        # blank yellow roof sign: bands, crisp inset frame, no lettering
        t.bands(yb, yl, yd, tall=True)
        t.rect(0.05, 0.10, 0.95, 0.125, yd)
        t.rect(0.05, 0.125, 0.95, 0.14, yl)
        t.rect(0.05, 0.86, 0.95, 0.875, yd)
        t.rect(0.05, 0.875, 0.95, 0.89, yl)
        t.rect(0.05, 0.10, 0.065, 0.89, yd)
        t.rect(0.935, 0.10, 0.95, 0.89, yd)
    elif style == "rack":
        t.bands(tb, tl, td)
        t.rect(0.06, 0.36, 0.94, 0.42, td)
        t.rect(0.06, 0.64, 0.94, 0.68, tl)
    elif style == "bag":
        # olive duffel: bands, 2 dark straps, steel buckles
        bb, bl, bd = PAL["bag"], PAL["bag_lt"], PAL["bag_dk"]
        t.bands(bb, bl, bd)
        for u in (0.24, 0.64):
            t.rect(u, 0.06, u + 0.07, 0.94, td)
            t.rect(u + 0.015, 0.42, u + 0.055, 0.54, stl)
        t.rect(0.06, 0.70, 0.94, 0.735, bd)
    elif style == "case":
        # grey-tan hard suitcase: bands, 2 latches, seam line
        cb, cl, cd = PAL["case"], PAL["case_lt"], PAL["case_dk"]
        t.bands(cb, cl, cd)
        t.rect(0.06, 0.50, 0.94, 0.525, cd)
        t.rect(0.06, 0.525, 0.94, 0.54, cl)
        for u in (0.20, 0.68):
            t.rect(u, 0.09, u + 0.12, 0.20, td)
            t.rect(u + 0.02, 0.12, u + 0.10, 0.17, stl)
    elif style == "fuel_cap":
        t.bands(tb, tl, td)
        t.ell(0.50, 0.50, 0.34, td)
        t.ell(0.50, 0.50, 0.26, stb)
        t.ell(0.50, 0.50, 0.10, stl)
    elif style == "cowl":
        t.bands(tb, tl, td)
        t.rect(0.08, 0.42, 0.92, 0.47, td)
        t.rect(0.08, 0.56, 0.92, 0.61, tl)
    elif style == "grille":
        t.bands(PAL["grille"], PAL["grille_lt"], PAL["grille_dk"])
        for v in (0.18, 0.42, 0.66):
            t.rect(0.05, v, 0.95, v + 0.13, PAL["grille_dk"])
            t.rect(0.05, v + 0.13, 0.95, v + 0.16, PAL["grille_lt"])
        # centre oval emblem (plain steel, no badge text)
        t.ell(0.50, 0.50, 0.075, std, rv=0.20)
        t.ell(0.50, 0.50, 0.052, stl, rv=0.15)
    elif style == "grille_bar":
        t.bands(PAL["steel"], stl, std)
    elif style == "headlight":
        t.rect(0, 0, 1, 1, PAL["plate"])
        t.rect(0, 0, 1, 0.16, PAL["plate_lt"])
        t.rect(0, 0.30, 1, 0.62, PAL["plate_lt"])
        t.rect(0, 0.76, 1, 1, PAL["plate_dk"])
    elif style == "headlight_div":
        t.bands(tb, tl, td)
    elif style == "turn":
        t.bands(PAL["ochre"], PAL["ochre_lt"], PAL["ochre_dk"])
        t.rect(0.10, 0.38, 0.90, 0.50, PAL["ochre_lt"])
    elif style in ("tail_light_l", "tail_light_r"):
        # wide red lamp with pale reverse block on the inner end and a dark divider
        mir = style.endswith("_l")

        def R(u0, u1, v0, v1, c):
            if mir:
                u0, u1 = 1.0 - u1, 1.0 - u0
            t.rect(u0, v0, u1, v1, c)
        R(0.0, 1.0, 0.0, 1.0, PAL["brick"])
        R(0.0, 1.0, 0.0, 0.15, PAL["brick_lt"])
        R(0.0, 1.0, 0.84, 1.0, PAL["brick_dk"])
        R(0.46, 1.0, 0.20, 0.80, PAL["brick_lt"])
        R(0.46, 1.0, 0.62, 0.80, PAL["brick_dk"])
        # pale reverse block on the inner end
        R(0.10, 0.40, 0.14, 0.86, PAL["plate"])
        R(0.10, 0.40, 0.14, 0.28, PAL["plate_lt"])
        R(0.10, 0.40, 0.74, 0.86, PAL["plate_dk"])
        # dark divider
        R(0.42, 0.48, 0.04, 0.96, td)
        R(0.02, 0.08, 0.06, 0.94, PAL["brick_dk"])
    elif style in ("glass", "glass_rear", "glass_side"):
        t.bands(PAL["glass"], PAL["glass_lt"], PAL["glass_dk"])
        t.rect(0.04, 0.32, 0.96, 0.40, PAL["glass_lt"])
        t.rect(0.04, 0.52, 0.96, 0.56, PAL["glass_dk"])
    elif style == "bumper":
        t.bands(stb, stl, std)
        t.rect(0.04, 0.28, 0.96, 0.34, std)
        t.rect(0.04, 0.34, 0.96, 0.38, stl)
        t.rect(0.04, 0.66, 0.96, 0.72, std)
        t.rect(0.04, 0.72, 0.96, 0.76, stl)
    elif style == "latch":
        t.bands(stb, stl, std)
        t.rect(0.10, 0.42, 0.90, 0.54, stl)
        t.rect(0.10, 0.54, 0.90, 0.58, std)
    elif style in ("handle", "mirror_arm"):
        t.bands(rb, rl, rd)
        t.rect(0.10, 0.42, 0.90, 0.54, rl)
        t.rect(0.10, 0.54, 0.90, 0.58, rd)
    elif style == "plate":
        t.bands(PAL["plate"], PAL["plate_lt"], PAL["plate_dk"])
        t.d.rectangle([t.P(0.025, 0.025), t.P(0.975, 0.975)], outline=PAL["plate_dk"], width=2)
        t.ell(0.15, 0.20, 0.022, PAL["plate_dk"])
        t.ell(0.85, 0.80, 0.022, PAL["plate_dk"])
    elif style == "mirror":
        t.rect(0, 0, 1, 1, tb)
        t.rect(0, 0, 1, 0.14, tl)
        t.rect(0, 0.86, 1, 1, td)
        t.rect(0.12, 0.16, 0.88, 0.84, PAL["mirror_glass"])
        t.rect(0.12, 0.26, 0.88, 0.38, PAL["mirror_lt"])
        t.rect(0.12, 0.68, 0.88, 0.84, PAL["mirror_dk"])
    elif style in ("side_trim", "belt_trim"):
        # black rubber rub strip
        t.bands(rb, rl, rd)
        t.rect(0.04, 0.44, 0.96, 0.50, rd)
        t.rect(0.04, 0.58, 0.96, 0.62, rl)
    elif style == "rear_trim":
        t.bands(tb, tl, td)
        t.rect(0.04, 0.42, 0.96, 0.46, td)
        t.rect(0.04, 0.54, 0.96, 0.58, tl)
    elif style in ("exhaust", "axle"):
        t.bands(tb, tl, td)
        t.rect(0.06, 0.34, 0.94, 0.40, td)
        t.rect(0.06, 0.64, 0.94, 0.68, tl)
    elif style == "tyre":
        t.rect(0, 0, 1, 0.5, rb)
        t.rect(0, 0, 1, 0.10, rl)
        t.rect(0, 0.40, 1, 0.5, rd)
        for i in range(12):
            u = i / 12.0
            c = rl if i % 2 == 0 else rd
            t.rect(u + 0.015, 0.14, u + 0.060, 0.38, c)
        t.line([(0, 0.12), (1, 0.12)], rd, 0.02)
        t.line([(0, 0.40), (1, 0.40)], rd, 0.025)
        t.rect(0, 0.50, 1, 0.60, rl)
        t.rect(0, 0.60, 1, 0.86, rb)
        t.rect(0, 0.86, 1, 0.90, rl)
        t.rect(0, 0.90, 1, 0.97, PAL["ink"])
        t.rect(0, 0.97, 1, 1.0, rd)
        t.line([(0, 0.60), (1, 0.60)], rd, 0.03)
    elif style == "rim":
        # dark brown-grey steel wheel: barrel top half, lid/cap bottom half
        wb, wl, wd = PAL["rim"], PAL["rim_lt"], PAL["rim_dk"]
        t.rect(0, 0, 1, 0.5, wb)
        t.rect(0, 0.0, 1, 0.16, wd)
        t.rect(0, 0.20, 1, 0.34, PAL["dust"])
        t.rect(0, 0.36, 1, 0.5, wl)
        t.rect(0, 0.5, 1, 1.0, wb)
        t.rect(0, 0.55, 1, 0.68, wl)
        t.rect(0, 0.68, 1, 0.80, PAL["dust"])
        t.rect(0, 0.80, 1, 0.90, wb)
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.045, 0.80, u + 0.045, 0.94, wl)
        t.rect(0, 0.94, 1, 1.0, ink)
        t.rect(0.44, 0.58, 0.56, 0.66, wd)
    else:
        t.bands(yb, yl, yd)


IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), PAL["bg"])
for _p in L.PARTS:
    _name = _p[0]
    _tx, _ty, _s = L.TILES[_name]
    paint_tile(_name, (_tx, _ty, _tx + _s, _ty + _s))
IMG.save(OUT, optimize=True)

px = IMG.load()
pil_min = 255
rec_min = 255.0
for y in range(L.ATLAS):
    for x in range(L.ATLAS):
        r, g, b = px[x, y]
        v = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if v < rec_min:
            rec_min = v
        pv = 0.299 * r + 0.587 * g + 0.114 * b
        if pv < pil_min:
            pil_min = pv
print("ATLAS %s %d bytes %dx%d used_h=%d min_luma_pil=%.2f rec709=%.2f" % (
    OUT, os.path.getsize(OUT), L.ATLAS, L.ATLAS, L.ATLAS_USED_H, pil_min, rec_min))

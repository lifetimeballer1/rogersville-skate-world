"""Fix pass 3 for prop-floodlight (branch model/prop-floodlight).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/prop-floodlight/apply3.py

Clean 3-band atlas with 21 rectangular face-band tiles (no filler), luma floor
46.0, lifted palette, Yoke_Bar z -0.007 (passes through Mast_Upper), Yoke_Neck
z -0.054 (2 mm clear of mast, seated on bar front), Conduit_Box z -0.08 (butts
mast front, no intrusion). Idempotent: if the fixpass3 marker is present it
skips that file. Does not build the GLB (run build_prop_floodlight.py in the
open Blender window after apply).
"""
import os

LAYOUT = os.path.join("models", "prop-floodlight", "build", "layout.py")
BUILD = os.path.join("models", "prop-floodlight", "build", "build_prop_floodlight.py")
PAINT = os.path.join("models", "prop-floodlight", "build", "paint_atlas.py")
SPEC = os.path.join("models", "specs", "prop-floodlight.md")
MARK_L = "fixpass3-prop-floodlight-clean-atlas"
MARK_P = "Fix pass 3: clean atlas"
MARK_S = "<!-- fixpass3-prop-floodlight -->"
PAINT_SRC = '"""Hand-painted 1024 px atlas for prop-floodlight (system Python + PIL).\n\nFix pass 3: clean atlas, no hatching/blobs/wear. 21 rectangular face-band tiles\n(one per part, width TILE_PX, height = width * UV_BAND, 2 px pad, no filler).\nEvery tile has 3 hard value bands and crisp seams/detail. Palette from the spec\nhexes (lifted for the dark parts): wet asphalt #4C5A60 (base, gussets, collar,\ncap, yokes, visors), steel #56606A (bolts, lower mast, conduit box), upper mast\n#7F8580, weathered wood #8C7A64 with two crisp rust #A6512A patches on the lamp\ncases, cable #4B4D4B, warm lens #F5D9A0 paint only (not emissive). Wrapped\ntiles (masts, collar, cable): u along the axis 0..1, v around the section once.\nBox tiles: fit band with v normalized by layout.UV_BAND, so the main face fills\nthe tile. Luma floor 46.0, PIL convert("L") min >= 44 (target 46) on every atlas pixel.\n"""\nimport math\nimport os\nimport sys\nfrom PIL import Image, ImageDraw\n\nHERE = os.path.dirname(os.path.abspath(__file__))\nsys.path.insert(0, HERE)\nimport layout as L\n\nOUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,\n                   "prop-floodlight-paint.png")\n\nCREAM = (255, 246, 226)\nRUST = (166, 81, 42)\n\n\ndef H(h):\n    h = h.lstrip("#")\n    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))\n\n\ndef mix(a, b, t):\n    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t\n    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))\n\n\ndef sh(c, f):\n    return tuple(max(0, min(255, int(round(v * f)))) for v in c)\n\n\nclass T:\n    def __init__(self, dr, rect):\n        self.d = dr\n        self.x0, self.y0, self.x1, self.y1 = rect\n        self.w = float(self.x1 - self.x0)\n        self.h = float(self.y1 - self.y0)\n        self.k = self.w / 100.0\n\n    def P(self, u, v):\n        return (self.x0 + u * self.w, self.y0 + v * self.h)\n\n    def fill(self, c):\n        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)\n\n    def poly(self, pts, c):\n        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)\n\n    def line(self, pts, c, w=1.4):\n        px = []\n        for u, v in pts:\n            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)\n            y = min(max(self.y0 + v * self.h, self.y0), self.y1 - 1)\n            px.append((x, y))\n        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))\n\n    def rect(self, u0, v0, u1, v1, c):\n        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)\n\n    def frame(self, u0, v0, u1, v1, c, w=1.6):\n        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)\n\n    def ell(self, cu, cv, ru, rv, c):\n        x, y = self.P(cu, cv)\n        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)\n\n    def ring(self, cu, cv, r, w_px, c):\n        x, y = self.P(cu, cv)\n        rx, ry = r * self.w, r * self.h\n        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(round(w_px * self.k))))\n\n\ndef lift_luma(img, floor=44.5):\n    """Hard gate: every atlas pixel has luma >= floor. Lifts dark pixels by an\n    equal RGB offset so hue is kept and luma rises by that offset."""\n    px = img.load()\n    w, h = img.size\n    n = 0\n    for y in range(h):\n        for x in range(w):\n            r, g, b = px[x, y][:3]\n            lum = 0.299 * r + 0.587 * g + 0.114 * b\n            if lum < floor:\n                k = int(math.ceil(floor - lum))\n                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))\n                n += 1\n    return n\n\n\ndef tones(ch):\n    return ch, mix(ch, CREAM, 0.36), mix(ch, (26, 20, 16), 0.38), mix(ch, (22, 16, 12), 0.62)\n\n\ndef box_bands(t, col):\n    base, light, dark, deep = tones(col)\n    t.fill(base)\n    t.rect(0.0, 0.0, 1.0, 0.30, light)\n    t.rect(0.0, 0.70, 1.0, 1.0, dark)\n    t.line([(0.0, 0.30), (1.0, 0.30)], deep, 1.6)\n    t.line([(0.0, 0.70), (1.0, 0.70)], deep, 1.6)\n    return base, light, dark, deep\n\n\ndef cyl_bands(t, col, light_t=0.42):\n    base = col\n    light = mix(col, CREAM, light_t)\n    dark = mix(col, (26, 20, 16), 0.38)\n    deep = mix(col, (22, 16, 12), 0.62)\n    t.fill(base)\n    t.rect(0.0, 0.36, 1.0, 0.64, light)\n    t.rect(0.0, 0.0, 1.0, 0.14, dark)\n    t.rect(0.0, 0.86, 1.0, 1.0, dark)\n    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.4)\n    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.4)\n    return base, light, dark, deep\n\n\ndef bolt(t, u, v, r, light, deep, steel):\n    t.ell(u, v, r, r, deep)\n    t.ell(u, v, r * 0.74, r * 0.74, light)\n    t.ell(u, v, r * 0.36, r * 0.36, steel)\n\n\ndef paint_tile(name, rect):\n    p = L.PART_BY_NAME[name]\n    col = H(p[4])\n    dr = ImageDraw.Draw(IMG)\n    t = T(dr, rect)\n    cream = H("#E8DFC8")\n    sage = H("#8A9B8B")\n    steel = H("#6F7C88")\n    rust = RUST\n\n    if name == "Base_Plate":\n        base, light, dark, deep = box_bands(t, col)\n        t.frame(0.03, 0.03, 0.97, 0.97, deep, 2.4)\n        t.frame(0.065, 0.065, 0.935, 0.935, mix(col, light, 0.45), 1.2)\n        for (cu, cv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):\n            t.ell(cu, cv, 0.066, 0.066, deep)\n            t.ell(cu, cv, 0.046, 0.046, steel)\n            t.ring(cu, cv, 0.038, 2.0, mix(steel, light, 0.55))\n            t.ell(cu - 0.010, cv - 0.010, 0.012, 0.012, mix(cream, col, 0.35))\n    elif name.startswith("Base_Bolt"):\n        base, light, dark, deep = box_bands(t, col)\n        t.frame(0.08, 0.08, 0.92, 0.92, deep, 2.2)\n        t.ell(0.50, 0.50, 0.30, 0.30, mix(col, light, 0.38))\n        t.ring(0.50, 0.50, 0.28, 2.2, deep)\n        t.ring(0.50, 0.50, 0.17, 1.6, mix(col, light, 0.62))\n        t.ell(0.50, 0.50, 0.085, 0.085, deep)\n        t.ell(0.44, 0.44, 0.035, 0.035, mix(cream, col, 0.25))\n    elif name.startswith("Gusset"):\n        base, light, dark, deep = box_bands(t, col)\n        for u in (0.30, 0.50, 0.70):\n            t.line([(u, 0.04), (u, 0.96)], deep, 2.2)\n            t.line([(u + 0.032, 0.04), (u + 0.032, 0.96)], mix(col, light, 0.42), 1.2)\n        for v in (0.12, 0.26, 0.40, 0.54, 0.68, 0.82):\n            t.ell(0.10, v, 0.030, 0.026, deep)\n            t.ell(0.10, v - 0.006, 0.016, 0.014, mix(col, cream, 0.55))\n            t.ell(0.90, v, 0.030, 0.026, deep)\n            t.ell(0.90, v - 0.006, 0.016, 0.014, mix(col, cream, 0.55))\n    elif name == "Mast_Lower":\n        base, light, dark, deep = cyl_bands(t, col, 0.36)\n        for uu, ww in ((0.03, 2.2), (0.50, 1.8), (0.965, 2.4)):\n            t.line([(uu, 0.0), (uu, 1.0)], deep, ww)\n            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, light, 0.42), 1.2)\n        t.frame(0.18, 0.40, 0.30, 0.60, deep, 1.8)\n        t.rect(0.192, 0.422, 0.288, 0.578, mix(col, light, 0.26))\n        t.ring(0.24, 0.50, 0.022, 1.6, deep)\n        t.ell(0.24, 0.50, 0.010, 0.010, mix(col, light, 0.55))\n        for uu in (0.11, 0.27, 0.43, 0.59, 0.75, 0.91):\n            t.ell(uu, 0.28, 0.016, 0.028, mix(col, light, 0.45))\n            t.ell(uu, 0.72, 0.016, 0.028, deep)\n    elif name == "Mast_Upper":\n        base, light, dark, deep = cyl_bands(t, col, 0.44)\n        for uu in (0.04, 0.30, 0.62, 0.96):\n            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)\n            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, cream, 0.36), 1.2)\n        for uu in (0.20, 0.52, 0.82):\n            t.rect(uu, 0.42, uu + 0.050, 0.58, dark)\n            t.rect(uu + 0.008, 0.44, uu + 0.020, 0.56, mix(col, light, 0.34))\n            t.ring(uu + 0.034, 0.50, 0.020, 1.6, deep)\n            t.ell(uu + 0.034, 0.50, 0.009, 0.009, mix(col, light, 0.55))\n    elif name == "Mast_Collar":\n        base, light, dark, deep = cyl_bands(t, col, 0.38)\n        for uu in (0.16, 0.80):\n            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.4)\n            t.line([(uu + 0.035, 0.0), (uu + 0.035, 1.0)], mix(col, light, 0.46), 1.4)\n        t.rect(0.04, 0.20, 0.96, 0.24, mix(col, light, 0.45))\n        t.rect(0.04, 0.76, 0.96, 0.80, mix(col, light, 0.45))\n        for vv in (0.22, 0.50, 0.78):\n            t.ring(0.48, vv, 0.030, 1.8, deep)\n            t.ell(0.48, vv, 0.016, 0.016, mix(col, light, 0.52))\n    elif name == "Mast_Cap":\n        base, light, dark, deep = box_bands(t, col)\n        t.poly([(0.0, 0.0), (1.0, 0.0), (0.78, 0.30), (0.22, 0.30)], mix(col, light, 0.50))\n        t.rect(0.0, 0.30, 1.0, 0.38, deep)\n        t.line([(0.22, 0.30), (0.0, 0.0)], mix(col, light, 0.62), 1.6)\n        t.line([(0.78, 0.30), (1.0, 0.0)], mix(col, light, 0.62), 1.6)\n        t.line([(0.0, 0.38), (1.0, 0.38)], mix(col, light, 0.38), 1.2)\n    elif name == "Yoke_Bar":\n        base, light, dark, deep = box_bands(t, col)\n        for uu in (0.05, 0.90):\n            t.rect(uu, 0.0, uu + 0.05, 1.0, deep)\n            t.line([(uu + 0.05, 0.0), (uu + 0.05, 1.0)], mix(col, light, 0.42), 1.4)\n            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, light, 0.28), 1.0)\n        for uu in (0.28, 0.68):\n            t.ell(uu, 0.50, 0.028, 0.16, deep)\n            t.ell(uu, 0.50, 0.018, 0.11, mix(col, cream, 0.45))\n    elif name == "Yoke_Neck":\n        base, light, dark, deep = box_bands(t, col)\n        t.rect(0.0, 0.10, 1.0, 0.18, deep)\n        t.rect(0.0, 0.82, 1.0, 0.90, deep)\n        t.rect(0.0, 0.18, 1.0, 0.22, mix(col, light, 0.42))\n        t.rect(0.0, 0.78, 1.0, 0.82, mix(col, light, 0.42))\n        for vv in (0.34, 0.50, 0.66):\n            bolt(t, 0.28, vv, 0.055, mix(col, light, 0.38), deep, steel)\n            bolt(t, 0.72, vv, 0.055, mix(col, light, 0.38), deep, steel)\n    elif name.startswith("Lamp_Case"):\n        base, light, dark, deep = box_bands(t, col)\n        t.frame(0.05, 0.06, 0.95, 0.94, deep, 2.4)\n        t.frame(0.09, 0.10, 0.91, 0.90, mix(col, light, 0.36), 1.2)\n        for k in range(4):\n            vv = 0.15 + k * 0.075\n            t.rect(0.18, vv, 0.82, vv + 0.038, deep)\n            t.rect(0.18, vv + 0.038, 0.82, vv + 0.050, mix(col, light, 0.34))\n        t.rect(0.16, 0.78, 0.34, 0.86, rust)\n        t.rect(0.66, 0.78, 0.84, 0.86, rust)\n        t.line([(0.16, 0.86), (0.34, 0.86)], mix(rust, (60, 30, 16), 0.55), 1.4)\n        t.line([(0.66, 0.86), (0.84, 0.86)], mix(rust, (60, 30, 16), 0.55), 1.4)\n        for (cu, cv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):\n            t.ell(cu, cv, 0.032, 0.046, deep)\n            t.ell(cu, cv, 0.020, 0.030, mix(steel, light, 0.30))\n            t.ell(cu - 0.006, cv - 0.008, 0.008, 0.012, mix(cream, col, 0.35))\n    elif name.startswith("Lamp_Lens"):\n        warm_hi = mix(col, (252, 240, 214), 0.45)\n        warm_mid = mix(col, (178, 146, 104), 0.26)\n        warm_lo = mix(col, (104, 78, 54), 0.46)\n        deep = mix(col, (56, 40, 28), 0.70)\n        t.fill(warm_mid)\n        t.rect(0.0, 0.0, 1.0, 0.26, warm_hi)\n        t.rect(0.0, 0.26, 1.0, 0.72, warm_mid)\n        t.rect(0.0, 0.72, 1.0, 1.0, warm_lo)\n        t.frame(0.06, 0.08, 0.94, 0.92, deep, 2.6)\n        t.frame(0.10, 0.13, 0.90, 0.87, mix(warm_lo, warm_hi, 0.35), 1.4)\n        t.line([(0.22, 0.34), (0.42, 0.22)], mix(warm_hi, (255, 250, 236), 0.55), 2.2)\n        t.line([(0.26, 0.40), (0.38, 0.32)], mix(warm_hi, (255, 250, 236), 0.45), 1.5)\n    elif name.startswith("Lamp_Visor"):\n        base, light, dark, deep = box_bands(t, col)\n        t.rect(0.0, 0.0, 1.0, 0.08, light)\n        t.rect(0.0, 0.62, 1.0, 0.72, mix(col, sage, 0.38))\n        t.rect(0.0, 0.92, 1.0, 1.0, deep)\n        t.line([(0.0, 0.92), (1.0, 0.92)], mix(col, light, 0.50), 1.6)\n        t.rect(0.0, 0.0, 0.06, 1.0, deep)\n        t.line([(0.06, 0.0), (0.06, 1.0)], mix(col, light, 0.40), 1.4)\n    elif name == "Cable":\n        base, light, dark, deep = cyl_bands(t, col, 0.40)\n        for uu in (0.05, 0.34, 0.66, 0.95):\n            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)\n            t.line([(uu + 0.014, 0.0), (uu + 0.014, 1.0)], mix(col, light, 0.46), 1.2)\n    elif name == "Conduit_Box":\n        base, light, dark, deep = box_bands(t, col)\n        t.frame(0.08, 0.10, 0.92, 0.90, deep, 2.4)\n        t.rect(0.13, 0.17, 0.87, 0.83, mix(col, light, 0.22))\n        t.frame(0.13, 0.17, 0.87, 0.83, mix(col, deep, 0.35), 1.2)\n        for vv in (0.26, 0.74):\n            t.rect(0.04, vv - 0.07, 0.12, vv + 0.07, mix(col, light, 0.38))\n            t.line([(0.08, vv - 0.07), (0.08, vv + 0.07)], deep, 1.4)\n        for (cu, cv) in ((0.20, 0.25), (0.80, 0.25), (0.20, 0.75), (0.80, 0.75)):\n            bolt(t, cu, cv, 0.045, mix(col, light, 0.42), deep, steel)\n        t.rect(0.42, 0.40, 0.58, 0.60, mix(col, light, 0.16))\n        t.frame(0.42, 0.40, 0.58, 0.60, deep, 1.4)\n    else:\n        base, light, dark, deep = box_bands(t, col)\n        t.frame(0.06, 0.06, 0.94, 0.94, deep, 2.0)\n\n\ndef main():\n    global IMG\n    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (72, 82, 88))\n    rects = L.tile_rects()\n    assert len(rects) == len(L.PARTS) == 21, len(rects)\n    for p in L.PARTS:\n        paint_tile(p[0], rects[p[0]])\n    lifted = lift_luma(IMG, 46.0)\n    pil_min = IMG.convert("L").getextrema()[0]\n    px = IMG.load()\n    minl = min(0.299 * px[x, y][0] + 0.587 * px[x, y][1] + 0.114 * px[x, y][2]\n               for x in range(L.ATLAS) for y in range(L.ATLAS))\n    print("LUMA_FLOOR lifted", lifted, "PIL min", pil_min, "Rec601 min", round(minl, 2))\n    assert pil_min >= 44, pil_min\n    assert minl >= 44.0, minl\n    IMG.save(OUT, "PNG")\n    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "max_y",\n          max(v[3] for v in rects.values()), "tile_area",\n          sum((v[2] - v[0]) * (v[3] - v[1]) for v in rects.values()))\n\n\nif __name__ == "__main__":\n    main()\n'


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def patch_layout():
    t = read(LAYOUT)
    if MARK_L in t:
        print("skip (already fixed):", LAYOUT)
        return
    nl = "\r\n" if "\r\n" in t else "\n"
    def rep(old, new):
        nonlocal t
        o = old.replace("\n", nl) if nl == "\r\n" else old
        n = new.replace("\n", nl) if nl == "\r\n" else new
        if o not in t:
            raise SystemExit("ERROR layout anchor not found: " + old[:70])
        t = t.replace(o, n, 1)
    rep('"""# fixpass2-prop-floodlight-yoke-neck', '"""# fixpass3-prop-floodlight-clean-atlas')
    reps = [
        ('(0.0, 0.03, 0.0), "#3A4448"', '(0.0, 0.03, 0.0), "#4C5A60"'),
        ('(-0.05, 0.18, 0.0), "#3A4448"', '(-0.05, 0.18, 0.0), "#4C5A60"'),
        ('(0.05, 0.18, 0.0), "#3A4448"', '(0.05, 0.18, 0.0), "#4C5A60"'),
        ('(0.0, 2.97, 0.0), "#6B6F6A"', '(0.0, 2.97, 0.0), "#7F8580"'),
        ('(0.0, 2.00, 0.0), "#3A4448"', '(0.0, 2.00, 0.0), "#4C5A60"'),
        ('(0.0, 3.97, 0.0), "#3A4448"', '(0.0, 3.97, 0.0), "#4C5A60"'),
        ('(0.0, 3.88, 0.0), "#3A4448"', '(0.0, 3.88, -0.007), "#4C5A60"'),
        ('(0.0, 3.82, -0.04), "#3A4448"', '(0.0, 3.82, -0.054), "#4C5A60"'),
        ('(-0.14, 3.94, -0.20), "#3A4448"', '(-0.14, 3.94, -0.20), "#4C5A60"'),
        ('(0.14, 3.94, -0.20), "#3A4448"', '(0.14, 3.94, -0.20), "#4C5A60"'),
        ('(0.0, 1.00, 0.052), "#2E2E2C"', '(0.0, 1.00, 0.052), "#4B4D4B"'),
        ('(0.10, 0.60, -0.02), "#56606A"', '(0.10, 0.60, -0.08), "#56606A"'),
    ]
    for a, b in reps:
        rep(a, b)
    start = t.index("TILE_PX = {")
    end = t.index('if __name__ == "__main__":')
    block = TILE_BLOCK.replace("\n", nl)
    t = t[:start] + block + t[end:]
    write(LAYOUT, t)
    print("patched:", LAYOUT)


TILE_BLOCK = '''TILE_PX = {
    "Base_Plate": 320, "Mast_Lower": 224, "Mast_Upper": 224,
    "Lamp_Case_L": 256, "Lamp_Case_R": 256,
    "Lamp_Lens_L": 224, "Lamp_Lens_R": 224,
    "Gusset_L": 192, "Gusset_R": 192,
    "Lamp_Visor_L": 192, "Lamp_Visor_R": 192,
    "Conduit_Box": 192,
    "Yoke_Bar": 384, "Yoke_Neck": 128, "Mast_Collar": 112, "Mast_Cap": 128,
    "Cable": 128, "Base_Bolt_FL": 64, "Base_Bolt_FR": 64,
    "Base_Bolt_RL": 64, "Base_Bolt_RR": 64,
}


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {n: max(2, int(round(TILE_PX[n] * UV_BAND[n]))) for n in TILE_PX}


def tile_rects():
    """Rectangular tiles: width TILE_PX, height = round(width * UV_BAND) (the used face band), 2 px pad. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_H[p[0]], -TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        n = p[0]
        w = TILE_PX[n]
        h = TILE_H[n]
        if x + w > ATLAS - 2:
            x = 2
            y += row_h + 2
            row_h = 0
        rects[n] = (x, y, x + w, y + h)
        x += w + 2
        row_h = max(row_h, h)
    if y + row_h > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


'''


def patch_build():
    b = read(BUILD)
    if "# fixpass3: rectangular tiles" in b:
        print("skip (already fixed):", BUILD)
        return
    old = '''    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        py = y0 + clamp01(v) * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)'''
    new = '''    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        # fixpass3: rectangular tiles are the exact face band; normalize v by UV_BAND
        vv = clamp01(v) if cyl else clamp01(v / L.UV_BAND[name])
        py = y0 + vv * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)'''
    if old.replace("\n", "\r\n") in b:
        old = old.replace("\n", "\r\n"); new = new.replace("\n", "\r\n")
    if old not in b:
        raise SystemExit("ERROR build put anchor not found")
    b = b.replace(old, new, 1)
    write(BUILD, b)
    print("patched:", BUILD)


def patch_paint():
    t = read(PAINT)
    if MARK_P in t:
        print("skip (already fixed):", PAINT)
        return
    write(PAINT, PAINT_SRC)
    print("patched:", PAINT)


patch_layout()
patch_build()
patch_paint()
print("done; run paint_atlas.py, precheck_layout.py, then build live in Blender")

"""Fix pass 3 for prop-sandbag-stack (branch model/prop-sandbag-stack).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/prop-sandbag-stack/apply3.py

Clean 3-band atlas, 14 rectangular face-band tiles (no filler), luma floor 44.5,
course 3 back row z +0.135, box UV v normalization, spec/README corrections.
Idempotent: skips each file when the fixpass3 marker is present. Does not build
the GLB (run build_prop_sandbag_stack.py in the open Blender window after apply).
"""
import os

LAYOUT = os.path.join("models", "prop-sandbag-stack", "build", "layout.py")
BUILD = os.path.join("models", "prop-sandbag-stack", "build", "build_prop_sandbag_stack.py")
PAINT = os.path.join("models", "prop-sandbag-stack", "build", "paint_atlas.py")
MARK_L = "fixpass3-prop-sandbag-stack-clean-atlas"
MARK_P = "Fix pass 3: clean atlas"
PAINT_SRC = '"""Hand-painted 1024 px atlas for prop-sandbag-stack (system Python + PIL).\n\nFix pass 3: clean atlas, no random weave dashes, hatching, blobs, zig-zag\ncreases or random marks. 14 rectangular face-band tiles (12 bags width 224 px,\n2 tie knots width 128 px; height = width * UV_BAND, 2 px pad, no filler).\nEvery tile has 3 hard value bands plus crisp details:\n- bags: crisp top hem with stitch ticks, crisp end seams with stitch ticks,\n  one crisp fold line, and at most one clean blank patch box (on alternate bags).\n- tie knots: 4 crisp diagonal twine wraps.\nPalette is a small set per tile: base col, light, dark, deep, twine and patch\n(colours from the layout hexes #B59E78 / #A58E68 bags, #8C7A64 ties). Luma\nfloor 44.5, PIL convert("L") min >= 44 on every atlas pixel.\n"""\nimport math\nimport os\nimport sys\nfrom PIL import Image, ImageDraw\n\nHERE = os.path.dirname(os.path.abspath(__file__))\nsys.path.insert(0, HERE)\nimport layout as L\n\nOUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,\n                   "prop-sandbag-stack-paint.png")\n\nCREAM = (255, 246, 226)\n\n\ndef H(h):\n    h = h.lstrip("#")\n    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))\n\n\ndef mix(a, b, t):\n    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t\n    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))\n\n\nclass T:\n    def __init__(self, dr, rect):\n        self.d = dr\n        self.x0, self.y0, self.x1, self.y1 = rect\n        self.w = float(self.x1 - self.x0)\n        self.h = float(self.y1 - self.y0)\n        self.k = self.w / 100.0\n\n    def P(self, u, v):\n        return (self.x0 + u * self.w, self.y0 + v * self.h)\n\n    def fill(self, c):\n        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)\n\n    def line(self, pts, c, w=1.4):\n        px = []\n        for u, v in pts:\n            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)\n            y = min(max(self.y0 + v * self.h, self.y0), self.y1 - 1)\n            px.append((x, y))\n        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))\n\n    def rect(self, u0, v0, u1, v1, c):\n        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)\n\n    def frame(self, u0, v0, u1, v1, c, w=1.6):\n        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)\n\n\ndef lift_luma(img, floor=44.5):\n    """Hard gate: every atlas pixel has luma >= floor. Lifts dark pixels by an\n    equal RGB offset so hue is kept and luma rises by that offset."""\n    px = img.load()\n    w, h = img.size\n    n = 0\n    for y in range(h):\n        for x in range(w):\n            r, g, b = px[x, y][:3]\n            lum = 0.299 * r + 0.587 * g + 0.114 * b\n            if lum < floor:\n                k = int(math.ceil(floor - lum))\n                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))\n                n += 1\n    return n\n\n\ndef paint_bag(t, col, patch_on):\n    light = mix(col, CREAM, 0.34)\n    dark = mix(col, (86, 66, 46), 0.34)\n    deep = mix(col, (52, 40, 30), 0.58)\n    twine = mix(col, (96, 76, 54), 0.55)\n    patchcol = mix(col, (242, 230, 204), 0.58)\n\n    # 3 hard clean value bands\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 0.30, light)\n    t.rect(0.0, 0.68, 1.0, 1.0, dark)\n\n    # crisp end seams with stitch ticks (left/right)\n    for uu, side in ((0.065, 1), (0.935, -1)):\n        t.line([(uu, 0.02), (uu, 0.98)], deep, 2.4)\n        t.line([(uu + 0.020 * side, 0.02), (uu + 0.020 * side, 0.98)], light, 1.4)\n        for k in range(8):\n            vv = 0.08 + k * 0.12\n            t.line([(uu - 0.016, vv), (uu + 0.016, vv + 0.018)], twine, 1.5)\n\n    # crisp top hem with stitch ticks\n    t.line([(0.06, 0.075), (0.94, 0.075)], deep, 2.2)\n    t.line([(0.06, 0.105), (0.94, 0.105)], light, 1.4)\n    for k in range(14):\n        uu = 0.085 + k * 0.063\n        t.line([(uu, 0.070), (uu + 0.012, 0.112)], twine, 1.5)\n\n    # one crisp fold line down the face\n    t.line([(0.50, 0.14), (0.50, 0.94)], deep, 1.8)\n    t.line([(0.525, 0.14), (0.525, 0.94)], light, 1.3)\n\n    # at most one clean blank patch box, with crisp stitched border\n    if patch_on:\n        pu, pv, pw, ph = 0.64, 0.34, 0.22, 0.22\n        t.rect(pu, pv, pu + pw, pv + ph, patchcol)\n        t.frame(pu, pv, pu + pw, pv + ph, twine, 1.8)\n        for k in range(4):\n            su = pu + 0.03 + k * (pw - 0.06) / 3.0\n            t.line([(su, pv - 0.015), (su, pv + 0.012)], deep, 1.5)\n            t.line([(su, pv + ph - 0.012), (su, pv + ph + 0.015)], deep, 1.5)\n\n\ndef paint_tie(t, col):\n    light = mix(col, CREAM, 0.36)\n    dark = mix(col, (58, 44, 32), 0.42)\n    deep = mix(col, (40, 30, 22), 0.62)\n\n    # 3 hard clean bands\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 0.30, light)\n    t.rect(0.0, 0.68, 1.0, 1.0, dark)\n\n    # 4 crisp twine wraps\n    for k in range(4):\n        uu = 0.10 + k * 0.24\n        t.line([(uu, 0.04), (uu + 0.10, 0.96)], deep, 2.8)\n        t.line([(uu + 0.032, 0.04), (uu + 0.132, 0.96)], light, 1.6)\n\n\ndef main():\n    global IMG\n    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (190, 168, 130))\n    rects = L.tile_rects()\n    assert len(rects) == len(L.PARTS) == 14, len(rects)\n    for i, p in enumerate(L.PARTS):\n        nm = p[0]\n        col = H(p[4])\n        dr = ImageDraw.Draw(IMG)\n        t = T(dr, rects[nm])\n        if nm.startswith("Bag_Tie"):\n            paint_tie(t, col)\n        else:\n            paint_bag(t, col, patch_on=(i % 2 == 0))\n    lifted = lift_luma(IMG, 44.5)\n    pil_min = IMG.convert("L").getextrema()[0]\n    px = IMG.load()\n    minl = min(0.299 * px[x, y][0] + 0.587 * px[x, y][1] + 0.114 * px[x, y][2]\n               for x in range(L.ATLAS) for y in range(L.ATLAS))\n    print("LUMA_FLOOR lifted", lifted, "PIL min", pil_min, "Rec601 min", round(minl, 2))\n    assert pil_min >= 44, pil_min\n    assert minl >= 44.0, minl\n    IMG.save(OUT, "PNG")\n    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "max_y",\n          max(v[3] for v in rects.values()), "tile_area",\n          sum((v[2] - v[0]) * (v[3] - v[1]) for v in rects.values()))\n\n\nif __name__ == "__main__":\n    main()\n'


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as fh:
        fh.write(t)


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
    rep('"""# fixpass2-prop-sandbag-stack-top-seam', '"""# fixpass3-prop-sandbag-stack-clean-atlas')
    rep('("Bag_3_3", (-0.29, 0.40, 0.14), "#A58E68", "D", 0.58),',
        '("Bag_3_3", (-0.29, 0.40, 0.135), "#A58E68", "D", 0.58),')
    rep('("Bag_3_4", (0.29, 0.40, 0.14), "#B59E78", "B", 0.58),',
        '("Bag_3_4", (0.29, 0.40, 0.135), "#B59E78", "B", 0.58),')
    start = t.index("TILE_PX = {}")
    end = t.index('if __name__ == "__main__":')
    t = t[:start] + TILE_BLOCK.replace("\n", nl) + t[end:]
    write(LAYOUT, t)
    print("patched:", LAYOUT)


TILE_BLOCK = '''TILE_PX = {}
for _p in PARTS:
    TILE_PX[_p[0]] = 128 if _p[0].startswith("Bag_Tie") else 224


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
        old = old.replace("\n", "\r\n")
        new = new.replace("\n", "\r\n")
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

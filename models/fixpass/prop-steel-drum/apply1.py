"""Fix pass 2 for prop-steel-drum (branch model/prop-steel-drum).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/prop-steel-drum/apply1.py

Clean 11-tile atlas (no hatching/wear/scratches/dent rings/rust streaks/blobs),
real PIL convert("L") luma floor 45.5 (assert >= 44.5 and >= 44), rectangular
face-band tiles (height = round(width * UV_BAND), 2 px pad, no filler), box UV
v normalised by UV_BAND. Idempotent: skips each file when the fixpass2 marker
is present. Does not build the GLB (run build_prop_steel_drum.py live in the
open Blender window after apply).
"""
import os

LAYOUT = os.path.join("models", "prop-steel-drum", "build", "layout.py")
BUILD = os.path.join("models", "prop-steel-drum", "build", "build_prop_steel_drum.py")
PAINT = os.path.join("models", "prop-steel-drum", "build", "paint_atlas.py")
PAINT_SRC = '"""Hand-painted 1024 px atlas for prop-steel-drum (system Python + PIL).\n\nFix pass 2 (judge FAIL): clean paint, no hatching, wear, scratches, dent rings,\nrust streaks or blobs. 11 rectangular face-band tiles (width TILE_PX, height\nround(width * UV_BAND), 2 px pad), no filler. Palette from the spec: wet\nasphalt #3A4448 body, steel #56606A rims/lid/handles, #6B6F6A hoops, #2E2E2C\nbung cap, #8A9B8B blank label plate, rust #A6512A / #B15E3A crisp patches only.\nLuma floor: PIL convert("L") min >= 44.5 (asserted on the saved image pixels).\nUV: cyl parts u around the section once, v along axis top-down; box parts fit\nthe face band v 0..UV_BAND and build assign_uv divides v by UV_BAND.\n"""\nimport math\nimport os\nimport sys\nfrom PIL import Image, ImageDraw\n\nHERE = os.path.dirname(os.path.abspath(__file__))\nsys.path.insert(0, HERE)\nimport layout as L\n\nOUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,\n                   "prop-steel-drum-paint.png")\nLUMA_FLOOR = 45.5\nASSERT_FLOOR = 44.5\n\n\ndef H(h):\n    h = h.lstrip("#")\n    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))\n\n\ndef mix(a, b, t):\n    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t\n    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))\n\n\ndef tones(col):\n    light = mix(col, (220, 232, 234), 0.45)\n    dark = mix(col, (28, 34, 38), 0.45)\n    deep = mix(col, (24, 28, 32), 0.55)\n    return light, dark, deep\n\n\nclass T:\n    def __init__(self, dr, rect):\n        self.d = dr\n        self.x0, self.y0, self.x1, self.y1 = rect\n        self.w = self.x1 - self.x0\n        self.h = self.y1 - self.y0\n\n    def px(self, u, v):\n        x = self.x0 + int(round(u * self.w))\n        y = self.y0 + int(round(v * self.h))\n        return (min(max(x, self.x0), self.x1 - 1), min(max(y, self.y0), self.y1 - 1))\n\n    def fill(self, c):\n        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)\n\n    def rect(self, u0, v0, u1, v1, c):\n        x0, y0 = self.px(u0, v0)\n        x1, y1 = self.px(u1, v1)\n        if x1 <= x0:\n            x1 = min(self.x1 - 1, x0 + 1)\n        if y1 <= y0:\n            y1 = min(self.y1 - 1, y0 + 1)\n        self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=c)\n\n    def line(self, u0, v0, u1, v1, c, width=2):\n        self.d.line([self.px(u0, v0), self.px(u1, v1)], fill=c, width=max(1, int(width)))\n\n    def frame(self, u0, v0, u1, v1, c, width=2):\n        x0, y0 = self.px(u0, v0)\n        x1, y1 = self.px(u1, v1)\n        self.d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=c, width=max(1, int(width)))\n\n    def dot(self, cu, cv, ru, rv, c):\n        x, y = self.px(cu, cv)\n        rx = max(1.0, ru * self.w)\n        ry = max(1.0, rv * self.h)\n        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)\n\n    def ring(self, cu, cv, r, c, width=3):\n        x, y = self.px(cu, cv)\n        rx = r * self.w\n        ry = r * self.h\n        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(width)))\n\n\nRUST = (166, 81, 42)\nRUST_L = (177, 94, 58)\n\n\ndef paint_body(t, col):\n    """Drum body: 3 hard value bands, 2 clean vertical shade strips, 2 crisp rust patches."""\n    light, dark, deep = tones(col)\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 0.30, light)\n    t.rect(0.0, 0.30, 1.0, 0.68, col)\n    t.rect(0.0, 0.68, 1.0, 1.0, dark)\n    t.rect(0.38, 0.30, 0.48, 0.68, mix(light, (255, 255, 255), 0.12))\n    t.rect(0.88, 0.30, 1.0, 0.68, deep)\n    t.rect(0.0, 0.0, 1.0, 0.025, mix(light, (255, 255, 255), 0.12))\n    t.rect(0.0, 0.975, 1.0, 1.0, deep)\n    t.rect(0.10, 0.74, 0.22, 0.88, RUST)\n    t.rect(0.64, 0.42, 0.76, 0.54, RUST_L)\n\n\ndef paint_band(t, col):\n    """Rim / hoop: 3 clean vertical bands, crisp rolled-lip lines top and bottom."""\n    light, dark, deep = tones(col)\n    t.fill(col)\n    t.rect(0.0, 0.0, 0.30, 1.0, light)\n    t.rect(0.30, 0.0, 0.66, 1.0, col)\n    t.rect(0.66, 0.0, 1.0, 1.0, dark)\n    t.rect(0.0, 0.0, 1.0, 0.12, mix(light, (255, 255, 255), 0.12))\n    t.rect(0.0, 0.88, 1.0, 1.0, deep)\n    t.line(0.0, 0.18, 1.0, 0.18, deep, 2)\n    t.line(0.0, 0.82, 1.0, 0.82, mix(light, (255, 255, 255), 0.12), 2)\n\n\ndef paint_lid(t, col):\n    """Lid top: 3 clean bands, one crisp rim line, 2 crisp dark seat circles."""\n    light, dark, deep = tones(col)\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 0.30, light)\n    t.rect(0.0, 0.30, 1.0, 0.68, col)\n    t.rect(0.0, 0.68, 1.0, 1.0, dark)\n    t.ring(0.50, 0.50, 0.455, deep, 5)\n    t.dot(0.35, 0.41, 0.085, 0.085, deep)\n    t.dot(0.65, 0.60, 0.10, 0.10, deep)\n\n\ndef paint_bung(t, col):\n    """Bung cap top: 3 clean bands and 1 crisp ring."""\n    light, dark, deep = tones(col)\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 0.30, light)\n    t.rect(0.0, 0.30, 1.0, 0.68, col)\n    t.rect(0.0, 0.68, 1.0, 1.0, dark)\n    t.ring(0.50, 0.50, 0.33, deep, 4)\n\n\ndef paint_label(t, col):\n    """Blank label plate: 3 bands, crisp frame, pale blank panel with 3 blank bars, 4 rivet dots."""\n    light, dark, deep = tones(col)\n    paper = mix(col, (232, 224, 200), 0.62)\n    paper_d = mix(col, (170, 166, 148), 0.45)\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 0.28, light)\n    t.rect(0.0, 0.28, 1.0, 0.68, col)\n    t.rect(0.0, 0.68, 1.0, 1.0, dark)\n    t.frame(0.05, 0.05, 0.95, 0.95, deep, 4)\n    t.frame(0.09, 0.09, 0.91, 0.91, mix(light, (255, 255, 255), 0.2), 2)\n    t.rect(0.16, 0.16, 0.84, 0.84, paper)\n    t.frame(0.16, 0.16, 0.84, 0.84, paper_d, 3)\n    t.rect(0.28, 0.30, 0.72, 0.38, mix(paper, paper_d, 0.75))\n    t.rect(0.28, 0.46, 0.58, 0.53, mix(paper, paper_d, 0.75))\n    t.rect(0.28, 0.61, 0.66, 0.70, mix(paper, paper_d, 0.85))\n    for (cu, cv) in ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88)):\n        t.dot(cu, cv, 0.026, 0.026, deep)\n        t.dot(cu, cv, 0.013, 0.013, mix(light, (255, 255, 255), 0.35))\n\n\ndef paint_handle(t, col):\n    """Lid handle strap: 3 clean bands, strap edge lines, 2 rivet dots."""\n    light, dark, deep = tones(col)\n    t.fill(col)\n    t.rect(0.0, 0.0, 0.30, 1.0, light)\n    t.rect(0.30, 0.0, 0.70, 1.0, col)\n    t.rect(0.70, 0.0, 1.0, 1.0, dark)\n    t.rect(0.0, 0.0, 1.0, 0.13, mix(light, (255, 255, 255), 0.15))\n    t.rect(0.0, 0.87, 1.0, 1.0, deep)\n    t.line(0.0, 0.19, 1.0, 0.19, deep, 1)\n    t.line(0.0, 0.81, 1.0, 0.81, mix(light, (255, 255, 255), 0.15), 1)\n    t.line(0.06, 0.13, 0.06, 0.87, deep, 1)\n    t.line(0.94, 0.13, 0.94, 0.87, deep, 1)\n    for cu in (0.13, 0.87):\n        t.dot(cu, 0.50, 0.024, 0.10, deep)\n        t.dot(cu, 0.50, 0.012, 0.05, mix(light, (255, 255, 255), 0.3))\n\n\ndef pil_min(img):\n    """Real PIL convert("L") minimum (Rec.601 weights, PIL rounding)."""\n    return img.convert("L").getextrema()[0]\n\n\ndef lift_luma(img, floor=LUMA_FLOOR):\n    """Lift pixels until the real PIL convert("L") min is >= floor. Uses the\n    measured PIL grey value per pass (not a guessed formula), RGB offset keeps\n    hue and raises luma."""\n    w, h = img.size\n    counted = [[False] * w for _ in range(h)]\n    px = img.load()\n    n = 0\n    for _ in range(12):\n        g = img.convert("L")\n        if g.getextrema()[0] >= floor:\n            break\n        gp = g.load()\n        for y in range(h):\n            for x in range(w):\n                lv = gp[x, y]\n                if lv < floor:\n                    k = int(math.ceil(floor - lv))\n                    r, gc, b = px[x, y][:3]\n                    px[x, y] = (min(255, r + k), min(255, gc + k), min(255, b + k))\n                    if not counted[y][x]:\n                        counted[y][x] = True\n                        n += 1\n    return n\n\n\ndef paint_tile(name, rect):\n    col = H(L.PART_BY_NAME[name][4])\n    dr = ImageDraw.Draw(IMG)\n    t = T(dr, rect)\n    if name == "Drum_Body":\n        paint_body(t, col)\n    elif name == "Lid":\n        paint_lid(t, col)\n    elif name == "Bung_Cap":\n        paint_bung(t, col)\n    elif name == "Label_Plate":\n        paint_label(t, col)\n    elif name.startswith("Lid_Handle"):\n        paint_handle(t, col)\n    else:\n        paint_band(t, col)\n\n\ndef main():\n    global IMG\n    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (58, 68, 72))\n    rects = L.tile_rects()\n    assert len(rects) == len(L.PARTS) == 11, len(rects)\n    for p in L.PARTS:\n        paint_tile(p[0], rects[p[0]])\n    lifted = lift_luma(IMG, LUMA_FLOOR)\n    pmin = pil_min(IMG)\n    print("LUMA_FLOOR lifted", lifted, "PIL L min", pmin, "max", IMG.convert("L").getextrema()[1])\n    assert pmin >= ASSERT_FLOOR, pmin\n    assert pmin >= 44, pmin\n    IMG.save(OUT, "PNG")\n    # re-measure the saved PNG with PIL convert("L")\n    saved = Image.open(OUT).convert("L").getextrema()\n    assert saved[0] >= ASSERT_FLOOR and saved[0] >= 44, saved\n    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "PIL_saved_min", saved[0], "max", saved[1])\n\n\nif __name__ == "__main__":\n    main()\n'

TILE_BLOCK = '''def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {n: max(2, int(round(TILE_PX[n] * UV_BAND[n]))) for n in TILE_PX}


def tile_rects():
    """Rectangular face-band tiles: width TILE_PX, height round(width * UV_BAND), 2 px pad. Returns name -> (x0,y0,x1,y1) px."""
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


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as fh:
        fh.write(t)


def patch_layout():
    t = read(LAYOUT)
    if "rectangular face-band tiles" in t and "Fix pass 2" in t:
        print("skip (already fixed):", LAYOUT)
        return
    nl = "\r\n" if "\r\n" in t else "\n"
    old_doc = "Fix pass 1: cyl UV on body/rims/hoops" + nl + "(u around once, no repeats), luma floor 40."
    new_doc = ("Fix pass 1: cyl UV on body/rims/hoops" + nl + "(u around once, no repeats). Fix pass 2 (judge FAIL): clean 11-tile atlas," +
               nl + "luma floor 44.5 on PIL convert(\"L\"), rectangular face-band tiles (height =" + nl + "width x UV_BAND, 2 px pad), no filler.")
    if old_doc in t:
        t = t.replace(old_doc, new_doc, 1)
    s = t.index("def tile_rects():")
    e = t.index('if __name__ == "__main__":')
    t = t[:s] + TILE_BLOCK.replace("\n", nl) + t[e:]
    write(LAYOUT, t)
    print("patched:", LAYOUT)


def patch_build():
    b = read(BUILD)
    if "# fixpass2: rectangular tiles" in b:
        print("skip (already fixed):", BUILD)
        return
    nl = "\r\n" if "\r\n" in b else "\n"
    old = '''    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        py = y0 + clamp01(v) * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)'''.replace("\n", nl)
    new = '''    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        # fixpass2: rectangular tiles are the exact face band; normalize v by UV_BAND
        py = y0 + clamp01(v / L.UV_BAND[name]) * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)'''.replace("\n", nl)
    if old not in b:
        raise SystemExit("ERROR build put anchor not found")
    b = b.replace(old, new, 1)
    write(BUILD, b)
    print("patched:", BUILD)


def patch_paint():
    t = read(PAINT)
    if "Fix pass 2 (judge FAIL)" in t:
        print("skip (already fixed):", PAINT)
        return
    write(PAINT, PAINT_SRC)
    print("patched:", PAINT)


patch_layout()
patch_build()
patch_paint()
print("done; run paint_atlas.py, precheck_layout.py, then build live in Blender")

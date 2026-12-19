"""Fix pass 3 for prop-tarped-crate (branch model/prop-tarped-crate).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/prop-tarped-crate/apply3.py

Clean 15-tile atlas (no hatching/wear/scratch dashes/mud blobs/fibre dashes),
real PIL convert("L") luma lift floor 45.5 (Rec.709 floor 45.0) with asserts
PIL >= 44.5 and Rec.709 >= 44 on the saved PNG, rectangular face-band tiles
(height = round(width * UV_BAND), 2 px pad, no filler), box UV v normalised by
UV_BAND, ropes at y 0.740..0.776 on Tarp_Top, flap at y 0.07..0.27 (no
flap/hem y overlap), hem centred at z -0.3825 with z thickness 0.035.
Idempotent: skips each file when the fixpass3 marker is present. Does not
build the GLB (run build_prop_tarped_crate.py live in the Blender window).
"""
import os

LAYOUT = os.path.join("models", "prop-tarped-crate", "build", "layout.py")
BUILD = os.path.join("models", "prop-tarped-crate", "build", "build_prop_tarped_crate.py")
PAINT = os.path.join("models", "prop-tarped-crate", "build", "paint_atlas.py")
PAINT_SRC = '"""# fixpass3-prop-tarped-crate-clean-atlas\nHand-painted 1024 px atlas for prop-tarped-crate (system Python + PIL).\n\nFix pass 3 (judge FAIL): clean flat paint on all 15 rectangular face-band\ntiles (height = round(width * UV_BAND), 2 px pad, NO filler). No hatch marks,\nwear, scratches, mud blobs, fibre dashes or round nail blobs. Palette from the\nspec: tarp sage/olive #6E7048 and #5A5E3C, rope #B59E78, crate weathered wood\n#8C7A64 and battens #6B4630; blank parts only, no readable text.\nLuma: lift on the real PIL convert("L") value (floor 45.5); asserted PIL >=\n44.5 and Rec.709 >= 44 on the saved PNG.\nUV: box parts fit the face band v 0..UV_BAND; build assign_uv divides v by\nUV_BAND so the band fills the rectangular tile.\n"""\nimport math\nimport os\nimport sys\nfrom PIL import Image, ImageDraw\n\nHERE = os.path.dirname(os.path.abspath(__file__))\nsys.path.insert(0, HERE)\nimport layout as L\n\nOUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,\n                   "prop-tarped-crate-paint.png")\nLUMA_FLOOR = 45.5\nREC709_FLOOR = 45.0\nPIL_ASSERT = 44.5\nREC_ASSERT = 44.0\n\n\ndef H(h):\n    h = h.lstrip("#")\n    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))\n\n\ndef mix(a, b, t):\n    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t\n    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))\n\n\ndef wood_tones(col):\n    return (mix(col, (232, 208, 172), 0.42), mix(col, (52, 38, 26), 0.42), mix(col, (34, 24, 16), 0.62))\n\n\ndef tarp_tones(col):\n    return (mix(col, (206, 204, 150), 0.45), mix(col, (36, 40, 24), 0.48), mix(col, (24, 28, 16), 0.66))\n\n\ndef rope_tones(col):\n    return (mix(col, (255, 240, 210), 0.46), mix(col, (70, 54, 36), 0.48), mix(col, (46, 34, 22), 0.66))\n\n\nclass T:\n    def __init__(self, dr, rect):\n        self.d = dr\n        self.x0, self.y0, self.x1, self.y1 = rect\n        self.w = self.x1 - self.x0\n        self.h = self.y1 - self.y0\n\n    def px(self, u, v):\n        x = self.x0 + int(round(u * self.w))\n        y = self.y0 + int(round(v * self.h))\n        return (min(max(x, self.x0), self.x1 - 1), min(max(y, self.y0), self.y1 - 1))\n\n    def fill(self, c):\n        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)\n\n    def rect(self, u0, v0, u1, v1, c):\n        x0, y0 = self.px(u0, v0)\n        x1, y1 = self.px(u1, v1)\n        self.d.rectangle([x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)], fill=c)\n\n    def line(self, u0, v0, u1, v1, c, width=1):\n        self.d.line([self.px(u0, v0), self.px(u1, v1)], fill=c, width=max(1, int(width)))\n\n    def frame(self, u0, v0, u1, v1, c, width=2):\n        x0, y0 = self.px(u0, v0)\n        x1, y1 = self.px(u1, v1)\n        self.d.rectangle([x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)], outline=c, width=max(1, int(width)))\n\n    def square_px(self, cu, cv, rpx, c):\n        x, y = self.px(cu, cv)\n        x0 = max(self.x0, x - rpx); x1 = min(self.x1 - 1, x + rpx)\n        y0 = max(self.y0, y - rpx); y1 = min(self.y1 - 1, y + rpx)\n        self.d.rectangle([x0, y0, x1, y1], fill=c)\n\n    def dot_px(self, cu, cv, rpx, c):\n        x, y = self.px(cu, cv)\n        self.d.ellipse([x - rpx, y - rpx, x + rpx, y + rpx], fill=c)\n\n    def bands_v(self, col, light, dark):\n        self.fill(col)\n        self.rect(0.0, 0.0, 1.0, 0.30, light)\n        self.rect(0.0, 0.68, 1.0, 1.0, dark)\n\n    def bands_u(self, col, light, dark):\n        self.fill(col)\n        self.rect(0.0, 0.0, 0.30, 1.0, light)\n        self.rect(0.68, 0.0, 1.0, 1.0, dark)\n\n\ndef seg(t, u0, v0, u1, v1, c, w=1):\n    du, dv = u1 - u0, v1 - v0\n    t0, t1 = 0.0, 1.0\n    for p, q in ((du, u0), (-du, 1.0 - u0), (dv, v0), (-dv, 1.0 - v0)):\n        if abs(p) < 1e-12:\n            if q < 0.0:\n                return\n        else:\n            r = q / p\n            if p < 0.0:\n                if r > t1:\n                    return\n                if r > t0:\n                    t0 = r\n            else:\n                if r < t0:\n                    return\n                if r < t1:\n                    t1 = r\n    if t1 <= t0:\n        return\n    t.line(u0 + t0 * du, v0 + t0 * dv, u0 + t1 * du, v0 + t1 * dv, c, w)\n\n\ndef paint_wood(t, col):\n    """Crate body: 3 crisp plank bands, 2 clean plank seams, 6 square nail heads, one blank panel."""\n    light, dark, deep = wood_tones(col)\n    panel = mix(col, (222, 208, 180), 0.58)\n    t.fill(col)\n    t.rect(0.0, 0.0, 1.0, 1.0 / 3.0, light)\n    t.rect(0.0, 2.0 / 3.0, 1.0, 1.0, dark)\n    t.line(0.0, 1.0 / 3.0, 1.0, 1.0 / 3.0, deep, 3)\n    t.line(0.0, 2.0 / 3.0, 1.0, 2.0 / 3.0, deep, 3)\n    # one blank panel (no text) with a crisp double frame\n    t.rect(0.58, 0.10, 0.88, 0.27, panel)\n    t.frame(0.58, 0.10, 0.88, 0.27, deep, 3)\n    t.frame(0.61, 0.13, 0.85, 0.24, mix(panel, col, 0.55), 1)\n    # crisp square nail heads (max 6, no round blobs)\n    for cu in (0.06, 0.94):\n        for cv in (0.12, 0.50, 0.88):\n            t.square_px(cu, cv, 2, deep)\n\n\ndef paint_batten(t, col):\n    """Corner batten: 3 clean bands along u, 2 crisp end lines, 2 crisp nail dots."""\n    light, dark, deep = wood_tones(col)\n    t.bands_u(col, light, dark)\n    t.line(0.06, 0.0, 0.06, 1.0, deep, 2)\n    t.line(0.94, 0.0, 0.94, 1.0, deep, 2)\n    for cu in (0.30, 0.70):\n        t.dot_px(cu, 0.50, 2, deep)\n\n\ndef paint_tarp_top(t, col):\n    """Tarp top: 3 hard bands along v, 3 crisp fold lines on the sag rings, one crisp seam box."""\n    light, dark, deep = tarp_tones(col)\n    t.bands_v(col, light, dark)\n    for u in (0.1473, 0.50, 0.8527):  # sag rings at x -0.34, 0, +0.34 in u = (x + 0.482) / 0.964\n        t.line(u, 0.0, u, 1.0, deep, 3)\n        t.line(u + 0.018, 0.0, u + 0.018, 1.0, mix(col, light, 0.45), 1)\n    # one crisp seam box (no stitches, no patch noise)\n    t.rect(0.56, 0.72, 0.80, 0.90, mix(col, light, 0.20))\n    t.frame(0.56, 0.72, 0.80, 0.90, deep, 3)\n    t.frame(0.60, 0.76, 0.76, 0.86, mix(col, deep, 0.35), 1)\n\n\ndef paint_tarp_ridge(t, col):\n    """Ridge fold: 3 clean bands along v, 1 crisp top crest line, 2 crisp end pinch lines."""\n    light, dark, deep = tarp_tones(col)\n    t.bands_v(col, light, dark)\n    t.line(0.04, 0.50, 0.96, 0.50, deep, 4)\n    t.line(0.07, 0.0, 0.07, 1.0, deep, 2)\n    t.line(0.93, 0.0, 0.93, 1.0, deep, 2)\n\n\ndef paint_drape(t, col, folds, hem=True, ticks=7):\n    """Drape: 3 clean bands along v, crisp fold lines on the fold rings, crisp hem line + stitch ticks."""\n    light, dark, deep = tarp_tones(col)\n    thread = mix(col, (196, 190, 140), 0.55)\n    t.bands_v(col, light, dark)\n    for u in folds:\n        t.line(u, 0.0, u, 1.0, deep, 3)\n        t.line(u + 0.016, 0.0, u + 0.016, 1.0, mix(col, light, 0.40), 1)\n    if hem:\n        hy = 0.90\n        t.line(0.0, hy, 1.0, hy, deep, 3)\n        for k in range(ticks):\n            uu = (k + 0.5) / ticks\n            t.line(uu, hy - 0.040, uu, hy + 0.040, thread, 2)\n\n\ndef paint_flap(t, col):\n    """Front flap: 3 clean bands, crisp hem/edge stitches, 2 rivets max."""\n    light, dark, deep = tarp_tones(col)\n    thread = mix(col, (196, 190, 140), 0.55)\n    t.bands_v(col, light, dark)\n    hy = 0.88\n    t.line(0.0, hy, 1.0, hy, deep, 3)\n    for k in range(7):\n        uu = (k + 0.5) / 7.0\n        t.line(uu, hy - 0.070, uu, hy + 0.050, thread, 2)\n    t.line(0.06, 0.0, 0.06, hy, deep, 1)\n    t.line(0.94, 0.0, 0.94, hy, deep, 1)\n    for cu in (0.22, 0.78):\n        t.dot_px(cu, 0.20, 3, deep)\n\n\ndef paint_hem(t, col):\n    """Hem band: 3 clean bands along u, crisp edge stitch lines with 8 ticks, 2 rivets max."""\n    light, dark, deep = tarp_tones(col)\n    thread = mix(col, (196, 190, 140), 0.55)\n    t.bands_u(col, light, dark)\n    t.line(0.0, 0.22, 1.0, 0.22, deep, 1)\n    t.line(0.0, 0.78, 1.0, 0.78, deep, 1)\n    for k in range(8):\n        uu = (k + 0.5) / 8.0\n        t.line(uu, 0.22, uu, 0.78, thread, 1)\n    for cu in (0.18, 0.82):\n        t.dot_px(cu, 0.50, 2, deep)\n\n\ndef paint_rope(t, col):\n    """Tie rope: 3 clean bands along u, 4 crisp twisted-strand lines."""\n    light, dark, deep = rope_tones(col)\n    t.bands_u(col, light, dark)\n    for k in range(4):\n        u0 = 0.05 + k * 0.26\n        seg(t, u0, 1.0, u0 + 0.16, 0.0, deep, 1)\n\n\ndef pil_min(img):\n    return img.convert("L").getextrema()[0]\n\n\ndef rec709_min(img):\n    px = img.convert("RGB").load()\n    w, h = img.size\n    mn = 255.0\n    for y in range(h):\n        for x in range(w):\n            r, g, b = px[x, y][:3]\n            v = 0.2126 * r + 0.7152 * g + 0.0722 * b\n            if v < mn:\n                mn = v\n    return mn\n\n\ndef lift_luma(img, floor=LUMA_FLOOR, rec_floor=REC709_FLOOR):\n    """Lift pixels using the real PIL convert("L") value (Rec.601 weights,\n    PIL rounding) and the Rec.709 luma so both reach the floors. RGB offset\n    keeps hue and raises luma."""\n    w, h = img.size\n    counted = [[False] * w for _ in range(h)]\n    px = img.load()\n    n = 0\n    for _ in range(16):\n        g = img.convert("L")\n        gp = g.load()\n        any_lift = False\n        for y in range(h):\n            for x in range(w):\n                r, gc, b = px[x, y][:3]\n                pl = gp[x, y]\n                r7 = 0.2126 * r + 0.7152 * gc + 0.0722 * b\n                if pl < floor or r7 < rec_floor:\n                    k = int(math.ceil(max(floor - pl, rec_floor - r7)))\n                    if k < 1:\n                        k = 1\n                    px[x, y] = (min(255, r + k), min(255, gc + k), min(255, b + k))\n                    any_lift = True\n                    if not counted[y][x]:\n                        counted[y][x] = True\n                        n += 1\n        if not any_lift:\n            break\n    return n\n\n\ndef paint_tile(name, rect):\n    col = H(L.PART_BY_NAME[name][4])\n    dr = ImageDraw.Draw(IMG)\n    t = T(dr, rect)\n    if name == "Crate_Body":\n        paint_wood(t, col)\n    elif name.startswith("Crate_Batten"):\n        paint_batten(t, col)\n    elif name == "Tarp_Top":\n        paint_tarp_top(t, col)\n    elif name == "Tarp_Ridge":\n        paint_tarp_ridge(t, col)\n    elif name == "Tarp_Flap_F":\n        paint_flap(t, col)\n    elif name == "Tarp_Hem_F":\n        paint_hem(t, col)\n    elif name.startswith("Rope_Cross"):\n        paint_rope(t, col)\n    elif name in ("Tarp_Front", "Tarp_Back"):\n        paint_drape(t, col, (0.12, 0.25, 0.75, 0.88), hem=True, ticks=7)\n    else:\n        paint_drape(t, col, (0.125, 0.275, 0.725, 0.875), hem=True, ticks=7)\n\n\ndef main():\n    global IMG\n    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (110, 112, 72))\n    rects = L.tile_rects()\n    assert len(rects) == len(L.PARTS) == 15, len(rects)\n    for p in L.PARTS:\n        paint_tile(p[0], rects[p[0]])\n    lifted = lift_luma(IMG, LUMA_FLOOR, REC709_FLOOR)\n    pmin = pil_min(IMG)\n    r7min = rec709_min(IMG)\n    print("LUMA_FLOOR lifted", lifted, "PIL L min", pmin, "max", IMG.convert("L").getextrema()[1],\n          "Rec709 min", round(r7min, 2))\n    assert pmin >= PIL_ASSERT and pmin >= 44, pmin\n    assert r7min >= REC_ASSERT and r7min >= 44.0, r7min\n    IMG.save(OUT, "PNG")\n    saved = Image.open(OUT).convert("RGB")\n    sp = saved.convert("L").getextrema()[0]\n    sr = rec709_min(saved)\n    assert sp >= PIL_ASSERT and sp >= 44, sp\n    assert sr >= REC_ASSERT and sr >= 44.0, sr\n    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "PIL_saved_min", sp,\n          "Rec709_saved_min", round(sr, 2))\n\n\nif __name__ == "__main__":\n    main()\n'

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
    if "# fixpass3-prop-tarped-crate-clean-atlas" in t:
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

    rep('"""Shared layout for prop-tarped-crate (spec models/specs/prop-tarped-crate.md).',
        '"""# fixpass3-prop-tarped-crate-clean-atlas\nShared layout for prop-tarped-crate (spec models/specs/prop-tarped-crate.md).')
    rep("y 0.28, front flap and hem band) draped over it; 2 tie ropes on top of the\ntarp at x ±0.18 outside the 0.24 m wide ridge fold (y 0.772..0.808).",
        "y 0.28, front flap and hem band) draped over it; 2 tie ropes on top of the\ntarp at x ±0.18 outside the 0.24 m wide ridge fold (y 0.740..0.776).\nFix pass 3: ropes on Tarp_Top (y 0.740..0.776), flap/hem y overlap removed,\nhem centred at z -0.3825 (z -0.400..-0.365), rectangular face-band tiles.")
    rep('    # Tarp_Flap_F: centred hanging flap x ±0.25, y 0.15..0.35, 5 mm proud of the front\n    # drape (z -0.398..-0.368), hangs below the drape hem; rect 7 rings fan = 56 tris.\n    ("Tarp_Flap_F", "Paint", (0.50, 0.20, 0.030), (0.0, 0.25, -0.383), "#6E7048", 56, "prism",',
        '    # Tarp_Flap_F: centred hanging flap x ±0.25, y 0.07..0.27, 5 mm proud of the front\n    # drape (z -0.398..-0.368), hangs below the hem band and touches it at y 0.27 (no y overlap); rect 7 rings fan = 56 tris.\n    ("Tarp_Flap_F", "Paint", (0.50, 0.20, 0.030), (0.0, 0.17, -0.383), "#6E7048", 56, "prism",')
    rep('    # Tarp_Hem_F: full-width hem band x ±0.50, y 0.27..0.33, 5 mm proud of the front\n    # drape (z -0.400..-0.370); rect 7 rings fan = 56 tris.\n    ("Tarp_Hem_F", "Paint", (1.00, 0.06, 0.030), (0.0, 0.30, -0.385), "#5A5E3C", 56, "prism",',
        '    # Tarp_Hem_F: full-width hem band x ±0.50, y 0.27..0.33, centred at z -0.3825\n    # (z -0.400..-0.365, 5 mm proud of the front drape, flush at the drape back); rect 7 rings fan = 56 tris.\n    ("Tarp_Hem_F", "Paint", (1.00, 0.06, 0.035), (0.0, 0.30, -0.3825), "#5A5E3C", 56, "prism",')
    rep('    # Tie ropes: 8-sided 4 rings flat caps = 16*4 - 4 = 60 tris each; lie on the tarp top\n    # at x ±0.18, y 0.732..0.768, z ±0.375 (ends inside the top panel, not flush).',
        '    # Tie ropes: 8-sided 4 rings flat caps = 16*4 - 4 = 60 tris each; sit on the tarp top\n    # at x ±0.18, y 0.740..0.776, z ±0.375 (ends inside the top panel, not flush).')
    rep('("Rope_Cross_A", "Paint", (0.036, 0.036, 0.75), (-0.18, 0.75, 0.0), "#B59E78", 60, "prism",',
        '("Rope_Cross_A", "Paint", (0.036, 0.036, 0.75), (-0.18, 0.758, 0.0), "#B59E78", 60, "prism",')
    rep('("Rope_Cross_B", "Paint", (0.036, 0.036, 0.75), (0.18, 0.75, 0.0), "#B59E78", 60, "prism",',
        '("Rope_Cross_B", "Paint", (0.036, 0.036, 0.75), (0.18, 0.758, 0.0), "#B59E78", 60, "prism",')
    s = t.index("def tile_rects():")
    e = t.index('if __name__ == "__main__":')
    t = t[:s] + TILE_BLOCK.replace("\n", nl) + t[e:]
    rep('    print("tiles", len(r), "max y", max(v[3] for v in r.values()))',
        '    print("tiles", len(r), "max y", max(v[3] for v in r.values()),\n          "tile area", sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values()))')
    write(LAYOUT, t)
    print("patched:", LAYOUT)


def patch_build():
    b = read(BUILD)
    if "# fixpass3: rectangular tiles" in b:
        print("skip (already fixed):", BUILD)
        return
    nl = "\r\n" if "\r\n" in b else "\n"
    old = '''    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        py = y0 + clamp01(v) * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)'''.replace("\n", nl)
    new = '''    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        # fixpass3: rectangular tiles are the exact face band; normalize v by UV_BAND
        py = y0 + clamp01(v / L.UV_BAND[name]) * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)'''.replace("\n", nl)
    if old not in b:
        raise SystemExit("ERROR build put anchor not found")
    b = b.replace(old, new, 1)
    write(BUILD, b)
    print("patched:", BUILD)


def patch_paint():
    t = read(PAINT)
    if "# fixpass3-prop-tarped-crate-clean-atlas" in t:
        print("skip (already fixed):", PAINT)
        return
    write(PAINT, PAINT_SRC)
    print("patched:", PAINT)


patch_layout()
patch_build()
patch_paint()
print("done; run paint_atlas.py, precheck_layout.py, then build live in Blender")

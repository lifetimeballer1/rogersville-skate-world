"""Fix pass 6 for bank-the-vault (branch model/bank-the-vault): WALLS region.

Judge walls 2/10 FAIL fix list:
  1. Repaint 11 wall tiles clean: Body, Foundation, Win_Front_L/R, Win_Side,
     Win_Back, Canopy, Canopy_Column_1/2, Bush_L/R. No hatch, wear, cracks,
     blobs, ellipses, glare, rust, leaf smears. 3 clean value bands + crisp
     joints/panels/leaves. PIL luma floor 45 kept.
  2. Body: remove rib rings; add raised plinth, cornice, corner pilasters and
     belt course (compound boxes, recessed field, exact same AABB).
  3. Foundation: add water-table ledge 0.04 m proud (same AABB).
  4. Windows: recessed glass, raised frame + mullions, raised stone sill and
     raised 3+1 iron bars on the three barred windows; exact same AABBs.
  5. Canopy: raised standing-seam ribs aligned to the painted seams, timber
     fascia boards on both edges, drip edge and 2 brackets; canopy column
     overlap 0.025 m kept; exact same AABB.
  6. Columns: square base plinth and square capital around the 9-sided shaft.
  7. Bushes: 5 overlapping faceted pent-prism lobes instead of one prism.
  8. Spec/README tri rows, numbers, no-hatching claim; PR body helper text.
Roof, doors and ground tiles/shapes are not touched. Same-path guard. Idempotent.
"""
import os
import re
import sys

ROOT = os.getcwd()
ATLAS = os.path.join("models", "bank-the-vault", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "bank-the-vault", "build", "layout.py")
BUILD = os.path.join("models", "bank-the-vault", "build", "build_bank_the_vault.py")
SPEC = os.path.join("models", "specs", "bank-the-vault.md")
README = os.path.join("models", "README.md")
FIXREADME = os.path.join("models", "fixpass", "bank-the-vault", "README.txt")
SPEC_MARK = "<!-- fixpass6-bank-the-vault-walls -->"
CHANGED = []


def guard():
    here = os.path.realpath(ROOT)
    seen = set()
    for p in (ATLAS, LAYOUT, BUILD, SPEC, README, FIXREADME):
        rp = os.path.realpath(p)
        if rp in seen or not rp.startswith(here + os.sep) or not os.path.isfile(rp):
            raise SystemExit("ERROR guard: " + p)
        seen.add(rp)


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    CHANGED.append(path)


def lf(s):
    return s.replace("\r\n", "\n")


def crlf(s, sample):
    return s.replace("\n", "\r\n") if "\r\n" in sample else s


def replace_once(path, old, new):
    raw = read(path)
    t = lf(raw)
    if new in t:
        return False
    if old not in t:
        raise SystemExit("ERROR anchor not found in %s: %r" % (path, old[:80]))
    write(path, crlf(t.replace(old, new, 1), raw))
    return True


def replace_func(path, name, code):
    raw = read(path)
    t = lf(raw)
    pat = re.compile(r"def " + name + r"\(.*?(?=\n\ndef |\nD = )", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit("ERROR func not found: " + name)
    if "# fixpass6" in m.group(0):
        return False
    code = code.rstrip("\n")
    write(path, crlf(t[:m.start()] + code + t[m.end():], raw))
    return True


# ---------------------------------------------------------------- paint ------
PAINT_LIMESTONE = '''def paint_limestone(t, col, rng):
    # fixpass6: clean 3-band limestone body, crisp ashlar courses, plinth/belt/cornice bands; no hatch/wear/cracks/ivy.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.55)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.32))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.30))
    # crisp 8 stone courses between cornice and plinth (v=0 top y 4.6, v=1 bottom y 0.5)
    rows = 8
    v_top, v_bot = 0.074, 0.902
    for k in range(rows + 1):
        v = v_top + (v_bot - v_top) * k / rows
        t.line([(0.0, v), (1.0, v)], deep, 1.3)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], hi, 0.6)
    for k in range(rows):
        v0 = v_top + (v_bot - v_top) * k / rows
        v1 = v_top + (v_bot - v_top) * (k + 1) / rows
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 7):
            u = (j + off) / 7.0
            if 0.04 < u < 0.96:
                t.line([(u, v0), (u, v1)], deep, 1.1)
    # corner pilaster faces at both edges: crisp quoins
    for (u0, u1, inner) in ((0.0, 0.032, 0.026), (1.0, 0.968, 0.974)):
        t.rect(min(u0, u1), v_top, max(u0, u1), v_bot, mix(col, light, 0.18))
        t.rect(inner, v_top, inner + 0.006 if u0 == 0.0 else inner, v_bot, deep)
        t.line([(u0, v_top), (u0, v_bot)], deep, 1.2)
        t.line([(u1, v_top), (u1, v_bot)], deep, 1.2)
        for k in range(1, rows):
            v = v_top + (v_bot - v_top) * k / rows
            t.line([(min(u0, u1), v), (max(u0, u1), v)], deep, 1.0)
    # raised belt course band (y 2.62..2.82 -> v 0.434..0.483)
    t.rect(0.0, 0.434, 1.0, 0.483, mix(col, light, 0.28))
    t.rect(0.0, 0.434, 1.0, 0.444, hi)
    t.rect(0.0, 0.473, 1.0, 0.483, deep)
    t.line([(0.0, 0.434), (1.0, 0.434)], deep, 1.3)
    t.line([(0.0, 0.483), (1.0, 0.483)], deep, 1.3)
    # cornice band at the top, plinth band at the bottom
    t.rect(0.0, 0.0, 1.0, 0.074, mix(col, light, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.022, hi)
    t.rect(0.0, 0.064, 1.0, 0.074, deep)
    t.line([(0.0, 0.074), (1.0, 0.074)], deep, 1.4)
    t.rect(0.0, 0.902, 1.0, 1.0, mix(dark, col, 0.25))
    t.rect(0.0, 0.902, 1.0, 0.918, mix(col, dark, 0.15))
    t.line([(0.0, 0.902), (1.0, 0.902)], deep, 1.5)
'''

PAINT_FOUNDATION = '''def paint_foundation(t, col, rng):
    # fixpass6: clean 3-band foundation course with raised water-table ledge; no hatch/wear/cracks/streaks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    # 3 clean value bands (v=0 top y 0.5, v=1 bottom y 0.15)
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.62, col)
    t.rect(0.0, 0.62, 1.0, 1.0, mix(col, dark, 0.30))
    # water-table ledge strip (y 0.36..0.50 -> v 0..0.40)
    t.rect(0.0, 0.0, 1.0, 0.40, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.06, hi)
    t.rect(0.0, 0.355, 1.0, 0.40, deep)
    t.line([(0.0, 0.40), (1.0, 0.40)], deep, 1.6)
    # crisp block joints in the base course below the ledge
    for k in range(1, 3):
        u = k / 3.0
        t.line([(u, 0.40), (u, 1.0)], deep, 1.2)
    t.line([(0.5, 0.40), (0.5, 1.0)], mix(deep, col, 0.30), 0.8)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.25))
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.4)
'''

PAINT_WINDOW = '''def paint_window(t, col, rng):
    # fixpass6: clean 3-band barred window: sepia panes, crisp frame/mullions/bars/sill; no hatch/wear/glare.
    frame = CREAM
    frame_l = mix(CREAM, (255, 250, 235), 0.38)
    frame_d = mix(CREAM, SAND, 0.48)
    glass_l = mix(GLASS, (150, 160, 170), 0.32)
    glass_d = mix(GLASS, (16, 20, 26), 0.38)
    deep = mix(BARS, (10, 8, 6), 0.40)
    bar_l = mix(SEAM, (200, 208, 214), 0.30)
    t.fill(mix(frame, frame_l, 0.25))
    # 3 clean value bands on the frame
    t.rect(0.0, 0.0, 1.0, 0.30, frame_l)
    t.rect(0.0, 0.30, 1.0, 0.64, frame)
    t.rect(0.0, 0.64, 1.0, 1.0, frame_d)
    # 2 x 2 sepia glass panes, crisp edges, no glare or hatch
    for (u0, v0, u1, v1) in ((0.10, 0.10, 0.46, 0.46), (0.54, 0.10, 0.90, 0.46),
                             (0.10, 0.54, 0.46, 0.90), (0.54, 0.54, 0.90, 0.90)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v1 - 0.018, GLASS)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v0 + 0.11, mix(GLASS, glass_l, 0.55))
        t.rect(u0 + 0.018, v1 - 0.07, u1 - 0.018, v1 - 0.018, glass_d)
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.1)
    # crisp mullions
    t.rect(0.46, 0.0, 0.54, 1.0, frame_d)
    t.rect(0.0, 0.46, 1.0, 0.54, frame_d)
    t.rect(0.47, 0.0, 0.50, 1.0, frame_l)
    t.rect(0.0, 0.47, 1.0, 0.50, frame_l)
    t.line([(0.46, 0.0), (0.46, 1.0)], deep, 1.0)
    t.line([(0.54, 0.0), (0.54, 1.0)], deep, 1.0)
    t.line([(0.0, 0.46), (1.0, 0.46)], deep, 1.0)
    t.line([(0.0, 0.54), (1.0, 0.54)], deep, 1.0)
    # iron bars: 3 vertical + 1 horizontal, 3 value steps each
    for u in (0.28, 0.50, 0.72):
        t.rect(u - 0.030, 0.06, u + 0.030, 0.90, BARS)
        t.rect(u - 0.030, 0.06, u - 0.012, 0.90, bar_l)
        t.rect(u + 0.016, 0.06, u + 0.030, 0.90, deep)
    t.rect(0.06, 0.30, 0.94, 0.36, BARS)
    t.rect(0.06, 0.30, 0.94, 0.318, bar_l)
    t.rect(0.06, 0.345, 0.94, 0.36, deep)
    # raised stone sill at the bottom
    t.rect(0.0, 0.90, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.90, 1.0, 0.955, frame_l)
    t.rect(0.0, 0.90, 1.0, 0.922, frame)
    t.rect(0.0, 0.975, 1.0, 1.0, frame_d)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.2)
'''

PAINT_WIN_BACK = '''def paint_win_back(t, col, rng):
    # fixpass6: clean 3-band back window: sepia panes, crisp trim/mullions/sill; no hatch/wear/glare.
    trim = CREAM
    trim_l = mix(CREAM, (255, 250, 235), 0.38)
    trim_d = mix(CREAM, SAND, 0.48)
    glass_l = mix(GLASS, (150, 160, 170), 0.32)
    glass_d = mix(GLASS, (16, 20, 26), 0.38)
    deep = mix(SAND, (30, 26, 20), 0.45)
    t.fill(mix(trim, trim_l, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.30, trim_l)
    t.rect(0.0, 0.30, 1.0, 0.64, trim)
    t.rect(0.0, 0.64, 1.0, 1.0, trim_d)
    for (u0, v0, u1, v1) in ((0.10, 0.10, 0.46, 0.46), (0.54, 0.10, 0.90, 0.46),
                             (0.10, 0.54, 0.46, 0.90), (0.54, 0.54, 0.90, 0.90)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v1 - 0.018, GLASS)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v0 + 0.11, mix(GLASS, glass_l, 0.55))
        t.rect(u0 + 0.018, v1 - 0.07, u1 - 0.018, v1 - 0.018, glass_d)
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.1)
    t.rect(0.46, 0.0, 0.54, 1.0, trim_d)
    t.rect(0.0, 0.46, 1.0, 0.54, trim_d)
    t.rect(0.47, 0.0, 0.50, 1.0, trim_l)
    t.rect(0.0, 0.47, 1.0, 0.50, trim_l)
    t.line([(0.46, 0.0), (0.46, 1.0)], deep, 1.0)
    t.line([(0.54, 0.0), (0.54, 1.0)], deep, 1.0)
    t.line([(0.0, 0.46), (1.0, 0.46)], deep, 1.0)
    t.line([(0.0, 0.54), (1.0, 0.54)], deep, 1.0)
    t.rect(0.0, 0.90, 1.0, 1.0, trim_d)
    t.rect(0.0, 0.90, 1.0, 0.955, trim_l)
    t.rect(0.0, 0.90, 1.0, 0.922, trim)
    t.rect(0.0, 0.975, 1.0, 1.0, trim_d)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.2)
'''

PAINT_CANOPY = '''def paint_canopy(t, col, rng):
    # fixpass6: clean 3-band standing-seam canopy, 7 ribs at v=k/8, timber fascia both edges, drip edge; no rust/hatch/wear.
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    hi = mix(col, light, 0.50)
    tim = TIMBER
    tim_l = mix(TIMBER, (170, 130, 96), 0.35)
    tim_d = mix(TIMBER, (24, 16, 10), 0.45)
    # 3 clean value bands on the metal deck
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    # 7 crisp standing seams aligned with the raised ribs at v = k/8
    for k in range(1, 8):
        v = k / 8.0
        t.line([(0.0, v), (1.0, v)], deep, 2.0)
        t.line([(0.0, v - 0.008), (1.0, v - 0.008)], hi, 0.8)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, dark, 0.40), 0.8)
    # crisp panel joints along x
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.08), (u, 0.92)], mix(col, dark, 0.35), 1.0)
    # timber fascia boards on both long edges (v 0..0.08 and 0.92..1.0)
    for (v0, v1) in ((0.0, 0.08), (0.92, 1.0)):
        t.rect(0.0, v0, 1.0, v1, tim)
        t.rect(0.0, v0, 1.0, v0 + 0.022, tim_l)
        t.rect(0.0, v1 - 0.018, 1.0, v1, tim_d)
        t.line([(0.0, v0), (1.0, v0)], tim_d, 1.2)
        t.line([(0.0, v1), (1.0, v1)], tim_d, 1.2)
        for k in range(1, 5):
            u = k / 5.0
            t.line([(u, v0), (u, v1)], tim_d, 1.0)
    # crisp drip edge band at the outer end
    t.rect(0.97, 0.0, 1.0, 1.0, deep)
    t.rect(0.97, 0.0, 0.985, 1.0, mix(SEAM, (200, 208, 214), 0.30))
    t.line([(0.97, 0.0), (0.97, 1.0)], deep, 1.2)
'''

PAINT_COLUMN = '''def paint_column(t, col, rng):
    # fixpass6: clean 3-band stone column, crisp courses, square base plinth and capital bands; no hatch/moss/cracks.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.32))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.30))
    # shaft courses between capital (top 8.5%) and plinth (bottom 13%)
    rows = 6
    v_top, v_bot = 0.085, 0.87
    for k in range(rows + 1):
        v = v_top + (v_bot - v_top) * k / rows
        t.line([(0.0, v), (1.0, v)], deep, 1.3)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], hi, 0.6)
    for k in range(rows):
        v0 = v_top + (v_bot - v_top) * k / rows
        v1 = v_top + (v_bot - v_top) * (k + 1) / rows
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 3):
            u = (j + off) / 3.0
            if 0.03 < u < 0.97:
                t.line([(u, v0), (u, v1)], deep, 1.0)
    # square capital band at top
    t.rect(0.0, 0.0, 1.0, 0.085, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.022, hi)
    t.rect(0.0, 0.072, 1.0, 0.085, deep)
    t.line([(0.0, 0.085), (1.0, 0.085)], deep, 1.4)
    # square base plinth at bottom (y 0.15..0.55 -> v 0.87..1.0)
    t.rect(0.0, 0.87, 1.0, 1.0, mix(col, dark, 0.28))
    t.rect(0.0, 0.87, 1.0, 0.89, mix(col, light, 0.20))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.line([(0.0, 0.87), (1.0, 0.87)], deep, 1.5)
'''

PAINT_BUSH = '''def paint_bush(t, col, rng):
    # fixpass6: clean 3-band faceted bush: crisp angular leaves only; no blobs, smears, hatch or wear.
    light = mix(MOSS_L, (196, 216, 132), 0.42)
    dark = mix(MOSS_D, (44, 60, 30), 0.45)
    deep = mix(MOSS_D, (30, 42, 22), 0.35)
    mid = col
    mid_l = mix(mid, MOSS_L, 0.45)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(mid, MOSS_L, 0.28))
    t.rect(0.0, 0.34, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)

    def leaf(cu, cv, ru, rv, c, ang=0.0):
        pts = []
        for k in range(7):
            a = 2.0 * math.pi * k / 6.0 + ang
            rr = 1.0 if k % 2 == 0 else 0.58
            pts.append((cu + ru * rr * math.cos(a), cv + rv * rr * math.sin(a)))
        t.poly(pts, c)
        t.poly([(cu, cv),
                (cu + ru * 0.78 * math.cos(ang + 0.35), cv + rv * 0.78 * math.sin(ang + 0.35)),
                (cu + ru * 0.25 * math.cos(ang - 0.5), cv + rv * 0.25 * math.sin(ang - 0.5))],
               mix(c, light, 0.45))

    # fixed layered faceted leaf layout, no random speckle or ellipses
    for layer, rr in ((0, 0.062), (1, 0.055), (2, 0.048)):
        for row in range(5):
            for col_i in range(5):
                cu = 0.10 + col_i * 0.20 + (0.05 if row % 2 else 0.0)
                cv = 0.10 + row * 0.19
                if cu > 0.96 or cv > 0.94:
                    continue
                ang = ((row + col_i + layer) % 3) * 0.6 - 0.6
                if layer == 0:
                    cc = dark if (row + col_i) % 2 == 0 else mix(mid, dark, 0.55)
                elif layer == 1:
                    cc = mid if (row + col_i) % 2 == 0 else mid_l
                else:
                    cc = light if (row + col_i) % 2 == 0 else mid_l
                leaf(cu, cv, rr, rr * 0.86, cc, ang)
    # crisp ground shadow strip at the bottom
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.4)
'''

# ---------------------------------------------------------------- layout -----
GEN_BOXES_NEW = '''def _merge_geom(a, b):
    va, fa = a
    vb, fb = b
    o = len(va)
    return va + vb, fa + [tuple(o + i for i in f) for f in fb]


def gen_prism(p, pos, size):
    if "lobes" in p:
        out = ([], [])
        base = dict((k, v) for k, v in p.items() if k != "lobes")
        for (lp, ls, lr) in p["lobes"]:
            sub = dict(base)
            sub["rings"] = lr
            out = _merge_geom(out, gen_prism(sub, lp, ls))
        return out
    if "boxes" in p:
        out = gen_boxes(p["boxes"])
        if "rings" in p:
            base = dict((k, v) for k, v in p.items() if k != "boxes")
            out = _merge_geom(out, gen_prism(base, pos, size))
        return out
'''

OLD_GEN_HEAD = '''def gen_prism(p, pos, size):
    if "boxes" in p:
        return gen_boxes(p["boxes"])
'''

WALL_HELPERS = '''def _body_boxes():
    return [
        (-7.47, 3.47, 0.90, 4.30, -3.97, 3.97),     # recessed wall field (0.03 m behind trims)
        (-7.50, 3.50, 0.50, 0.90, -4.00, 4.00),     # raised plinth
        (-7.50, 3.50, 4.30, 4.60, -4.00, 4.00),     # raised cornice
        (-7.50, 3.50, 2.62, 2.82, -4.00, 4.00),     # raised belt course
        (-7.50, -7.22, 0.90, 4.30, -4.00, -3.72),   # corner pilaster FL
        (3.22, 3.50, 0.90, 4.30, -4.00, -3.72),     # corner pilaster FR
        (-7.50, -7.22, 0.90, 4.30, 3.72, 4.00),     # corner pilaster BL
        (3.22, 3.50, 0.90, 4.30, 3.72, 4.00),       # corner pilaster BR
        (-6.24, -4.96, 1.52, 3.28, -4.00, -3.95),   # window surround pad FL
        (0.96, 2.24, 1.52, 3.28, -4.00, -3.95),     # window surround pad FR
        (-3.24, -0.76, 3.81, 4.34, -4.00, -3.95),   # plaque backing pad
        (-7.50, -7.44, 1.55, 3.25, -0.65, 0.65),    # window surround pad side
        (-2.56, -1.44, 1.69, 3.11, 3.95, 4.00),     # window surround pad back
        (3.47, 3.50, 3.15, 3.55, -3.50, 3.50),      # canopy wall bearing pad
    ]


def _foundation_boxes():
    return [
        (-7.46, 3.46, 0.15, 0.40, -4.06, 4.06),     # inset base course
        (-7.50, 3.50, 0.36, 0.50, -4.10, 4.10),     # water-table ledge, 0.04 m proud
    ]


def _win_front_boxes(cx):
    return [
        (cx - 0.60, cx - 0.42, 1.72, 3.08, -4.16, -4.04),          # left frame stile (raised)
        (cx + 0.42, cx + 0.60, 1.72, 3.08, -4.16, -4.04),          # right frame stile (raised)
        (cx - 0.42, cx + 0.42, 3.08, 3.25, -4.16, -4.04),          # top frame rail (raised)
        (cx - 0.60, cx + 0.60, 1.55, 1.72, -4.16, -4.02),          # raised stone sill
        (cx - 0.40, cx + 0.40, 1.74, 3.06, -4.06, -4.00),          # recessed glass slab
        (cx - 0.025, cx + 0.025, 1.74, 3.06, -4.12, -4.04),        # raised vertical mullion
        (cx - 0.40, cx + 0.40, 2.37, 2.43, -4.12, -4.04),          # raised horizontal mullion
        (cx - 0.245, cx - 0.195, 1.74, 3.06, -4.155, -4.115),      # iron bar vertical 1
        (cx - 0.025, cx + 0.025, 1.74, 3.06, -4.155, -4.115),      # iron bar vertical 2
        (cx + 0.195, cx + 0.245, 1.74, 3.06, -4.155, -4.115),      # iron bar vertical 3
        (cx - 0.40, cx + 0.40, 2.37, 2.43, -4.16, -4.12),          # iron bar horizontal
    ]


def _win_side_boxes():
    return [
        (-7.66, -7.54, 1.80, 3.00, -0.55, -0.37),    # frame stile front
        (-7.66, -7.54, 1.80, 3.00, 0.37, 0.55),      # frame stile back
        (-7.66, -7.54, 3.00, 3.15, -0.37, 0.37),     # top frame rail
        (-7.66, -7.52, 1.65, 1.80, -0.55, 0.55),     # raised stone sill
        (-7.56, -7.50, 1.82, 2.98, -0.35, 0.35),     # recessed glass slab
        (-7.62, -7.55, 1.82, 2.98, -0.025, 0.025),   # raised vertical mullion
        (-7.62, -7.55, 2.37, 2.43, -0.35, 0.35),     # raised horizontal mullion
        (-7.655, -7.615, 1.82, 2.98, -0.265, -0.215),  # iron bar vertical 1
        (-7.655, -7.615, 1.82, 2.98, -0.025, 0.025),   # iron bar vertical 2
        (-7.655, -7.615, 1.82, 2.98, 0.215, 0.265),    # iron bar vertical 3
        (-7.66, -7.62, 2.37, 2.43, -0.35, 0.35),       # iron bar horizontal
    ]


def _win_back_boxes():
    return [
        (-2.50, -2.32, 1.88, 2.90, 4.04, 4.16),      # left frame stile
        (-1.68, -1.50, 1.88, 2.90, 4.04, 4.16),      # right frame stile
        (-2.32, -1.68, 2.90, 3.05, 4.04, 4.16),      # top frame rail
        (-2.50, -1.50, 1.75, 1.88, 4.02, 4.16),      # raised stone sill
        (-2.32, -1.68, 1.90, 2.88, 4.00, 4.06),      # recessed glass slab
        (-2.025, -1.975, 1.90, 2.88, 4.05, 4.13),    # raised vertical mullion
        (-2.32, -1.68, 2.37, 2.43, 4.05, 4.13),      # raised horizontal mullion
    ]


def _canopy_boxes():
    boxes = [
        (3.50, 7.70, 3.175, 3.44, -3.50, 3.50),      # metal roof deck
        (3.50, 7.70, 3.175, 3.47, -3.50, -3.42),     # timber fascia front board
        (3.50, 7.70, 3.175, 3.47, 3.42, 3.50),       # timber fascia back board
        (7.62, 7.70, 3.39, 3.525, -3.50, 3.50),      # drip edge
        (6.10, 6.70, 2.95, 3.175, -2.88, -2.72),     # bracket 1 (to column 1)
        (6.10, 6.70, 2.95, 3.175, 2.72, 2.88),       # bracket 2 (to column 2)
    ]
    for k in range(1, 8):
        zc = -3.5 + 7.0 * k / 8.0
        boxes.append((3.56, 7.62, 3.44, 3.525, zc - 0.025, zc + 0.025))  # standing-seam rib k/8
    return boxes


def _column_boxes(cx, cz):
    return [
        (cx - 0.30, cx + 0.30, 0.15, 0.55, cz - 0.30, cz + 0.30),   # square base plinth
        (cx - 0.30, cx + 0.30, 2.95, 3.20, cz - 0.30, cz + 0.30),   # square capital
    ]


def bush(name, cx, cy, cz, sx, sy, sz, col):
    """Bush: 5 overlapping faceted pent-prism lobes, pent fan k=2 = 20 tris each."""
    hz = sz * 0.5
    f = hz / 0.70
    lobes = []
    for (dx, dy, dz, lx, ly, lz) in (
        (-0.30, -0.08, 0.25, 0.60, 0.54, 0.90),
        (0.28, -0.05, -0.22, 0.64, 0.60, 0.96),
        (0.02, 0.13, 0.02, 0.70, 0.44, 0.86),
        (-0.22, 0.02, -0.30, 0.56, 0.50, 0.74),
        (0.20, 0.02, 0.28, 0.56, 0.46, 0.72),
    ):
        dz2 = round(dz * f, 9)
        sz2 = round(lz * f, 9)
        lpos = (round(cx + dx, 9), round(cy + dy, 9), round(cz + dz2, 9))
        lsize = (lx, ly, sz2)
        t0 = round(lpos[2] - sz2 * 0.5, 9)
        t1 = round(lpos[2] + sz2 * 0.5, 9)
        lobes.append((lpos, lsize, [(t0, 0.0), (t1, 0.0)]))
    return (name, "Paint", (sx, sy, sz), (cx, cy, cz), col, 100, "prism",
            dict(axis="z", prof="pent", c=0.0, cap="fan", lobes=lobes))


'''

LAYOUT_REPS = [
    ('"""# fixpass5-bank-the-vault-doors',
     '"""# fixpass6-bank-the-vault-walls\n# fixpass5-bank-the-vault-doors'),
    ("paint 3944, ink 3944, total 7888 (caps 6000 / 20000). Chimney_L/R\ncarry a raised 0.96 m cap collar (19 rings, 148 tris each); the 10\ndoor-region parts are compound box parts (12 tris per box).",
     "paint 3040, ink 3040, total 6080 (caps 6000 / 20000). Chimney_L/R\ncarry a raised 0.96 m cap collar (19 rings, 148 tris each); the 10\ndoor-region parts and the wall-region analogy Body/Foundation/windows/\ncanopy are compound box parts (12 tris per box); the columns merge the\n9-sided shaft with 2 plinth/capital boxes, and the bushes merge 5\noverlapping faceted pent-prism lobes."),
    ("Rows that need a non-rectangular shape to hit their exact count:\nRoof 520 = hip k=65 (8k tris); Canopy_Column_1/2 90 = ngon9 fan k=5;\nLantern_L/R 50 = pent fan k=5; Bush_L/R 130 = pent fan k=13.",
     "Shapes that hit their exact counts: Roof 520 = hip k=65 (8k tris);\nCanopy_Column_1/2 114 = ngon9 fan k=5 (90) + 2 boxes (24) each;\nBush_L/R 100 = 5 pent fan k=2 lobes (20 tris each)."),
    ("# ---------------- Vault_Paint (25 parts, 3960 tris; all hull) ----------------",
     "# ---------------- Vault_Paint (25 parts, 3040 tris; all hull) ----------------"),
    ('    ("Foundation", "Paint", (11.0, 0.35, 8.2), (-2.0, 0.325, 0.0), "#8C7A64", 140, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_FOUND)),',
     '    compound("Foundation", _foundation_boxes(), "#8C7A64"),'),
    ('    ("Body", "Paint", (11.0, 4.1, 8.0), (-2.0, 2.55, 0.0), "#D6C3A3", 760, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_BODY)),',
     '    compound("Body", _body_boxes(), "#D6C3A3"),'),
    ('    ("Win_Front_L", "Paint", (1.2, 1.7, 0.16), (-5.6, 2.4, -4.08), "#3B4A5A", 140, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_WIN_F)),',
     '    compound("Win_Front_L", _win_front_boxes(-5.6), "#3B4A5A"),'),
    ('    ("Win_Front_R", "Paint", (1.2, 1.7, 0.16), (1.6, 2.4, -4.08), "#3B4A5A", 140, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_WIN_F)),',
     '    compound("Win_Front_R", _win_front_boxes(1.6), "#3B4A5A"),'),
    ('    ("Win_Side", "Paint", (0.16, 1.5, 1.1), (-7.58, 2.4, 0.0), "#3B4A5A", 110, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_WIN_S)),',
     '    compound("Win_Side", _win_side_boxes(), "#3B4A5A"),'),
    ('    ("Win_Back", "Paint", (1.0, 1.3, 0.16), (-2.0, 2.4, 4.08), "#3B4A5A", 110, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_WIN_B)),',
     '    compound("Win_Back", _win_back_boxes(), "#3B4A5A"),'),
    ('    ("Canopy", "Paint", (4.2, 0.35, 7.0), (5.6, 3.35, 0.0), "#8B939C", 320, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_CANOPY)),',
     '    compound("Canopy", _canopy_boxes(), "#8B939C"),'),
    ('    ("Canopy_Column_1", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, -2.8), "#D6C3A3", 90, "prism",\n     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL)),',
     '    ("Canopy_Column_1", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, -2.8), "#D6C3A3", 114, "prism",\n     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL, boxes=_column_boxes(7.0, -2.8))),'),
    ('    ("Canopy_Column_2", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, 2.8), "#D6C3A3", 90, "prism",\n     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL)),',
     '    ("Canopy_Column_2", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, 2.8), "#D6C3A3", 114, "prism",\n     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL, boxes=_column_boxes(7.0, 2.8))),'),
    ('    ("Bush_L", "Paint", (1.2, 0.7, 1.4), (-6.7, 0.5, -4.2), "#5A7830", 130, "prism",\n     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BUSH_L)),',
     '    bush("Bush_L", -6.7, 0.5, -4.2, 1.2, 0.7, 1.4, "#5A7830"),'),
    ('    ("Bush_R", "Paint", (1.2, 0.7, 1.2), (6.6, 0.5, -4.3), "#5A7830", 130, "prism",\n     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BUSH_R)),',
     '    bush("Bush_R", 6.6, 0.5, -4.3, 1.2, 0.7, 1.2, "#5A7830"),'),
    ("assert len(PARTS) == 25 and tot == 3944 and len(HULL_PARTS) == 25 and not DETAIL_PARTS",
     "assert len(PARTS) == 25 and tot == 3040 and len(HULL_PARTS) == 25 and not DETAIL_PARTS"),
    ("assert HULL_TRIS == 3944", "assert HULL_TRIS == 3040"),
]

# ---------------------------------------------------------------- spec -------
SPEC_REPS = [
    ("| Foundation | stone foundation course | 11 × 0.35 × 8.2 | -2, 0.325, 0 | #8C7A64 + #6A5040 | 140 | hull |",
     "| Foundation | stone foundation course with raised 0.04 m water-table ledge | 11 × 0.35 × 8.2 | -2, 0.325, 0 | #8C7A64 + #6A5040 | 24 | hull |"),
    ("| Body | pale limestone bank box | 11 × 4.1 × 8 | -2, 2.55, 0 | #D6C3A3 + #A8946F stone courses + #B4B2A6 worn + #5A7830 ivy paint | 760 | hull |",
     "| Body | pale limestone bank box with raised plinth, cornice, corner pilasters and belt course | 11 × 4.1 × 8 | -2, 2.55, 0 | #D6C3A3 + #A8946F stone courses | 168 | hull |"),
    ("| Win_Front_L | barred front window with stone sill | 1.2 × 1.7 × 0.16 | -5.6, 2.4, -4.08 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 140 | hull |",
     "| Win_Front_L | barred front window with recessed glass, raised frame, mullions, stone sill and 3+1 iron bars | 1.2 × 1.7 × 0.16 | -5.6, 2.4, -4.08 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 132 | hull |"),
    ("| Win_Front_R | barred front window with stone sill | 1.2 × 1.7 × 0.16 | 1.6, 2.4, -4.08 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 140 | hull |",
     "| Win_Front_R | barred front window with recessed glass, raised frame, mullions, stone sill and 3+1 iron bars | 1.2 × 1.7 × 0.16 | 1.6, 2.4, -4.08 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 132 | hull |"),
    ("| Win_Side | barred side window with stone sill | 0.16 × 1.5 × 1.1 | -7.58, 2.4, 0 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 110 | hull |",
     "| Win_Side | barred side window with recessed glass, raised frame, mullions, stone sill and 3+1 iron bars | 0.16 × 1.5 × 1.1 | -7.58, 2.4, 0 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 132 | hull |"),
    ("| Win_Back | back window, sepia glass | 1 × 1.3 × 0.16 | -2, 2.4, 4.08 | #3B4A5A glass + #D6C3A3 trim | 110 | hull |",
     "| Win_Back | back window with recessed glass, raised frame, mullions and stone sill | 1 × 1.3 × 0.16 | -2, 2.4, 4.08 | #3B4A5A glass + #D6C3A3 trim | 84 | hull |"),
    ("| Canopy | drive-through metal canopy roof with timber fascia paint | 4.2 × 0.35 × 7 | 5.6, 3.35, 0 | #8B939C + #56606A + #A6512A rust + #6A5040 timber fascia | 320 | hull |",
     "| Canopy | drive-through metal canopy with raised standing-seam ribs, timber fascia boards, drip edge and 2 brackets | 4.2 × 0.35 × 7 | 5.6, 3.35, 0 | #8B939C + #56606A + #6A5040 timber fascia | 156 | hull |"),
    ("| Canopy_Column_1 | stone canopy column | 0.6 × 3.05 × 0.6 | 7, 1.675, -2.8 | #D6C3A3 + #A8946F + #5A7830 moss | 90 | hull |",
     "| Canopy_Column_1 | stone canopy column with 9-sided shaft, square base plinth and square capital | 0.6 × 3.05 × 0.6 | 7, 1.675, -2.8 | #D6C3A3 + #A8946F | 114 | hull |"),
    ("| Canopy_Column_2 | stone canopy column | 0.6 × 3.05 × 0.6 | 7, 1.675, 2.8 | #D6C3A3 + #A8946F + #5A7830 moss | 90 | hull |",
     "| Canopy_Column_2 | stone canopy column with 9-sided shaft, square base plinth and square capital | 0.6 × 3.05 × 0.6 | 7, 1.675, 2.8 | #D6C3A3 + #A8946F | 114 | hull |"),
    ("| Bush_L | weed clump at left front | 1.2 × 0.7 × 1.4 | -6.7, 0.5, -4.2 | #5A7830 + #384820 + #7C9648 | 130 | hull |",
     "| Bush_L | weed clump at left front, 5 overlapping faceted lobes | 1.2 × 0.7 × 1.4 | -6.7, 0.5, -4.2 | #5A7830 + #384820 + #7C9648 | 100 | hull |"),
    ("| Bush_R | weed clump at right front | 1.2 × 0.7 × 1.2 | 6.6, 0.5, -4.3 | #5A7830 + #384820 + #7C9648 | 130 | hull |",
     "| Bush_R | weed clump at right front, 5 overlapping faceted lobes | 1.2 × 0.7 × 1.2 | 6.6, 0.5, -4.3 | #5A7830 + #384820 + #7C9648 | 100 | hull |"),
    ("- [ ] Budget: paint tris 3944 / cap 6000; ink tris 3944; total 7888 / cap 20000;",
     "- [ ] Budget: paint tris 3040 / cap 6000; ink tris 3040; total 6080 / cap 20000;"),
    ("<!-- fixpass5-bank-the-vault-doors -->\n<!-- fixpass1-bank-the-vault-spec -->",
     "<!-- fixpass5-bank-the-vault-doors -->\n\n## walls fix round 1 (fixpass6)\n\n"
     "- Wall-region tiles repainted clean (Body, Foundation, Win_Front_L/R, Win_Side, Win_Back, Canopy, Canopy_Column_1/2, Bush_L/R): 3 clean value bands, crisp joints/panels/leaves, no hatch, wear, cracks, blobs, ellipses, glare, rust or leaf smears; PIL luma floor 45 kept.\n"
     "- Raised geometry, all inside the same part AABBs and contacts: Body compound boxes replace the rib rings (recessed wall field with raised plinth, cornice, corner pilasters and belt course); Foundation adds a 0.04 m proud water-table ledge; windows have recessed glass, raised frame and mullions, raised stone sill and raised 3+1 iron bars on the three barred windows; Canopy has 7 raised standing-seam ribs at k/8 aligned to the painted seams, timber fascia boards on both edges, drip edge and 2 brackets (column overlap 0.025 m kept); canopy columns merge the 9-sided shaft with a square base plinth and square capital; bushes merge 5 overlapping faceted pent-prism lobes.\n"
     "- Counts: paint 3040, ink 3040, total 6080 (under 6000 paint cap).\n\n"
     "<!-- fixpass6-bank-the-vault-walls -->\n<!-- fixpass1-bank-the-vault-spec -->"),
]

# ---------------------------------------------------------------- readme -----
README_REPS = [
    ("paint 3,944 tris (spec budget 3,944, every row exact; cap 6,000), ink 3,944 tris, total 7,888 (cap 20,000)",
     "paint 3,040 tris (spec budget 3,040, every row exact; cap 6,000), ink 3,040 tris, total 6,080 (cap 20,000)"),
    ("source_tris=3944", "source_tris=3040"),
    ("`ink.hull_parts` 25 rows summing 3,944", "`ink.hull_parts` 25 rows summing 3,040"),
    ("Shapes: Ground_Slab rect flat k=33 = 260; Foundation rect flat k=18 = 140; Body rect fan k=95 = 760;",
     "Shapes: Ground_Slab rect flat k=33 = 260; Foundation compound 2 boxes = 24 (inset base + 0.04 m proud water-table ledge); Body compound 14 boxes = 168 (recessed field + raised plinth, cornice, belt course, 4 corner pilasters and fixture backing pads);"),
    ("Win_Front_L/R rect flat k=18 = 140 each; Win_Side rect fan1 k=14 = 110; Win_Back rect fan1 k=14 = 110;",
     "Win_Front_L/R compound 11 boxes = 132 each (recessed glass, raised frame/mullions/sill, 3+1 iron bars); Win_Side compound 11 boxes = 132; Win_Back compound 7 boxes = 84;"),
    ("Canopy rect fan k=40 = 320; Canopy_Column_1/2 ngon9 fan k=5 = 90 each (9-sided round stone column); Bush_L/Bush_R pent fan k=13 = 130 each (mound profile, flat bottom on the slab).",
     "Canopy compound 13 boxes = 156 (deck, 7 standing-seam ribs at k/8, 2 timber fascia boards, drip edge, 2 brackets); Canopy_Column_1/2 ngon9 fan k=5 + 2 boxes = 114 each (9-sided shaft + square base plinth + square capital); Bush_L/Bush_R 5 overlapping pent fan k=2 lobes = 100 each."),
    ("body `#D6C3A3` + `#A8946F` stone courses + `#B4B2A6` worn + `#5A7830` ivy paint;",
     "body `#D6C3A3` + `#A8946F` clean 3 bands, crisp ashlar courses, plinth/belt/cornice bands, no ivy;"),
    ("bushes lifted tones `#5A7830` + `#384820` + `#7C9648`;",
     "bushes `#5A7830` + `#384820` + `#7C9648` clean 3 bands, crisp angular leaves (no blobs/smears/hatch);"),
    ("canopy `#8B939C` + `#56606A` + `#A6512A` rust + `#6A5040` timber fascia; columns `#D6C3A3` + `#A8946F` + `#5A7830` moss;",
     "canopy `#8B939C` + `#56606A` clean 3 bands + 7 seams at k/8 + `#6A5040` timber fascia both edges + drip edge (no rust); columns `#D6C3A3` + `#A8946F` clean 3 bands, courses, plinth and capital bands (no moss);"),
    ("foundation `#8C7A64` + `#6A5040` damp band;",
     "foundation `#8C7A64` + `#6A5040` clean 3 bands, water-table ledge band, crisp block joints (no damp streaks);"),
    ("front and side windows `#3B4A5A` sepia glass + `#43332A` bars + `#D6C3A3` stone sill (painted, no transparency); back window `#3B4A5A` + `#D6C3A3` trim;",
     "front and side windows `#3B4A5A` sepia glass + `#43332A` bars + `#D6C3A3` stone sill, clean panes/frame/mullions/bars/sill (no hatch/glare); back window `#3B4A5A` + `#D6C3A3` trim, clean panes/frame/mullions/sill;"),
    ("<!-- fixpass5-bank-the-vault-doors -->\n<!-- fixpass1-bank-the-vault-readme -->",
     "<!-- fixpass5-bank-the-vault-doors -->\n\n"
     "- **Fix pass 6 (walls, fixpass6):** Body, Foundation, Win_Front_L/R, Win_Side, Win_Back, Canopy, Canopy_Column_1/2 and Bush_L/R tiles repainted clean (3 value bands, crisp joints/panels/leaves; no hatch/wear/cracks/blobs/ellipses/glare/rust/leaf smears; PIL luma floor 45 kept). Raised geometry inside the same AABBs and contacts: Body compound boxes with recessed field, raised plinth, cornice, corner pilasters and belt course (rib rings removed); Foundation 0.04 m proud water-table ledge; windows recessed glass, raised frame/mullions, raised stone sill, raised 3+1 iron bars (barred three); Canopy 7 raised ribs aligned to seams, timber fascia boards, drip edge and 2 brackets (column overlap 0.025 m kept); columns square base plinth + square capital around the 9-sided shaft; bushes 5 overlapping faceted lobes. Counts: 25 parts, paint 3,040, ink 3,040, total 6,080.\n\n"
     "<!-- fixpass6-bank-the-vault-walls -->\n<!-- fixpass1-bank-the-vault-readme -->"),
]

FIX_LINE = ("fix pass 6 (walls): 11 wall tiles repainted clean; Body compound boxes (plinth/cornice/pilasters/belt, rib rings removed); "
            "Foundation water-table ledge; windows recessed glass/frame/mullions/sill/3+1 bars; Canopy ribs/timber fascia/drip edge/2 brackets; "
            "column plinth+capital; bushes 5 lobes; spec/README tri rows 3040/3040/6080.\n")


def main():
    guard()
    # ---- paint_atlas.py
    replace_once(ATLAS, '"""# fixpass5-bank-the-vault-doors',
                 '"""# fixpass6-bank-the-vault-walls\n# fixpass5-bank-the-vault-doors')
    replace_once(ATLAS,
                 "Every tile gets 3 hard value bands, hatching on the dark step and edge wear.",
                 "Every tile gets 3 clean flat value bands; crisp joints, panels and leaves only, no hatching, wear, cracks, blobs or ellipses.")
    for nm, code in (("paint_limestone", PAINT_LIMESTONE), ("paint_foundation", PAINT_FOUNDATION),
                     ("paint_window", PAINT_WINDOW), ("paint_win_back", PAINT_WIN_BACK),
                     ("paint_canopy", PAINT_CANOPY), ("paint_column", PAINT_COLUMN),
                     ("paint_bush", PAINT_BUSH)):
        replace_func(ATLAS, nm, code)
    # ---- layout.py
    for old, new in LAYOUT_REPS:
        replace_once(LAYOUT, old, new)
    replace_once(LAYOUT, OLD_GEN_HEAD, GEN_BOXES_NEW)
    replace_once(LAYOUT, "BOXES = {\n", WALL_HELPERS + "BOXES = {\n")
    # ---- build script comment
    replace_once(BUILD, "# fixpass5-bank-the-vault-doors\n# fixpass4-bank-the-vault-roof",
                 "# fixpass6-bank-the-vault-walls\n# fixpass5-bank-the-vault-doors\n# fixpass4-bank-the-vault-roof")
    replace_once(BUILD, "# 25 parts (25 hull, 0 detail), 3960 paint + 3960 ink tris, 2 draws,",
                 "# 25 parts (25 hull, 0 detail), 3040 paint + 3040 ink tris, 2 draws,")
    # ---- spec
    for old, new in SPEC_REPS:
        replace_once(SPEC, old, new)
    # ---- README
    for old, new in README_REPS:
        replace_once(README, old, new)
    # ---- fixpass README
    raw = read(FIXREADME)
    if "fix pass 6" not in lf(raw):
        if raw and not raw.endswith("\n"):
            raw += "\n"
        write(FIXREADME, raw + (FIX_LINE.replace("\n", "\r\n") if "\r\n" in raw else FIX_LINE))
    print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")


if __name__ == "__main__":
    main()

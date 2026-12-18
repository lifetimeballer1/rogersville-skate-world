"""Fix pass 7 for bank-the-vault (branch model/bank-the-vault): GROUND region.

Judge ground 2/10 FAIL fix list:
  1. Replace the rib-ring prism with a flat slab 15.4 x 0.15 x 10 at
     (0, 0.075, 0): bottom y 0, top y 0.15 over the whole footprint.
     Foundation, Step_1, Back_Step, columns and bushes sit on flat top 0.15.
  2. Add raised ground detail inside Ground_Slab: concrete curb 0.15 m wide
     (top y 0.22) along front and +X edges with the entry kept clear; 0.04 m
     gravel apron ring around the foundation base; step pad under Step_1;
     4 low faceted pent-prism weed clumps at corners/joints.
  3. Repaint Ground_Slab clean: 3 clean bands, crisp 6 x 4 joint grid,
     clean curb border + edge gravel strip, 5 angular gravel patches, 5 crisp
     angular leaf weed clumps, panel tone variation; no ell/hatch/wear/cracks.
  4. Update spec row/tris/fixpass notes, README numbers/claims, PR #146.
Roof, doors and walls tiles/shapes untouched. Same-path guard. Idempotent.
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
    if "# fixpass7" in m.group(0):
        return False
    code = code.rstrip("\n")
    write(path, crlf(t[:m.start()] + code + t[m.end():], raw))
    return True


PAINT_LOT = '''def paint_lot(t, col, rng):
    # fixpass7: clean 3-band concrete slab: crisp 6x4 joint grid, curb border, edge gravel strip, angular patches/leaf clumps; no ell/hatch/wear/cracks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    gravel = STONE
    gravel_l = mix(STONE, (240, 238, 228), 0.38)
    gravel_d = mix(STONE, (30, 26, 20), 0.40)
    weed = WEED
    weed_l = mix(WEED, MOSS_L, 0.45)
    weed_d = mix(WEED, (30, 40, 20), 0.45)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.30))
    # clean panel tone variation (4 x 3 crisp panel tones)
    for r in range(4):
        for c in range(6):
            u0, u1 = c / 6.0, (c + 1) / 6.0
            v0, v1 = r / 4.0, (r + 1) / 4.0
            if (r + c) % 2 == 0:
                t.rect(u0, v0, u1, v1, mix(col, light, 0.10))
            else:
                t.rect(u0, v0, u1, v1, mix(col, dark, 0.10))
    # crisp 6 x 4 joint grid
    for c in range(1, 6):
        u = c / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(col, light, 0.45), 0.7)
    for r in range(1, 4):
        v = r / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.45), 0.7)
    # edge gravel strip: crisp border frame, 0.04 wide
    e = 0.04
    g2 = mix(gravel, col, 0.25)
    t.rect(0.0, 0.0, 1.0, e, g2)
    t.rect(0.0, 1.0 - e, 1.0, 1.0, g2)
    t.rect(0.0, e, e, 1.0 - e, g2)
    t.rect(1.0 - e, e, 1.0, 1.0 - e, g2)
    t.line([(0.0, e), (1.0, e)], deep, 1.2)
    t.line([(0.0, 1.0 - e), (1.0, 1.0 - e)], deep, 1.2)
    t.line([(e, e), (e, 1.0 - e)], deep, 1.2)
    t.line([(1.0 - e, e), (1.0 - e, 1.0 - e)], deep, 1.2)
    # clean concrete curb border bands along the +X (right) and front (bottom) edges
    cb0, cb1 = 0.04, 0.10
    curb = mix(col, light, 0.40)
    t.rect(1.0 - cb1, 0.0, 1.0 - cb0, 1.0, curb)
    t.rect(1.0 - cb1, 0.0, 1.0 - cb1 + 0.012, 1.0, mix(col, light, 0.62))
    t.line([(1.0 - cb1, 0.0), (1.0 - cb1, 1.0)], deep, 1.3)
    t.line([(1.0 - cb0, 0.0), (1.0 - cb0, 1.0)], deep, 1.3)
    t.rect(0.0, 1.0 - cb1, 1.0, 1.0 - cb0, curb)
    t.rect(0.0, 1.0 - cb1, 1.0, 1.0 - cb1 + 0.012, mix(col, light, 0.62))
    t.line([(0.0, 1.0 - cb1), (1.0, 1.0 - cb1)], deep, 1.3)
    t.line([(0.0, 1.0 - cb0), (1.0, 1.0 - cb0)], deep, 1.3)
    # 5 compact angular gravel patches (6-sided polygons, 3 clean tones, no ellipses)
    patches = [
        (0.20, 0.18, 0.050, 0.034), (0.47, 0.34, 0.042, 0.030), (0.72, 0.61, 0.048, 0.032),
        (0.30, 0.70, 0.044, 0.030), (0.62, 0.82, 0.040, 0.028),
    ]
    for (cu, cv, ru, rv) in patches:
        pts = [(cu - ru, cv - rv * 0.25), (cu - ru * 0.25, cv - rv), (cu + ru * 0.70, cv - rv * 0.70),
               (cu + ru, cv + rv * 0.20), (cu + ru * 0.20, cv + rv), (cu - ru * 0.70, cv + rv * 0.60)]
        t.poly(pts, gravel)
        t.poly([(cu - ru * 0.45, cv - rv * 0.35), (cu + ru * 0.35, cv - rv * 0.45),
                (cu + ru * 0.10, cv + rv * 0.15), (cu - ru * 0.35, cv + rv * 0.20)], gravel_l)
        t.poly([(cu + ru * 0.10, cv + rv * 0.35), (cu + ru * 0.80, cv + rv * 0.10),
                (cu + ru * 0.30, cv + rv * 0.85)], gravel_d)
        t.line(pts + [pts[0]], deep, 0.9)
    # 5 crisp angular leaf weed clumps at joint crossings/corners (no ellipses/hatch)
    clumps = [(0.17, 0.27), (0.52, 0.47), (0.82, 0.22), (0.36, 0.73), (0.77, 0.74)]
    for (cu, cv) in clumps:
        leaves = [(-0.045, 0.010, 0.040, 0.022, -0.5, weed_d),
                  (0.040, 0.020, 0.044, 0.024, 0.4, weed),
                  (-0.010, -0.035, 0.038, 0.020, 0.1, weed_l),
                  (0.030, -0.030, 0.032, 0.018, -0.6, weed)]
        for (du, dv, ru, rv, ang, cc) in leaves:
            pts = []
            for k in range(5):
                a = 2.0 * math.pi * k / 5.0 + ang
                rr = 1.0 if k % 2 == 0 else 0.55
                pts.append((cu + du + ru * rr * math.cos(a), cv + dv + rv * rr * math.sin(a)))
            t.poly(pts, cc)
            t.line(pts + [pts[0]], deep, 0.8)
'''

GEN_OLD = '''    if "lobes" in p:
        out = ([], [])
        base = dict((k, v) for k, v in p.items() if k != "lobes")
'''
GEN_NEW = '''    if "lobes" in p:
        out = gen_boxes(p["boxes"]) if "boxes" in p else ([], [])
        base = dict((k, v) for k, v in p.items() if k not in ("lobes", "boxes"))
'''

GROUND_HELPERS = '''def _ground_boxes():
    return [
        (-7.70, 7.70, 0.00, 0.15, -5.00, 5.00),      # flat slab 15.4 x 0.15 x 10 (top y 0.15 whole footprint)
        (-7.70, -3.80, 0.15, 0.22, -5.00, -4.85),    # front curb left of entry (0.15 wide, entry kept clear)
        (-0.20, 7.70, 0.15, 0.22, -5.00, -4.85),     # front curb right of entry
        (7.55, 7.70, 0.15, 0.22, -5.00, 5.00),       # +X edge curb (0.15 wide)
        (-7.70, -7.50, 0.15, 0.19, -4.30, 4.30),     # gravel apron strip left of foundation (0.04 proud)
        (3.50, 3.70, 0.15, 0.19, -4.30, 4.30),       # gravel apron strip right of foundation
        (-7.70, 3.70, 0.15, 0.19, 4.10, 4.30),       # gravel apron strip behind foundation
        (-7.70, 3.70, 0.15, 0.19, -4.30, -4.10),     # gravel apron strip in front of foundation
        (-3.85, -0.15, 0.15, 0.18, -4.98, -4.10),    # concrete step pad under Step_1
    ]


def _ground_lobes():
    out = []
    for (cx, cz, sx, sy, sz) in ((4.65, -4.60, 0.42, 0.08, 0.36), (5.20, 4.55, 0.38, 0.08, 0.32),
                                 (7.05, 0.20, 0.36, 0.08, 0.34), (-4.55, -4.55, 0.38, 0.08, 0.32)):
        cy = 0.15 + sy * 0.5
        out.append(((cx, cy, cz), (sx, sy, sz),
                    [(round(cz - sz * 0.5, 9), 0.0), (round(cz + sz * 0.5, 9), 0.0)]))
    return out


def ground():
    """Ground_Slab: flat slab + 9 raised detail boxes + 4 low faceted weed clumps."""
    return ("Ground_Slab", "Paint", (15.4, 0.23, 10.0), (0.0, 0.115, 0.0), "#B4B2A6", 188, "prism",
            dict(axis="z", prof="pent", c=0.0, cap="fan", boxes=_ground_boxes(), lobes=_ground_lobes()))


'''

LAYOUT_REPS = [
    ('"""# fixpass6-bank-the-vault-walls',
     '"""# fixpass7-bank-the-vault-ground\n# fixpass6-bank-the-vault-walls'),
    ("paint 3040, ink 3040, total 6080 (caps 6000 / 20000). Chimney_L/R\ncarry a raised 0.96 m cap collar (19 rings, 148 tris each); the 10\ndoor-region parts and the wall-region analogy Body/Foundation/windows/\ncanopy are compound box parts (12 tris per box); the columns merge the\n9-sided shaft with 2 plinth/capital boxes, and the bushes merge 5\noverlapping faceted pent-prism lobes.",
     "paint 2968, ink 2968, total 5936 (caps 6000 / 20000). Chimney_L/R\ncarry a raised 0.96 m cap collar (19 rings, 148 tris each); the 10\ndoor-region parts, the wall-region Body/Foundation/windows/canopy and\nGround_Slab are compound box parts (12 tris per box; Ground_Slab also\nmerges 4 low faceted weed clumps); the columns merge the 9-sided shaft\nwith 2 plinth/capital boxes, and the bushes merge 5 overlapping faceted\npent-prism lobes."),
    ("Shapes that hit their exact counts: Roof 520 = hip k=65 (8k tris);\nCanopy_Column_1/2 114 = ngon9 fan k=5 (90) + 2 boxes (24) each;\nBush_L/R 100 = 5 pent fan k=2 lobes (20 tris each).",
     "Shapes that hit their exact counts: Roof 520 = hip k=65 (8k tris);\nGround_Slab 188 = 9 boxes (108) + 4 pent fan k=2 weed clumps (80);\nCanopy_Column_1/2 114 = ngon9 fan k=5 (90) + 2 boxes (24) each;\nBush_L/R 100 = 5 pent fan k=2 lobes (20 tris each)."),
    ('    ("Ground_Slab", "Paint", (15.4, 0.15, 10.0), (0.0, 0.075, 0.0), "#B4B2A6", 260, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SLAB)),',
     '    ground(),'),
    ("assert len(PARTS) == 25 and tot == 3040 and len(HULL_PARTS) == 25 and not DETAIL_PARTS",
     "assert len(PARTS) == 25 and tot == 2968 and len(HULL_PARTS) == 25 and not DETAIL_PARTS"),
    ("assert HULL_TRIS == 3040", "assert HULL_TRIS == 2968"),
]

SPEC_REPS = [
    ("| Ground_Slab | concrete and gravel bank lot slab | 15.4 × 0.15 × 10 | 0, 0.075, 0 | #B4B2A6 + #8C7A64 gravel + #6E7048 weeds | 260 | hull |",
     "| Ground_Slab | flat concrete slab 15.4 × 0.15 × 10 (y 0..0.15) with raised front/+X curbs, 0.04 m gravel apron, step pad and 4 low faceted weed clumps | 15.4 × 0.23 × 10 | 0, 0.115, 0 | #B4B2A6 + #8C7A64 gravel + #6E7048 weeds | 188 | hull |"),
    ("- [ ] Budget: paint tris 3040 / cap 6000; ink tris 3040; total 6080 / cap 20000;",
     "- [ ] Budget: paint tris 2968 / cap 6000; ink tris 2968; total 5936 / cap 20000;"),
    ("<!-- fixpass6-bank-the-vault-walls -->\n<!-- fixpass1-bank-the-vault-spec -->",
     "<!-- fixpass6-bank-the-vault-walls -->\n\n## ground fix round 1 (fixpass7)\n\n"
     "- Ground_Slab rebuilt as a flat slab 15.4 × 0.15 × 10 at (0, 0.075, 0) (bottom y 0, top y 0.15 over the whole footprint; rib-ring prism removed) plus raised detail: concrete curbs 0.15 m wide (top y 0.22) along the front edge (entry kept clear x -3.8..-0.2) and +X edge; 0.04 m gravel apron strips around the foundation base; concrete step pad under Step_1; 4 low faceted weed clumps at corners/joints. AABB y 0..0.23 at (0, 0.115, 0). Foundation, Step_1, Back_Step, canopy columns and bushes still sit on flat top y 0.15.\n"
     "- Ground_Slab tile repainted clean: 3 clean value bands, crisp 6 x 4 joint grid, clean curb border and edge gravel strip, 5 angular gravel patches, 5 crisp angular leaf weed clumps, panel tone variation; no ellipses, hatching, wear or cracks. PIL luma floor 45 kept.\n"
     "- Counts: paint 2968, ink 2968, total 5936 (under 6000 paint cap).\n\n"
     "<!-- fixpass7-bank-the-vault-ground -->\n<!-- fixpass1-bank-the-vault-spec -->"),
]

README_REPS = [
    ("paint 3,040 tris (spec budget 3,040, every row exact; cap 6,000), ink 3,040 tris, total 6,080 (cap 20,000)",
     "paint 2,968 tris (spec budget 2,968, every row exact; cap 6,000), ink 2,968 tris, total 5,936 (cap 20,000)"),
    ("source_tris=3040", "source_tris=2968"),
    ("`ink.hull_parts` 25 rows summing 3,040", "`ink.hull_parts` 25 rows summing 2,968"),
    ("Shapes: Ground_Slab rect flat k=33 = 260;",
     "Shapes: Ground_Slab compound 9 boxes + 4 pent fan k=2 weed clumps = 188 (flat slab y 0..0.15, front/+X curbs 0.15 m wide top y 0.22, gravel apron ring, step pad, 4 low faceted clumps);"),
    ("Flush: Ground_Slab x -7.7..7.7, y 0..0.15, z -5..5 (lot top y 0.15);",
     "Flush: Ground_Slab x -7.7..7.7, y 0..0.15 slab (raised curbs to y 0.22, weed clumps to y 0.23), z -5..5 (lot top y 0.15);"),
    ("palette per spec rows - lot `#B4B2A6` + `#8C7A64` gravel + `#6E7048` weeds;",
     "palette per spec rows - lot `#B4B2A6` + `#8C7A64` gravel + `#6E7048` weeds, clean 3 bands, crisp 6x4 joint grid, curb border + edge gravel strip, 5 angular gravel patches + 5 leaf clumps (no ellipses/hatch/wear/cracks);"),
    ("<!-- fixpass6-bank-the-vault-walls -->\n<!-- fixpass1-bank-the-vault-readme -->",
     "<!-- fixpass6-bank-the-vault-walls -->\n\n"
     "- **Fix pass 7 (ground, fixpass7):** Ground_Slab rebuilt as a flat slab 15.4 x 0.15 x 10 at (0, 0.075, 0) (rib-ring prism removed; top y 0.15 over the whole footprint, Foundation/Step_1/Back_Step/columns/bushes sit on it) plus raised detail: 0.15 m wide concrete curbs (top y 0.22) along the front edge (entry kept clear) and +X edge, 0.04 m gravel apron strips around the foundation base, step pad under Step_1, and 4 low faceted weed clumps; Ground_Slab tile repainted clean (3 value bands, crisp 6x4 joint grid, curb border, edge gravel strip, 5 angular gravel patches, 5 angular leaf clumps; no ellipses/hatch/wear/cracks; PIL luma floor 45 kept). Counts: 25 parts, paint 2,968, ink 2,968, total 5,936.\n\n"
     "<!-- fixpass7-bank-the-vault-ground -->\n<!-- fixpass1-bank-the-vault-readme -->"),
]

FIX_LINE = ("fix pass 7 (ground): Ground_Slab flat slab 15.4 x 0.15 x 10 (rib-ring prism removed) + front/+X curbs, "
            "gravel apron strips, step pad, 4 low faceted weed clumps; ground tile repainted clean (6x4 grid, curb border, "
            "edge gravel strip, angular patches/leaf clumps); spec/README tri rows 2968/2968/5936.\n")


def main():
    guard()
    replace_once(ATLAS, '"""# fixpass6-bank-the-vault-walls',
                 '"""# fixpass7-bank-the-vault-ground\n# fixpass6-bank-the-vault-walls')
    replace_func(ATLAS, "paint_lot", PAINT_LOT)
    replace_once(LAYOUT, GEN_OLD, GEN_NEW)
    replace_once(LAYOUT, "def _body_boxes():", GROUND_HELPERS + "def _body_boxes():")
    for old, new in LAYOUT_REPS:
        replace_once(LAYOUT, old, new)
    replace_once(BUILD, "# fixpass6-bank-the-vault-walls\n# fixpass5-bank-the-vault-doors",
                 "# fixpass7-bank-the-vault-ground\n# fixpass6-bank-the-vault-walls\n# fixpass5-bank-the-vault-doors")
    replace_once(BUILD, "# 25 parts (25 hull, 0 detail), 3040 paint + 3040 ink tris, 2 draws,",
                 "# 25 parts (25 hull, 0 detail), 2968 paint + 2968 ink tris, 2 draws,")
    for old, new in SPEC_REPS:
        replace_once(SPEC, old, new)
    for old, new in README_REPS:
        replace_once(README, old, new)
    raw = read(FIXREADME)
    if "fix pass 7" not in lf(raw):
        if raw and not raw.endswith("\n"):
            raw += "\n"
        write(FIXREADME, raw + (FIX_LINE.replace("\n", "\r\n") if "\r\n" in raw else FIX_LINE))
    print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")


if __name__ == "__main__":
    main()

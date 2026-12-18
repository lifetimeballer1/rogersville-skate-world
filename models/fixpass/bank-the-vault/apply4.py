"""Fix pass 4 for bank-the-vault (branch model/bank-the-vault): roof/atlas.

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/bank-the-vault/apply4.py

Judge fix list (roof 4/10 FAIL):
  R1 roof tile: no hatch/wear/rust ellipses/streak lines; clean 3 value bands,
     fixed clip/rivet marks, 16 crisp seams; uniform roof UVs (2x ping-pong
     across the roof tile, same px/m in u and v) so seams align with the ribs.
  R2 chimney tiles: no hatch/wear/moss blobs/cracks; clean 3 bands, crisp 9
     courses, strap + rivet fasteners, crisp cap band; raised 0.96 m cap
     collar geometry on each chimney in layout.py (148 tris each).
  R3 bush tiles lifted; atlas luma floor 44 on the PIL convert("L") formula.
  R4 spec: node contract uses built Vault_<Part> names, ridge 5.5 m;
     README and manifest bytes updated.
Idempotent, same-path guard.
"""
import os
import sys

ROOT = os.getcwd()
ATLAS_PY = os.path.join("models", "bank-the-vault", "build", "paint_atlas.py")
LAYOUT_PY = os.path.join("models", "bank-the-vault", "build", "layout.py")
BUILD_PY = os.path.join("models", "bank-the-vault", "build", "build_bank_the_vault.py")
SPEC = os.path.join("models", "specs", "bank-the-vault.md")
README = os.path.join("models", "README.md")
FIXREADME = os.path.join("models", "fixpass", "bank-the-vault", "README.txt")
MARK = "# fixpass4-bank-the-vault-roof"
SPEC_MARK = "<!-- fixpass4-bank-the-vault-roof -->"
CHANGED = []


def guard():
    here = os.path.realpath(ROOT)
    seen = set()
    for p in (ATLAS_PY, LAYOUT_PY, BUILD_PY, SPEC, README, FIXREADME):
        rp = os.path.realpath(p)
        if rp in seen:
            raise SystemExit("ERROR same-path: " + p)
        seen.add(rp)
        if not rp.startswith(here + os.sep):
            raise SystemExit("ERROR outside repo: " + p)
        if not os.path.isfile(rp):
            raise SystemExit("ERROR missing file: " + p)


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    CHANGED.append(path)


def lf(text):
    return text.replace("\r\n", "\n")


def crlf(text, sample):
    return text.replace("\n", "\r\n") if "\r\n" in sample else text


def replace_once(path, old, new):
    raw = read(path)
    text = lf(raw)
    if new in text:
        return False
    if old not in text:
        raise SystemExit("ERROR anchor not found in %s: %r" % (path, old[:70]))
    text = text.replace(old, new, 1)
    write(path, crlf(text, raw))
    return True


def add_comment_marker(path, marker):
    raw = read(path)
    text = lf(raw)
    if marker in text:
        return False
    if text.startswith('"""'):
        text = text.replace('"""', '"""' + marker + "\n", 1)
    else:
        text = marker + "\n" + text
    write(path, crlf(text, raw))
    return True


ROOF_NEW = '''def paint_roof(t, col, rng):
    # fixpass4: clean 3-band standing-seam roof; no hatch, wear or rust.
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    hi = mix(col, light, 0.50)
    clip_d = mix(SEAM, (16, 20, 24), 0.55)
    clip_l = mix(SEAM, (236, 240, 244), 0.60)
    # 3 clean value bands (light top, base mid, dark bottom)
    t.rect(0.0, 0.0, 1.0, 0.25, light)
    t.rect(0.0, 0.25, 1.0, 0.50, col)
    t.rect(0.0, 0.50, 1.0, 1.0, dark)
    t.line([(0.0, 0.25), (1.0, 0.25)], mix(light, col, 0.40), 0.7)
    t.line([(0.0, 0.50), (1.0, 0.50)], mix(col, dark, 0.40), 0.7)
    # 16 crisp standing seams per tile: they line up with every 2nd roof rib
    n = 16
    for k in range(n):
        u = k / float(n)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.0)
        t.line([(u - 0.010, 0.0), (u - 0.010, 1.0)], hi, 0.5)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, deep, 0.45), 0.5)
    # fixed clip / rivet marks on every seam, two rows
    for k in range(n):
        u = k / float(n)
        for vv in (0.18, 0.64):
            t.rect(u - 0.014, vv - 0.022, u + 0.014, vv + 0.022, clip_d)
            t.rect(u - 0.014, vv - 0.022, u + 0.014, vv - 0.011, clip_l)
'''

CHIM_NEW = '''def paint_chimney(t, col, rng):
    # fixpass4: clean 3-band stone courses, straps + rivets, cap band; no hatch, wear, moss or cracks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    cap = BARS
    cap_l = mix(SEAM, (200, 208, 214), 0.30)
    strap = mix(SEAM, (24, 28, 32), 0.55)
    strap_l = mix(SEAM, (206, 214, 220), 0.36)
    rivet = mix(BARS, (210, 200, 180), 0.42)
    # 3 clean value bands: v=0 top y 5.6, v=1 bottom y 0
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.32))
    t.rect(0.0, 0.30, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    # crisp 9 stone courses
    rows = 9
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.2)
        t.line([(0.0, v0 + 0.009), (1.0, v0 + 0.009)], mix(col, light, 0.40), 0.5)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 4):
            u = (j + off) / 4.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.0)
    # strap bands with fixed rivet rows
    for vv in (0.36, 0.72):
        t.rect(0.0, vv, 1.0, vv + 0.045, strap)
        t.rect(0.0, vv, 1.0, vv + 0.012, strap_l)
        t.line([(0.0, vv + 0.045), (1.0, vv + 0.045)], deep, 1.0)
        for cu in (0.10, 0.32, 0.54, 0.76, 0.92):
            t.rect(cu - 0.022, vv + 0.010, cu + 0.022, vv + 0.034, rivet)
            t.rect(cu - 0.014, vv + 0.014, cu + 0.014, vv + 0.022, mix(rivet, (255, 250, 235), 0.40))
    # crisp cap band at the top
    t.rect(0.0, 0.0, 1.0, 0.09, cap)
    t.rect(0.0, 0.0, 1.0, 0.025, cap_l)
    t.rect(0.0, 0.09, 1.0, 0.11, deep)
    t.line([(0.0, 0.09), (1.0, 0.09)], deep, 1.2)
'''

ROOF_UV = '''    if p[0] == "Roof":
        # fixpass4-bank-the-vault-roof-uv: uniform roof UVs, 2x ping-pong across
        # the 11 m width, same px/m in u and v (no per-face fit; no clamp strip).
        # 512 px over 11.0 m -> 46.545 px/m; depth q = 4.1 - |z| (eave 0 -> ridge).
        _sc_r = (x1 - x0) * 2.0 / 11.0
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = vs[me.loops[li].vertex_index].co
                sx_, sy_, sz_ = co.x, co.z, -co.y
                _un = (sx_ - xmin) / 11.0 * 2.0
                _m = _un % 2.0
                if _m > 1.0:
                    _m = 2.0 - _m
                px = x0 + _m * (x1 - x0)
                py = y0 + (4.1 - abs(sz_)) * _sc_r
                px = x0 if px < x0 else (x1 if px > x1 else px)
                py = y0 if py < y0 else (y1 if py > y1 else py)
                uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
        return
'''


def main():
    guard()
    # ---------------------------------------------------------------- atlas --
    t = lf(read(ATLAS_PY))
    if MARK not in t:
        t = t.replace('"""', '"""' + MARK + "\n", 1)
        a = t.index("def paint_roof(t, col, rng):")
        b = t.index("\n\ndef paint_foundation(t, col, rng):")
        t = t[:a] + ROOF_NEW + t[b:]
        a = t.index("def paint_chimney(t, col, rng):")
        b = t.index("\n\ndef paint_window(t, col, rng):")
        t = t[:a] + CHIM_NEW + t[b:]
        old_dark = "    dark = mix(MOSS_D, (20, 30, 14), 0.42)\n    deep = mix(MOSS_D, (8, 12, 6), 0.52)\n"
        new_dark = "    dark = mix(MOSS_D, (44, 60, 30), 0.45)\n    deep = mix(MOSS_D, (34, 46, 24), 0.35)\n"
        assert old_dark in t, "bush tones anchor"
        t = t.replace(old_dark, new_dark, 1)
        old_floor = '''    # paint luma floor 40 (no pixel below 40 in the atlas)
    px = IMG.load()
    for yy in range(IMG.height):
        for xx in range(IMG.width):
            r0, g0, b0 = px[xx, yy]
            lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            if lum < 40.0:
                add = int(math.ceil(40.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
'''
        new_floor = '''    # fixpass4: paint luma floor 44 on the PIL convert("L") (ITU-R 601) formula
    # L = 0.299 R + 0.587 G + 0.114 B, so PIL L min and Rec.709 both stay >= 44
    px = IMG.load()
    for yy in range(IMG.height):
        for xx in range(IMG.width):
            r0, g0, b0 = px[xx, yy]
            lum601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
            lum709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            lum = lum601 if lum601 < lum709 else lum709
            if lum < 45.0:
                add = int(math.ceil(45.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
'''
        assert old_floor in t, "luma floor anchor"
        t = t.replace(old_floor, new_floor, 1)
        write(ATLAS_PY, crlf(t, read(ATLAS_PY)))
    # --------------------------------------------------------------- layout --
    replace_once(LAYOUT_PY,
                 "Tri accounting: 25 hull parts, 0 detail. Every spec row is met exactly:\n"
                 "paint 3960, ink 3960, total 7920 (caps 6000 / 20000).",
                 "Tri accounting: 25 hull parts, 0 detail. Every spec row is met exactly:\n"
                 "paint 3976, ink 3976, total 7952 (caps 6000 / 20000). Chimney_L/R\n"
                 "carry a raised 0.96 m cap collar (19 rings, 148 tris each).")
    replace_once(LAYOUT_PY,
                 "R_CHIM = alt(0.0, 5.6, 18, 0.025)\n",
                 "R_CHIM = alt(0.0, 5.6, 18, 0.025)\n"
                 "# fixpass4: shaft 0..4.941 + raised cap collar (0.96 m wide, 0.08 m proud)\n"
                 "R_CHIM_CAP = R_CHIM[:16] + [(5.25, 0.0), (5.32, 0.0), (5.6, 0.0)]\n"
                 "R_CHIM_SCALE = [(0.8333333333333334, 0.8333333333333334)] * 17 + [(1.0, 1.0)] * 2\n")
    replace_once(LAYOUT_PY, '("CHIM", R_CHIM, 18)', '("CHIM_CAP", R_CHIM_CAP, 19)')
    replace_once(LAYOUT_PY,
                 '    ("Chimney_L", "Paint", (0.8, 5.6, 0.8), (-6.6, 2.8, 2.0), "#B4B2A6", 140, "prism",\n'
                 '     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM)),\n'
                 '    ("Chimney_R", "Paint", (0.8, 5.6, 0.8), (2.6, 2.8, 2.0), "#B4B2A6", 140, "prism",\n'
                 '     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM)),\n',
                 '    ("Chimney_L", "Paint", (0.96, 5.6, 0.96), (-6.6, 2.8, 2.0), "#B4B2A6", 148, "prism",\n'
                 '     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM_CAP, scale=R_CHIM_SCALE)),\n'
                 '    ("Chimney_R", "Paint", (0.96, 5.6, 0.96), (2.6, 2.8, 2.0), "#B4B2A6", 148, "prism",\n'
                 '     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM_CAP, scale=R_CHIM_SCALE)),\n')
    replace_once(LAYOUT_PY,
                 "assert len(PARTS) == 25 and tot == 3960 and len(HULL_PARTS) == 25 and not DETAIL_PARTS",
                 "assert len(PARTS) == 25 and tot == 3976 and len(HULL_PARTS) == 25 and not DETAIL_PARTS")
    replace_once(LAYOUT_PY, "assert HULL_TRIS == 3960", "assert HULL_TRIS == 3976")
    add_comment_marker(LAYOUT_PY, MARK)
    # ---------------------------------------------------------------- build --
    t = lf(read(BUILD_PY))
    if "fixpass4-bank-the-vault-roof-uv" not in t:
        anchor = "    x0, y0, x1, y1 = rect\n    for poly in me.polygons:\n"
        assert t.count(anchor) == 1, "assign_uv anchor"
        t = t.replace(anchor, "    x0, y0, x1, y1 = rect\n" + ROOF_UV + "    for poly in me.polygons:\n", 1)
        t = MARK + "\n" + t
        write(BUILD_PY, crlf(t, read(BUILD_PY)))
    # ----------------------------------------------------------------- spec --
    replace_once(SPEC, "4.6 m eaves, 5.2 m ridge", "4.6 m eaves, 5.5 m ridge")
    replace_once(SPEC, "wall 4.6 m, ridge 5.2 m, chimneys to 5.6 m", "wall 4.6 m, ridge 5.5 m, chimneys to 5.6 m")
    replace_once(SPEC,
                 "door nodes `Door`, `Back_Door`; window nodes `Win_Front_L`, `Win_Front_R`, `Win_Side`, `Win_Back`; canopy nodes `Canopy`, `Canopy_Column_1`, `Canopy_Column_2`. No game code reads bank nodes yet; keep these names.",
                 "every part node is `Vault_<Part>` (25 preserved empties); door nodes `Vault_Door`, `Vault_Back_Door`; window nodes `Vault_Win_Front_L`, `Vault_Win_Front_R`, `Vault_Win_Side`, `Vault_Win_Back`; canopy nodes `Vault_Canopy`, `Vault_Canopy_Column_1`, `Vault_Canopy_Column_2`. No game code reads bank nodes yet; keep these names.")
    replace_once(SPEC,
                 "| Roof | sage-grey metal hipped roof | 11 × 0.9 × 8.2 | -2, 5.05, 0 | #8B939C + #56606A seams + #A6512A rust bloom | 520 | hull |",
                 "| Roof | sage-grey metal hipped roof | 11 × 0.9 × 8.2 | -2, 5.05, 0 | #8B939C + #56606A seams + clip marks | 520 | hull |")
    replace_once(SPEC,
                 "| Chimney_L | stone chimney | 0.8 × 5.6 × 0.8 | -6.6, 2.8, 2 | #B4B2A6 + #8C7A64 + #43332A cap | 140 | hull |",
                 "| Chimney_L | stone chimney with raised 0.96 m cap collar | 0.96 × 5.6 × 0.96 | -6.6, 2.8, 2 | #B4B2A6 + #8C7A64 + #43332A cap | 148 | hull |")
    replace_once(SPEC,
                 "| Chimney_R | stone chimney | 0.8 × 5.6 × 0.8 | 2.6, 2.8, 2 | #B4B2A6 + #8C7A64 + #43332A cap | 140 | hull |",
                 "| Chimney_R | stone chimney with raised 0.96 m cap collar | 0.96 × 5.6 × 0.96 | 2.6, 2.8, 2 | #B4B2A6 + #8C7A64 + #43332A cap | 148 | hull |")
    replace_once(SPEC,
                 "Ink growth cap 0.045 m, ink top clamped at 5.630 m; UVs aspect-fit per face.",
                 "Ink growth cap 0.045 m, ink top clamped at 5.630 m; UVs aspect-fit per face except Roof (uniform world UVs, 2x ping-pong across the 11 m width, same px/m in u and v, seams at 16ths aligned with every 2nd rib).")
    replace_once(SPEC,
                 "- Roof is mid sage-grey metal (#8B939C / #56606A with rust, not near-black);",
                 "- Roof is mid sage-grey metal (#8B939C / #56606A, 3 clean value bands + clip marks, no rust blotches, not near-black);")
    replace_once(SPEC,
                 "- [ ] Budget: paint tris 3960 / cap 6000; ink tris 3960; total 7920 / cap 20000;",
                 "- [ ] Budget: paint tris 3976 / cap 6000; ink tris 3976; total 7952 / cap 20000;")
    raw = read(SPEC)
    if SPEC_MARK not in raw:
        write(SPEC, crlf(lf(raw).replace("<!-- fixpass1-bank-the-vault-spec -->",
                                          SPEC_MARK + "\n<!-- fixpass1-bank-the-vault-spec -->"), raw))
    # --------------------------------------------------------------- README --
    replace_once(README,
                 "- **Fix pass 1 (audit pass 1):** UV aspect-fit per face in `assign_uv` (removes the 102.8x slab stretch); ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 5.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 35.69); manifest bytes and README/spec rows updated.\n",
                 "- **Fix pass 1 (audit pass 1):** UV aspect-fit per face in `assign_uv` (removes the 102.8x slab stretch); ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 5.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 35.69); manifest bytes and README/spec rows updated.\n"
                 "- **Fix pass 4 (roof fail):** roof tile repainted clean (3 bands, 16 crisp seams, fixed clip marks; no hatch/wear/rust) and roof UVs are uniform world UVs (2x ping-pong across the 11 m width, same px/m in u and v, seams aligned to every 2nd rib); chimney tiles repainted clean (3 bands, 9 crisp courses, strap + rivet rows, cap band; no hatch/wear/moss/cracks) with a real raised 0.96 m cap collar on each chimney (`Chimney_L`/`Chimney_R` 148 tris each); bush tones lifted and atlas luma floor 44 on the PIL `convert(\"L\")` formula; spec node names now `Vault_<Part>` and ridge 5.5 m.\n")
    replace_once(README,
                 "paint 3,960 tris (spec budget 3,960, every row exact; cap 6,000), ink 3,960 tris, total 7,920 (cap 20,000)",
                 "paint 3,976 tris (spec budget 3,976, every row exact; cap 6,000), ink 3,976 tris, total 7,952 (cap 20,000)")
    replace_once(README,
                 "`source_tris=3960`", "`source_tris=3976`")
    replace_once(README,
                 "`ink.hull_parts` 25 rows summing 3,960",
                 "`ink.hull_parts` 25 rows summing 3,976")
    replace_once(README,
                 "Chimney_L x -7.0..-6.2 and Chimney_R x 2.2..3.0, y 0..5.6, z 1.6..2.4 (run from ground y 0 to y 5.6 = model top, through the roof);",
                 "Chimney_L x -7.08..-6.12 and Chimney_R x 2.12..3.08, y 0..5.6, z 1.52..2.48 (0.8 m shaft with a raised 0.96 m cap collar from y 5.32 to 5.6; run from ground y 0 to y 5.6 = model top, through the roof);")
    replace_once(README,
                 "Chimney_L/R rect flat k=18 = 140 each;",
                 "Chimney_L/R rect flat k=19 = 148 each (0.8 m shaft at scale 0.8333, raised 0.96 m cap collar at scale 1.0, 2 rings);")
    replace_once(README,
                 "roof `#8B939C` + `#56606A` seams + `#A6512A` rust bloom (sage-grey metal, mid value, not near-black); chimneys `#B4B2A6` + `#8C7A64` + `#43332A` cap;",
                 "roof `#8B939C` + `#56606A` clean 3 bands, 16 seams + clip marks, no rust (sage-grey metal, mid value, not near-black); chimneys `#B4B2A6` + `#8C7A64` clean 3 bands, 9 courses, strap + rivet rows + `#43332A` cap band; bushes lifted tones `#5A7830` + `#384820` + `#7C9648`;")
    raw = read(README)
    if "<!-- fixpass4-bank-the-vault-readme -->" not in lf(raw):
        write(README, crlf(lf(raw).replace("<!-- fixpass1-bank-the-vault-readme -->",
                                           "<!-- fixpass4-bank-the-vault-readme -->\n<!-- fixpass1-bank-the-vault-readme -->"), raw))
    # ---------------------------------------------------- fixpass README.txt --
    raw = read(FIXREADME)
    line = ("\nfix pass 4 (roof fail): clean roof tile + uniform 2x ping-pong roof UVs aligned to ribs; "
            "clean chimney tiles + raised 0.96 m cap collar (148 tris each); bush tones lifted, luma floor 44; "
            "spec Vault_<Part> nodes and ridge 5.5 m; README + manifest bytes.\n")
    if "fix pass 4" not in raw:
        write(FIXREADME, raw + (line if "\r\n" not in raw else line.replace("\n", "\r\n")))
    print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")


if __name__ == "__main__":
    main()

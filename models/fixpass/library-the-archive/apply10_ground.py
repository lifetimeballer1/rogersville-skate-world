"""LB9 ground fix pass 2 for library-the-archive (new file, round 3).

Judge ground 4/10 FAIL fix list:
1. Ground_Slab paint_ground: delete the inset fill painted after the 6x8 panel
   tone variation; add 4 interior weed clumps at joint crossings.
2. Spec table: Step_Lower 3.6 x 0.18 x 1 at (0, 0.21, -5.5); Ramp_Post_1/2
   depth 0.18; step-stack trap line matches the built stack.
3. Atlas luma floor 45 on the PIL convert("L") formula (PIL L min >= 44).
Roof, doors and walls tiles are not repainted; no geometry change; Landing,
Step_Upper and Ramp_Slab are not changed. Zero tri change: paint 5096,
ink 5096, total 10192. Same-path guard. Idempotent.
"""
import math
import os
import sys

ATLAS = os.path.join("models", "library-the-archive", "build", "paint_atlas.py")
SPEC = os.path.join("models", "specs", "library-the-archive.md")
README = os.path.join("models", "README.md")
FIXREADME = os.path.join("models", "fixpass", "library-the-archive", "README.txt")
MARK = "# LB9"

OLD_INSET = """    # inset fill BEFORE the joint grid so interior joints stay visible
    t.rect(0.075, 0.15, 0.925, 0.917, mix(dark, deep, 0.30))
    t.rect(0.075, 0.15, 0.925, 0.18, deep)
    t.rect(0.381, 0.0, 0.619, 0.15, mix(dark, col, 0.30))
    t.rect(0.381, 0.0, 0.619, 0.03, deep)
    t.rect(0.925, 0.192, 0.9875, 0.575, mix(dark, col, 0.26))
    t.rect(0.925, 0.192, 0.9875, 0.21, deep)
"""

NEW_INSET = """    # LB9: inset fill removed; the 6x8 panel tone variation stays visible
"""

OLD_WEEDS_ANCHOR = """        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.36), 0.9)
    for (a0, b0, a1, b1) in ((0.04, 0.04, 0.10, 0.08), (0.90, 0.04, 0.96, 0.08),
"""

NEW_WEEDS_ANCHOR = """        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.36), 0.9)
    # LB9: 4 interior weed clumps at joint crossings (u = k/8, v = k/6)
    for (iu, iv) in ((2, 2), (5, 1), (3, 4), (6, 5)):
        cu = iu / 8.0
        cv = iv / 6.0
        w = rng.uniform(0.024, 0.038)
        h = rng.uniform(0.020, 0.032)
        wl = mix(WEEDS, (172, 178, 122), rng.uniform(0.30, 0.54))
        t.rect(cu - w * 0.5, cv - h * 0.5, cu + w * 0.5, cv + h * 0.5, wl)
        t.rect(cu - w * 0.24, cv - h * 0.10, cu + w * 0.24, cv + h * 0.60, mix(WEEDS, CANOPY_D, 0.24))
    for (a0, b0, a1, b1) in ((0.04, 0.04, 0.10, 0.08), (0.90, 0.04, 0.96, 0.08),
"""

OLD_FLOOR = """    # paint luma floor 40 (no pixel below 40 in the atlas)
    px = IMG.load()
    for yy in range(IMG.height):
        for xx in range(IMG.width):
            r0, g0, b0 = px[xx, yy]
            lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            if lum < 40.0:
                add = int(math.ceil(40.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
"""

NEW_FLOOR = """    # LB9: paint luma floor 45 on the PIL convert("L") (ITU-R 601) formula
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
"""


def lf(s):
    return s.replace("\r\n", "\n")


def crlf(s, sample):
    return s.replace("\n", "\r\n") if "\r\n" in sample else s


def main():
    here = os.path.realpath(os.getcwd())
    seen = set()
    for p in (ATLAS, SPEC, README, FIXREADME):
        rp = os.path.realpath(p)
        if rp in seen or not rp.startswith(here + os.sep) or not os.path.isfile(rp):
            raise SystemExit("ERROR guard: " + p)
        seen.add(rp)
    changed = []
    # ------------------------------------------------------------- paint_atlas
    raw = open(ATLAS, "r", encoding="utf-8", newline="").read()
    t = lf(raw)
    if MARK not in t:
        for old, new, name in ((OLD_INSET, NEW_INSET, "inset"), (OLD_WEEDS_ANCHOR, NEW_WEEDS_ANCHOR, "weeds"),
                               (OLD_FLOOR, NEW_FLOOR, "floor")):
            if old not in t:
                raise SystemExit("ERROR anchor %s not found in %s" % (name, ATLAS))
            t = t.replace(old, new, 1)
        t = t.replace('# LB8-GROUND: 3 clean bands, panel tone variation, inset fill first, then\n'
                      '    # the joint grid on top; varied corner and joint weed clumps; fasteners.',
                      '# LB8/LB9-GROUND: 3 clean bands, 6x8 panel tone variation, no inset fill,\n'
                      '    # joint grid on top; corner, border and 4 interior joint weed clumps; fasteners.',
                      1)
        t = MARK + "\n" + t
        open(ATLAS, "w", encoding="utf-8", newline="").write(crlf(t, raw))
        changed.append(ATLAS)
    # -------------------------------------------------------------------- spec
    raw = open(SPEC, "r", encoding="utf-8", newline="").read()
    t = lf(raw)
    if "<!-- LB9-spec -->" not in t:
        reps = [
            ("| Step_Lower | stone step | 3.6 × 0.16 × 1 | 0, 0.2, -5.5 |",
             "| Step_Lower | stone step | 3.6 × 0.18 × 1 | 0, 0.21, -5.5 |"),
            ("| Ramp_Post_1 | ramp rail post | 0.14 × 1.3 × 0.14 | 7.93, 0.77, -1.5 |",
             "| Ramp_Post_1 | ramp rail post | 0.14 × 1.3 × 0.18 | 7.93, 0.77, -1.5 |"),
            ("| Ramp_Post_2 | ramp rail post | 0.14 × 1.3 × 0.14 | 7.93, 0.77, 2.7 |",
             "| Ramp_Post_2 | ramp rail post | 0.14 × 1.3 × 0.18 | 7.93, 0.77, 2.7 |"),
            ("- Steps stack: lower step (y 0.12..0.28), upper step (y 0.28..0.44), landing (y 0.44..0.62); landing meets the foundation and the doors start at landing top y 0.62.",
             "- Steps stack: lower step (y 0.12..0.30, 0.18 m thick at y 0.21), upper step (y 0.30..0.48), landing (y 0.12..0.62, top y 0.62); the landing meets the foundation and the doors start at landing top y 0.62."),
            ("Raised geometry: steps and landing raised (Step_Lower y 0.12..0.30, Step_Upper y 0.30..0.48, Landing y 0.48..0.68), Ramp_Rail 0.02 m thicker and posts 0.04 m deeper.",
             "Raised geometry: steps and landing raised (Step_Lower y 0.12..0.30, Step_Upper y 0.30..0.48, Landing then y 0.48..0.68 before LB8; current stack in LB8), Ramp_Rail 0.02 m thicker and posts 0.04 m deeper."),
        ]
        for old, new in reps:
            if old not in t:
                raise SystemExit("ERROR spec anchor not found: " + old[:60])
            t = t.replace(old, new, 1)
        note = ("\n## ground fix round 3 (LB9)\n\n"
                "- Ground_Slab tile: inset fill removed so the 6x8 panel tone variation stays visible over the whole tile; "
                "4 interior weed clumps added at joint crossings (u = 2/8, 5/8, 3/8, 6/8; v = 2/6, 1/6, 4/6, 5/6); "
                "atlas luma floor raised to 45 on the PIL convert(\"L\") formula so PIL L min >= 44. "
                "Spec table fixed: Step_Lower 3.6 x 0.18 x 1 at (0, 0.21, -5.5); Ramp_Post_1/2 depth 0.18; "
                "step-stack trap line matches the built stack. Roof, doors and walls tiles not repainted; no geometry change. "
                "Counts unchanged: paint 5096, ink 5096, total 10192 (under 6000 paint cap).\n\n"
                "<!-- LB9-spec -->\n")
        if "<!-- LB8-spec -->" in t:
            t = t.replace("<!-- LB8-spec -->\n", "<!-- LB8-spec -->\n" + note, 1)
        else:
            t = t + note
        open(SPEC, "w", encoding="utf-8", newline="").write(crlf(t, raw))
        changed.append(SPEC)
    # ------------------------------------------------------------------ README
    raw = open(README, "r", encoding="utf-8", newline="").read()
    t = lf(raw)
    if "<!-- LB9-readme -->" not in t:
        note = ("\n- **Fix pass 10 (ground, LB9):** ground fix pass 3 (LB9): Ground_Slab inset fill removed so the 6x8 panel tone variation fills the tile; "
                "4 interior weed clumps at joint crossings; atlas luma floor 45 on the PIL convert(\"L\") formula (PIL L min >= 44). "
                "Spec fixed: Step_Lower 3.6 x 0.18 x 1 at (0, 0.21, -5.5); Ramp_Post_1/2 depth 0.18; step-stack trap line. "
                "Roof, doors and walls tiles not repainted; no geometry change. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.\n\n"
                "<!-- LB9-readme -->\n")
        if "<!-- LB8-readme -->" in t:
            t = t.replace("<!-- LB8-readme -->\n", "<!-- LB8-readme -->\n" + note, 1)
        else:
            t = t + note
        open(README, "w", encoding="utf-8", newline="").write(crlf(t, raw))
        changed.append(README)
    # ---------------------------------------------------------- fixpass README
    raw = open(FIXREADME, "r", encoding="utf-8", newline="").read()
    if "LB9" not in raw:
        line = ("LB9 ground fix pass 3: Ground_Slab inset fill removed, 4 interior joint weed clumps, "
                "atlas luma floor 45 on PIL L formula; spec Step_Lower 3.6 x 0.18 x 1 at (0, 0.21, -5.5), "
                "Ramp_Post_1/2 depth 0.18, step-stack trap line.\n")
        if raw and not raw.endswith("\n"):
            raw += "\n"
        open(FIXREADME, "w", encoding="utf-8", newline="").write(raw + (line.replace("\n", "\r\n") if "\r\n" in raw else line))
        changed.append(FIXREADME)
    print("done; changed files:", ", ".join(changed) if changed else "(none)")


if __name__ == "__main__":
    main()

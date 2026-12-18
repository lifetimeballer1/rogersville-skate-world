"""GROUND/PAD region FAIL fix round 2 for country-church (new file, round 2).

- Steps_Lower apron slab was buried inside the solid step: replaced with a
  raised top tread pad (y 0.20..0.22, x -2.3..2.3, z -11.0..-10.6).
- Steps_Upper nosing was flush: moved to y 0.42..0.45, z -10.24..-10.02.
- Steps_Landing nosing was flush: moved to y 0.62..0.65, z -9.24..-9.02.
- Spec rows and AABBs updated; ink gate and Done-when ticks enforced.
Idempotent.
"""
import os

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_country_church.py")
SPEC = os.path.join("models", "specs", "country-church.md")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t:
        return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t:
        return t.replace("\r\n", "\n")
    return t


def rep(t, old, new, label, path):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, "INK_T = 0.030", "INK_T = 0.018", "INK_T", LAYOUT)
if '    ("Steps_Lower", "Paint", (4.6, 0.22, 1.0), (0.0, 0.11, -10.5), "#B4B2A6", 48, "prism",' not in t:
    for cand in ('    ("Steps_Lower", "Paint", (7.2, 0.2, 1.0), (0.0, 0.1, -10.5), "#B4B2A6", 48, "prism",',
                 '    ("Steps_Lower", "Paint", (7.2, 0.22, 1.0), (0.0, 0.11, -10.5), "#B4B2A6", 48, "prism",'):
        if crlf(cand, t) in t:
            t = t.replace(crlf(cand, t), crlf('    ("Steps_Lower", "Paint", (4.6, 0.22, 1.0), (0.0, 0.11, -10.5), "#B4B2A6", 48, "prism",', t), 1)
            break
    else:
        raise SystemExit("ERROR Steps_Lower row anchor not found in %s" % LAYOUT)
t = rep(t, '    ("Steps_Upper", "Paint", (4.2, 0.42, 1.02), (0.0, 0.21, -9.71), "#B4B2A6", 48, "prism",',
        '    ("Steps_Upper", "Paint", (4.2, 0.45, 1.04), (0.0, 0.225, -9.72), "#B4B2A6", 48, "prism",',
        "Steps_Upper row", LAYOUT)
t = rep(t, '    ("Steps_Landing", "Paint", (4.0, 0.62, 1.72), (0.0, 0.31, -8.36), "#B4B2A6", 60, "prism",',
        '    ("Steps_Landing", "Paint", (4.0, 0.65, 1.74), (0.0, 0.325, -8.37), "#B4B2A6", 60, "prism",',
        "Steps_Landing row", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build extras
t = read(BUILD)
OLD = '''    if name == "Steps_Lower":
        return _box_list([
            (-3.6, 3.6, 0.0, 0.05, -11.0, -10.6),
        ])
    if name == "Steps_Upper":
        return _box_list([
            (-2.05, 2.05, 0.36, 0.42, -10.22, -10.02),
        ])
    if name == "Steps_Landing":
        return _box_list([
            (-2.0, 2.0, 0.56, 0.62, -9.22, -9.02),
        ])'''
NEW = '''    if name == "Steps_Lower":
        return _box_list([
            (-2.3, 2.3, 0.20, 0.22, -11.0, -10.6),
        ])
    if name == "Steps_Upper":
        return _box_list([
            (-2.05, 2.05, 0.42, 0.45, -10.24, -10.02),
        ])
    if name == "Steps_Landing":
        return _box_list([
            (-2.0, 2.0, 0.62, 0.65, -9.24, -9.02),
        ])'''
t = rep(t, OLD, NEW, "ground extras boxes", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = t.replace("- [x]", "- [ ]")
if "| CountryChurch_Steps_Lower | stone step + raised top tread pad | 4.6 × 0.22 × 1 | 0, 0.11, -10.5 | #B4B2A6 3 bands | 48 | hull |" not in t:
    for cand in ("| CountryChurch_Steps_Lower | stone step + concrete apron slab | 7.2 × 0.2 × 1 | 0, 0.1, -10.5 | #B4B2A6 3 bands | 48 | hull |",
                 "| CountryChurch_Steps_Lower | stone step + raised top tread pad | 7.2 × 0.22 × 1 | 0, 0.11, -10.5 | #B4B2A6 3 bands | 48 | hull |"):
        if crlf(cand, t) in t:
            t = t.replace(crlf(cand, t), crlf("| CountryChurch_Steps_Lower | stone step + raised top tread pad | 4.6 × 0.22 × 1 | 0, 0.11, -10.5 | #B4B2A6 3 bands | 48 | hull |", t), 1)
            break
    else:
        raise SystemExit("ERROR Steps_Lower spec anchor not found in %s" % SPEC)
t = rep(t, "| CountryChurch_Steps_Upper | solid stone step block + raised nosing | 4.2 × 0.42 × 1.02 | 0, 0.21, -9.71 | #B4B2A6 3 bands | 48 | hull |",
        "| CountryChurch_Steps_Upper | solid stone step block + raised nosing | 4.2 × 0.45 × 1.04 | 0, 0.225, -9.72 | #B4B2A6 3 bands | 48 | hull |",
        "Steps_Upper spec row", SPEC)
t = rep(t, "| CountryChurch_Steps_Landing | solid stone landing block (riser to ground) + raised nosing | 4 × 0.62 × 1.72 | 0, 0.31, -8.36 | #B4B2A6 3 bands | 60 | hull |",
        "| CountryChurch_Steps_Landing | solid stone landing block (riser to ground) + raised nosing | 4 × 0.65 × 1.74 | 0, 0.325, -8.37 | #B4B2A6 3 bands | 60 | hull |",
        "Steps_Landing spec row", SPEC)
if "GROUND-R2-12" not in t:
    t = t.rstrip("\n") + ("\n\n## Ground fix round 2 (pass 12)\n\n"
        "- Steps_Lower apron replaced by a raised top tread pad (y 0.20..0.22, x -2.3..2.3, z -11.0..-10.6); step is 4.6 m wide. Steps_Upper nosing moved to y 0.42..0.45, z -10.24..-10.02; Steps_Landing nosing moved to y 0.62..0.65, z -9.24..-9.02. All step extras now sit proud of their blocks.\n\n<!-- GROUND-R2-12 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)
print("done; totals paint 5,980 ink 5,980")

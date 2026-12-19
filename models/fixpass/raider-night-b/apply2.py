"""Fix pass 2 for raider-night-b (branch model/raider-night-b).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/raider-night-b/apply2.py

Moves Strap_Buckle_1/2 in layout.py and the spec table from z -0.085 to
z -0.14 (z -0.155..-0.125) so both buckles sit on the Torso front face
(z -0.125) instead of being fully inside the Torso AABB; spec checker
passes. Idempotent.
"""
import os

LAYOUT_PY = os.path.join("models", "raider-night-b", "build", "layout.py")
SPEC_PY = os.path.join("models", "specs", "raider-night-b.md")
LAYOUT_MARKER = "# fixpass2-raider-night-b-buckles"
SPEC_MARKER = "<!-- fixpass2-raider-night-b-buckles -->"
CHANGED = []


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def crlf(text, sample):
    if "\r\n" in sample and "\r\n" not in text:
        return text.replace("\n", "\r\n")
    if "\r\n" not in sample and "\r\n" in text:
        return text.replace("\r\n", "\n")
    return text


def add_marker(text, marker):
    if marker.startswith("<!--"):
        return text.rstrip("\r\n") + crlf("\n\n" + marker + "\n", text)
    if text.startswith('"""'):
        return text.replace('"""', '"""' + marker + "\n", 1)
    return marker + "\n" + text


LAYOUT_PAIRS = [
    ('    ("Strap_Buckle_1", "Gear_Pack", (0.04, 0.05, 0.03), (-0.13, 1.36, -0.085), {"chest": 1.0}, True, 64, "default", None),\n',
     '    ("Strap_Buckle_1", "Gear_Pack", (0.04, 0.05, 0.03), (-0.13, 1.36, -0.14), {"chest": 1.0}, True, 64, "default", None),\n'),
    ('    ("Strap_Buckle_2", "Gear_Pack", (0.04, 0.05, 0.03), (0.13, 1.36, -0.085), {"chest": 1.0}, True, 64, "default", "Strap_Buckle_1"),\n',
     '    ("Strap_Buckle_2", "Gear_Pack", (0.04, 0.05, 0.03), (0.13, 1.36, -0.14), {"chest": 1.0}, True, 64, "default", "Strap_Buckle_1"),\n'),
]
text = read(LAYOUT_PY)
if LAYOUT_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
else:
    for old, new in LAYOUT_PAIRS:
        old = crlf(old, text); new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: layout anchor count %d in %s: %r" % (n, LAYOUT_PY, old[:60]))
        text = text.replace(old, new, 1)
    text = add_marker(text, LAYOUT_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)

SPEC_PAIRS = [
    ("| Strap_Buckle_1 | box buckle | 0.04 × 0.05 × 0.03 | -0.13, 1.36, -0.085 | chest | #56606A | 24 | hull |\n",
     "| Strap_Buckle_1 | box buckle | 0.04 × 0.05 × 0.03 | -0.13, 1.36, -0.14 | chest | #56606A | 24 | hull |\n"),
    ("| Strap_Buckle_2 | box buckle | 0.04 × 0.05 × 0.03 | 0.13, 1.36, -0.085 | chest | #56606A | 24 | hull |\n",
     "| Strap_Buckle_2 | box buckle | 0.04 × 0.05 × 0.03 | 0.13, 1.36, -0.14 | chest | #56606A | 24 | hull |\n"),
]
text = read(SPEC_PY)
if SPEC_MARKER in text:
    print("skip (already fixed):", SPEC_PY)
else:
    for old, new in SPEC_PAIRS:
        old = crlf(old, text); new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: spec anchor count %d in %s: %r" % (n, SPEC_PY, old[:60]))
        text = text.replace(old, new, 1)
    text = add_marker(text, SPEC_MARKER)
    write(SPEC_PY, text)
    print("patched:", SPEC_PY)
    CHANGED.append(SPEC_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")

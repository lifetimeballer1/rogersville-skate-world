"""Fix pass 2 for prop-sandbag-stack (branch model/prop-sandbag-stack).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/prop-sandbag-stack/apply2.py

Moves the four top-course bags (Bag_3_1..4) in layout.py and their spec
rows from x +-0.28 to x +-0.29 so adjacent bags meet edge to edge at x 0
instead of overlapping 20 mm (removes the exposed coplanar top seam overlap
7,815.3 mm2). Bounds x +-0.60 are unchanged (tie knots). Idempotent.
"""
import os

LAYOUT_PY = os.path.join("models", "prop-sandbag-stack", "build", "layout.py")
SPEC_PY = os.path.join("models", "specs", "prop-sandbag-stack.md")
LAYOUT_MARKER = "# fixpass2-prop-sandbag-stack-top-seam"
SPEC_MARKER = "<!-- fixpass2-prop-sandbag-stack-top-seam -->"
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
    ('    ("Bag_3_1", (-0.28, 0.40, -0.135), "#B59E78", "C", 0.58),\n',
     '    ("Bag_3_1", (-0.29, 0.40, -0.135), "#B59E78", "C", 0.58),\n'),
    ('    ("Bag_3_2", (0.28, 0.40, -0.135), "#A58E68", "A", 0.58),\n',
     '    ("Bag_3_2", (0.29, 0.40, -0.135), "#A58E68", "A", 0.58),\n'),
    ('    ("Bag_3_3", (-0.28, 0.40, 0.14), "#A58E68", "D", 0.58),\n',
     '    ("Bag_3_3", (-0.29, 0.40, 0.14), "#A58E68", "D", 0.58),\n'),
    ('    ("Bag_3_4", (0.28, 0.40, 0.14), "#B59E78", "B", 0.58),\n',
     '    ("Bag_3_4", (0.29, 0.40, 0.14), "#B59E78", "B", 0.58),\n'),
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
    ("| Bag_3_1 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.28, 0.4, -0.135 | #B59E78 | 112 | hull |\n",
     "| Bag_3_1 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.29, 0.4, -0.135 | #B59E78 | 112 | hull |\n"),
    ("| Bag_3_2 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.28, 0.4, -0.135 | #A58E68 | 112 | hull |\n",
     "| Bag_3_2 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.29, 0.4, -0.135 | #A58E68 | 112 | hull |\n"),
    ("| Bag_3_3 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.28, 0.4, 0.14 | #A58E68 | 112 | hull |\n",
     "| Bag_3_3 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.29, 0.4, 0.14 | #A58E68 | 112 | hull |\n"),
    ("| Bag_3_4 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.28, 0.4, 0.14 | #B59E78 | 112 | hull |\n",
     "| Bag_3_4 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.29, 0.4, 0.14 | #B59E78 | 112 | hull |\n"),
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

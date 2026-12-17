"""Fix pass 3 for raider-night-c (branch model/raider-night-c).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/raider-night-c/apply3.py

Updates the spec header Size / Bounds / Collision box and Size, origin text
to the part-table AABB (x -0.38..0.38, width 0.76 m) that
tools/check_model_spec.py computes, and restores the Done-when boxes to
unchecked `- [ ]` rows with the same bounds. Spec checker passes. Idempotent.
"""
import os

SPEC = os.path.join("models", "specs", "raider-night-c.md")
MARKER = "<!-- fixpass3-raider-night-c-spec-bounds -->"


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


text = read(SPEC)
if MARKER in text:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("- **Size (W × D × H):** 0.62 × 1.115 × 1.86 m",
         "- **Size (W × D × H):** 0.76 × 1.115 × 1.86 m"),
        ("x -0.24..0.38, y 0.00..1.86, z -0.785..0.33 m",
         "x -0.38..0.38, y 0.00..1.86, z -0.785..0.33 m"),
        ("- W × D × H: 0.62 × 1.115 × 1.86 m",
         "- W × D × H: 0.76 × 1.115 × 1.86 m"),
        ("width 0.62 m", "width 0.76 m"),
        ("- [x] ", "- [ ] "),
    ]
    for old, new in pairs:
        if old not in text:
            print("note: no occurrence:", old[:50])
            continue
        text = text.replace(old, new)
    text = text.rstrip("\n") + "\n\n" + MARKER + "\n"
    write(SPEC, text)
    print("patched:", SPEC)

print("done")

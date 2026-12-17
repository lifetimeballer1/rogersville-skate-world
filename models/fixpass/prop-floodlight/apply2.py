"""Fix pass 2 for prop-floodlight (branch model/prop-floodlight).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/prop-floodlight/apply2.py

Moves Yoke_Neck in layout.py and its spec row from z 0.0 to z -0.04 so it
sits in front of Mast_Upper (z +-0.03) and is no longer fully inside the
Mast_Upper AABB; spec checker now passes. Idempotent.
"""
import os

LAYOUT_PY = os.path.join("models", "prop-floodlight", "build", "layout.py")
SPEC_PY = os.path.join("models", "specs", "prop-floodlight.md")
LAYOUT_MARKER = "# fixpass2-prop-floodlight-yoke-neck"
SPEC_MARKER = "<!-- fixpass2-prop-floodlight-yoke-neck -->"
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


OLD_L = '    ("Yoke_Neck", "Paint", (0.044, 0.10, 0.044), (0.0, 3.82, 0.0), "#3A4448", 32, "prism",\n'
NEW_L = '    ("Yoke_Neck", "Paint", (0.044, 0.10, 0.044), (0.0, 3.82, -0.04), "#3A4448", 32, "prism",\n'
text = read(LAYOUT_PY)
if LAYOUT_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
elif OLD_L.replace("\n", "\r\n") in text or OLD_L in text:
    text = text.replace(crlf(OLD_L, text), crlf(NEW_L, text), 1)
    text = add_marker(text, LAYOUT_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)
else:
    raise SystemExit("ERROR: Yoke_Neck layout anchor not found in %s" % LAYOUT_PY)

OLD_S = "| Yoke_Neck | yoke neck | 0.044 × 0.1 × 0.044 | 0, 3.82, 0 | #3A4448 | 32 | hull |\n"
NEW_S = "| Yoke_Neck | yoke neck | 0.044 × 0.1 × 0.044 | 0, 3.82, -0.04 | #3A4448 | 32 | hull |\n"
text = read(SPEC_PY)
if SPEC_MARKER in text:
    print("skip (already fixed):", SPEC_PY)
elif OLD_S.replace("\n", "\r\n") in text or OLD_S in text:
    text = text.replace(crlf(OLD_S, text), crlf(NEW_S, text), 1)
    text = add_marker(text, SPEC_MARKER)
    write(SPEC_PY, text)
    print("patched:", SPEC_PY)
    CHANGED.append(SPEC_PY)
else:
    raise SystemExit("ERROR: Yoke_Neck spec anchor not found in %s" % SPEC_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")

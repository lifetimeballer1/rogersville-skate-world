"""Fix pass 3 for country-church (branch model/country-church).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/country-church/apply3.py

Moves Window_Rear_2 from x 2.4 to x 1.0 (x 0.3..1.7) so it clears
Kudzu_Rear (x 2.5..7.5); removes the 0.227 m3 overlap. If the branch
already has the window at x 1.0 (fix pass 2 build), it prints skip.
Idempotent.
"""
import os

LAYOUT_PY = os.path.join("models", "country-church", "build", "layout.py")
MARKER = "# fixpass3-country-church-window-rear-2"
OLD = '    ("Window_Rear_2", "Paint", WIN_R, (2.4, 3.3, 8.59), "#3B4A5A", 200, "prism",\n'
NEW = '    ("Window_Rear_2", "Paint", WIN_R, (1.0, 3.3, 8.59), "#3B4A5A", 200, "prism",\n'
FIXED = '    ("Window_Rear_2", "Paint", WIN_R, (1.0, 3.3, 8.59), "#3B4A5A", 200, "prism",\n'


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


text = read(LAYOUT_PY)
if crlf(FIXED, text) in text:
    print("skip (already fixed):", LAYOUT_PY)
elif crlf(OLD, text) in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    text = MARKER + "\n" + text
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
else:
    raise SystemExit("ERROR: Window_Rear_2 anchor not found in %s" % LAYOUT_PY)
print("done")

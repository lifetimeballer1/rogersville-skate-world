"""Fix pass 2 for country-church (branch model/country-church).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/country-church/apply2.py

Moves Window_Rear_2 in layout.py from x 2.4 to x 1.0 (x 0.3..1.7) so it is
clear of Kudzu_Rear (x 2.5..7.5; was 0.227 m3 overlap on the rear wall).
It stays on the rear wall plane z 8.50..8.68 and clear of Window_Rear_1
(x -3.1..-1.7). Idempotent.
"""
import os

LAYOUT_PY = os.path.join("models", "country-church", "build", "layout.py")
MARKER = "# fixpass2-country-church-move-rear-window"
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


OLD = '    ("Window_Rear_2", "Paint", WIN_R, (2.4, 3.3, 8.59), "#3B4A5A", 200, "prism",\n'
NEW = '    ("Window_Rear_2", "Paint", WIN_R, (1.0, 3.3, 8.59), "#3B4A5A", 200, "prism",\n'

text = read(LAYOUT_PY)
if MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
elif OLD.replace("\n", "\r\n") in text or OLD in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    if text.startswith('"""'):
        text = text.replace('"""', '"""' + MARKER + "\n", 1)
    else:
        text = MARKER + "\n" + text
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)
else:
    raise SystemExit("ERROR: Window_Rear_2 anchor not found in %s" % LAYOUT_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")

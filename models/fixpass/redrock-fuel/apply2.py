"""Fix pass 2 for redrock-fuel (branch model/redrock-fuel).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/redrock-fuel/apply2.py

Lowers the ink shell displacement cap from 2.5 * INK_T (0.075 m) to
1.5 * INK_T (0.045 m) so the ink max growth is <= 45 mm (was 53.0 mm).
Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "redrock-fuel", "build", "build_redrock_fuel.py")
MARKER = "# fixpass2-redrock-fuel-ink-cap"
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


OLD = "        cap = 2.5 * L.INK_T\n"
NEW = "        cap = 1.5 * L.INK_T\n"

text = read(BUILD_PY)
if MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif OLD.replace("\n", "\r\n") in text or OLD in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    if text.startswith('"""'):
        text = text.replace('"""', '"""' + MARKER + "\n", 1)
    else:
        text = MARKER + "\n" + text
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
    CHANGED.append(BUILD_PY)
else:
    raise SystemExit("ERROR: ink cap anchor not found in %s" % BUILD_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")

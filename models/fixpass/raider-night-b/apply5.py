"""Fix pass 5 (finish pass) for raider-night-b (branch model/raider-night-b, PR #93).

Run from the repo worktree root with plain Python 3 + Pillow + NumPy:
    python models/fixpass/raider-night-b/apply5.py

Idempotent verification/rebuild helper for this finish pass: checks the clean
paint marker, regenerates the atlas, re-runs precheck_layout.py (parts, atlas
luma, GLB specularFactor 0.2, clip_check + glTF-slerp ground contact), runs the
spec contract checker, and refreshes README/manifest/COORDINATION bytes via
build/apply_docs.py. Does not rebuild the GLB (that is the live Blender build)
and does not touch other models.
"""
import os
import subprocess
import sys

MARKER = "raider-night-b-clean-paint-luma-48"
ATLAS_PY = os.path.join("models", "raider-night-b", "build", "paint_atlas.py")
PRECHECK = os.path.join("models", "raider-night-b", "build", "precheck_layout.py")
APPLY_DOCS = os.path.join("models", "raider-night-b", "build", "apply_docs.py")
SPEC = os.path.join("models", "specs", "raider-night-b.md")


def run(args, label):
    print("RUN", label, "::", " ".join(args))
    r = subprocess.run(args, cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR: %s failed with exit %d" % (label, r.returncode))


text = open(ATLAS_PY, encoding="utf-8").read()
if MARKER not in text:
    raise SystemExit("ERROR: clean paint marker missing in %s" % ATLAS_PY)
if "TOP_LIFT" not in text or "cloth_button" not in text:
    raise SystemExit("ERROR: finish pass 5 paint edits missing in %s" % ATLAS_PY)
print("clean paint marker OK:", MARKER)
run([sys.executable, ATLAS_PY], "paint_atlas.py")
run([sys.executable, PRECHECK], "precheck_layout.py")
run([sys.executable, os.path.join("tools", "check_model_spec.py"), SPEC], "check_model_spec.py")
if os.path.exists(APPLY_DOCS):
    run([sys.executable, APPLY_DOCS], "apply_docs.py")
log_path = os.path.join("renders", "raider-night-b", "in_game_run.log")
if os.path.exists(log_path):
    log = open(log_path, encoding="utf-8").read()
    if "C:\\\\" in log or "C:/" in log:
        raise SystemExit("ERROR: in_game_run.log has an absolute path")
    print("in_game_run.log relative-path check OK")
print("APPLY5_DONE")

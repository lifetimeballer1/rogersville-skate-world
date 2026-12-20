"""Headless Blender entry: build one or all Game Bible character GLBs.

    blender --background --python tools/build_character_cast.py --
    blender --background --python tools/build_character_cast.py -- rider-a-slate npc-sam
"""
from __future__ import annotations

import os
import sys
import traceback

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.path.join(ROOT, "models", "_lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from cast_specs import CAST_IDS, SPECS  # noqa: E402
from character_builder import build_character  # noqa: E402


def argv_ids():
    args = sys.argv
    if "--" in args:
        args = args[args.index("--") + 1:]
    else:
        args = []
    ids = [a for a in args if not a.startswith("-")]
    if ids:
        return ids
    # Playable riders A-E keep their authored meshes; this builder makes
    # raiders + Game Bible NPCs. Pass rider ids explicitly to rebuild them.
    return [i for i in CAST_IDS if not i.startswith("rider-")]


def main():
    ids = argv_ids()
    failed = []
    for cid in ids:
        spec = SPECS.get(cid)
        if not spec:
            print("UNKNOWN", cid)
            failed.append(cid)
            continue
        print("=" * 60)
        print("BUILD", cid)
        try:
            info = build_character(spec, ROOT)
            print("OK", cid, info["bytes"], "bytes")
        except Exception:
            traceback.print_exc()
            failed.append(cid)
    if failed:
        print("FAILED", ",".join(failed))
        sys.exit(1)
    print("ALL_OK", len(ids))


if __name__ == "__main__":
    main()

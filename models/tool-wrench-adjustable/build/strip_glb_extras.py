"""Strip live-session MCP scene extras from an exported GLB (pure Python).

The Blender MCP addon injects `blendermcp_server_running` into the exported
scene extras. This removes any `blendermcp*` key from scenes[*].extras and
rewrites the GLB with the same BIN chunk. Run standalone or from
build_tool_wrench_adjustable.py.
"""
import hashlib
import json
import os
import struct
import sys


def strip(path):
    d = open(path, "rb").read()
    magic, ver, length = struct.unpack("<4sII", d[:12])
    assert magic == b"glTF" and ver == 2, "not a GLB v2"
    assert length == len(d), "GLB length mismatch"
    jlen, jtype = struct.unpack("<II", d[12:20])
    assert jtype == 0x4E4F534A, "first chunk is not JSON"
    js = json.loads(d[20:20 + jlen])
    rest = d[20 + jlen:]
    removed = []
    for sc in js.get("scenes", []):
        ex = sc.get("extras")
        if isinstance(ex, dict):
            for k in list(ex.keys()):
                if k.startswith("blendermcp"):
                    removed.append(k)
                    del ex[k]
            if not ex:
                sc.pop("extras", None)
    if not removed:
        print("STRIP none", path, len(d), "bytes")
        return False
    jb = json.dumps(js, separators=(",", ":")).encode("utf-8")
    jb += b" " * ((4 - len(jb) % 4) % 4)
    out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + len(rest))
    out += struct.pack("<II", len(jb), 0x4E4F534A) + jb + rest
    open(path, "wb").write(out)
    print("STRIP removed", removed, "->", len(out), "bytes, sha256",
          hashlib.sha256(out).hexdigest())
    return True


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    default = os.path.join(here, "..", "tool-wrench-adjustable.glb")
    if not os.path.exists(default):
        default = os.path.join(here, "..", "..", "skate-refs", "models", "tool-wrench-adjustable",
                               "tool-wrench-adjustable.glb")
    p = sys.argv[1] if len(sys.argv) > 1 else default
    strip(os.path.abspath(p))

"""Strip live-session MCP scene extras from an exported GLB JSON chunk."""
import json
import struct


def strip(path):
    with open(path, "rb") as fh:
        data = bytearray(fh.read())
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or ver != 2:
        raise RuntimeError("not a GLB")
    clen, ctype = struct.unpack_from("<I4s", data, 12)
    if ctype != b"JSON":
        raise RuntimeError("first chunk not JSON")
    gj = json.loads(bytes(data[20:20 + clen]).decode("utf-8").rstrip("\x00 "))
    changed = False
    scn = gj.get("scenes", [{}])[gj.get("scene", 0)]
    ext = scn.get("extras")
    if isinstance(ext, dict):
        for k in list(ext):
            if k.startswith("blendermcp"):
                del ext[k]
                changed = True
        if not ext:
            del scn["extras"]
            changed = True
    if not changed:
        return
    raw = json.dumps(gj, separators=(",", ":")).encode("utf-8")
    pad = (-len(raw)) % 4
    raw += b" " * pad
    rest = bytes(data[20 + clen:])
    out = bytearray()
    out += struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(raw) + len(rest))
    out += struct.pack("<I4s", len(raw), b"JSON")
    out += raw
    out += rest
    with open(path, "wb") as fh:
        fh.write(out)

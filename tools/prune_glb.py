import struct, json, sys

src, dst = sys.argv[1], sys.argv[2]
d = open(src, "rb").read()
assert d[:4] == b"glTF"
cl = struct.unpack("<I", d[12:16])[0]
j = json.loads(d[20:20 + cl])
bin_off = 20 + cl
bl = struct.unpack("<I", d[bin_off:bin_off + 4])[0]
bin_data = d[bin_off + 8:bin_off + 8 + bl]
assert j.get("skins") is None and j.get("animations") is None, "unexpected skins/animations"

# reachable nodes from scene roots
reach = []
stack = list(j["scenes"][j.get("scene", 0)]["nodes"])
seen = set()
while stack:
    i = stack.pop()
    if i in seen:
        continue
    seen.add(i)
    reach.append(i)
    stack.extend(j["nodes"][i].get("children", []))
nremap = {old: new for new, old in enumerate(sorted(seen))}
old_nodes = j["nodes"]
j["nodes"] = [old_nodes[i] for i in sorted(seen)]
for s in j["scenes"]:
    s["nodes"] = [nremap[i] for i in s["nodes"]]
for n in j["nodes"]:
    if "children" in n:
        n["children"] = [nremap[i] for i in n["children"]]

# drop meshes no kept node references
refed = sorted({n["mesh"] for n in j["nodes"] if "mesh" in n})
mremap = {old: new for new, old in enumerate(refed)}
j["meshes"] = [j["meshes"][i] for i in refed]
for n in j["nodes"]:
    if "mesh" in n:
        n["mesh"] = mremap[n["mesh"]]

js = json.dumps(j).encode()
js += b" " * ((4 - len(js) % 4) % 4)
bd = bin_data + b"\x00" * ((4 - len(bin_data) % 4) % 4)
out = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(bd))
out += struct.pack("<I", len(js)) + b"JSON" + js
out += struct.pack("<I", len(bd)) + b"BIN\x00" + bd
open(dst, "wb").write(out)
print(f"nodes {len(seen)} kept (of {len(old_nodes)}), meshes {len(refed)} kept, wrote {dst} {len(out)} bytes")

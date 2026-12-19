"""Update models/README.md, models/manifest.json and COORDINATION.md for
raider-night-b (finish pass 5 on base 43aebce). Idempotent; reads GLB bytes/SHA.
Run from repo root: python models/raider-night-b/build/apply_docs.py
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

glb = os.path.join(REPO, "models", "raider-night-b", "raider-night-b.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = ("| `raider-night-b` | `Gear_Jacket` (jacket body, hem, 2 upper sleeves, 2 fore sleeves), "
              "`Gear_Head` (beanie crown, collar scarf, mask, 2 straps), `Gear_Pack` (pack body, flap, "
              "bedroll, 2 shoulder straps, 2 buckles, flashlight body, head, lens) | "
              "3524 + 3500 = 7024 | 5 |")

README_PARA = """`raider-night-b` was rebuilt in the ink-and-paint style
(`models/specs/raider-night-b.md`; Drive Refs `roger-night-raid-ref-sheet.webp`
section 06 Raider B - Flashlight / Pack and palette section 08, with
`roger-raider-variants-ref-sheet.webp` and `roger-raider-ref-sheet.webp` as the
gear/detail cross-check): night raider B, knit-beanie and dark-cloth-masked
scavenger in a dark green/charcoal rain jacket and grey-olive scarf, with an
olive kit pack, tan bedroll, leather over-shoulder straps, steel buckles and a
flashlight in the right hand (the sheet's other-hand baton is not built; the
33-part sheet / branch contract is flashlight + pack only). 33 parts (32 hull,
1 detail: `Flash_Lens`): 12 body parts (`RaiderNightB_Body`), 6 jacket parts
(`RaiderNightB_Gear_Jacket`: jacket body, hem, 2 upper sleeves, 2 fore sleeves),
5 head parts (`RaiderNightB_Gear_Head`: beanie crown, scarf collar, dark mask,
2 straps), 10 pack parts (`RaiderNightB_Gear_Pack`: pack body, flap, bedroll,
2 shoulder straps, 2 buckles, flashlight body, head, lens). 3524 paint tris +
3500 ink tris = 7024, 5 draws under the gear waiver, 2 materials
(`mat_raider-night-b`, `ink`), one 1024 px hand-painted atlas
(`models/raider-night-b/raider-night-b-paint.png`, 19,548 bytes, 33 square
tiles, used height 784 px, canvas #4C4238, per-tile 2x2 quadrants + per-tile
top and bottom strips at v 0.93-0.99). Clean paint: 3 hard value bands plus
crisp seams, small stitches, dark cloth buttons and steel only on buckles, pack
flap and flashlight; beanie 6 narrow knit ribs and one cuff line at v ~0.78 (no
plaid grid, no V stroke); dark cloth mask with one fold seam and 3 dark-thread
ticks (no steel studs, no cream/rust stripe, no orange visor); `Head` warm tan
#B5805A brow/eye skin band above the mask with dark brow #4A3628 and two clear
eye slots #352A22, `Mask_Strap_L/R` no stud; sage pack with crisp pocket/flap
seam, tie straps and square buckles; vertical leather over-shoulder chest
straps (0.05 x 0.42 x 0.065 at +-0.13, 1.25, -0.1425) with steel buckles;
asphalt legs/boots with crisp joint lines, sage-dark #6E786C knee patches and
dark lace eyelets; jacket underlayer #6E786C sage-dark; flashlight grip
rings/bezel and warm matte lens #F5D9A0 (no emission). Top band lifted +10 luma
on `Jacket_Body`, `Hood_Crown`, `Hood_Collar`, `Thigh_L/R`, `Shin_L/R`,
`Trousers_Waist` and +8 on `Pack_Body` for the 390x844 night read. No
hatching/grid, blobs, smears, wear, cracks, random ellipses, lettering or
near-black; the stale `models/raider-night-b/build/raider-night-b-paint.png`
was deleted. Saved-PNG luma asserts in `paint_atlas.py` and
`precheck_layout.py`: lift floor 48.5, PIL `convert("L")` min >= 44.5 per
tile, Rec.709 min >= 44.0 per tile, dark parts PIL min >= 48.0; actual saved
PNG (19,548 bytes) PIL min 49, Rec.709 min 48.56 (worst tile Head 49.00/48.76,
dark parts PIL min 49). Nodes: `RaiderNightB_Root`,
`RaiderNightB_Armature` (skin, 19 bones), `RaiderNightB_Body`,
`RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`,
`RaiderNightB_Gear_Pack`, `RaiderNightB_ink` (one merged shell over the 32 hull
parts at 0.012 m). 1.86 m to the beanie top, 0.74 m wide, feet at y 0, front
-Z; the kit pack reaches z +0.43 and the flashlight points forward -Z from the
right mitt. 17 clips with the exact names: `Idle` (3 s loop, flashlight held
low and scanning), `Walk` (0.8 s steady approach loop, about 1.1 m/s; the ink
hull is clamped to y = 0 with quarter-frame keys and 0.3 mm clearance, measured
eighth-frame minZ 0.00010 m and glTF-slerp minZ 0.000105 m, painted shell
glTF-slerp min 0.002119 m), `Point` (shove / light-in-face one-shot, no jump;
Blender minZ 0.00100 m, glTF-slerp minZ 0.000931 m, paint 0.001000 m) and 14
low-key Idle/Walk-derived fill clips (`SkatePush`, `SkateCruise`, `Ollie`,
`Brake`, `Fall`, `BikePedal`, `Sit`, `CarDrive`, `SkateGlide`, `SkateOllie`,
`Bail`, `IdleLook`, `EmoteWave`, `Victory`; legacy aliases
`SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`, `Fall`<-`Bail`); all 17
clips minZ >= 0 in `clip_check.json` and `clip_check_slerp.json` (glTF LINEAR
quaternion slerp), checked by `precheck_layout.py`. Ink material `ink`:
#2A1C14, roughness 1.0, specular 0, backface cull, no `COLOR_0`; painted
`mat_raider-night-b`: roughness 0.95, metallic 0, Specular IOR Level 0.10 ->
exported GLB `KHR_materials_specular` specularFactor 0.2 (hard assert in build
and `precheck_layout.py`), backface cull off, `Col` 3-step vertex colour on the
painted mesh only. Builder scripts: `models/raider-night-b/build/`
(`precheck_layout.py` -> PRECHECK_OK; `tools/check_model_spec.py
models/specs/raider-night-b.md` -> PASS). Editable source
`models/raider-night-b/raider-night-b.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`. Renders: `renders/raider-night-b/raider_b_fp5_{front,
back,side,head,head_side,three_quarter,night_front}.png`,
`raider_b_fp5_pose_{idle,walk,point}.png`,
`raider_b_fp5_ingame_front_left_390x844.png`,
`raider_b_fp5_ingame_front_right_390x844.png`, viewer committed
`renders/raider-night/in_game_viewer.html?char=raider-night-b`, run log
`renders/raider-night-b/in_game_run.log` (repo-relative paths);
`tools/verify_game_glb.py` is not present on this branch and was not created.
""".replace("{SIZE_C}", SIZE_C).replace("{SHA}", SHA)

COORD_LINE = (
    "- Raider-night-b finish pass 5 (branch `model/raider-night-b`, PR #93, rebased on "
    "`43aebce1badeaf1ec68536733a24fe3d95efda93`, judge 8/10 borderline items closed): "
    "`models/raider-night-b/raider-night-b.glb` {SIZE_C} B, SHA-256 `{SHA}`; "
    "`Head` warm tan #B5805A brow/eye skin with dark brow #4A3628 and two clear eye slots #352A22; "
    "`Mask_Face` steel studs removed (fold seam + 3 dark-thread ticks), `Mask_Strap_L/R` stud removed; "
    "`Hood_Crown` 6 narrow knit ribs + one cuff line at v ~0.78 (no plaid grid); steel removed/darkened on all "
    "cloth parts (dark cloth buttons, dark lace eyelets, dark mitt/waist patches; steel kept only on "
    "`Strap_Buckle_1/2`, `Pack_Roll` ties, `Pack_Flap`, `Flash_Body`); `Pack_Straps_L/R` reworked to vertical "
    "over-shoulder chest straps (0.05 x 0.42 x 0.065 at +-0.13, 1.25, -0.1425) with buckles at +-0.13, 1.34, -0.175; "
    "top band lifted +10 luma on `Jacket_Body`/`Hood_Crown`/`Hood_Collar`/`Thigh_L/R`/`Shin_L/R`/`Trousers_Waist` "
    "and +8 on `Pack_Body` (390x844 front-left figure pixels luma>35 median 56.3, 323 px >120 vs 49.5/259 before); "
    "lit front night shot `raider_b_fp5_night_front.png`; `in_game_run.log` repo-relative paths; docs match paint "
    "(`#6E786C` sage-dark knee patches + jacket underlayer, no olive on `Torso`, per-tile top + bottom strips at "
    "v 0.93-0.99); 33 parts (32 hull, 1 detail Flash_Lens), 3,524 paint + 3,500 ink = 7,024 tris, 5 draws, 2 mats, "
    "19 bones, 17 clips, atlas 1024 px (33 tiles, used height 784 px, PIL min 49, Rec.709 min 48.56, worst tile Head "
    "49.00/48.76, dark parts PIL min 49, PNG 19,548 B); painted Specular IOR Level 0.10 -> GLB specularFactor 0.2, "
    "roughness 0.95; ink #2A1C14 0.012 m, roughness 1.0, specular 0, backface cull, no COLOR_0; Walk ink hull minZ "
    "0.00010 m (glTF-slerp 0.000105 m ink / 0.002119 m paint), Point Blender minZ 0.00100 m (slerp 0.000931 m), all "
    "17 clips minZ >= 0 (`clip_check.json`, `clip_check_slerp.json`, `precheck_layout.py` PRECHECK_OK); spec "
    "`check_model_spec.py` PASS; built live in the open Blender window (MCP); `tools/verify_game_glb.py` absent and "
    "not created; local `web/game.js` + `web/weapons.js` stay uncommitted."
).replace("{SIZE_C}", SIZE_C).replace("{SHA}", SHA)


def update_readme():
    rp = os.path.join(REPO, "models", "README.md")
    d = open(rp, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in d else "\n"
    changed = False
    row_anchor = ("| `raider-night` | `Gear_Coat` (coat, skirts, sleeves), `Gear_Head` (hood + mask), "
                  "`Gear_Bat` (bat) | 4232 + 4232 = 8464 | 5 |")
    if "| `raider-night-b` |" not in d:
        if row_anchor not in d:
            raise SystemExit("ERROR: README raider-night row anchor not found")
        d = d.replace(row_anchor, row_anchor + nl + README_ROW, 1)
        changed = True
    para = README_PARA.replace("\n", nl)
    if not para.endswith(nl):
        para += nl
    start = d.find("`raider-night-b` was rebuilt in the ink-and-paint style")
    end = d.find("`raider-night` was rebuilt in the ink-and-paint style", start + 1) if start != -1 else -1
    if start != -1 and end != -1:
        if d[start:end] != para:
            d = d[:start] + para + d[end:]
            changed = True
    else:
        anchor = "`raider-night` was rebuilt in the ink-and-paint style"
        if anchor not in d:
            raise SystemExit("ERROR: README raider-night paragraph anchor not found")
        d = d.replace(anchor, para + anchor, 1)
        changed = True
    if changed:
        open(rp, "wb").write(d.encode("utf-8"))
        print("README updated, bytes", len(d))
    else:
        print("README already up to date")


def update_manifest():
    mp = os.path.join(REPO, "models", "manifest.json")
    d = open(mp, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in d else "\n"
    obj = json.loads(d)
    models = obj["models"]
    found = [m for m in models if m.get("id") == "raider-night-b"]
    if found:
        if found[0].get("bytes") == SIZE and found[0].get("file") == "raider-night-b/raider-night-b.glb":
            print("manifest already up to date")
            return
        for m in found:
            m["file"] = "raider-night-b/raider-night-b.glb"
            m["bytes"] = SIZE
        open(mp, "wb").write((json.dumps(obj, indent=2, ensure_ascii=False)).replace("\n", nl).encode("utf-8") + nl.encode("utf-8"))
        print("manifest bytes updated to", SIZE)
        return
    idx = next(i for i, m in enumerate(models) if m.get("id") == "raider-night")
    entry = {"id": "raider-night-b", "file": "raider-night-b/raider-night-b.glb", "bytes": SIZE}
    m = re.search(r'(\{\s*"id": "raider-night",\s*"file": "raider-night/raider-night\.glb",\s*"bytes": \d+\s*\},)', d)
    if not m:
        raise SystemExit("ERROR: manifest raider-night block not found")
    block = m.group(1)
    eol = "\r\n" if "\r\n" in block else "\n"
    indent_m = re.search(r'\n(\s*)\{\s*\n\s*"id": "raider-night"', block)
    indent = indent_m.group(1) if indent_m else "    "
    new_entry = (eol + indent + "{" + eol +
                 indent + '  "id": "raider-night-b",' + eol +
                 indent + '  "file": "raider-night-b/raider-night-b.glb",' + eol +
                 indent + '  "bytes": %d' % SIZE + eol +
                 indent + "},")
    d = d[:m.end()] + new_entry + d[m.end():]
    json.loads(d)
    open(mp, "wb").write(d.encode("utf-8"))
    print("manifest entry added, bytes", SIZE)


def update_coord():
    cp = os.path.join(REPO, "COORDINATION.md")
    d = open(cp, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in d else "\n"
    lines = d.split(nl)
    prefix = "- Raider-night-b pass (branch `model/raider-night-b`, PR #93"
    prefix5 = "- Raider-night-b finish pass 5 (branch `model/raider-night-b`, PR #93"
    hit = None
    for i, ln in enumerate(lines):
        if ln.startswith(prefix) or ln.startswith(prefix5):
            hit = i
            break
    if hit is not None:
        if lines[hit] == COORD_LINE:
            print("COORDINATION already up to date")
            return
        lines[hit] = COORD_LINE
        open(cp, "wb").write(nl.join(lines).encode("utf-8"))
        print("COORDINATION line updated")
        return
    if not d.endswith(nl):
        d += nl
    d += COORD_LINE + nl
    open(cp, "wb").write(d.encode("utf-8"))
    print("COORDINATION line appended")


if __name__ == "__main__":
    update_readme()
    update_manifest()
    update_coord()
    print("APPLY_DOCS_DONE", SIZE_C, SHA)

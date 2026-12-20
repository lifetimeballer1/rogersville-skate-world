"""Run the building-class audit on models/country-church/country-church.blend from inside the live Blender window.

Appends the saved single-scene `CountryChurch` blend into the open file (which
keeps its live scenes FireStation / TownHall / CountryChurch untouched), audits
ONLY the appended scene copy with models/_lib/audit_model.py rules, writes
models/country-church/build/audit.log, then removes the appended scene and its
new datablocks. No factory reset, no open_mainfile, no save of the live file.
No renaming of live datablocks (plain append lets Blender add .001 suffixes).
"""
import contextlib
import io
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "models", "_lib"))
import audit_model as A  # noqa: E402

BLEND = os.path.join(REPO, "models", "country-church", "country-church.blend")
GLB = os.path.join(REPO, "models", "country-church", "country-church.glb")
LOG = os.path.join(HERE, "audit.log")
MATS = ("ink", "mat_country-church")


def main():
    win = bpy.context.window
    live_scn = win.scene if win is not None else bpy.data.scenes[0]
    pre_scenes = set(bpy.data.scenes)
    pre_objs = set(bpy.data.objects)
    pre_colls = set(bpy.data.collections)
    pre_meshes = set(bpy.data.meshes)
    pre_mats = set(bpy.data.materials)
    pre_imgs = set(bpy.data.images)

    audit_scn = None
    report, code = "", 2
    try:
        with bpy.data.libraries.load(BLEND, link=False) as (df, dt):
            print("APPEND scenes available:", list(df.scenes))
            dt.scenes = list(df.scenes)
        new_scenes = [s for s in bpy.data.scenes if s not in pre_scenes]
        audit_scn = new_scenes[0]
        win.scene = audit_scn
        bpy.context.view_layer.update()
        audit_scn.view_layers[0].update()

        raw_class = A.prop_str(audit_scn.get("audit_class"))
        klass = A.resolve_class(raw_class)
        expected_size = A.prop_vec3(audit_scn.get("audit_size_m"))
        expected_parts = A.prop_list(audit_scn.get("audit_expected_parts"))
        meshes = [o for o in audit_scn.objects if A.is_mesh(o)]
        inks = [o for o in meshes if A.is_ink(o)]
        body = [o for o in meshes if not A.is_ink(o)]
        stats = {}
        for o in meshes:
            stats[o.name] = {
                "obj": o, "bb": A.world_bbox(o), "tris": A.tri_count(o),
                "ink": A.is_ink(o), "norm": A.norm_name(o.name),
            }
        glb_info = A.read_glb(GLB) if os.path.isfile(GLB) else (None, 0, "GLB not found")
        header = ("MODEL AUDIT  file=%s  meshes=%d (body=%d ink=%d)  class=%s  glb=%s"
                  % (os.path.basename(BLEND), len(meshes), len(body), len(inks),
                     (klass[0] if klass else "MISSING"), GLB))
        results = []

        def run(rid, fn):
            try:
                ok, detail = fn()
            except Exception as exc:
                ok, detail = False, "check error: %s: %s" % (type(exc).__name__, exc)
            results.append((rid, bool(ok), str(detail)))

        run("R01_symmetry_sides", lambda: A.rule_symmetry(body, stats))
        run("R02_no_duplicate_parts", lambda: A.rule_duplicates(body, stats))
        run("R03_expected_parts", lambda: A.rule_expected(body, stats, expected_parts))
        run("R04_no_floating_parts", lambda: A.rule_floating(body, stats))
        run("R05_no_zero_area_faces", lambda: A.rule_zero_area(meshes, stats))
        run("R06_triangle_cap", lambda: A.rule_triangles(meshes, stats, klass))
        run("R07_size_within_10pct", lambda: A.rule_size(body, stats, expected_size))
        run("R08_ground_contact_zero", lambda: A.rule_ground(body, stats))
        run("R09_materials_max_2", lambda: A.rule_materials(meshes, audit_scn, klass))
        run("R10_glb_file_size", lambda: A.rule_glb_size(GLB, klass, glb_info))
        run("R11_plain_glb_no_draco",
            lambda: A.rule_plain_glb(GLB, glb_info, A.glass_expectation(meshes, stats)))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = A.print_report(header, results)
        report = buf.getvalue()
        with open(LOG, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(report)
    finally:
        if win is not None:
            win.scene = live_scn
        app_objs = [o for o in bpy.data.objects if o not in pre_objs]
        app_colls = [c for c in bpy.data.collections if c not in pre_colls]
        app_meshes = [m for m in bpy.data.meshes if m not in pre_meshes]
        app_mats = [m for m in bpy.data.materials if m not in pre_mats]
        app_imgs = [im for im in bpy.data.images if im not in pre_imgs]
        for s in [s for s in bpy.data.scenes if s not in pre_scenes]:
            try:
                bpy.data.scenes.remove(s)
            except Exception:
                pass
        for o in app_objs:
            try:
                bpy.data.objects.remove(o, do_unlink=True)
            except Exception:
                pass
        for c in app_colls:
            try:
                bpy.data.collections.remove(c)
            except Exception:
                pass
        for m in app_mats:
            try:
                bpy.data.materials.remove(m, do_unlink=True)
            except Exception:
                pass
        for im in app_imgs:
            try:
                bpy.data.images.remove(im, do_unlink=True)
            except Exception:
                pass
        for me in app_meshes:
            try:
                if me.users == 0:
                    bpy.data.meshes.remove(me)
            except Exception:
                pass
        bpy.context.view_layer.update()
    print(report)
    print("AUDIT_LIVE_RC", code, "SCENES", [s.name for s in bpy.data.scenes])
    print("LIVE_CC_OBJS", len([o for o in bpy.data.scenes["CountryChurch"].objects]))
    print("LIVE_TH_OBJS", len([o for o in bpy.data.scenes["TownHall"].objects]))
    print("LIVE_FS_OBJS", len([o for o in bpy.data.scenes["FireStation"].objects]))
    return code


if __name__ == "__main__":
    main()

"""Run the car-class audit on models/trail-suv/trail-suv.blend from inside the live Blender window.

Appends the saved single-scene `TrailSuv` blend into the open file (which keeps its
live `Suv`, `TrailSuv`, `Pickup` and `Scene` scenes), audits only the appended
scene with models/_lib/audit_model.py rules, writes models/trail-suv/build/audit.log,
then removes the appended data and restores the live names. No factory reset,
no open_mainfile, no save of the live file.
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

BLEND = os.path.join(REPO, "models", "trail-suv", "trail-suv.blend")
GLB = os.path.join(REPO, "models", "trail-suv", "trail-suv.glb")
LOG = os.path.join(HERE, "audit.log")
MATS = ("ink", "mat_trail-suv", "mat_trail-suv_glass", "mat_trail-suv_taillight")


def main():
    win = bpy.context.window
    live_scn = bpy.data.scenes["TrailSuv"]
    stash_objs = {}
    for o in live_scn.objects:
        if o.name in ("TrailSuv_Root", "TrailSuv_ink"):
            stash_objs[o.name] = o
            o.name = "LIVE_TMP_" + o.name
    stash_mats = {}
    for nm in MATS:
        m = bpy.data.materials.get(nm)
        if m is not None:
            stash_mats[nm] = m
            m.name = "LIVE_TMP_" + nm
    stash_imgs = {}
    for im in list(bpy.data.images):
        if im.name.startswith("TX_TrailSuv_paint"):
            stash_imgs[im.name] = im
            im.name = "LIVE_TMP_" + im.name

    audit_scn = None
    pre_colls = set(bpy.data.collections)
    app_objs, app_colls, app_mesh_names, app_mat_names, app_img_names = [], [], [], [], []
    report, code = "", 2
    try:
        with bpy.data.libraries.load(BLEND, link=False) as (df, dt):
            print("APPEND scenes available:", list(df.scenes))
            dt.scenes = list(df.scenes)
        audit_scn = dt.scenes[0]
        app_colls = [c for c in bpy.data.collections if c not in pre_colls]
        app_objs = list(audit_scn.objects)
        app_mesh_names = sorted({o.data.name for o in app_objs if o.type == "MESH" and o.data})
        app_mat_names = sorted({m.name for m in bpy.data.materials if m.name in MATS})
        app_img_names = sorted({i.name for i in bpy.data.images if i.name.startswith("TX_TrailSuv_paint")})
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
        if audit_scn is not None and audit_scn.name in bpy.data.scenes:
            bpy.data.scenes.remove(audit_scn)
        for o in list(app_objs):
            if o is not None and o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        for c in list(app_colls):
            if c is not None and c.name in bpy.data.collections:
                bpy.data.collections.remove(c)
        for nm in app_mat_names:
            m = bpy.data.materials.get(nm)
            if m is not None:
                bpy.data.materials.remove(m, do_unlink=True)
        for nm in app_img_names:
            im = bpy.data.images.get(nm)
            if im is not None:
                bpy.data.images.remove(im, do_unlink=True)
        for nm in app_mesh_names:
            me = bpy.data.meshes.get(nm)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
        for nm, im in stash_imgs.items():
            try:
                im.name = nm
            except Exception:
                pass
        for nm, m in stash_mats.items():
            try:
                m.name = nm
            except Exception:
                pass
        for nm, o in stash_objs.items():
            try:
                o.name = nm
            except Exception:
                pass
        for w in list(bpy.data.worlds):
            if w.users == 0:
                try:
                    bpy.data.worlds.remove(w)
                except Exception:
                    pass
        bpy.context.view_layer.update()
    print(report)
    print("AUDIT_LIVE_RC", code, "SCENES", [s.name for s in bpy.data.scenes])
    print("LIVE_MATS", [m.name for m in bpy.data.materials if m.name in MATS or m.name.startswith("LIVE_TMP")])
    print("LIVE_SUV_OBJS", [o.name for o in bpy.data.scenes["TrailSuv"].objects])
    return code


if __name__ == "__main__":
    main()

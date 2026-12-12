import ast, collections, pathlib
src = pathlib.Path("src/rogersville_world/blender_scene.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name=="build_stage_leemid_terrain")
T = {}
for node in fn.body:
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple) and isinstance(node.targets[0], ast.Name):
        try: T[node.targets[0].id] = ast.literal_eval(node.value)
        except Exception: pass
for name in ("_PINES","_NORTH","_NORTH_INFILL","_VERGE","_VERGE_GAP","_NORTH2","_BUSHROW","_SOUTH"):
    print(name, len(T[name]), dict(collections.Counter(r[0] for r in T[name])))

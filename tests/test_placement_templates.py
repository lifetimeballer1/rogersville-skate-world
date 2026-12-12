"""Guard against silently-dropped tree placements.

A placement helper returns False (no object) when its prototype is missing, so a
species that no stage creates vanishes without any error — exactly how the world
lost every gothic_oak after a full purge. Every species used in the new terrain
tables must therefore be a template the scene actually creates.
"""
from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "rogersville_world" / "blender_scene.py"
TREE_STAGES = ("build_stage_leemid_terrain", "build_stage_us72tails_terrain",
               "build_stage_jimmysims_terrain")


def _module() -> ast.Module:
    return ast.parse(SRC.read_text(encoding="utf-8"))


def _template_names(tree: ast.Module) -> set[str]:
    names = set()
    for node in tree.body:
        if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple)
                and any(getattr(t, "id", "") == "PRESERVE_OBJECT_NAMES" for t in node.targets)):
            names |= {e.value for e in node.value.elts if isinstance(e, ast.Constant)}
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
              and n.name == "_build_procedural_tree_templates")
    # proc_* templates are joined procedurally in the same module.
    jobs = next((n.value for n in ast.walk(fn) if isinstance(n, ast.Assign)
                 and getattr(n.targets[0], "id", "") == "jobs"), None)
    if jobs is not None:
        names |= {e.elts[0].value for e in jobs.elts}
    return names


def test_every_placement_species_has_a_template():
    tree = _module()
    templates = _template_names(tree)
    missing: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in TREE_STAGES:
            for t in ast.walk(node):
                if (isinstance(t, ast.Tuple) and len(t.elts) == 5
                        and isinstance(t.elts[0], ast.Constant)
                        and isinstance(t.elts[0].value, str)
                        and all(isinstance(e, ast.Constant)
                                and not isinstance(e.value, str) for e in t.elts[1:])):
                    if t.elts[0].value not in templates:
                        missing.append(t.elts[0].value)
    assert not missing, f"species with no template (placement silently dropped): {sorted(set(missing))}"

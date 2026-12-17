import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_interiors_proximity_node():
    r = subprocess.run(
        ["node", "tools/test_interiors_proximity.mjs"],
        cwd=ROOT, capture_output=True, text=True, timeout=120,
    )
    assert "interiors_proximity PASS" in r.stdout, r.stdout + r.stderr
    assert r.returncode == 0


def test_game_wiring():
    game = (ROOT / "web/game.js").read_text()
    assert "createInteriorsProximity" in game
    assert "activeIds: layoutVisual.activeIds" in game
    assert "interiors.update(player.x, player.y)" in game
    assert "interiors-proximity" in game  # excluded from town-mesh capture
    # Interiors never edit roads/town data and never fetch on their own.
    module = (ROOT / "web/interiors_proximity.js").read_text()
    assert "fetch(" not in module and "writeFile" not in module
    assert "town.json" not in module


def test_prop_pools_are_modeled_new_assets_only():
    manifest = json.loads((ROOT / "models/manifest.json").read_text())
    modeled = {m["id"] for m in manifest["models"]}
    module = (ROOT / "web/interiors_proximity.js").read_text()
    for prop_id in (
        "loot-fridge", "loot-duffel", "loot-crate", "base-bedroll",
        "loot-toolbox", "loot-fuelcan", "base-workbench",
    ):
        assert prop_id in modeled, prop_id
        assert f"'{prop_id}'" in module, prop_id
    # Ref-only ids must never appear as interior dressing.
    for ref_only in ("farmhouse", "town-hall", "auto-parts-store"):
        assert ref_only not in module, ref_only

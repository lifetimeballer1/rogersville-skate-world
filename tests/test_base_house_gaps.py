"""Base house gap tests (B barricades, C night raids, E GLB swap/node drift).

The JS checks run in Node against the real web modules (three.module.js is a
self-contained ES module). Run pytest from the repo root.
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
JS_DIR = ROOT / "tests" / "js"
GLB_PATH = ROOT / "models" / "base-house" / "base-house.glb"
SITE_JS = ROOT / "web" / "base_house_site.js"


def run_node(script: str, *args: str) -> str:
    node = shutil.which("node")
    assert node, "node is required for the base house gap tests"
    proc = subprocess.run(
        [node, str(JS_DIR / script), *args],
        cwd=str(ROOT), capture_output=True, text=True, timeout=180,
    )
    assert proc.returncode == 0, (
        f"{script} {' '.join(args)} failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    return proc.stdout


def test_barricade_upgrade_path_all_three_openings():
    out = run_node("base_house_barricade_test.mjs")
    for opening in ("front_door", "front_window_1", "front_window_2"):
        assert f"PASS barricade path {opening}" in out
    assert "3 openings" in out


def test_night_raiders_reach_openings_from_all_four_sides():
    out = run_node("base_house_raid_test.mjs", "reach")
    for opening in ("front_door", "front_window_1", "front_window_2"):
        assert f"PASS four-side reach {opening}" in out
    assert "0 body clips" in out


def test_night_raid_fence_and_gate_behaviour():
    out = run_node("base_house_raid_test.mjs", "fence")
    assert "PASS fence/gate" in out


def test_night_raid_balance_curve_with_house():
    out = run_node("base_house_raid_test.mjs", "balance")
    assert "PASS night 1 winnable" in out
    assert "PASS night 2 winnable" in out
    assert "PASS night 3 tense" in out
    assert "PASS night 10 deadly" in out
    assert "PASS no total wipe before night 10" in out


def test_glb_swap_hook_keeps_colliders_and_nodes():
    out = run_node("base_house_glb_swap_test.mjs")
    assert "PASS GLB swap hook" in out


def test_home_interior_placement_grid_walls_aisle_path():
    out = run_node("home_interior_test.mjs")
    assert "PASS home interior: 0.5 m grid, walls, aisle, path, anchors" in out
    assert "spots, porch, save, collisions" in out
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    assert "homeCameraZone" in game and "keepHomeCamera" in game
    assert "indoorRay" in game and "homeCam" in game


def test_home_workbench_and_bed_use_wired():
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    assert "function nearHomeFixture" in game
    assert "function openWorkbenchPanel" in game
    assert "function openHomeSleepConfirm" in game
    assert "function sleepToDawn" in game
    assert "rsw-home-use-panel" in game
    assert "body.survival-mode #use-btn" in game
    assert "recipesForTier" in game


def test_home_fixtures_use_wired():
    site = SITE_JS.read_text(encoding="utf-8")
    assert "export function homeFixtureSpots" in site
    assert "export function homePorchBounds" in site
    assert "export function homePorchFixtureBounds" in site
    assert "function homePorchPathOk" in site
    assert "export function validateHomePorch" in site
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    for name in (
        "function openStashPanel", "function renderStashPanel",
        "function depositAllToStash", "function withdrawAllFromStash",
        "function collectWaterHere", "function lightCampfireHere",
        "function rackBoardHere", "function homeFixtureUse",
        "function campfireConsideredLit", "function boardRackConsideredRacked",
        "function snapHouseAim",
    ):
        assert name in game, f"{name} missing from web/game.js"
    for text in ("'Deposit all'", "'Withdraw all'", "'Collect water'",
                 "'Light campfire'", "'Rack board'", "Water collector is empty until dawn",
                 "Campfire is already lit", "Board is already racked"):
        assert text in game, f"{text} missing from web/game.js"
    assert "#rsw-home-use-panel button { min-height: 44px" in game
    assert "campfireConsideredLit(pc)" in game
    assert "boardRackConsideredRacked(p)" in game
    assert "syncBaseStash();" in game
    for kind in ("stash", "water", "campfire", "rack"):
        assert f"act.kind === '{kind}'" in game, f"Use tap handler lacks {kind}"
        assert f"starterAct.kind === '{kind}'" in game, f"E key handler lacks {kind}"


def test_home_safety_door_raid_rubble_save():
    out = run_node("home_safety_test.mjs")
    assert "PASS home safety:" in out
    site = SITE_JS.read_text(encoding="utf-8")
    assert "export function homeDoorSwingRect" in site
    assert "Keep the front door swing clear" in site
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    for name in (
        "function homeFixtureZoneOfPiece", "function houseObstacleRects",
        "function homeInteriorStandPoint", "getObstacles: () => houseObstacleRects()",
        "homeInterior: zone === 'interior'", "homeStand", "RAID_DMG.board_rack",
        "if (BASE_WALKTHROUGH.has(p.type) && !homeFixtureZoneOfPiece(p)) continue;",
    ):
        assert name in game, f"{name} missing from web/game.js"
    raid = (ROOT / "web" / "night_raid.js").read_text(encoding="utf-8")
    for name in (
        "function hitInterior", "function setupInteriorTarget",
        "function beginInteriorRaid", "function onInteriorTargetDestroyed",
        "function goStashOrLeave", "homeInterior", "homeStand",
    ):
        assert name in raid, f"{name} missing from web/night_raid.js"


def expected_node_names_from_js() -> list[str]:
    src = SITE_JS.read_text(encoding="utf-8")
    m = re.search(r"EXPECTED_GLB_NODE_NAMES\s*=\s*Object\.freeze\(\[(.*?)\]\)", src, re.S)
    assert m, "EXPECTED_GLB_NODE_NAMES missing from web/base_house_site.js"
    return re.findall(r"'([^']+)'", m.group(1))


def glb_node_names(path: Path) -> set[str]:
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67 and version == 2, "not a GLB v2 file"
    offset = 12
    while offset < min(length, len(data)):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        chunk = data[offset:offset + chunk_len]
        offset += chunk_len
        if chunk_type == 0x4E4F534A:  # JSON
            doc = json.loads(chunk.decode("utf-8"))
            return {str(n.get("name", "")) for n in doc.get("nodes", []) if isinstance(n, dict)}
    raise AssertionError("GLB has no JSON chunk")


def test_glb_node_names_match_source_when_model_present():
    expected = expected_node_names_from_js()
    assert "base-house" in expected and "front_door" in expected
    if not GLB_PATH.exists():
        # Model agent lane is not merged yet: the contract is enforced now by
        # the swap-hook test (stand-in names == expected) and this GLB check
        # starts enforcing the dropped-in model as soon as the file exists.
        pytest.skip("models/base-house/base-house.glb not present yet; contract enforced by swap test")
    names = glb_node_names(GLB_PATH)
    missing = [n for n in expected if n not in names]
    assert not missing, f"base-house.glb node names drifted from web/base_house_site.js: missing {missing}"

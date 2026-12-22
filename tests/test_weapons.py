"""Weapons / tools in the player's hands tests (spec data, balance, loot, combat).

Runs the Node checks against the real web modules. Run pytest from the repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS_DIR = ROOT / "tests" / "js"


def run_node(script: str) -> str:
    node = shutil.which("node")
    assert node, "node is required for the weapons tests"
    proc = subprocess.run(
        [node, str(JS_DIR / script)],
        cwd=str(ROOT), capture_output=True, text=True, timeout=180,
    )
    assert proc.returncode == 0, (
        f"{script} failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    return proc.stdout


def test_weapons_in_hands():
    out = run_node("weapons_test.mjs")
    assert "PASS weapons defs: 12 spec items with dimensions and grips" in out
    assert "PASS hit feel: impact scales with damage and walls stop bodies" in out
    assert "PASS weapons balance: nights 1-10 curve" in out
    assert "PASS loot spots: deterministic route spots and raider drops" in out
    assert "PASS weapon system: pickup, strip, swap, held stand-in/GLB, melee timing, rifle ammo" in out
    assert "PASS night raid hurt: raider hp, knockback, drop, slain report" in out
    assert "PASS raid hit weight: light" in out
    assert "PASS weapon feel: light" in out
    assert "PASS weapons test" in out


def test_weapons_wired_in_game_and_raid():
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    assert "from './weapons.js'" in game
    assert "createWeaponSystem(" in game
    assert "weapons.update(state.mode === 'play'" in game
    assert "weaponMeleeStrike" in game and "weaponGunShot" in game
    assert "hitMelee:" in game and "hitGun:" in game
    assert "onActorDown:" in game
    assert "hollowMaxHp" in game
    assert "hitImpact" in game and "moveBodyWithCollision" in game
    assert "collideBodyPush" in game and "collideBody:" in game
    assert "body.survival-mode" in (ROOT / "web" / "weapons.js").read_text(encoding="utf-8")
    raid = (ROOT / "web" / "night_raid.js").read_text(encoding="utf-8")
    assert "function hurtAt(" in raid
    assert "function listActors(" in raid
    assert "dawnReportLines" in raid and "You drove the raiders off." not in raid
    assert "drove the " in (ROOT / "web" / "f7_nights.js").read_text(encoding="utf-8")
    assert "raiderMaxHp" in raid
    assert "moveBodyWithCollision" in raid and "collideBody" in raid


def test_new_weapon_glbs_are_soft_fail_when_absent():
    # models/ has no weapon/tool GLBs yet; the module must not require them.
    specs = list((ROOT / "models" / "specs").glob("weapon-*.md")) + list((ROOT / "models" / "specs").glob("tool-*.md"))
    assert len(specs) == 12
    assert not list((ROOT / "models").glob("weapon-*/**/*.glb")), "weapon GLBs not in repo yet"
    weapons = (ROOT / "web" / "weapons.js").read_text(encoding="utf-8")
    assert "stand-in-" in weapons
    for gun_id in ("gun-pistol", "gun-shotgun", "gun-rifle"):
        glb = ROOT / "models" / gun_id / f"{gun_id}.glb"
        assert glb.is_file(), f"missing firearm GLB {gun_id}"
        assert glb.stat().st_size <= 256 * 1024, f"{gun_id} over 256 KB"

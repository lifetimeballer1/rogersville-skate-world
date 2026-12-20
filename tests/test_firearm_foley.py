"""Approved CC0 foley pack, firearm GLB budgets, and weapon configs."""
from __future__ import annotations

import json
import shutil
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_firearm_foley_node_checks():
    node = shutil.which("node")
    assert node, "node is required"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "firearm_foley_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"firearm_foley_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout


def _glb(path: Path) -> dict:
    data = path.read_bytes()
    json_len = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + json_len])


def test_firearm_glb_budgets_and_boot_gate():
    boot = (ROOT / "tests" / "js" / "mobile_crash_budget_test.mjs").read_text(encoding="utf-8")
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    for gun_id, length in (("gun-pistol", 0.22), ("gun-shotgun", 0.95), ("gun-rifle", 1.05)):
        path = ROOT / "models" / gun_id / f"{gun_id}.glb"
        assert path.is_file()
        assert path.stat().st_size <= 256 * 1024
        doc = _glb(path)
        tris = 0
        zmin, zmax = 1e9, -1e9
        for mesh in doc.get("meshes") or []:
            for prim in mesh.get("primitives") or []:
                acc = doc["accessors"][prim["indices"] if "indices" in prim else prim["attributes"]["POSITION"]]
                tris += acc["count"] // 3
                pos = doc["accessors"][prim["attributes"]["POSITION"]]
                zmin = min(zmin, pos["min"][2])
                zmax = max(zmax, pos["max"][2])
        assert tris <= 5000, f"{gun_id} tris {tris}"
        assert abs((zmax - zmin) - length) < 0.04
        assert f"!bootGateIds.includes('{gun_id}')" in boot
        assert gun_id not in game
    manifest = json.loads((ROOT / "models" / "manifest.json").read_text(encoding="utf-8"))
    listed = {m["id"] for m in manifest["models"]}
    for gun_id in ("gun-pistol", "gun-shotgun", "gun-rifle"):
        assert gun_id in listed

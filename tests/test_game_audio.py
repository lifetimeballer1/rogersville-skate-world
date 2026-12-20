"""Phone-first game audio: mix, prefs, unlock graph, and wiring.

Runs the Node checks against web/game_audio.js. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_game_audio():
    node = shutil.which("node")
    assert node, "node is required for the game audio tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "game_audio_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"game_audio_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
    audio_dir = ROOT / "web" / "audio"
    expected = [
        "skateboard_roll.mp3", "footsteps.mp3", "door_creak.mp3", "loot_rummage.mp3",
        "house_place.mp3", "hollow_growl.mp3", "heartbeat.mp3", "night_ambience.mp3",
        "car_engine_idle.mp3", "car_engine_drive.mp3", "car_horn.mp3", "car_door.mp3",
        "car_crash.mp3", "traffic_pass.mp3", "bike_roll.mp3", "bike_chain.mp3",
        "wind_loop.mp3", "radio_static.mp3", "skate_ollie.mp3", "skate_land.mp3",
        "skate_bail.mp3", "grind_scrape.mp3", "melee_swing.mp3", "melee_hit.mp3",
        "gun_shot.mp3", "ui_tap.mp3",
    ]
    total = 0
    for name in expected:
        path = audio_dir / name
        assert path.is_file(), f"missing recorded foley {name}"
        total += path.stat().st_size
        header = path.read_bytes()[:3]
        assert header == b"ID3" or header[:2] == b"\xff\xfb" or header[0] == 0xFF, (
            f"{name} is not an MP3"
        )
    assert 700_000 <= total <= 1_400_000, f"legacy foley pack is {total} bytes, outside 700-1400 KB"
    foley_dir = audio_dir / "foley"
    approved = [
        "skate_roll_asphalt.mp3", "skate_ollie_pop.mp3", "gravel_footsteps.mp3",
        "crowbar_impact.mp3", "radio_static_crackle.mp3", "alabama_night_ambience.mp3",
        "gun_pistol.mp3", "gun_shotgun.mp3", "gun_rifle.mp3", "gun_reload.mp3",
    ]
    foley_total = 0
    for name in approved:
        path = foley_dir / name
        assert path.is_file(), f"missing approved foley {name}"
        foley_total += path.stat().st_size
        header = path.read_bytes()[:3]
        assert header == b"ID3" or header[:2] == b"\xff\xfb" or header[0] == 0xFF, (
            f"{name} is not an MP3"
        )
    assert 400_000 <= foley_total <= 800_000, f"approved foley pack is {foley_total} bytes"
    foley_credits = (foley_dir / "CREDITS.md").read_text(encoding="utf-8")
    assert "CC0" in foley_credits and "836284" in foley_credits and "553820" in foley_credits
    credits = (audio_dir / "CREDITS.md").read_text(encoding="utf-8")
    assert "Mixkit" in credits and "CC0" in credits
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    engine = (ROOT / "web" / "game_audio.js").read_text(encoding="utf-8")
    assert "createOscillator" not in game
    # No synth anywhere: soundtrack is Scott Buckley's 'Blood' (CC BY 4.0),
    # streamed looped via a media element, never decoded/preloaded at boot.
    assert "createOscillator" not in engine
    assert "MUSIC_TRACK" in engine and "blood_scott_buckley.mp3" in engine
    assert "createMediaElementSource" in engine
    blood = ROOT / "web" / "blood_data.js"
    assert blood.is_file() and (ROOT / "web" / "blood_data_0.js").is_file() and (ROOT / "web" / "sleep_data.js").is_file() and (ROOT / "web" / "cobalt_data.js").is_file()
    credits_js = (ROOT / "web" / "credits.js").read_text(encoding="utf-8")
    assert "Blood' by Scott Buckley" in credits_js and "CC BY 4.0" in credits_js
    assert "EMBEDDED_LOOP_FILES" in engine
    assert (ROOT / "web" / "audio_loops_data.js").is_file()
    assert "decodeAudioData" in engine

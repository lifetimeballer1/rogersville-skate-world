#!/usr/bin/env python3
"""Compose labeled contact sheets from anim-pack preview tiles."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / "models" / "anim-pack-19" / "previews"
ART = Path("/opt/cursor/artifacts")

SHEETS = [
    ("locomotion", ["Walk", "Run", "Sprint", "CrouchIdle", "CrouchWalk", "Turn", "Jump", "Land"]),
    ("skate", ["SkatePush", "SkateGlide", "SkateCarveLeft", "SkateCarveRight", "SkateOllie", "SkateBrake", "SkatePickupBoard", "Bail"]),
    ("doors", ["OpenDoor", "UnlockDoor", "Lockpick", "BarricadeDoor", "KnockDoor", "ForceDoor", "HammerBoard", "SearchContainer"]),
    ("craft", ["CraftTable", "RepairTech", "PlaceFurniture", "CarryBox", "SetTrap", "CheckTrap", "PickupGround", "OpenBackpack"]),
    ("rest_story", ["Sit", "SitDown", "Sleep", "UseRadio", "HandOverItem", "ReadNote", "TalkGesture", "BartendWipe"]),
    ("combat", ["MeleeSwing", "MeleeHeavy", "BlockGuard", "DodgeStep", "HitReact", "GuardIdle", "TiedCapturedIdle", "HallowStalk"]),
]


def main() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except Exception:
        font = ImageFont.load_default()
    for sheet_name, clips in SHEETS:
        tiles = []
        for clip in clips:
            path = LOCAL / f"{sheet_name}_{clip}.png"
            tiles.append((clip, path))
        cols = 4
        rows = math.ceil(len(tiles) / cols)
        tw, th, label_h = 320, 420, 28
        sheet = Image.new("RGB", (cols * tw, rows * (th + label_h)), (18, 20, 24))
        draw = ImageDraw.Draw(sheet)
        for i, (clip, path) in enumerate(tiles):
            im = Image.open(path).convert("RGB")
            r, c = divmod(i, cols)
            x, y = c * tw, r * (th + label_h)
            sheet.paste(im, (x, y))
            draw.rectangle([x, y + th, x + tw, y + th + label_h], fill=(10, 12, 16))
            draw.text((x + 8, y + th + 6), clip, fill=(240, 230, 210), font=font)
        dest = ART / f"anim-pack-{sheet_name}.png"
        sheet.save(dest)
        sheet.save(LOCAL / f"{sheet_name}.png")
        print(dest)


if __name__ == "__main__":
    main()

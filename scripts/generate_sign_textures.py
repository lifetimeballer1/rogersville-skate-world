"""Generate business sign textures for the US-72 hero frontage.

Drawn with PIL/Arial from identities verified in Street View 360 at
16060 AL-2 (Sep 2026): FOODLAND grocery (red letters on cream), Dollar
General Market (green 'market' on dark fascia), Coca-Cola panel (red),
Advance Auto Parts pylon (red/white), Nails & Spa (dark/white).
Output: assets/textures/signs/*.png (committed; packed into the blend
at build time via _make_image_material).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures" / "signs"
F_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
F_ITALIC = r"C:\Windows\Fonts\arialbi.ttf"
F_BODY = r"C:\Windows\Fonts\arial.ttf"


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def _centered(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str,
              font, fill, spacing: int = 0) -> None:
    if spacing == 0:
        draw.text((cx, cy), text, font=font, fill=fill, anchor="mm")
        return
    widths = []
    for ch in text:
        bbox = draw.textbbox((0, 0), ch, font=font)
        widths.append(bbox[2] - bbox[0])
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, cy), ch, font=font, fill=fill, anchor="lm")
        x += w + spacing


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # FOODLAND — cream fascia, red spaced capitals.
    img = Image.new("RGB", (2048, 256), (238, 231, 218))
    d = ImageDraw.Draw(img)
    _centered(d, 1024, 128, "FOODLAND", _font(F_BOLD, 150), (176, 32, 24), spacing=18)
    img.save(OUT / "foodland.png")

    # Dollar General Market — dark fascia, yellow small caps + green 'market'.
    img = Image.new("RGB", (1024, 256), (40, 37, 33))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 58, "DOLLAR GENERAL", _font(F_BOLD, 52), (245, 197, 66), spacing=6)
    _centered(d, 512, 160, "market", _font(F_BOLD, 130), (55, 178, 74))
    img.save(OUT / "dgmarket.png")

    # Coca-Cola panel — red field, white italic script-style text.
    img = Image.new("RGB", (1024, 256), (200, 16, 46))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 132, "Coca-Cola", _font(F_ITALIC, 140), (255, 255, 255))
    img.save(OUT / "cocacola.png")

    # Advance Auto Parts pylon — red field, white bold text.
    img = Image.new("RGB", (1024, 256), (193, 39, 45))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 104, "Advance", _font(F_BOLD, 120), (255, 255, 255))
    _centered(d, 512, 196, "AUTO PARTS", _font(F_BOLD, 54), (255, 255, 255), spacing=10)
    img.save(OUT / "advance.png")

    # Nails & Spa — near-black field, white text.
    img = Image.new("RGB", (1024, 192), (30, 30, 34))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 96, "NAILS & SPA", _font(F_BOLD, 92), (245, 245, 245), spacing=8)
    img.save(OUT / "nailspa.png")

    # Insurance agency (north strip tenant, dark sign in SV crop).
    img = Image.new("RGB", (1024, 192), (24, 26, 30))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 80, "INSURANCE", _font(F_BOLD, 96), (245, 245, 245), spacing=10)
    _centered(d, 512, 150, "AGENCY", _font(F_BODY, 44), (190, 198, 210), spacing=8)
    img.save(OUT / "insurance.png")

    print("wrote sign textures:", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()

"""Generate the sign textures from ORIGINAL identities.

Copyright rules (README, AGENTS.md, data/sources.json): no real brand names,
logos, wordmarks, storefront colour layouts or copied murals. Every business in
the world carries an original name and an original mark of the same *type*
(grocery, discount store, fuel, grill, auto parts, nails, bank, realty).

Two kinds of sign are generated here:

* Place and road names - real, because they are geography: Rogersville street
  blades, the county road blade, the cemetery and the state park board.
* Business signs - original, listed in ORIGINAL_NAMES below, one per business
  type. `data/world/businesses.json` is the source of truth for which business
  uses which identity.

Shapes that are public standards (STOP octagon, DEAD END and crossroad
diamonds, the US flag) are drawn as standards; no chain look is reproduced.

Output: assets/textures/signs/*.png (committed; packed into the blend at build
time via _make_image_material). Run from the repo root:

    python scripts/generate_sign_textures.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures" / "signs"
F_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
F_BODY = r"C:\Windows\Fonts\arial.ttf"

# Original identities, one per business type. Nothing here is a real brand.
ORIGINAL_NAMES = {
    "grocery": "HARVEST LANE",
    "discount": "PINEWOOD OUTLET",
    "soda": "HOLLOWAY SODA",
    "grill": "ROUTE 72 GRILL",
    "auto_parts": "RIDGELINE AUTO",
    "nails": "LAKESIDE NAILS",
    "fuel": "BLUEBIRD FUEL",
    "convenience": "BLUEBIRD MART",
    "realty": "HICKORY RIDGE",
    "bank": "CYPRESS SAVINGS",
    "insurance": "SHOALS INSURANCE",
    "church": "FIRST COMMUNITY",
    "tyres": "SHOALS TIRE",
    "storage": "LAKEVIEW STORAGE",
    "car_wash": "SUNSHINE WASH",
    "winery": "CREEKBANK WINERY",
    "billiards": "CORNER POCKET",
    "dental": "SHOALS FAMILY DENTAL",
    "mexican": "CASA ROSITA",
    "pizza": "HEARTHSTONE PIZZA",
    "sandwich": "DELI MILE",
}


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


def _badge(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    """A plain ring badge used on the fuel and soda boards.

    Original shapes: no scallop shell, no golden arches, no copyrighted mark.
    """
    draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                 outline=(240, 240, 240), width=max(3, int(r * 0.16)))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # --- Grocery fascia: cream board, deep teal capitals, small MARKET line ---
    img = Image.new("RGB", (2048, 256), (236, 231, 220))
    d = ImageDraw.Draw(img)
    _centered(d, 1024, 100, ORIGINAL_NAMES["grocery"], _font(F_BOLD, 138), (20, 86, 84), spacing=16)
    _centered(d, 1024, 198, "M A R K E T", _font(F_BODY, 42), (72, 70, 64), spacing=10)
    img.save(OUT / "grocery_market.png")

    # --- Discount store: plum board, amber caps over a white OUTLET ---
    img = Image.new("RGB", (1024, 256), (58, 30, 52))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 86, ORIGINAL_NAMES["discount"], _font(F_BOLD, 56), (246, 196, 96), spacing=5)
    _centered(d, 512, 172, "OUTLET", _font(F_BOLD, 104), (246, 246, 242), spacing=8)
    img.save(OUT / "discount_store.png")

    # --- Soda panel: teal field, white slab caps and a plain ring ---
    img = Image.new("RGB", (1024, 256), (16, 78, 88))
    d = ImageDraw.Draw(img)
    _centered(d, 560, 128, ORIGINAL_NAMES["soda"], _font(F_BOLD, 112), (248, 246, 238))
    _badge(d, 128, 128, 76)
    _centered(d, 128, 128, "HS", _font(F_BOLD, 64), (248, 246, 238))
    img.save(OUT / "soda_panel.png")

    # --- Grill pylon: sunset board, rounded badge with a burger silhouette ---
    img = Image.new("RGB", (512, 256), (196, 92, 38))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, 492, 236], radius=28, outline=(250, 246, 236), width=8)
    _centered(d, 256, 118, ORIGINAL_NAMES["grill"], _font(F_BOLD, 48), (250, 246, 236))
    d.rounded_rectangle([176, 178, 336, 200], radius=11, fill=(250, 232, 190))
    d.rectangle([184, 200, 328, 214], fill=(112, 62, 34))
    d.rounded_rectangle([176, 214, 336, 228], radius=11, fill=(250, 232, 190))
    img.save(OUT / "grill_pylon.png")

    # --- Auto parts: navy field, white caps, amber rule underneath ---
    img = Image.new("RGB", (1024, 256), (24, 42, 78))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 106, ORIGINAL_NAMES["auto_parts"], _font(F_BOLD, 110), (250, 250, 246))
    _centered(d, 512, 196, "AUTO PARTS", _font(F_BOLD, 46), (250, 250, 246), spacing=10)
    d.rectangle([0, 240, 1024, 256], fill=(224, 156, 40))
    img.save(OUT / "auto_parts.png")

    # --- Nails salon: charcoal board, soft pink caps ---
    img = Image.new("RGB", (1024, 192), (34, 32, 36))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 96, ORIGINAL_NAMES["nails"], _font(F_BOLD, 84), (238, 196, 206), spacing=6)
    img.save(OUT / "nails_salon.png")

    # --- Fuel: canopy fascia band (navy, white caps, plain ring) ---
    img = Image.new("RGB", (1024, 128), (22, 46, 92))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 108, 1024, 128], fill=(238, 238, 234))
    _centered(d, 340, 56, ORIGINAL_NAMES["fuel"], _font(F_BOLD, 74), (246, 246, 242))
    _centered(d, 840, 56, ORIGINAL_NAMES["fuel"], _font(F_BOLD, 74), (246, 246, 242))
    _badge(d, 78, 56, 34)
    img.save(OUT / "fuel_fascia.png")

    # --- Fuel price pylon face ---
    img = Image.new("RGB", (512, 512), (238, 238, 234))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 512, 150], fill=(22, 46, 92))
    _badge(d, 64, 78, 40)
    _centered(d, 300, 78, ORIGINAL_NAMES["fuel"], _font(F_BOLD, 52), (246, 246, 242))
    d.rectangle([36, 176, 476, 476], fill=(28, 30, 36))
    _centered(d, 256, 222, "REGULAR", _font(F_BOLD, 44), (240, 240, 236), spacing=6)
    _centered(d, 256, 300, "3.19", _font(F_BOLD, 110), (250, 236, 150))
    _centered(d, 256, 386, "DIESEL", _font(F_BOLD, 44), (240, 240, 236), spacing=6)
    _centered(d, 256, 448, "3.69", _font(F_BOLD, 84), (250, 236, 150))
    img.save(OUT / "fuel_price.png")

    # --- Convenience mart fascia (the fuel station's store) ---
    img = Image.new("RGB", (1024, 192), (238, 238, 234))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1024, 26], fill=(22, 46, 92))
    _centered(d, 512, 108, ORIGINAL_NAMES["convenience"], _font(F_BOLD, 92), (22, 46, 92))
    img.save(OUT / "fuel_store.png")

    # --- Realty: deep green board, cream caps ---
    img = Image.new("RGB", (1024, 256), (20, 56, 42))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 104, ORIGINAL_NAMES["realty"], _font(F_BOLD, 96), (240, 236, 222))
    _centered(d, 512, 194, "REALTY", _font(F_BODY, 54), (206, 212, 200), spacing=12)
    img.save(OUT / "realty_sign.png")

    # --- Bank: slate blue board, white caps ---
    img = Image.new("RGB", (1024, 160), (34, 52, 78))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 80, ORIGINAL_NAMES["bank"], _font(F_BOLD, 76), (246, 246, 242), spacing=8)
    img.save(OUT / "bank_sign.png")

    # --- Insurance tenant board (generic wording, original agency name) ---
    img = Image.new("RGB", (1024, 192), (28, 30, 34))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 78, ORIGINAL_NAMES["insurance"], _font(F_BOLD, 84), (246, 246, 242), spacing=6)
    _centered(d, 512, 148, "AGENCY", _font(F_BODY, 44), (188, 196, 208), spacing=8)
    img.save(OUT / "insurance.png")

    # --- Church board (invented congregation name, no denomination mark) ---
    img = Image.new("RGB", (1536, 420), (238, 231, 218))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, 1522, 406], outline=(30, 30, 34), width=8)
    _centered(d, 768, 150, ORIGINAL_NAMES["church"], _font(F_BOLD, 104), (30, 30, 34), spacing=8)
    _centered(d, 768, 278, "CHURCH", _font(F_BOLD, 104), (30, 30, 34), spacing=16)
    img.save(OUT / "church_sign.png")

    # --- Cemetery board (generic public wording) ---
    img = Image.new("RGB", (1024, 320), (92, 62, 32))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, 1010, 306], outline=(238, 231, 218), width=6)
    _centered(d, 512, 128, "CITY CEMETERY", _font(F_BOLD, 96), (238, 231, 218), spacing=8)
    img.save(OUT / "cemetery_sign.png")

    # --- Sports complex entrance board: wording only, no mascot or logo ---
    img = Image.new("RGB", (1536, 288), (24, 26, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 1526, 278], outline=(245, 245, 245), width=6)
    _centered(d, 768, 118, "ROGERSVILLE SPORTS COMPLEX", _font(F_BOLD, 74), (245, 245, 245), spacing=4)
    _centered(d, 768, 208, "BALLFIELDS  -  COURTS", _font(F_BODY, 44), (190, 198, 210), spacing=8)
    img.save(OUT / "sports_sign.png")

    # --- State park entrance board (a real public place name) ---
    img = Image.new("RGB", (1536, 460), (16, 16, 18))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, 1524, 448], outline=(238, 231, 218), width=6)
    _centered(d, 768, 150, "JOE WHEELER", _font(F_BOLD, 118), (245, 245, 245), spacing=10)
    _centered(d, 700, 312, "STATE PARK", _font(F_BOLD, 66), (238, 231, 218), spacing=6)
    d.rectangle([1335, 296, 1435, 328], fill=(245, 245, 245))
    d.polygon([(1435, 282), (1500, 312), (1435, 342)], fill=(245, 245, 245))
    img.save(OUT / "jwsp_sign.png")

    # --- Storefront glass module (generic: panes, mullions, double door) ---
    img = Image.new("RGB", (1024, 320), (26, 36, 46))
    d = ImageDraw.Draw(img)
    for i in range(8):
        tone = 30 + (i % 3) * 8
        d.rectangle([i * 128, 0, i * 128 + 128, 320], fill=(tone, tone + 12, tone + 24))
    for mx in range(0, 1025, 128):
        d.rectangle([mx - 3, 0, mx + 3, 320], fill=(238, 240, 242))
    for my in (0, 106, 213, 317):
        d.rectangle([0, my - 3, 1024, my + 3], fill=(238, 240, 242))
    d.rectangle([452, 30, 572, 320], outline=(238, 240, 242), width=8)
    d.line([(512, 30), (512, 320)], fill=(238, 240, 242), width=6)
    d.ellipse([496, 168, 508, 180], fill=(238, 240, 242))
    d.ellipse([516, 168, 528, 180], fill=(238, 240, 242))
    img.save(OUT / "bd_storefront.png")

    # --- Standards: STOP octagon, DEAD END and crossroad diamonds ---
    img = Image.new("RGB", (256, 256), (0, 0, 0))
    d = ImageDraw.Draw(img)
    oct_pts = [(86, 14), (170, 14), (242, 86), (242, 170), (170, 242), (86, 242),
               (14, 170), (14, 86)]
    d.polygon(oct_pts, fill=(192, 24, 32))
    inner = [(94, 38), (162, 38), (218, 94), (218, 162), (162, 218), (94, 218),
             (38, 162), (38, 94)]
    d.line(inner + [inner[0]], fill=(245, 245, 245), width=6)
    _centered(d, 128, 128, "STOP", _font(F_BOLD, 64), (245, 245, 245), spacing=4)
    img.save(OUT / "stop_sign.png")

    img = Image.new("RGB", (512, 512), (252, 209, 22))
    d = ImageDraw.Draw(img)
    dia = [(256, 14), (498, 256), (256, 498), (14, 256)]
    d.polygon(dia, fill=(252, 209, 22))
    d.line(dia + [dia[0]], fill=(16, 16, 18), width=14)
    _centered(d, 256, 208, "DEAD", _font(F_BOLD, 92), (16, 16, 18), spacing=6)
    _centered(d, 256, 308, "END", _font(F_BOLD, 92), (16, 16, 18), spacing=10)
    img.save(OUT / "deadend_sign.png")

    img = Image.new("RGB", (512, 512), (16, 16, 18))
    d = ImageDraw.Draw(img)
    d.polygon(dia, fill=(232, 124, 26))
    d.line(dia + [dia[0]], fill=(16, 16, 18), width=14)
    d.rectangle([234, 176, 278, 336], fill=(16, 16, 18))
    d.rectangle([176, 234, 336, 278], fill=(16, 16, 18))
    img.save(OUT / "crossroad_sign.png")

    # --- US flag (public-domain design), 13 stripes + canton ---
    img = Image.new("RGB", (256, 144), (200, 40, 45))
    d = ImageDraw.Draw(img)
    for i in range(1, 7):
        d.rectangle([0, i * 22, 256, i * 22 + 11], fill=(240, 240, 240))
    d.rectangle([0, 0, 104, 78], fill=(40, 60, 140))
    for r in range(5):
        for c in range(6):
            d.ellipse([8 + c * 17, 8 + r * 15, 14 + c * 17, 14 + r * 15], fill=(240, 240, 240))
    img.save(OUT / "us_flag.png")

    # --- Street-name blades: real roads (geography), green board, white caps ---
    for fname, label in (("street_sign_church.png", "CHURCH ST"),
                         ("street_sign_hannah.png", "HANNAH DR"),
                         ("street_sign_lee.png", "LEE ST"),
                         ("street_sign_spring.png", "SPRING ST"),
                         ("street_sign_thornton.png", "THORNTON TER"),
                         ("street_sign_townview.png", "TOWNVIEW DR"),
                         ("street_sign_co92.png", "LAUDERDALE CO 92")):
        img = Image.new("RGB", (1024, 192), (10, 52, 30))
        d = ImageDraw.Draw(img)
        _centered(d, 512, 96, label, _font(F_BOLD, 84), (245, 245, 245), spacing=10)
        img.save(OUT / fname)

    print("wrote sign textures:", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()

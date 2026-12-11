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
    _centered(d, 1024, 128, "FOODMART", _font(F_BOLD, 150), (176, 32, 24), spacing=18)  # parody of Foodland
    img.save(OUT / "foodland.png")

    # Dollar General Market — dark green fascia, yellow small caps + green 'market'.
    img = Image.new("RGB", (1024, 256), (12, 58, 32))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 58, "DOLLAR DEPOT", _font(F_BOLD, 52), (245, 197, 66), spacing=6)  # parody
    _centered(d, 512, 160, "market", _font(F_BOLD, 130), (55, 178, 74))
    img.save(OUT / "dgmarket.png")

    # Coca-Cola panel — red field, white italic script-style text.
    img = Image.new("RGB", (1024, 256), (200, 16, 46))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 132, "Cola-Cola", _font(F_ITALIC, 140), (255, 255, 255))  # parody
    img.save(OUT / "cocacola.png")

    # Advance Auto Parts pylon — red field, white bold text.
    img = Image.new("RGB", (1024, 256), (193, 39, 45))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 104, "Advantage", _font(F_BOLD, 120), (255, 255, 255))  # parody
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

    # Shell (US-72 gas station store) — white board, red wordmark.
    img = Image.new("RGB", (1024, 256), (245, 245, 240))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 128, "Shelly", _font(F_BOLD, 150), (221, 27, 32))  # parody
    img.save(OUT / "shell.png")

    # BrickDriven Realty front sign — near-black board, white text.
    img = Image.new("RGB", (1024, 256), (18, 18, 20))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 118, "BrickDriver", _font(F_BOLD, 118), (245, 245, 245))  # parody
    _centered(d, 512, 196, "REALTY", _font(F_BODY, 52), (200, 205, 215), spacing=12)
    img.save(OUT / "brickdriven_sign.png")

    # BrickDriven south-wall mural — pale sky, layered mountain silhouettes.
    img = Image.new("RGB", (1024, 512), (206, 215, 222))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 512), (0, 300), (180, 190), (340, 290), (520, 170),
               (700, 300), (860, 210), (1024, 320), (1024, 512)],
              fill=(150, 162, 172))
    d.polygon([(0, 512), (120, 360), (320, 280), (520, 370), (720, 290),
               (900, 380), (1024, 340), (1024, 512)], fill=(110, 122, 134))
    _centered(d, 512, 84, "Welcome to Rogersville", _font(F_ITALIC, 44), (92, 104, 116))
    img.save(OUT / "brickdriven_mural.png")

    # BrickDriven tiger mural (south wall, SV yaw90): black wall, patched
    # brick decals, "HOME OF THE TIGERS", red badge w/ snarling head.
    # Canvas 1024x352 matches the 9.0x3.1 m board aspect (no stretch).
    img = Image.new("RGB", (1024, 352), (16, 16, 18))
    d = ImageDraw.Draw(img)
    for (px_, py_, pw_, ph_, pc_) in [(30, 110, 72, 28, (150, 140, 128)),
                                      (110, 240, 60, 24, (128, 84, 64)),
                                      (860, 80, 84, 30, (150, 140, 128)),
                                      (900, 250, 70, 26, (140, 132, 120)),
                                      (50, 290, 58, 22, (128, 84, 64)),
                                      (810, 310, 64, 24, (150, 140, 128))]:
        d.rectangle([px_, py_, px_ + pw_, py_ + ph_], fill=pc_)
    d.text((24, 18), "BrickDriver", font=_font(F_BOLD, 30), fill=(240, 240, 240), anchor="lt")  # parody
    _centered(d, 512, 36, "HOME OF THE TIGERS", _font(F_BOLD, 44), (240, 240, 240), spacing=6)
    d.ellipse([357, 40, 667, 350], fill=(196, 38, 32))
    _head = [(512, 126), (466, 113), (432, 128), (416, 166), (426, 204), (442, 238),
             (464, 265), (512, 280), (560, 265), (582, 238), (598, 204), (608, 166),
             (592, 128), (558, 113)]
    _feats = [([(448, 142), (434, 136), (444, 162)], False),
              ([(576, 142), (590, 136), (580, 162)], False),
              ([(435, 196), (456, 203), (434, 216)], False),
              ([(589, 196), (568, 203), (590, 216)], False),
              ([(429, 224), (450, 227), (432, 238)], False),
              ([(595, 224), (574, 227), (592, 238)], False),
              ([(451, 190), (488, 180), (486, 195), (454, 201)], False),
              ([(573, 190), (536, 180), (538, 195), (570, 201)], False),
              ([(492, 119), (503, 119), (497, 158)], False),
              ([(521, 119), (532, 119), (526, 158)], False),
              ([(506, 116), (518, 116), (512, 145)], False),
              ([(498, 232), (526, 232), (512, 248)], False),
              ([(472, 246), (552, 246), (512, 278)], False),
              ([(485, 246), (497, 246), (490, 266)], True),
              ([(527, 246), (539, 246), (534, 266)], True)]

    def _tf(poly):
        return [(512 + (x - 512) * 1.32, 192 + (y - 194) * 1.32) for (x, y) in poly]

    d.polygon(_tf(_head), fill=(242, 242, 242))
    for _poly, _white in _feats:
        _fc = (242, 242, 242) if _white else (16, 16, 18)
        d.polygon(_tf(_poly), fill=_fc, outline=_fc, width=4)  # boldened for street legibility
    # Round-12 legibility pass: wide orange stripes (forehead wedges +
    # cheek stripes), orange inner ears, larger black eyes ringed orange.
    _orange = (224, 123, 36)  # #E07B24
    for _stripe in ([(478, 118), (496, 118), (487, 158)],
                    [(503, 114), (521, 114), (512, 160)],
                    [(528, 118), (546, 118), (537, 158)],
                    [(432, 190), (468, 198), (430, 220)],
                    [(592, 190), (556, 198), (594, 220)],
                    [(426, 218), (462, 224), (428, 244)],
                    [(598, 218), (562, 224), (596, 244)]):
        d.polygon(_tf(_stripe), fill=_orange)
    for _ear_in in ([(447, 143), (440, 141), (445, 157)],
                    [(577, 143), (584, 141), (579, 157)]):
        d.polygon(_tf(_ear_in), fill=_orange)
    for _ecx in (470, 554):
        _ex, _ey = _tf([(_ecx, 192)])[0]
        d.ellipse([_ex - 32, _ey - 24, _ex + 32, _ey + 24], fill=_orange)
        d.ellipse([_ex - 24, _ey - 17, _ex + 24, _ey + 17], fill=(16, 16, 18))
    img.save(OUT / "brickdriven_tiger.png")

    # BrickDriven storefront — reflective glass panes, white mullions,
    # centered double door (replaces 4-door tan tile look).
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

    # McDonald's golden-arches pylon face.
    img = Image.new("RGB", (512, 256), (22, 22, 24))
    d = ImageDraw.Draw(img)
    # Parody golden arches: W-stroke (distinct from the trademark M).
    d.line([(86, 84), (170, 216), (256, 84), (342, 216), (426, 84)], fill=(255, 192, 0),
           width=30, joint="curve")
    img.save(OUT / "mcd_sign.png")

    # Shell price pylon face — yellow scallop header + dark price panel.
    img = Image.new("RGB", (512, 512), (245, 245, 240))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([16, 16, 496, 150], radius=40, fill=(252, 209, 22))
    _centered(d, 256, 86, "Shelly", _font(F_BOLD, 84), (221, 27, 32))  # parody
    d.rectangle([36, 176, 476, 476], fill=(28, 28, 32))
    _centered(d, 256, 222, "REGULAR", _font(F_BOLD, 44), (245, 245, 240), spacing=6)
    _centered(d, 256, 300, "3.49", _font(F_BOLD, 110), (255, 210, 60))
    _centered(d, 256, 386, "DIESEL", _font(F_BOLD, 44), (245, 245, 240), spacing=6)
    _centered(d, 256, 448, "3.89", _font(F_BOLD, 84), (255, 210, 60))
    img.save(OUT / "shell_price.png")

    # Shell canopy fascia band — yellow field, red wordmark x2, white stripe.
    img = Image.new("RGB", (1024, 128), (252, 209, 22))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 112, 1024, 128], fill=(245, 245, 240))
    _centered(d, 256, 58, "Shelly", _font(F_BOLD, 88), (221, 27, 32))  # parody
    _centered(d, 768, 58, "Shelly", _font(F_BOLD, 88), (221, 27, 32))
    img.save(OUT / "shellfascia.png")

    # US flag (Town Hall flagpoles) — 13 stripes, blue canton.
    img = Image.new("RGB", (256, 144), (200, 40, 45))
    d = ImageDraw.Draw(img)
    for i in range(1, 7):
        d.rectangle([0, i * 22, 256, i * 22 + 11], fill=(240, 240, 240))
    d.rectangle([0, 0, 104, 78], fill=(40, 60, 140))
    for r in range(5):
        for c in range(6):
            d.ellipse([8 + c * 17, 8 + r * 15, 14 + c * 17, 14 + r * 15], fill=(240, 240, 240))
    img.save(OUT / "us_flag.png")

    # STOP sign face — red octagon, white border + letters.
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

    # First National bank facade board (Bank x Lee NW corner, SV banklee) —
    # dark green field, white spaced capitals.
    img = Image.new("RGB", (1024, 160), (10, 52, 30))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 80, "FIRST NATIONAL", _font(F_BOLD, 84), (245, 245, 245), spacing=10)
    img.save(OUT / "firstnational.png")

    # Street-name blade (Church x College junction, SV churchcollege) —
    # green board, white capitals.
    img = Image.new("RGB", (1024, 192), (10, 52, 30))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 96, "CHURCH ST", _font(F_BOLD, 104), (245, 245, 245), spacing=12)
    img.save(OUT / "street_sign_church.png")

    # Street-name blades (Spring x Townview junction, SV spring pano) —
    # same green board / white capitals pattern as Church St.
    for _fname, _label in (("street_sign_spring.png", "SPRING ST"),
                           ("street_sign_townview.png", "TOWNVIEW DR"),
                           ("street_sign_lee.png", "LEE ST"),
                           ("street_sign_thornton.png", "THORNTON TER")):
        img = Image.new("RGB", (1024, 192), (10, 52, 30))
        d = ImageDraw.Draw(img)
        _centered(d, 512, 96, _label, _font(F_BOLD, 104), (245, 245, 245), spacing=12)
        img.save(OUT / _fname)

    # Sports-complex entrance board (Wheeler/Ala-207 east fields, SV
    # wheeler207 yaw180 left) — dark board, white capitals, 2 round logos.
    img = Image.new("RGB", (1536, 288), (24, 26, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 1526, 278], outline=(245, 245, 245), width=6)
    _centered(d, 768, 118, "ROGERSVILLE SPORTS COMPLEX", _font(F_BOLD, 74),
              (245, 245, 245), spacing=4)
    _centered(d, 768, 208, "BALLFIELDS  •  COURTS", _font(F_BODY, 44),
              (190, 198, 210), spacing=8)
    for _lx in (120, 1416):
        d.ellipse([_lx - 62, 82, _lx + 62, 206], fill=(196, 38, 32),
                  outline=(245, 245, 245), width=6)
        _centered(d, _lx, 144, "R", _font(F_BOLD, 84), (245, 245, 245))
    img.save(OUT / "sports_sign.png")

    # Cemetery entrance board (US-72 x Civitan NW quadrant, SV civitan
    # yaw315: small brown sign, illegible in SV) — brown board, cream text.
    img = Image.new("RGB", (1024, 320), (92, 62, 32))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, 1010, 306], outline=(238, 231, 218), width=6)
    _centered(d, 512, 128, "CITY CEMETERY", _font(F_BOLD, 96), (238, 231, 218), spacing=8)
    img.save(OUT / "cemetery_sign.png")

    # Church signboard (US-72 x Civitan NE church lawn, SV civitan yaw45:
    # parody of the real name board on twin posts) — cream board, dark text.
    img = Image.new("RGB", (1536, 420), (238, 231, 218))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, 1522, 406], outline=(30, 30, 34), width=8)
    _centered(d, 768, 150, "FIRST COMMUNITY", _font(F_BOLD, 104), (30, 30, 34), spacing=8)  # parody
    _centered(d, 768, 278, "CHURCH", _font(F_BOLD, 104), (30, 30, 34), spacing=16)
    img.save(OUT / "church_sign.png")

    # DEAD END warning diamond (College x Cherry NW corner, SV cherrycoll
    # yaw270 readable from the junction pano) — yellow diamond inscribed
    # in the square canvas (corners never sampled: the mesh is a diamond
    # quad whose UVs sit at the inscribed-diamond points), black border,
    # upright DEAD / END lines.
    img = Image.new("RGB", (512, 512), (252, 209, 22))
    d = ImageDraw.Draw(img)
    _dia = [(256, 14), (498, 256), (256, 498), (14, 256)]
    d.polygon(_dia, fill=(252, 209, 22))
    d.line(_dia + [_dia[0]], fill=(16, 16, 18), width=14)
    _centered(d, 256, 208, "DEAD", _font(F_BOLD, 92), (16, 16, 18), spacing=6)
    _centered(d, 256, 308, "END", _font(F_BOLD, 92), (16, 16, 18), spacing=10)
    img.save(OUT / "deadend_sign.png")

    # Crossroad warning diamond (Turner x Hannah NE corner, SV
    # turnerlane yaw0) — orange diamond inscribed in the square canvas
    # (corners never sampled: diamond-quad mesh UVs sit at the inscribed
    # points), black border + black cross symbol.
    img = Image.new("RGB", (512, 512), (16, 16, 18))
    d = ImageDraw.Draw(img)
    _dia = [(256, 14), (498, 256), (256, 498), (14, 256)]
    d.polygon(_dia, fill=(232, 124, 26))
    d.line(_dia + [_dia[0]], fill=(16, 16, 18), width=14)
    d.rectangle([234, 176, 278, 336], fill=(16, 16, 18))
    d.rectangle([176, 234, 336, 278], fill=(16, 16, 18))
    img.save(OUT / "crossroad_sign.png")

    # Street-name blade (Turner x Hannah NE signpost, SV yaw0).
    img = Image.new("RGB", (1024, 192), (10, 52, 30))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 96, "HANNAH DR", _font(F_BOLD, 104), (245, 245, 245), spacing=12)
    img.save(OUT / "street_sign_hannah.png")

    # County-road blade (Turner Lindsey x Lauderdale Co. 92 SE corner,
    # SV tlnorth yaw90: blurred green blade, illegible in SV).
    img = Image.new("RGB", (1024, 192), (10, 52, 30))
    d = ImageDraw.Draw(img)
    _centered(d, 512, 96, "LAUDERDALE CO 92", _font(F_BOLD, 72), (245, 245, 245), spacing=6)
    img.save(OUT / "street_sign_co92.png")

    # Joe Wheeler State Park Resort entrance board (Lee St x US-72 west /
    # McLean Dr junction, SV swwest yaw180: large black board, cream text,
    # right arrow) — canvas 1536x460 matches the 6.0x1.8 m board (no stretch).
    img = Image.new("RGB", (1536, 460), (16, 16, 18))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, 1524, 448], outline=(238, 231, 218), width=6)
    _centered(d, 768, 150, "JOE WHEELER", _font(F_BOLD, 118), (245, 245, 245), spacing=10)
    _centered(d, 700, 312, "STATE PARK RESORT", _font(F_BOLD, 66), (238, 231, 218), spacing=6)
    # Right-pointing arrow (manual polygon; Arial arrow glyph unreliable).
    d.rectangle([1335, 296, 1435, 328], fill=(245, 245, 245))
    d.polygon([(1435, 282), (1500, 312), (1435, 342)], fill=(245, 245, 245))
    img.save(OUT / "jwsp_sign.png")

    print("wrote sign textures:", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()

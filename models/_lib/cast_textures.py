"""Ink-and-Watercolor Stylized 3D texture atlas generator (v4) for all 19 Rogersville cast members."""
from __future__ import annotations

import math
import os
import random
try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
except ImportError:
    Image = ImageDraw = ImageEnhance = ImageFilter = None

from cast_profiles import get_profile

MPFB_SKINS = "/workspace/eli-sculpted/dl/sys/skins/"

# Atlas UV regions in normalized [0..1] (u0, v0, u1, v1) with v=0 at bottom (OpenGL/glTF convention)
UV_REGIONS = {
    "skin":    (0.00, 0.50, 0.50, 1.00),
    "torso_f": (0.50, 0.75, 0.75, 1.00),
    "torso_b": (0.75, 0.75, 1.00, 1.00),
    "sleeve":  (0.50, 0.50, 0.75, 0.75),
    "shirt":   (0.75, 0.50, 1.00, 0.75),
    "pants":   (0.00, 0.25, 0.25, 0.50),
    "shoe":    (0.25, 0.25, 0.50, 0.50),
    "hair":    (0.50, 0.25, 0.75, 0.50),
    "cap":     (0.75, 0.25, 1.00, 0.50),
    "pack":    (0.00, 0.00, 0.25, 0.25),
    "glove":   (0.25, 0.00, 0.50, 0.25),
    "metal":   (0.50, 0.00, 0.75, 0.25),
    "extra":   (0.75, 0.00, 0.875, 0.25),
    "eye":     (0.875, 0.125, 1.00, 0.25),
}

SKIN_TEXTURES = {
    ("m", "light", "young"): "young_caucasian_male/young_lightskinned_male_diffuse.png",
    ("m", "light", "mid"):   "middleage_caucasian_male/middleage_lightskinned_male_diffuse.png",
    ("m", "light", "old"):   "old_caucasian_male/old_lightskinned_male_diffuse.png",
    ("f", "light", "young"): "young_caucasian_female/young_lightskinned_female_diffuse.png",
    ("f", "light", "mid"):   "middleage_caucasian_female/middleage_lightskinned_female_diffuse.png",
    ("f", "light", "old"):   "old_caucasian_female/old_lightskinned_female_diffuse.png",
    ("m", "tan",   "young"): "young_caucasian_male/young_lightskinned_male_diffuse2.png",
    ("m", "tan",   "mid"):   "middleage_caucasian_male/middleage_lightskinned_male_diffuse.png",
    ("m", "tan",   "old"):   "old_caucasian_male/old_lightskinned_male_diffuse.png",
    ("f", "tan",   "young"): "young_asian_female/young_asian_female_diffuse.png",
    ("f", "tan",   "mid"):   "middleage_asian_female/middleage_asian_female_diffuse.png",
    ("f", "tan",   "old"):   "old_caucasian_female/old_lightskinned_female_diffuse.png",
    ("m", "dark",  "young"): "young_african_male/young_african_male_diffuse.png",
    ("m", "dark",  "mid"):   "middleage_african_male/middleage_african_male_diffuse.png",
    ("m", "dark",  "old"):   "old_african_male/old_african_male_diffuse.png",
    ("f", "dark",  "young"): "young_african_female/young_african_female_diffuse.png",
    ("f", "dark",  "mid"):   "middleage_african_female/middleage_african_female_diffuse.png",
    ("f", "dark",  "old"):   "old_african_female/old_african_female_diffuse.png",
}

INK = (34, 27, 23)          # Warm sepia-charcoal ink (Rogersville Ink-and-Paint!)
INK_SOFT = (62, 50, 42)     # Soft secondary sketch ink
DIRT = (94, 76, 58)         # Warm Alabama red-clay / road dust grime


def _hex(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _mul(c: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(v * f))) for v in c)


def _blend(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(a[i] * (1.0 - t) + b[i] * t))) for i in range(3))


def _watercolor_base(size: int, base_col: tuple[int, int, int], rng: random.Random,
                     mottle: float = 0.14, weave: str = "canvas", grime_bottom: float = 0.22) -> Image.Image:
    """Create a rich Ink-and-Watercolor fabric tile with organic pigment wash, weave & weathering."""
    # Multi-scale watercolor wash via low-res random pigment blotches blurred & upscaled
    lo = 16
    wash_lo = Image.new("RGB", (lo, lo), base_col)
    px_lo = wash_lo.load()
    warm = _blend(base_col, (238, 218, 186), 0.18)
    cool = _blend(base_col, (46, 44, 52), 0.20)
    for y in range(lo):
        for x in range(lo):
            v = rng.uniform(-1.0, 1.0)
            c = _blend(base_col, warm if v > 0 else cool, abs(v) * mottle)
            px_lo[x, y] = c
    img = wash_lo.resize((size, size), Image.Resampling.BICUBIC)

    # Second medium-scale organic wash (water stains / wear)
    md = 48
    st_lo = Image.new("RGB", (md, md), (128, 128, 128))
    px_md = st_lo.load()
    for y in range(md):
        for x in range(md):
            d = rng.randint(-18, 18)
            px_md[x, y] = (128 + d, 128 + d, 128 + d)
    st = st_lo.resize((size, size), Image.Resampling.BICUBIC)

    px = img.load()
    px_s = st.load()
    for y in range(size):
        # Bottom-edge dust/grime gradient
        gf = max(0.0, (y / size - 0.62) / 0.38) * grime_bottom
        for x in range(size):
            r, g, b = px[x, y]
            delta = (px_s[x, y][0] - 128) * 0.55
            # Fabric weave texture
            if weave == "denim":
                # Diagonal twill weave
                w = (((x + y) % 4) - 1.5) * 3.5 + (rng.randint(-4, 4))
            elif weave == "canvas":
                w = ((x % 3 == 0) * -4 + (y % 3 == 0) * -3) + rng.randint(-4, 4)
            elif weave == "knit":
                w = (math.sin(x * 0.9) * 3.5 + math.cos(y * 0.7) * 3.5) + rng.randint(-3, 3)
            elif weave == "leather":
                w = rng.randint(-6, 6)
            else:
                w = rng.randint(-3, 3)
            r = max(0, min(255, int(r + delta + w)))
            g = max(0, min(255, int(g + delta + w)))
            b = max(0, min(255, int(b + delta + w)))
            if gf > 0.01:
                r, g, b = _blend((r, g, b), DIRT, gf)
            px[x, y] = (r, g, b)
    return img


def _draw_stitched_patch(dr: ImageDraw.ImageDraw, rect: tuple[int, int, int, int],
                         fill: tuple[int, int, int], rng: random.Random, cross_stitch: bool = True) -> None:
    """Draw a hand-inked, slightly weathered stitched cloth patch with cross-stitches."""
    x0, y0, x1, y1 = rect
    dr.rounded_rectangle(rect, radius=4, fill=fill, outline=INK, width=2)
    # Subtle inner watercolor shadow along bottom-right
    dr.line((x0 + 3, y1 - 2, x1 - 3, y1 - 2), fill=_mul(fill, 0.76), width=2)
    dr.line((x1 - 2, y0 + 3, x1 - 2, y1 - 3), fill=_mul(fill, 0.78), width=2)
    # Hand-inked cross-stitches along edges
    step = 11
    st_col = _blend(INK, (215, 200, 176), 0.35)
    for x in range(x0 + 6, x1 - 5, step):
        for yy in (y0, y1):
            if cross_stitch:
                dr.line((x - 3, yy - 3, x + 3, yy + 3), fill=st_col, width=1)
                dr.line((x - 3, yy + 3, x + 3, yy - 3), fill=st_col, width=1)
            else:
                dr.line((x, yy - 3, x, yy + 3), fill=st_col, width=1)
    for y in range(y0 + 6, y1 - 5, step):
        for xx in (x0, x1):
            if cross_stitch:
                dr.line((xx - 3, y - 3, xx + 3, y + 3), fill=st_col, width=1)
                dr.line((xx - 3, y + 3, xx + 3, y - 3), fill=st_col, width=1)
            else:
                dr.line((xx - 3, y, xx + 3, y), fill=st_col, width=1)


def _draw_crease_lines(dr: ImageDraw.ImageDraw, lines: list[tuple[int, int, int, int]],
                       color: tuple[int, int, int] = INK_SOFT, width: int = 2) -> None:
    for x0, y0, x1, y1 in lines:
        dr.line((x0, y0, x1, y1), fill=color, width=width)


def _draw_eye(spec: dict, s: int = 256) -> Image.Image:
    """High-detail expressive eye tile: crisp warm-white sclera, luminous radial iris & bright twin catchlights."""
    prof = get_profile(spec["id"])
    iris_col = _hex(prof.get("eye_color", "#6E492A"))
    iris_hi = _blend(iris_col, (250, 224, 175), 0.52)
    iris_dk = _mul(iris_col, 0.55)

    img = Image.new("RGB", (s, s), (246, 242, 236))
    dr = ImageDraw.Draw(img)
    cx, cy = s // 2, s // 2

    # Crisp dark limbal ring (compact r=0.20 so white sclera shows clearly inside MakeHuman eyelid opening!)
    r_iris = int(s * 0.20)
    dr.ellipse((cx - r_iris, cy - r_iris, cx + r_iris, cy + r_iris), fill=(36, 26, 20))

    # Luminous iris base
    r_in = int(s * 0.175)
    dr.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), fill=iris_col)

    # Radial iris fibers
    for k in range(28):
        a = (k / 28.0) * math.tau
        c_fib = iris_hi if k % 2 == 0 else iris_dk
        x0 = cx + int(math.cos(a) * r_in * 0.42)
        y0 = cy + int(math.sin(a) * r_in * 0.42)
        x1 = cx + int(math.cos(a) * r_in * 0.94)
        y1 = cy + int(math.sin(a) * r_in * 0.94)
        dr.line((x0, y0, x1, y1), fill=c_fib, width=2)

    # Warm translucent lower iris crescent
    dr.pieslice((cx - int(r_in * 0.85), cy - int(r_in * 0.85),
                 cx + int(r_in * 0.85), cy + int(r_in * 0.85)),
                start=20, end=160, fill=iris_hi)

    # Deep pupil
    r_pup = int(s * 0.088)
    dr.ellipse((cx - r_pup, cy - r_pup, cx + r_pup, cy + r_pup), fill=(14, 11, 10))

    # Bright twin specular catchlights
    r_c1 = max(5, int(s * 0.048))
    dr.ellipse((cx - int(s * 0.08) - r_c1, cy - int(s * 0.07) - r_c1,
                cx - int(s * 0.08) + r_c1, cy - int(s * 0.07) + r_c1), fill=(255, 254, 250))
    r_c2 = max(3, int(s * 0.024))
    dr.ellipse((cx + int(s * 0.07) - r_c2, cy + int(s * 0.06) - r_c2,
                cx + int(s * 0.07) + r_c2, cy + int(s * 0.06) + r_c2), fill=(250, 246, 238))
    return img


def _stylize_skin(spec: dict, size: int = 1024) -> Image.Image:
    """Warm, expressive Ink-and-Watercolor face aligned to exact measured MakeHuman UV (VC=0.4832, u=0.81..0.98)."""
    look = spec["look"]
    pal = spec["palette"]
    prof = get_profile(spec["id"])
    rng = random.Random(hash(spec["id"] + "_skin_v42"))

    key = (look.get("sex", "m"), look.get("skin", "light"), look.get("age", "young"))
    rel = SKIN_TEXTURES.get(key, "young_caucasian_male/young_lightskinned_male_diffuse.png")
    path = os.path.join(MPFB_SKINS, rel)
    if not os.path.exists(path):
        folder = os.path.dirname(path)
        if os.path.isdir(folder):
            pngs = sorted(f for f in os.listdir(folder) if f.endswith(".png") and "diffuse" in f)
            if pngs:
                path = os.path.join(folder, pngs[0])
        if not os.path.exists(path):
            path = os.path.join(MPFB_SKINS, "young_caucasian_male/young_lightskinned_male_diffuse.png")

    base = Image.open(path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    base = base.filter(ImageFilter.SMOOTH_MORE)
    base = ImageEnhance.Color(base).enhance(1.12)
    base = ImageEnhance.Contrast(base).enhance(1.05)

    target = _hex(pal["skin"])
    tint = Image.new("RGB", (size, size), target)
    img = Image.blend(base, tint, 0.22)
    dr = ImageDraw.Draw(img, "RGBA")

    S = size
    def px(u: float, v: float) -> tuple[int, int]:
        return (int(u * S), int((1.0 - v) * S))

    # EXACT measured MakeHuman face symmetry axis & vertical coordinates (u increases downward from forehead to chin!)
    VC = 0.4832

    hair_col = _hex(pal.get("hair", "#3E2C1E"))
    brow_col = _mul(hair_col, 0.72)
    skin_dk = _mul(target, 0.74)
    blush = _blend(target, (202, 102, 82), 0.34)
    lip_col = _blend(target, (168, 92, 84), 0.38)
    wrinkle_col = _mul(target, 0.68)

    # 1. Warm watercolor cheek & nose-bridge blush
    for sgn in (-1, 1):
        cx, cy = px(0.878, VC + sgn * 0.042)
        r = int(S * 0.018)
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*blush, 48))

    nx, ny = px(0.872, VC)
    dr.ellipse((nx - int(S * 0.010), ny - int(S * 0.008), nx + int(S * 0.010), ny + int(S * 0.008)),
               fill=(*blush, 38))

    # 2. Feathered multi-stroke eyebrows at EXACT brow ridge (u = 0.826..0.834, v = VC ± 0.012..0.044)!
    bstyle = prof.get("brow_style", "natural")
    for sgn in (-1, 1):
        if bstyle == "determined":
            p0 = (0.833, VC + sgn * 0.012)
            p1 = (0.826, VC + sgn * 0.028)
            p2 = (0.831, VC + sgn * 0.044)
            thick = 3.6
        elif bstyle == "stern":
            p0 = (0.835, VC + sgn * 0.011)
            p1 = (0.827, VC + sgn * 0.028)
            p2 = (0.830, VC + sgn * 0.045)
            thick = 4.2
        elif bstyle == "arched":
            p0 = (0.831, VC + sgn * 0.013)
            p1 = (0.823, VC + sgn * 0.029)
            p2 = (0.831, VC + sgn * 0.043)
            thick = 2.8
        elif bstyle == "soft":
            p0 = (0.831, VC + sgn * 0.014)
            p1 = (0.826, VC + sgn * 0.028)
            p2 = (0.831, VC + sgn * 0.042)
            thick = 2.8
        elif bstyle == "heavy":
            p0 = (0.834, VC + sgn * 0.011)
            p1 = (0.826, VC + sgn * 0.028)
            p2 = (0.831, VC + sgn * 0.046)
            thick = 4.8
        else:
            p0 = (0.832, VC + sgn * 0.012)
            p1 = (0.826, VC + sgn * 0.028)
            p2 = (0.831, VC + sgn * 0.044)
            thick = 3.4

        dr.line([px(*p0), px(*p1), px(*p2)], fill=(*brow_col, 175), width=max(2, int(thick * S / 512)))
        for k in range(14):
            t = k / 13.0
            u = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            v = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            dr.line((px(u + 0.002, v), px(u - 0.003, v + sgn * 0.004)),
                    fill=(*_mul(brow_col, rng.uniform(0.75, 1.12)), 215),
                    width=max(1, int(1.4 * S / 512)))

        # Crisp subtle upper lashline & eyelid crease right at u = 0.838..0.843!
        dr.line([px(0.842, VC + sgn * 0.018), px(0.838, VC + sgn * 0.030), px(0.842, VC + sgn * 0.041)],
                fill=(*INK, 175), width=max(2, int(1.8 * S / 512)))

    # 3. Subtle nose bridge & nostril shading (u = 0.855..0.878)
    dr.line([px(0.854, VC + 0.005), px(0.872, VC + 0.006)], fill=(*skin_dk, 75), width=max(1, int(1.6 * S / 512)))

    # 4. Natural clean lips at EXACT mouth position (u = 0.910..0.922, v = VC ± 0.018) — ZERO dark smudges!
    dr.polygon([px(0.908, VC - 0.012), px(0.907, VC), px(0.908, VC + 0.012),
                px(0.912, VC + 0.018), px(0.921, VC), px(0.912, VC - 0.018)],
               fill=(*lip_col, 120))
    dr.line([px(0.911, VC - 0.017), px(0.914, VC), px(0.911, VC + 0.017)],
            fill=(*_mul(lip_col, 0.75), 140), width=max(1, int(1.6 * S / 512)))

    # 5. Subtle warm freckles across nose bridge & cheeks (u = 0.866..0.888, v = VC ± 0.050)!
    if prof.get("freckles"):
        fcol = _blend(target, (142, 86, 56), 0.36)
        for _ in range(24):
            u = rng.uniform(0.866, 0.888)
            v = VC + rng.uniform(-0.048, 0.048)
            fx, fy = px(u, v)
            rr = rng.randint(1, max(2, int(1.8 * S / 512)))
            dr.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), fill=(*fcol, rng.randint(70, 125)))

    # 6. Weathered age lines / crow's feet / forehead creases (for older NPCs)
    wr = float(prof.get("wrinkles", 0.0))
    if wr > 0.12:
        alpha = int(min(165, 70 + wr * 105))
        for off in (0.812, 0.819):
            dr.line([px(off, VC - 0.032), px(off - 0.002, VC), px(off, VC + 0.032)],
                    fill=(*wrinkle_col, alpha), width=max(1, int(1.6 * S / 512)))
        for sgn in (-1, 1):
            dr.line([px(0.849, VC + sgn * 0.020), px(0.852, VC + sgn * 0.031), px(0.848, VC + sgn * 0.042)],
                    fill=(*wrinkle_col, alpha), width=max(1, int(1.6 * S / 512)))
            dr.line([px(0.884, VC + sgn * 0.018), px(0.908, VC + sgn * 0.026)],
                    fill=(*wrinkle_col, alpha), width=max(1, int(1.6 * S / 512)))

    # 7. Character scar (on cheekbone!)
    if prof.get("scar"):
        scol = _blend(target, (150, 78, 70), 0.45)
        dr.line([px(0.864, VC + 0.034), px(0.888, VC + 0.048)], fill=(*scol, 175), width=max(2, int(2.2 * S / 512)))

    # 8. Textured stubble / goatee / full beard at EXACT jaw/chin (u = 0.900..0.985, v = VC ± 0.056)!
    beard = prof.get("beard")
    if beard:
        bcol = _hex(pal.get("hair", "#3E2C1E"))
        if beard in ("grey_full", "grey_stubble"):
            bcol = _blend(bcol, (186, 182, 174), 0.56)
        if beard in ("stubble", "grey_stubble"):
            n_hairs, alpha = 260, 115
            u0, u1, dv_max = 0.905, 0.975, 0.052
        elif beard == "goatee":
            n_hairs, alpha = 240, 180
            u0, u1, dv_max = 0.902, 0.972, 0.024
        else:  # full / grey_full
            dr.ellipse((px(0.902, VC + 0.056)[0], px(0.902, VC + 0.056)[1],
                        px(0.982, VC - 0.056)[0], px(0.982, VC - 0.056)[1]),
                       fill=(*bcol, 135))
            n_hairs, alpha = 680, 205
            u0, u1, dv_max = 0.898, 0.984, 0.058

        for _ in range(n_hairs):
            u = rng.uniform(u0, u1)
            v = VC + rng.uniform(-dv_max, dv_max)
            # Keep lips clean!
            if 0.905 < u < 0.924 and abs(v - VC) < 0.019:
                continue
            p_a = px(u, v)
            p_b = px(u + rng.uniform(0.004, 0.008), v + rng.uniform(-0.002, 0.002))
            c = _mul(bcol, rng.uniform(0.74, 1.16))
            dr.line((p_a, p_b), fill=(*c, alpha), width=max(1, int(1.5 * S / 512)))

    return img.convert("RGB")


def _draw_shirt(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    pal = spec["palette"]
    col = _hex(pal.get("shirt", pal.get("jacket", "#DDD5C4")))
    img = _watercolor_base(s, col, rng, mottle=0.14, weave="knit", grime_bottom=0.18)
    dr = ImageDraw.Draw(img)

    # Crew-neck ribbed collar shading + subtle vertical chest drape folds
    dr.arc((int(s * 0.28), -int(s * 0.10), int(s * 0.72), int(s * 0.18)),
           start=0, end=180, fill=INK, width=4)
    dr.arc((int(s * 0.30), -int(s * 0.08), int(s * 0.70), int(s * 0.16)),
           start=0, end=180, fill=_mul(col, 0.76), width=5)
    # Soft hand-inked shirt drape creases
    _draw_crease_lines(dr, [
        (int(s * 0.34), int(s * 0.26), int(s * 0.38), int(s * 0.62)),
        (int(s * 0.64), int(s * 0.30), int(s * 0.60), int(s * 0.68)),
        (int(s * 0.44), int(s * 0.72), int(s * 0.56), int(s * 0.76)),
    ], color=_mul(col, 0.72), width=3)
    return img


def _draw_torso_front(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    cid = spec["id"]
    pal = spec["palette"]
    look = spec["look"]
    prof = get_profile(cid)
    jcol = _hex(pal["jacket"])
    acol = _hex(pal["accent"])
    scol = _hex(pal.get("shirt", "#DDD5C4"))

    img = _watercolor_base(s, jcol, rng, mottle=0.18, weave="canvas", grime_bottom=0.26)
    dr = ImageDraw.Draw(img)

    # Rider B Flannel plaid pattern!
    if cid == "rider-b-flannel":
        plaid_dk = _mul(jcol, 0.42)
        plaid_lt = _blend(jcol, acol, 0.45)
        for k in range(0, s, 44):
            dr.rectangle((k, 0, k + 14, s), fill=plaid_dk)
            dr.rectangle((0, k, s, k + 14), fill=plaid_dk)
            dr.line((k + 24, 0, k + 24, s), fill=plaid_lt, width=3)
            dr.line((0, k + 24, s, k + 24), fill=plaid_lt, width=3)
        img = Image.blend(img, _watercolor_base(s, jcol, rng, mottle=0.16, weave="canvas"), 0.25)
        dr = ImageDraw.Draw(img)

    # Raider 01 / Night Raiders: authentic Rogersville scavenger patchwork jacket (matches raider-ref-sheet!)
    if cid.startswith("raider-"):
        sage = (122, 133, 101)
        rust = (164, 92, 58)
        cream = (210, 198, 174)
        char = (62, 60, 56)
        _draw_stitched_patch(dr, (int(s * 0.08), int(s * 0.14), int(s * 0.36), int(s * 0.40)), rust, rng)
        _draw_stitched_patch(dr, (int(s * 0.64), int(s * 0.18), int(s * 0.92), int(s * 0.44)), sage, rng)
        _draw_stitched_patch(dr, (int(s * 0.10), int(s * 0.50), int(s * 0.38), int(s * 0.80)), sage, rng)
        _draw_stitched_patch(dr, (int(s * 0.62), int(s * 0.52), int(s * 0.90), int(s * 0.82)), rust, rng)
        _draw_stitched_patch(dr, (int(s * 0.16), int(s * 0.38), int(s * 0.34), int(s * 0.52)), cream, rng)
        _draw_stitched_patch(dr, (int(s * 0.68), int(s * 0.42), int(s * 0.88), int(s * 0.58)), char, rng)

    # Eli & courier/workwear jackets: signature rust shoulder yoke + sage trim + chest pockets + patches!
    else:
        # Contrasting shoulder yoke panel (matches Eli player-model-ref-sheet!)
        dr.rectangle((0, 0, s, int(s * 0.22)), fill=acol)
        dr.line((0, int(s * 0.22), s, int(s * 0.22)), fill=INK, width=4)
        # Double-stitched yoke seam
        for x in range(8, s - 8, 14):
            dr.line((x, int(s * 0.20), x + 6, int(s * 0.20)), fill=_mul(acol, 0.55), width=2)

        # Chest flap pockets with brass snap buttons
        for px0 in (int(s * 0.10), int(s * 0.64)):
            px1 = px0 + int(s * 0.24)
            py0, py1 = int(s * 0.28), int(s * 0.48)
            dr.rounded_rectangle((px0, py0, px1, py1), radius=6, fill=_mul(jcol, 0.92), outline=INK, width=3)
            dr.polygon([(px0, py0), (px1, py0), (px1, py0 + int(s * 0.06)),
                        ((px0 + px1) // 2, py0 + int(s * 0.09)), (px0, py0 + int(s * 0.06))],
                       fill=acol, outline=INK)
            # Brass snap button
            bx, by = (px0 + px1) // 2, py0 + int(s * 0.06)
            dr.ellipse((bx - 4, by - 4, bx + 4, by + 4), fill=(212, 178, 118), outline=INK, width=1)

        # Lower hand-warmer welt pockets + stitched repair patch
        for px0 in (int(s * 0.10), int(s * 0.66)):
            dr.line((px0, int(s * 0.64), px0 + int(s * 0.22), int(s * 0.78)), fill=INK, width=4)
            dr.line((px0 + 4, int(s * 0.64), px0 + int(s * 0.22) + 4, int(s * 0.78)), fill=_mul(jcol, 0.72), width=3)
        _draw_stitched_patch(dr, (int(s * 0.68), int(s * 0.54), int(s * 0.86), int(s * 0.66)),
                             _blend(jcol, (232, 222, 198), 0.45), rng, cross_stitch=True)

    # Open jacket center placket & crisp ink lapel edges vs closed zipper/buttons
    if prof.get("jacket_open"):
        dr.rectangle((int(s * 0.40), 0, int(s * 0.60), s), fill=scol)
        for lx in (int(s * 0.40), int(s * 0.60)):
            dr.line((lx, 0, lx, s), fill=INK, width=5)
            dr.line((lx + (6 if lx > s // 2 else -6), 0, lx + (6 if lx > s // 2 else -6), s),
                    fill=_mul(jcol, 0.70), width=2)
    else:
        dr.line((s // 2, 0, s // 2, s), fill=INK, width=4)
        for y in range(int(s * 0.14), int(s * 0.88), int(s * 0.12)):
            dr.ellipse((s // 2 - 5, y - 5, s // 2 + 5, y + 5), fill=(198, 174, 132), outline=INK, width=2)

    # Bottom weathered hem band (sage/accent trim on Eli!)
    hem_col = _hex(pal.get("pack", pal["accent"])) if cid == "rider-a-slate" else _mul(jcol, 0.82)
    dr.rectangle((0, int(s * 0.88), s, s), fill=hem_col)
    dr.line((0, int(s * 0.88), s, int(s * 0.88)), fill=INK, width=4)

    # Hand-inked organic cloth creases
    _draw_crease_lines(dr, [
        (int(s * 0.16), int(s * 0.56), int(s * 0.34), int(s * 0.62)),
        (int(s * 0.68), int(s * 0.74), int(s * 0.84), int(s * 0.82)),
        (int(s * 0.22), int(s * 0.80), int(s * 0.36), int(s * 0.86)),
    ], color=INK_SOFT, width=2)
    return img


def _draw_torso_back(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    cid = spec["id"]
    pal = spec["palette"]
    jcol = _hex(pal["jacket"])
    acol = _hex(pal["accent"])
    img = _watercolor_base(s, jcol, rng, mottle=0.18, weave="canvas", grime_bottom=0.26)
    dr = ImageDraw.Draw(img)

    if cid.startswith("raider-"):
        # Authentic muted cream & sage canvas panels for Raider hood & back (matches raider-ref-sheet!)
        dr.rectangle((0, 0, s // 2, s), fill=(218, 206, 182))
        dr.rectangle((s // 2, 0, s, s), fill=(128, 136, 106))
        dr.line((s // 2, 0, s // 2, s), fill=INK, width=4)
        _draw_stitched_patch(dr, (int(s * 0.10), int(s * 0.58), int(s * 0.42), int(s * 0.84)), (168, 92, 58), rng)
        _draw_stitched_patch(dr, (int(s * 0.58), int(s * 0.20), int(s * 0.88), int(s * 0.46)), (204, 192, 168), rng)
    else:
        dr.rectangle((0, 0, s, int(s * 0.22)), fill=acol)
        dr.line((0, int(s * 0.22), s, int(s * 0.22)), fill=INK, width=4)
        # Vertical princess/workwear back seams
        for sx in (int(s * 0.28), int(s * 0.72)):
            dr.line((sx, int(s * 0.22), sx, int(s * 0.88)), fill=INK_SOFT, width=3)
        hem_col = _hex(pal.get("pack", pal["accent"])) if cid == "rider-a-slate" else _mul(jcol, 0.82)
        dr.rectangle((0, int(s * 0.88), s, s), fill=hem_col)
        dr.line((0, int(s * 0.88), s, int(s * 0.88)), fill=INK, width=4)

    return img


def _draw_sleeve(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    cid = spec["id"]
    pal = spec["palette"]
    jcol = _hex(pal["jacket"])
    acol = _hex(pal["accent"])
    img = _watercolor_base(s, jcol, rng, mottle=0.18, weave="canvas", grime_bottom=0.22)
    dr = ImageDraw.Draw(img)

    # Shoulder rust/accent cap at u=0..0.16, weathered cuff with brass button at u=0.84..1.0!
    dr.rectangle((0, 0, int(s * 0.16), s), fill=acol)
    dr.line((int(s * 0.16), 0, int(s * 0.16), s), fill=INK, width=4)

    # Stitched elbow/forearm patch (iconic detail on Eli & Raider 01 ref sheets!)
    p_col = (158, 92, 60) if cid.startswith("raider-") else _blend(jcol, (236, 226, 204), 0.42)
    _draw_stitched_patch(dr, (int(s * 0.44), int(s * 0.28), int(s * 0.68), int(s * 0.68)), p_col, rng)

    # Weathered cuff band + snap button
    cuff_col = acol if cid in ("rider-a-slate", "raider-night") else _mul(jcol, 0.78)
    dr.rectangle((int(s * 0.84), 0, s, s), fill=cuff_col)
    dr.line((int(s * 0.84), 0, int(s * 0.84), s), fill=INK, width=4)
    dr.ellipse((int(s * 0.90) - 6, int(s * 0.50) - 6, int(s * 0.90) + 6, int(s * 0.50) + 6),
               fill=(206, 174, 118), outline=INK, width=2)

    # Hand-inked elbow bend creases
    _draw_crease_lines(dr, [
        (int(s * 0.42), int(s * 0.12), int(s * 0.48), int(s * 0.44)),
        (int(s * 0.52), int(s * 0.58), int(s * 0.58), int(s * 0.88)),
        (int(s * 0.74), int(s * 0.20), int(s * 0.80), int(s * 0.76)),
    ], color=INK_SOFT, width=3)
    return img


def _draw_pants(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    cid = spec["id"]
    pal = spec["palette"]
    pcol = _hex(pal["pants"])
    img = _watercolor_base(s, pcol, rng, mottle=0.18, weave="denim", grime_bottom=0.34)
    dr = ImageDraw.Draw(img)

    # Subtle faded thigh/knee denim wash
    fade = _blend(pcol, (220, 212, 198), 0.24)
    for cx in (int(s * 0.26), int(s * 0.74)):
        dr.ellipse((cx - int(s * 0.14), int(s * 0.34), cx + int(s * 0.14), int(s * 0.60)), fill=fade)

    # Outer leg seam + pocket stitching
    for sx in (int(s * 0.06), int(s * 0.50), int(s * 0.94)):
        dr.line((sx, 0, sx, s), fill=INK_SOFT, width=3)

    # Hip pockets + fly
    dr.arc((int(s * 0.04), -int(s * 0.04), int(s * 0.28), int(s * 0.20)), start=0, end=120, fill=INK, width=3)
    dr.arc((int(s * 0.72), -int(s * 0.04), int(s * 0.96), int(s * 0.20)), start=60, end=180, fill=INK, width=3)

    # Weathered knee repair patch / skate scuff (matches Eli & Raider ref sheets!)
    patch_col = _blend(pcol, (164, 152, 134), 0.42)
    _draw_stitched_patch(dr, (int(s * 0.16), int(s * 0.44), int(s * 0.36), int(s * 0.58)), patch_col, rng)
    _draw_stitched_patch(dr, (int(s * 0.66), int(s * 0.48), int(s * 0.84), int(s * 0.60)), _mul(pcol, 0.82), rng)

    # Hand-inked knee & stacked ankle crease lines
    _draw_crease_lines(dr, [
        (int(s * 0.12), int(s * 0.42), int(s * 0.40), int(s * 0.45)),
        (int(s * 0.14), int(s * 0.54), int(s * 0.38), int(s * 0.52)),
        (int(s * 0.60), int(s * 0.44), int(s * 0.88), int(s * 0.47)),
        (int(s * 0.10), int(s * 0.84), int(s * 0.42), int(s * 0.87)),
        (int(s * 0.58), int(s * 0.84), int(s * 0.90), int(s * 0.87)),
    ], color=INK, width=3)

    # Rolled/cuffed denim hem band at bottom (matches Eli!)
    cuff = _blend(pcol, (215, 206, 190), 0.28) if not cid.startswith("raider-") else _mul(pcol, 0.72)
    dr.rectangle((0, int(s * 0.91), s, s), fill=cuff)
    dr.line((0, int(s * 0.91), s, int(s * 0.91)), fill=INK, width=4)
    return img


def _draw_shoe(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    pal = spec["palette"]
    is_boot = spec["look"].get("shoes") == "boot"
    scol = _hex(pal.get("shoes", "#8C7B68"))
    acol = _hex(pal.get("accent", "#C05A32"))
    img = _watercolor_base(s, scol, rng, mottle=0.14, weave="leather" if is_boot else "canvas", grime_bottom=0.30)
    dr = ImageDraw.Draw(img)

    if is_boot:
        # Rugged weathered combat/work boot with dark lug outsole, leather panels & lace eyelets
        dr.rectangle((0, int(s * 0.74), s, s), fill=(42, 34, 28))
        dr.line((0, int(s * 0.74), s, int(s * 0.74)), fill=INK, width=5)
        for y in range(int(s * 0.14), int(s * 0.56), int(s * 0.09)):
            dr.line((int(s * 0.34), y, int(s * 0.66), y + 10), fill=(198, 178, 146), width=4)
            dr.ellipse((int(s * 0.30), y - 4, int(s * 0.38), y + 4), fill=(168, 140, 96), outline=INK, width=2)
            dr.ellipse((int(s * 0.62), y - 4, int(s * 0.70), y + 4), fill=(168, 140, 96), outline=INK, width=2)
    else:
        # Classic Rogersville skate sneaker (cream rubber sole + foxing stripe + rust/sage side panels + laces!)
        cream = (232, 224, 206)
        dr.rectangle((0, int(s * 0.70), s, s), fill=cream)
        dr.line((0, int(s * 0.70), s, int(s * 0.70)), fill=INK, width=5)
        dr.line((0, int(s * 0.80), s, int(s * 0.80)), fill=acol, width=5)
        # Side canvas panel accent
        dr.polygon([(int(s * 0.10), int(s * 0.42)), (int(s * 0.44), int(s * 0.32)),
                    (int(s * 0.56), int(s * 0.68)), (int(s * 0.10), int(s * 0.68))],
                   fill=acol, outline=INK)
        # Crossed skate laces
        for y in range(int(s * 0.16), int(s * 0.52), int(s * 0.09)):
            dr.line((int(s * 0.34), y, int(s * 0.66), y + 12), fill=cream, width=5)
            dr.line((int(s * 0.66), y, int(s * 0.34), y + 12), fill=cream, width=5)
    return img


def _draw_hair(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    pal = spec["palette"]
    hcol = _hex(pal.get("hair", "#3E2C1E"))
    img = _watercolor_base(s, hcol, rng, mottle=0.14, weave="none", grime_bottom=0.0)
    dr = ImageDraw.Draw(img)
    # Rich directional painted hair strand highlights & deep shadow grooves
    for _ in range(180):
        x = rng.randint(0, s - 1)
        t = rng.uniform(0.60, 1.38)
        c = _mul(hcol, t)
        w = rng.randint(2, 5)
        dr.line((x, 0, x + rng.randint(-12, 12), s), fill=c, width=w)
    return img


def _draw_cap(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    pal = spec["palette"]
    look = spec["look"]
    ccol = _hex(pal.get("cap", pal.get("accent", "#7A8565")))
    img = _watercolor_base(s, ccol, rng, mottle=0.15, weave="canvas", grime_bottom=0.10)
    dr = ImageDraw.Draw(img)

    if look.get("cap") == "trucker":
        # Cylindrical cap layout: centered cream front panel + rust Rogersville water-tower emblem!
        cream = (232, 223, 202)
        dr.rounded_rectangle((int(s * 0.35), int(s * 0.16), int(s * 0.65), int(s * 0.72)),
                             radius=24, fill=cream, outline=INK, width=5)
        # Rust patch emblem
        dr.rounded_rectangle((int(s * 0.43), int(s * 0.34), int(s * 0.57), int(s * 0.56)),
                             radius=8, fill=_hex(pal["accent"]), outline=INK, width=4)
        # Clean visor zone below y=0.74 (pure weathered olive/sage + double visor stitch!)
        dr.line((0, int(s * 0.74), s, int(s * 0.74)), fill=INK, width=4)
        dr.line((0, int(s * 0.82), s, int(s * 0.82)), fill=_mul(ccol, 0.72), width=2)
        dr.line((0, int(s * 0.90), s, int(s * 0.90)), fill=_mul(ccol, 0.72), width=2)
    elif look.get("cap") == "beanie":
        # Knit ribbed beanie texture
        for x in range(0, s, 14):
            dr.line((x, 0, x, s), fill=_mul(ccol, 0.74), width=4)
        dr.rectangle((0, int(s * 0.72), s, s), fill=_mul(ccol, 0.86))
        dr.line((0, int(s * 0.72), s, int(s * 0.72)), fill=INK, width=4)
    return img


def _draw_pack(spec: dict, rng: random.Random, s: int = 512) -> Image.Image:
    cid = spec["id"]
    pal = spec["palette"]
    pcol = _hex(pal.get("pack", "#7A8565"))
    acol = _hex(pal.get("accent", "#C05A32"))
    cream = (224, 214, 192)
    img = _watercolor_base(s, pcol, rng, mottle=0.18, weave="canvas", grime_bottom=0.25)
    dr = ImageDraw.Draw(img)

    if cid == "rider-a-slate":
        # Eli's iconic cream canvas top rucksack + sage ripstop lower pouch + dual leather straps!
        dr.rectangle((0, 0, s, int(s * 0.62)), fill=cream)
        dr.line((0, int(s * 0.62), s, int(s * 0.62)), fill=INK, width=5)
        for sx in (int(s * 0.28), int(s * 0.72)):
            dr.rectangle((sx - 14, 0, sx + 14, s), fill=(116, 78, 52), outline=INK, width=3)
            dr.rectangle((sx - 18, int(s * 0.44), sx + 18, int(s * 0.52)), fill=(192, 162, 112), outline=INK, width=3)
    elif cid.startswith("raider-"):
        # Raider 01's weathered sage rucksack with rust Rogersville center patch & leather straps!
        _draw_stitched_patch(dr, (int(s * 0.18), int(s * 0.18), int(s * 0.82), int(s * 0.76)), acol, rng)
        for sx in (int(s * 0.26), int(s * 0.74)):
            dr.rectangle((sx - 12, 0, sx + 12, s), fill=(96, 68, 48), outline=INK, width=3)
    else:
        dr.rounded_rectangle((int(s * 0.12), int(s * 0.14), int(s * 0.88), int(s * 0.86)),
                             radius=16, fill=_mul(pcol, 0.90), outline=INK, width=4)
        for sx in (int(s * 0.28), int(s * 0.72)):
            dr.rectangle((sx - 12, 0, sx + 12, s), fill=(104, 74, 52), outline=INK, width=3)
    return img


def generate_atlas(spec: dict, out_path: str, high_res: bool = False) -> str:
    """Generate the Stage-1 Ink-and-Watercolor atlas (2048x2048 when high_res=True for Cycles baking)."""
    S = 2048 if high_res else 1024
    tile = S // 4
    rng = random.Random(hash(spec["id"] + "_atlas_v4"))
    pal = spec["palette"]
    atlas = Image.new("RGB", (S, S), (128, 128, 128))

    def paste_region(name: str, img: Image.Image) -> None:
        u0, v0, u1, v1 = UV_REGIONS[name]
        x0, x1 = int(round(u0 * S)), int(round(u1 * S))
        y0, y1 = int(round((1.0 - v1) * S)), int(round((1.0 - v0) * S))
        atlas.paste(img.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS), (x0, y0))

    paste_region("skin",    _stylize_skin(spec, S // 2))
    paste_region("torso_f", _draw_torso_front(spec, rng, tile))
    paste_region("torso_b", _draw_torso_back(spec, rng, tile))
    paste_region("sleeve",  _draw_sleeve(spec, rng, tile))
    paste_region("shirt",   _draw_shirt(spec, rng, tile))
    paste_region("pants",   _draw_pants(spec, rng, tile))
    paste_region("shoe",    _draw_shoe(spec, rng, tile))
    paste_region("hair",    _draw_hair(spec, rng, tile))
    paste_region("cap",     _draw_cap(spec, rng, tile))
    paste_region("pack",    _draw_pack(spec, rng, tile))

    # Glove / leather strap tile
    glove_col = _hex(pal.get("gloves", "#3A3632"))
    paste_region("glove", _watercolor_base(tile, glove_col, rng, mottle=0.14, weave="leather", grime_bottom=0.15))

    # Weathered steel / radio metal tile
    metal_col = _hex(pal.get("metal", "#5A5652"))
    m_img = _watercolor_base(tile, metal_col, rng, mottle=0.18, weave="none", grime_bottom=0.20)
    mdr = ImageDraw.Draw(m_img)
    mdr.rectangle((int(tile * 0.20), int(tile * 0.16), int(tile * 0.80), int(tile * 0.84)),
                  outline=INK, width=4)
    for y in range(int(tile * 0.28), int(tile * 0.72), int(tile * 0.10)):
        mdr.line((int(tile * 0.30), y, int(tile * 0.70), y), fill=INK, width=3)
    paste_region("metal", m_img)

    # Extra tile (scarf, belt, bedroll, apron, toolbelt)
    extra_col = _hex(pal.get("accent", "#C05A32"))
    e_img = _watercolor_base(tile, extra_col, rng, mottle=0.18, weave="canvas", grime_bottom=0.18)
    edr = ImageDraw.Draw(e_img)
    for y in range(int(tile * 0.15), int(tile * 0.85), int(tile * 0.16)):
        edr.line((0, y, tile, y + 12), fill=_mul(extra_col, 0.72), width=4)
    paste_region("extra", e_img)

    paste_region("eye", _draw_eye(spec, tile // 2))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if high_res:
        atlas.save(out_path, "PNG")
    else:
        q = atlas.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        q.save(out_path, "PNG", optimize=True)
    return out_path

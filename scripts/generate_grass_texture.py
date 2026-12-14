"""Generate the tileable ground-grass texture (assets/textures/grass_ground.png).

Multi-octave periodic value noise (numpy) mixing deep green / summer green /
dry yellow-green / rare earth brown, matching the mottled summer grass in
Street View along Turner Lindsey. Tileable: every octave grid wraps.
Re-running overwrites the PNG deterministically (fixed seed).
"""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures" / "grass_ground.png"
SIZE = 2048


def periodic_upsample(grid: np.ndarray, size: int) -> np.ndarray:
    """Bilinear-upsample a small periodic grid to size x size (wraps at edges)."""
    n = grid.shape[0]
    idx = np.arange(size) * n / size
    i0 = idx.astype(int) % n
    i1 = (i0 + 1) % n
    frac_row = (idx - np.floor(idx))[None, :]          # x interpolation weights
    tmp = grid[:, i0] * (1 - frac_row) + grid[:, i1] * frac_row
    frac_col = (idx - np.floor(idx))[:, None]          # y interpolation weights
    return tmp[i0] * (1 - frac_col) + tmp[i1] * frac_col


def main() -> None:
    rng = np.random.default_rng(20261210)
    large = periodic_upsample(rng.random((6, 6)), SIZE)      # ~340px mottled patches
    medium = periodic_upsample(rng.random((24, 24)), SIZE)   # ~85px patches
    fine = periodic_upsample(rng.random((192, 192)), SIZE)   # ~11px grain
    moist = periodic_upsample(rng.random((8, 8)), SIZE)      # ~256px moist patches

    deep = np.array([84, 104, 58], float)
    summer = np.array([112, 126, 72], float)
    dry = np.array([148, 144, 90], float)
    earth = np.array([126, 108, 76], float)

    t = np.clip(0.65 * large + 0.35 * medium, 0, 1)
    img = np.zeros((SIZE, SIZE, 3))
    # deep -> summer -> dry ramp by large-patch value
    for lo, hi, c0, c1 in ((0.0, 0.45, deep, summer), (0.45, 0.8, summer, dry), (0.8, 1.01, dry, dry)):
        m = (t >= lo) & (t < hi)
        f = np.clip((t - lo) / max(hi - lo, 1e-6), 0, 1)[..., None]
        img[m] = (c0[None, :] * (1 - f[m]) + c1[None, :] * f[m])
    # rare earth-brown patches where medium noise peaks
    m = medium > 0.93
    img[m] = img[m] * 0.35 + earth * 0.65
    # subtle darker moist patches: blend toward deep green where moist peaks
    moist_m = np.clip((moist - 0.62) / 0.38, 0, 1)[..., None]
    img = img * (1 - 0.22 * moist_m) + deep[None, None, :] * (0.22 * moist_m)
    # fine grain brightness
    img *= (0.88 + 0.24 * fine)[..., None]
    # sparse litter flecks (~0.5% area): tiny brown/tan dot clusters.
    # Coordinates wrap modulo SIZE so clusters crossing an edge stay tileable.
    litter = np.array([[138, 110, 64], [160, 132, 82], [112, 88, 52], [172, 148, 96]], float)
    for _ in range(1600):
        cx, cy = int(rng.integers(0, SIZE)), int(rng.integers(0, SIZE))
        for _dot in range(int(rng.integers(3, 8))):
            x = (cx + int(rng.integers(-6, 7))) % SIZE
            y = (cy + int(rng.integers(-6, 7))) % SIZE
            w = int(rng.integers(1, 4))
            h = 2 if rng.random() < 0.3 else 1
            col = litter[int(rng.integers(0, len(litter)))]
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    img[yy % SIZE, xx % SIZE] = col
    # fine per-pixel speckle (±12, same offset all channels)
    img += rng.integers(-12, 13, size=(SIZE, SIZE, 1))

    out = np.clip(img, 0, 255).astype(np.uint8)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(OUT, optimize=True)
    print("wrote", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()

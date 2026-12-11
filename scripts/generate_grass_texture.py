"""Generate the tileable ground-grass texture (assets/textures/grass_ground.png).

Multi-octave periodic value noise (numpy) mixing deep green / summer green /
dry yellow-green / rare earth brown, matching the mottled summer grass in
Street View along Turner Lindsey. Tileable: every octave grid wraps.
Re-running overwrites the PNG deterministically (fixed seed).
"""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world")
OUT = ROOT / "assets" / "textures" / "grass_ground.png"
SIZE = 1024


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
    large = periodic_upsample(rng.random((6, 6)), SIZE)      # ~170px patches
    medium = periodic_upsample(rng.random((24, 24)), SIZE)   # ~43px patches
    fine = periodic_upsample(rng.random((96, 96)), SIZE)     # ~11px grain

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
    # fine grain brightness + speckle
    img *= (0.88 + 0.24 * fine)[..., None]
    spk = rng.random((SIZE, SIZE))
    img[spk > 0.995] *= 1.25
    img[spk < 0.005] *= 0.7

    out = np.clip(img, 0, 255).astype(np.uint8)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(OUT, optimize=True)
    print("wrote", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()

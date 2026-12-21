"""Texturas v2 del lote 05 (Claude B3, PC-2): talud de pasto seco y pasto de camellon, derivadas de T_pasto_cc0 (CC0, ya en lote_02).
python3 texturas_lote05b.py <pasto_cc0_dir> <texturas_lote05>
"""
import sys
import numpy as np
from PIL import Image

PAS, TEX = sys.argv[1:3]
exec(open(__file__.replace("texturas_lote05b.py", "texturas_lote05.py")).read().split("# ----------------------------------------------------------------- lineas de pintura")[0].replace("TEX, DEC = sys.argv[1:3]", ""))


def lerp(a, b, t):
    return a + (b - a) * t[..., None]


def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


bc = np.asarray(Image.open(f"{PAS}/T_pasto_cc0_BC.png").convert("RGB")).astype(float) / 255
N = bc.shape[0]
L = bc @ np.array([0.3, 0.59, 0.11])
Ld = (L - L.mean()) / (L.std() + 1e-6)                       # detalle de hoja de pasto
rng = np.random.default_rng(907)

# ---- pasto de camellon: verde olivo apagado, manchas de pasto seco y tierra, sin neon
big = noise(rng, N, N, 90, 90); mid = noise(rng, N, N, 22, 22); fine = noise(rng, N, N, 3, 3)
green = lerp(rgb(70, 92, 38)[None, None, :] * np.ones((N, N, 1)), rgb(112, 118, 52)[None, None, :] * np.ones((N, N, 1)), mid)
straw = rgb(158, 140, 82)[None, None, :] * np.ones((N, N, 1))
soil = rgb(104, 82, 56)[None, None, :] * np.ones((N, N, 1))
col = lerp(green, straw, sm(0.55, 0.9, big) * 0.75)
col = lerp(col, soil, sm(0.80, 0.97, noise(rng, N, N, 14, 14)) * 0.45)
col = col * np.clip(0.80 + 0.22 * Ld[..., None] + 0.15 * (fine[..., None] - 0.5), 0.5, 1.3)
save(f"{TEX}/T_pasto_camellon_BC.png", col)
print("[OK] pasto_camellon")

# ---- talud: pasto seco ralo sobre tierra, con piedras sueltas (tile 3 m)
big = noise(rng, N, N, 70, 70); mid = noise(rng, N, N, 16, 16); fine = noise(rng, N, N, 2.5, 2.5)
soil = lerp(rgb(96, 74, 50)[None, None, :] * np.ones((N, N, 1)), rgb(128, 100, 68)[None, None, :] * np.ones((N, N, 1)), mid)
dry = lerp(rgb(126, 112, 62)[None, None, :] * np.ones((N, N, 1)), rgb(168, 150, 90)[None, None, :] * np.ones((N, N, 1)), fine)
green2 = rgb(88, 100, 46)[None, None, :] * np.ones((N, N, 1))
cover = sm(0.30, 0.62, big * 0.7 + mid * 0.4)                      # cuanta tierra queda a la vista
col = lerp(soil, dry, cover * 0.9)
col = lerp(col, green2, sm(0.7, 0.95, noise(rng, N, N, 30, 30)) * 0.5)
col = col * np.clip(0.78 + 0.3 * Ld[..., None], 0.45, 1.35)
big_c, big_h = stones_layer(rng, N, N, 160, 5, 14)
img = Image.alpha_composite(Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA"), big_c)
col = np.asarray(img.convert("RGB")).astype(float) / 255
h = 0.55 * L + 0.45 * np.asarray(big_h).astype(float) / 255
save(f"{TEX}/T_talud_BC.png", col)
save(f"{TEX}/T_talud_N.png", normal_dx(blur(h, 0.8, 0.8), 3.0))
save(f"{TEX}/T_talud_R.png", np.dstack([np.clip(0.9 - 0.1 * (np.asarray(big_h) > 128), 0, 1)] * 3))
print("[OK] talud")

"""Texturas originales (procedurales) de Teotihuacan: piedra volcanica en bloques, estuco desgastado y piso de plaza.
python3 teo_texturas.py <salida>. Tile de 4 m, 1024 px, periodicas. Valores segun PC2/GUIA_VISUAL.md (sat <= 0.6, sin blanco/negro puro).
"""
import sys, os
import numpy as np
from PIL import Image

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
N = 1024
rng = np.random.default_rng(23)


def noise(scale, seed):
    r = np.random.default_rng(seed)
    a = r.standard_normal((N, N))
    f = np.fft.fft2(a)
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
    k = np.sqrt(fx ** 2 + fy ** 2) + 1e-9
    f *= np.exp(-(k * scale) ** 2)
    b = np.real(np.fft.ifft2(f))
    return (b - b.mean()) / (b.std() + 1e-9)


def save(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name))


def blocks(rows, seed, wmin, wmax):
    """mampostería de bloques irregulares: devuelve (id por pixel, mortero 0..1, altura) periodico"""
    r = np.random.default_rng(seed)
    ids = np.zeros((N, N), int); mort = np.zeros((N, N)); nid = 0
    rh = N // rows
    for i in range(rows):
        y0, y1 = i * rh, (i + 1) * rh if i < rows - 1 else N
        xs = [0]
        while xs[-1] < N:
            xs.append(xs[-1] + int(r.uniform(wmin, wmax) * N / 4.0))
        scale = N / xs[-1]
        xs = [int(round(x * scale)) for x in xs]; xs[-1] = N
        off = int(r.integers(0, N))
        for a, b in zip(xs[:-1], xs[1:]):
            if b - a < 6: continue
            cols = (np.arange(a, b) + off) % N
            ids[y0:y1, cols] = nid
            mort[y0:y1, cols[:3]] = 1.0; mort[y0:y1, cols[-2:]] = 1.0
            nid += 1
        mort[y0:y0 + 3, :] = 1.0
    return ids, mort, nid


def piedra():
    ids, mort, n = blocks(13, 5, 0.22, 0.5)               # bloques casi cuadrados (0.45 m de alto, 0.33-0.75 m de ancho a 6 m de tile)
    tone = rng.uniform(-1, 1, n)[ids]
    base = np.array([112, 98, 84], float)               # piedra volcanica gris-parda
    warm = np.array([14, 8, 2], float)
    img = np.empty((N, N, 3))
    big = noise(40, 1); mid = noise(10, 2); fine = noise(2.2, 3)
    for c in range(3):
        img[..., c] = base[c] + tone * 11 + big * 7 + mid * 5 + fine * 4 + (tone * warm[c])
    img *= (1 - 0.28 * mort[..., None] * (0.7 + 0.3 * fine[..., None]))   # juntas mas suaves: sin franjas de lejos
    # mortero/juntas: tierra oscura
    h = 0.55 * (1 - mort) + 0.12 * mid + 0.06 * fine + 0.12 * tone
    return img, h


def estuco():
    ids, mort, n = blocks(4, 9, 1.2, 2.4)
    tone = rng.uniform(-1, 1, n)[ids]
    base = np.array([164, 150, 128], float)             # estuco viejo
    big = noise(60, 11); mid = noise(14, 12); fine = noise(2.5, 13)
    img = np.empty((N, N, 3))
    for c in range(3):
        img[..., c] = base[c] + big * 8 + mid * 6 + fine * 4 + tone * 5
    # manchas de lluvia verticales y desprendimientos de pintura rojiza
    streak = noise(90, 14)[:, :]
    streak = np.repeat(streak[:1, :], N, axis=0) * 0.5 + noise(30, 15) * 0.5
    img *= (1 - 0.06 * np.clip(streak, 0, 2)[..., None])
    red = np.clip(noise(25, 16) - 1.2, 0, 1)             # restos de pigmento rojo, muy sutil
    img[..., 0] += red * 22; img[..., 1] -= red * 10; img[..., 2] -= red * 12
    img *= (1 - 0.22 * mort[..., None])
    h = 0.5 + 0.1 * mid + 0.05 * fine - 0.25 * mort
    return img, h


def plaza():
    ids, mort, n = blocks(5, 21, 1.3, 2.2)
    tone = rng.uniform(-1, 1, n)[ids]
    base = np.array([138, 124, 104], float)             # lajas de piedra y tierra apisonada
    big = noise(50, 31); mid = noise(9, 32); fine = noise(2.0, 33)
    img = np.empty((N, N, 3))
    for c in range(3):
        img[..., c] = base[c] + tone * 7 + big * 8 + mid * 6 + fine * 5
    img *= (1 - 0.30 * mort[..., None])
    h = 0.5 + 0.1 * mid + 0.05 * fine - 0.3 * mort
    return img, h


def normal_dx(h, strength):
    gy, gx = np.gradient(np.pad(h, 1, mode='wrap'))
    gx = gx[1:-1, 1:-1]; gy = gy[1:-1, 1:-1]
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(gx)   # DirectX: Y hacia abajo
    l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    return np.stack([(nx / l * 0.5 + 0.5) * 255, (ny / l * 0.5 + 0.5) * 255, (nz / l * 0.5 + 0.5) * 255], -1)


for nm, fn, st, rough in (("piedra", piedra, 22, 0.90), ("estuco", estuco, 14, 0.85), ("plaza", plaza, 16, 0.92)):
    img, h = fn()
    img = np.clip(img, 22, 205)
    save(img, f"T_teo_{nm}_BC.png")
    save(normal_dx(h, st), f"T_teo_{nm}_N.png")
    r = np.clip(rough * 255 + (noise(6, 77) * 12) - (1 - h) * 20, 150, 250)
    save(np.stack([r, r, r], -1), f"T_teo_{nm}_R.png")
    m = img.reshape(-1, 3).mean(0); mx = img.max(2); mn = img.min(2)
    print(nm, "rgb", [int(x) for x in m], "sat %.2f" % ((mx - mn) / (mx + 1e-6)).mean())
# mascara de variacion a gran escala (tile de ~96 m = 16 tiles de 6 m): rompe la repeticion; multiplicar el color base
mac = 0.86 + 0.13 * np.tanh(noise(60, 91)) + 0.07 * noise(14, 92) / 3
mac = np.clip(mac, 0.6, 1.08)
save(np.stack([mac * 235] * 3, -1), "T_teo_macro_BC.png")
print("LISTO")

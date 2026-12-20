"""Texturas para arboles/plantas del lote 02 (procedurales, numpy). Claude B, PC-2.
blender -b --python texturas_arboles.py -- <salida>
- T_hojas_<especie>_BC.png : RGBA 2048x2048, atlas 2x2 de ramitas (alfa = mascara de hojas)
- T_corteza_*_BC/_N/_R.png : corteza sin costuras 2K
- T_nopal_BC.png / T_maguey_BC.png : 1024x1024 (UV de la planta, no tilean)
"""
import sys, os, zlib, struct
import numpy as np

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
N = 2048


def write_png(path, arr):
    a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    if a.ndim == 2:
        h, w = a.shape; ct, bpp = 0, 1; raw = a
    else:
        h, w, c = a.shape; ct, bpp = (2, 3) if c == 3 else (6, 4); raw = a.reshape(h, w * c)
    left = np.zeros_like(raw); left[:, bpp:] = raw[:, :-bpp]
    filt = (raw.astype(np.int16) - left.astype(np.int16)).astype(np.uint8)
    rows = np.concatenate([np.ones((h, 1), np.uint8), filt], axis=1)
    comp = zlib.compress(rows.tobytes(), 9)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
                           + ch(b"IDAT", comp) + ch(b"IEND", b""))


def fnoise(rng, beta, n=N):
    w = rng.standard_normal((n, n)); F = np.fft.fft2(w)
    fx = np.fft.fftfreq(n)[None, :]; fy = np.fft.fftfreq(n)[:, None]
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1.0
    F *= f ** (-beta / 2.0); F[0, 0] = 0
    r = np.real(np.fft.ifft2(F)); lo, hi = np.percentile(r, [1, 99])
    return np.clip((r - lo) / (hi - lo), 0, 1)


def blur(a, sx, sy=None):
    sy = sx if sy is None else sy
    fx = np.fft.fftfreq(a.shape[1])[None, :]; fy = np.fft.fftfreq(a.shape[0])[:, None]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))))


def norm01(a):
    lo, hi = np.percentile(a, [0.5, 99.5]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def lerp(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a + (b - a) * t


def col(r, g, b):
    return np.array([r, g, b], float) / 255.0


def normal_from_height(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny, nz = -dx * k, -dy * k, np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * .5 + .5, ny / l * .5 + .5, nz / l * .5 + .5], 2)


# ----------------------------------------------------------------- dibujo de hojas sobre un canvas RGBA
class Canvas:
    def __init__(self, n):
        self.n = n
        self.rgb = np.zeros((n, n, 3)); self.a = np.zeros((n, n))
        self.Y, self.X = np.mgrid[0:n, 0:n].astype(float)

    def leaf(self, bx, by, ang, length, width, color, p=1.0, q=0.7, rib=True, shade=0.14, rng=None):
        """Hoja que sale de (bx,by) hacia el angulo ang (rad, imagen: x der, y abajo)."""
        dxv, dyv = np.cos(ang), np.sin(ang)
        r = int(length + width + 4)
        x0, x1 = int(max(bx - r, 0)), int(min(bx + r, self.n))
        y0, y1 = int(max(by - r, 0)), int(min(by + r, self.n))
        if x1 <= x0 or y1 <= y0:
            return
        X = self.X[y0:y1, x0:x1] - bx; Y = self.Y[y0:y1, x0:x1] - by
        t = (X * dxv + Y * dyv) / length
        s = (-X * dyv + Y * dxv)
        tc = np.clip(t, 1e-4, 1)
        w = width * np.sin(np.pi * tc ** q) ** p
        alpha = np.clip(w - np.abs(s) + 0.5, 0, 1) * np.clip(t * length + 0.5, 0, 1) * np.clip((1 - t) * length + 0.5, 0, 1)
        if alpha.max() <= 0:
            return
        k = (s / np.maximum(w, 1.0))
        c = np.array(color)[None, None, :] * (1 + shade * k)[..., None]
        c = c * (1 - 0.18 * np.clip(np.abs(k), 0, 1) ** 3)[..., None]
        if rib:
            c = np.where((np.abs(s) < 0.9)[..., None] & (t > 0)[..., None], c * 1.22, c)
        a_old = self.a[y0:y1, x0:x1]
        a_new = alpha + a_old * (1 - alpha)
        rgb_old = self.rgb[y0:y1, x0:x1]
        self.rgb[y0:y1, x0:x1] = (c * alpha[..., None] + rgb_old * (a_old * (1 - alpha))[..., None]) / np.maximum(a_new, 1e-6)[..., None]
        self.a[y0:y1, x0:x1] = a_new

    def stem(self, pts, width, color):
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            ang = np.arctan2(y1 - y0, x1 - x0); L = np.hypot(x1 - x0, y1 - y0)
            self.leaf(x0, y0, ang, L + 1.0, width, color, p=0.25, q=1.0, rib=False, shade=0.0)

    def result(self):
        out = self.rgb.copy()
        m = self.a > 0.02
        mean = out[m].mean(axis=0) if m.any() else np.array([0.3, 0.5, 0.2])
        out[~m] = mean                 # evita halos oscuros al filtrar
        return np.dstack([out, self.a])


def curve(p0, p1, bend, n=12):
    (x0, y0), (x1, y1) = p0, p1
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + bend * np.sin(np.pi * t), y0 + (y1 - y0) * t))
    return pts


def jitter(c, rng, amt=0.07):
    return np.clip(np.array(c) * (1 + rng.uniform(-amt, amt, 3)), 0, 1)


def pt_on(pts, s):
    f = s * (len(pts) - 1); i = int(min(f, len(pts) - 2)); u = f - i
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, np.arctan2(y1 - y0, x1 - x0)


# ----------------------------------------------------------------- atlas por especie
def atlas(nombre, fn, seed):
    rng = np.random.default_rng(seed)
    cv = Canvas(N)
    C = N // 2
    for cell in range(4):
        ox, oy = (cell % 2) * C, (cell // 2) * C
        fn(cv, ox, oy, C, cell, rng)
    write_png(f"{OUT}/T_hojas_{nombre}_BC.png", cv.result())
    print("[OK] hojas", nombre, "cobertura", round(float(cv.a.mean()), 3))


def sprig_ahuehuete(cv, ox, oy, C, cell, rng):
    base = col(88, 128, 54)
    pts = curve((ox + C * 0.5, oy + C * 0.97), (ox + C * 0.5 + rng.uniform(-80, 80), oy + C * 0.04), rng.uniform(-70, 70))
    cv.stem(pts, 3.0, col(92, 78, 52))
    nb = 26
    for i in range(nb):
        s = 0.06 + 0.9 * i / nb
        x, y, a = pt_on(pts, s)
        for sd in (-1, 1):
            ab = a + sd * rng.uniform(1.0, 1.25) + 0.25 * sd * (-1)
            Lb = C * 0.36 * (1 - 0.65 * s) * rng.uniform(0.85, 1.1)
            bp = [(x + np.cos(ab) * Lb * k / 6 + 0, y + np.sin(ab) * Lb * k / 6 + 0.08 * Lb * (k / 6) ** 2 * 40 / 6) for k in range(7)]
            cv.stem(bp, 1.6, col(110, 96, 60))
            for j in range(1, 14):
                sx, sy, sa = pt_on(bp, j / 14)
                for sd2 in (-1, 1):
                    cv.leaf(sx, sy, sa + sd2 * 1.0, 34 - j * 0.8, 3.4, jitter(base, rng), p=0.8, q=0.85, rib=False, shade=0.1)
            cv.leaf(*bp[-1], bp and np.arctan2(bp[-1][1] - bp[-2][1], bp[-1][0] - bp[-2][0]), 30, 3.2, jitter(base, rng), p=0.8, q=0.85, rib=False)


def sprig_jacaranda(cv, ox, oy, C, cell, rng):
    verde = col(66, 112, 58)
    flor = cell >= 2
    pts = curve((ox + C * 0.5, oy + C * 0.97), (ox + C * 0.5 + rng.uniform(-60, 60), oy + C * 0.05), rng.uniform(-60, 60))
    cv.stem(pts, 3.4, col(86, 90, 56))
    npin = 9 if not flor else 6
    for i in range(npin):
        s = 0.12 + 0.82 * i / npin
        x, y, a = pt_on(pts, s)
        for sd in (-1, 1):
            ab = a + sd * 1.15
            Lp = C * 0.34 * (1 - 0.55 * s)
            pp = [(x + np.cos(ab) * Lp * k / 5, y + np.sin(ab) * Lp * k / 5) for k in range(6)]
            cv.stem(pp, 1.6, col(90, 100, 60))
            for j in range(1, 17):
                sx, sy, sa = pt_on(pp, j / 17)
                for sd2 in (-1, 1):
                    cv.leaf(sx, sy, sa + sd2 * 1.25, 21 - j * 0.45, 5.4, jitter(verde, rng, 0.1), p=0.7, q=0.8, rib=False, shade=0.1)
    if flor:
        for i in range(90):
            s = rng.uniform(0.25, 0.97)
            x, y, a = pt_on(pts, s)
            ang = rng.uniform(0, 2 * np.pi)
            rr = rng.uniform(0, 150) * (1.1 - s * 0.6)
            fx, fy = x + np.cos(ang) * rr, y + np.sin(ang) * rr * 0.7
            tono = rng.uniform(0, 1)
            colf = lerp(col(116, 84, 188), col(176, 136, 226), np.array(tono))
            cv.leaf(fx, fy, rng.uniform(0, 2 * np.pi), 44, 12.5, colf, p=0.9, q=0.45, rib=False, shade=0.22)


def sprig_ficus(cv, ox, oy, C, cell, rng):
    verde = col(38, 86, 40)
    pts = curve((ox + C * 0.5, oy + C * 0.97), (ox + C * 0.5 + rng.uniform(-50, 50), oy + C * 0.36), rng.uniform(-50, 50))
    cv.stem(pts, 3.4, col(96, 84, 60))
    n = 12
    for i in range(n):
        s = 0.10 + 0.86 * i / n
        x, y, a = pt_on(pts, s)
        sd = 1 if i % 2 == 0 else -1
        ang = a + sd * rng.uniform(0.75, 1.1)
        L = 235 * rng.uniform(0.85, 1.1) * (1 - 0.25 * s)
        cv.leaf(x, y, ang, L, 80 * (L / 235), jitter(verde, rng, 0.12), p=0.8, q=0.62, rib=True, shade=0.18)
    x, y, a = pt_on(pts, 1.0)
    cv.leaf(x, y, a, 210, 72, jitter(verde, rng, 0.1), p=0.8, q=0.62)


def sprig_pirul(cv, ox, oy, C, cell, rng):
    verde = col(120, 156, 72)
    # cuelga: nace arriba y cae
    pts = curve((ox + C * 0.5, oy + C * 0.03), (ox + C * 0.5 + rng.uniform(-100, 100), oy + C * 0.97), rng.uniform(-50, 50))
    cv.stem(pts, 3.2, col(96, 92, 58))
    nb = 30
    for i in range(nb):
        s = 0.07 + 0.9 * i / nb
        x, y, a = pt_on(pts, s)
        for sd in (-1, 1):
            Lh = 125 * (1 - 0.55 * s) * rng.uniform(0.85, 1.1)
            cv.leaf(x, y, a + sd * 1.05, Lh, 4.8, jitter(verde, rng, 0.1), p=0.75, q=0.85, rib=False, shade=0.1)
    x, y, a = pt_on(pts, 1.0)
    cv.leaf(x, y, a, 90, 4.5, jitter(verde, rng), p=0.75, q=0.85, rib=False)


atlas("ahuehuete", sprig_ahuehuete, 11)
atlas("jacaranda", sprig_jacaranda, 22)
atlas("ficus", sprig_ficus, 33)
atlas("pirul", sprig_pirul, 44)


# ----------------------------------------------------------------- cortezas
def corteza(nombre, oscuro, claro, sx, sy, grietas, seed, k):
    rng = np.random.default_rng(seed)
    v = norm01(blur(rng.standard_normal((N, N)), sx, sy))
    v2 = norm01(blur(rng.standard_normal((N, N)), sx * 2.6, sy * 0.6))
    cr = smooth((norm01(blur(rng.standard_normal((N, N)), 38, 1.4)) - (1 - grietas)) * 6) if grietas > 0 else 0
    f = fnoise(rng, 1.6); fi = fnoise(rng, 0.2)
    cresta = 1 - np.abs(2 * v - 1)
    h = 0.55 * cresta + 0.25 * v2 + 0.12 * f + 0.08 * fi
    h = h * (1 - 0.45 * cr) if grietas > 0 else h
    c = lerp(oscuro, claro, smooth(h * 1.25 - 0.1))
    c = c * (0.9 + 0.2 * f)[..., None] * (0.96 + 0.08 * fi)[..., None]
    rough = np.clip(0.86 + 0.1 * fi - 0.06 * cresta, 0, 1)
    write_png(f"{OUT}/T_corteza_{nombre}_BC.png", c)
    write_png(f"{OUT}/T_corteza_{nombre}_N.png", normal_from_height(h, k))
    write_png(f"{OUT}/T_corteza_{nombre}_R.png", rough)
    print("[OK] corteza", nombre)


corteza("surcada_parda", col(46, 36, 28), col(128, 108, 88), 1.6, 34, 0.25, 5, 12.0)       # ahuehuete, pirul, jacaranda
corteza("lisa_gris", col(88, 82, 72), col(168, 160, 146), 3.0, 22, 0.0, 6, 5.0)            # ficus


# ----------------------------------------------------------------- nopal (UV planar de la penca)
def nopal():
    n = 1024
    rng = np.random.default_rng(77)
    cv = Canvas(n)
    cv.rgb[:] = col(78, 124, 84); cv.a[:] = 1
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    g = fnoise(rng, 2.0, n)
    base = lerp(col(64, 108, 80), col(112, 150, 92), g)
    # gradiente: borde mas claro y amarillento, centro azulado
    r = np.sqrt(((X - n / 2) / (n / 2)) ** 2 + ((Y - n / 2) / (n / 2)) ** 2)
    base = lerp(base, col(150, 170, 96), np.clip((r - 0.7) * 2.2, 0, 1) * 0.6)
    cv.rgb = base
    step = 86
    for j in range(-1, n // step + 2):
        for i in range(-1, n // step + 2):
            cx = i * step + (step / 2 if j % 2 else 0) + rng.uniform(-6, 6)
            cy = j * step * 0.86 + rng.uniform(-6, 6)
            # halo claro y areola oscura
            cv.leaf(cx - 9, cy, 0, 18, 9, col(214, 204, 150), p=0.7, q=0.5, rib=False, shade=0)
            cv.leaf(cx - 4, cy, 0, 8, 4, col(92, 70, 44), p=0.8, q=0.5, rib=False, shade=0)
            for k in range(9):
                a = rng.uniform(0, 2 * np.pi)
                cv.leaf(cx, cy, a, rng.uniform(16, 26), 0.9, col(236, 226, 184), p=0.5, q=1.0, rib=False, shade=0)
    # cv.leaf mezcla con alfa sobre cv.rgb; recomponemos usando rgb final
    out = cv.rgb * cv.a[..., None] + base * (1 - cv.a)[..., None]
    out = out * (0.94 + 0.12 * fnoise(rng, 0.6, n))[..., None]
    write_png(f"{OUT}/T_nopal_BC.png", out)
    print("[OK] nopal")


nopal()


# ----------------------------------------------------------------- maguey (u = ancho, v = largo, base abajo en la imagen)
def maguey():
    n = 1024
    rng = np.random.default_rng(88)
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    u = X / (n - 1); v = 1 - Y / (n - 1)          # v=0 base (abajo de la imagen)
    g = fnoise(rng, 1.8, n); fi = fnoise(rng, 0.3, n)
    base = col(150, 168, 112); medio = col(94, 134, 122); punta = col(112, 66, 50)
    c = lerp(lerp(base, medio, smooth(v * 5)), punta, smooth((v - 0.93) * 18))
    c = c * (0.88 + 0.22 * g)[..., None] * (0.96 + 0.08 * fi)[..., None]
    # nervadura central clara y rayado fino longitudinal
    c = lerp(c, c * 1.18 + 0.03, np.exp(-((u - 0.5) / 0.035) ** 2) * 0.7)
    c = c * (0.95 + 0.07 * np.sin(u * 140 + g * 6))[..., None]
    # margen pardo + dientes oscuros (en el borde de la hoja, u~0 y u~1)
    borde = np.minimum(u, 1 - u)
    c = lerp(c, col(128, 98, 58), smooth(1 - borde / 0.025) * 0.85)
    for lado in (0.012, 0.988):
        for k in range(26):
            vv = 0.05 + 0.88 * k / 26 + rng.uniform(-0.01, 0.01)
            d = np.sqrt(((u - lado) / 0.014) ** 2 + ((v - vv) / 0.016) ** 2)
            c = lerp(c, col(70, 48, 34), np.clip(1 - d, 0, 1) * 0.95)
    write_png(f"{OUT}/T_maguey_BC.png", c)
    print("[OK] maguey")


maguey()
print("LISTO")

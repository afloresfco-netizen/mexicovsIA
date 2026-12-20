"""Texturas sin costuras 2K (procedurales, solo numpy). Claude B, PC-2.
blender -b --python texturas_lote01.py -- <salida> <previews>
Salida: T_<nombre>_BC.png (sRGB), _N.png (normal DirectX / Unreal, +Y abajo), _R.png (rugosidad, gris).
"""
import sys, zlib, struct, os
import numpy as np

OUT = sys.argv[sys.argv.index("--") + 1]
PRE = sys.argv[sys.argv.index("--") + 2]
os.makedirs(OUT, exist_ok=True)
os.makedirs(PRE, exist_ok=True)
N = 2048


# ------------------------------------------------------------------ PNG
def write_png(path, arr):
    a = np.clip(arr, 0, 1)
    a = (a * 255 + 0.5).astype(np.uint8)
    if a.ndim == 2:
        h, w = a.shape
        ct, bpp = 0, 1
        raw = a
    else:
        h, w, c = a.shape
        ct, bpp = (2, 3) if c == 3 else (6, 4)
        raw = a.reshape(h, w * c)
    left = np.zeros_like(raw)
    left[:, bpp:] = raw[:, :-bpp]
    filt = (raw.astype(np.int16) - left.astype(np.int16)).astype(np.uint8)   # filtro Sub
    rows = np.concatenate([np.ones((h, 1), np.uint8), filt], axis=1)
    comp = zlib.compress(rows.tobytes(), 9)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)) \
        + chunk(b"IDAT", comp) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------------ ruido periodico
def fnoise(rng, beta, n=N):
    w = rng.standard_normal((n, n))
    F = np.fft.fft2(w)
    fx = np.fft.fftfreq(n)[None, :]
    fy = np.fft.fftfreq(n)[:, None]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    F *= f ** (-beta / 2.0)
    F[0, 0] = 0
    r = np.real(np.fft.ifft2(F))
    lo, hi = np.percentile(r, [1, 99])
    return np.clip((r - lo) / (hi - lo), 0, 1)


def blur(a, sx, sy=None):
    sy = sx if sy is None else sy
    n = a.shape[0]
    fx = np.fft.fftfreq(a.shape[1])[None, :]
    fy = np.fft.fftfreq(a.shape[0])[:, None]
    k = np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k))


def norm01(a):
    lo, hi = np.percentile(a, [0.5, 99.5])
    return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5     # filas hacia abajo
    nx = -dx * strength
    ny = -dy * strength            # DirectX (Unreal): verde invertido respecto a OpenGL
    nz = np.ones_like(nx)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], axis=2)


def lerp(a, b, t):
    t = t[..., None] if t.ndim == 2 else t
    return a + (b - a) * t


def col(r, g, b):
    return np.array([r, g, b], float) / 255.0


def save_set(name, bc, h, rough, nstrength):
    write_png(f"{OUT}/T_{name}_BC.png", bc)
    write_png(f"{OUT}/T_{name}_N.png", normal_from_height(h, nstrength))
    write_png(f"{OUT}/T_{name}_R.png", rough)
    # vista previa: 2x2 para revisar costuras (no se sube al repo)
    t = np.tile(bc, (2, 2, 1))[::2, ::2]
    write_png(f"{PRE}/{name}_2x2.png", t)
    print(f"[OK] T_{name}")


def save_extra_bc(name, bc):
    write_png(f"{OUT}/T_{name}_BC.png", bc)
    write_png(f"{PRE}/{name}_2x2.png", np.tile(bc, (2, 2, 1))[::2, ::2])
    print(f"[OK] T_{name}_BC")


# ------------------------------------------------------------------ pasto
def pasto():
    rng = np.random.default_rng(101)
    gran = fnoise(rng, 2.6)          # parches grandes
    medio = fnoise(rng, 1.6)
    fino = fnoise(rng, 0.2)
    hoja = norm01(blur(rng.standard_normal((N, N)), 0.7, 3.2))
    hoja2 = norm01(blur(rng.standard_normal((N, N)), 3.2, 0.7))
    seco = smooth((fnoise(rng, 2.2) - 0.84) * 6) * 0.3
    sombra = norm01(blur(fino, 1.2))
    macro = norm01(blur(rng.standard_normal((N, N)), 14.0))
    cuchilla = norm01(blur(rng.standard_normal((N, N)), 0.5, 2.0))      # hojas finas
    cuchilla2 = norm01(blur(rng.standard_normal((N, N)), 2.0, 0.5))
    blades = 0.5 * cuchilla + 0.5 * cuchilla2
    oscuro, medioc, claro, amar = col(30, 66, 16), col(62, 108, 26), col(110, 152, 48), col(150, 138, 66)
    t = np.clip(0.25 * gran + 0.2 * medio + 0.15 * macro + 0.55 * blades - 0.1, 0, 1)
    bc = lerp(lerp(oscuro, medioc, smooth(t * 2)), claro, smooth(t * 2 - 1))
    bc = lerp(bc, amar, seco)
    bc *= (0.72 + 0.5 * blades)[..., None] * (0.92 + 0.16 * sombra)[..., None]
    h = 0.55 * (hoja * 0.5 + hoja2 * 0.5) + 0.3 * medio + 0.15 * fino
    rough = np.clip(0.78 + 0.14 * medio - 0.08 * claro[0] + 0.05 * fino, 0, 1)
    save_set("pasto_verde", bc, h, rough, 5.0)


# ------------------------------------------------------------------ talavera
def talavera():
    rng = np.random.default_rng(202)
    T, K = 256, 8
    u = (np.arange(T) + 0.5) / T * 2 - 1
    U, V = np.meshgrid(u, u)
    r = np.sqrt(U ** 2 + V ** 2)
    th = np.arctan2(V, U)
    aa = 0.018

    def line(x, c, w):
        return np.clip((w - np.abs(x - c)) / aa + 0.5, 0, 1)

    def disc(rr, R):
        return np.clip((R - rr) / aa + 0.5, 0, 1)

    m = np.minimum(1 - np.abs(U), 1 - np.abs(V))
    dc = np.sqrt((1 - np.abs(U)) ** 2 + (1 - np.abs(V)) ** 2)
    borde = line(m, 0.11, 0.025)
    # A: roseta con petalos + cuartos de anillo en esquinas
    R = 0.52 + 0.13 * np.cos(8 * th)
    A_b = np.maximum.reduce([line(r, 0, 1) * 0, np.clip(1 - np.abs(r - R) / 0.035, 0, 1) * (r < 0.8),
                             line(r, 0.26, 0.03), line(dc, 0.34, 0.035), borde])
    A_y = np.maximum(disc(r, 0.15), disc(dc, 0.13))
    # B: rombos concentricos
    s = np.abs(U) + np.abs(V)
    B_b = np.maximum.reduce([line(s, 0.92, 0.035), line(s, 0.52, 0.03), disc(dc, 0.17) * 0 + line(dc, 0.2, 0.04), borde])
    B_y = np.maximum(disc(s, 0.2), line(s, 0.72, 0.02))
    # C: cruz y anillo con puntos
    cruz = np.maximum(line(U, 0, 0.06) * (np.abs(V) < 0.78), line(V, 0, 0.06) * (np.abs(U) < 0.78))
    C_b = np.maximum.reduce([cruz, line(r, 0.62, 0.035), borde, disc(dc, 0.12)])
    pts = np.zeros_like(r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts = np.maximum(pts, disc(np.sqrt((U - sx * 0.44) ** 2 + (V - sy * 0.44) ** 2), 0.09))
    C_y = np.maximum(pts, disc(r, 0.12))
    motifs = [(A_b, A_y), (B_b, B_y), (C_b, C_y)]

    blue = np.zeros((N, N))
    yel = np.zeros((N, N))
    tone = np.zeros((N, N))
    for j in range(K):
        for i in range(K):
            b, y = motifs[rng.integers(0, 3)]
            k = rng.integers(0, 4)
            b, y = np.rot90(b, k), np.rot90(y, k)
            blue[j * T:(j + 1) * T, i * T:(i + 1) * T] = b
            yel[j * T:(j + 1) * T, i * T:(i + 1) * T] = y
            tone[j * T:(j + 1) * T, i * T:(i + 1) * T] = rng.uniform(-0.035, 0.035)
    blue = np.clip(blue - yel * 0.9, 0, 1)
    blue = np.clip(blue, 0, 1)
    # el pigmento se corre un poquito, como pintado a mano
    blue = blur(blue, 0.8)
    yel = blur(yel, 0.8)
    f1 = fnoise(rng, 1.2)
    f2 = fnoise(rng, 0.1)
    vet = fnoise(rng, 2.0)
    crema = col(236, 232, 218)
    azul = col(24, 52, 138)
    amar = col(222, 168, 36)
    bc = crema + np.zeros((N, N, 3))
    bc = bc * (0.965 + 0.05 * f1)[..., None] + (tone)[..., None]
    pig = (0.82 + 0.18 * vet)[..., None]
    bc = lerp(bc, azul * 0.9 + azul * 0.1 * pig, np.clip(blue, 0, 1) * 0.97)
    bc = lerp(bc, amar, np.clip(yel, 0, 1) * 0.95)
    # juntas
    px = np.arange(N) % T
    pxx, pyy = np.meshgrid(px, px)
    d = np.minimum(np.minimum(pxx, T - 1 - pxx), np.minimum(pyy, T - 1 - pyy)).astype(float)
    junta = 1 - smooth((d - 2.0) / 2.5)
    junta_c = col(168, 160, 142)
    bc = lerp(bc, junta_c * (0.92 + 0.12 * f2)[..., None], junta)
    # altura: azulejo con borde biselado, pintura apenas en relieve
    h = smooth((d - 2) / 6.0) * 0.8 + 0.03 * f1 + 0.02 * np.clip(blue + yel, 0, 1)
    rough = np.where(junta > 0.5, 0.85, 0.2 + 0.07 * f2 + 0.05 * f1) * (1 - junta) + junta * 0.88
    save_set("talavera_azulejo", bc, h, rough, 14.0)


# ------------------------------------------------------------------ ladrillo
def ladrillo_poblano():
    rng = np.random.default_rng(303)
    bw, bh, K = 256, 128, 8      # 8 ladrillos de ancho, 16 hiladas
    rows = N // bh
    ids = rng.uniform(0, 1, (rows, K))
    bc_idx = np.zeros((N, N))
    X, Y = np.meshgrid(np.arange(N), np.arange(N))
    row = Y // bh
    off = (row % 2) * (bw // 2)
    xs = (X + off) % N
    col_i = xs // bw
    lx = xs % bw
    ly = Y % bh
    tono = ids[row, col_i]
    d = np.minimum(np.minimum(lx, bw - 1 - lx), np.minimum(ly, bh - 1 - ly)).astype(float)
    junta = 1 - smooth((d - 5.0) / 3.0)
    f1, f2, f3 = fnoise(rng, 2.0), fnoise(rng, 1.0), fnoise(rng, 0.1)
    rojo1, rojo2, quem = col(150, 62, 38), col(186, 92, 54), col(88, 40, 30)
    base = lerp(lerp(rojo1, rojo2, tono), quem, smooth((f1 - 0.65) * 3) * 0.6)
    base = base * (0.9 + 0.2 * f2)[..., None] * (0.96 + 0.08 * f3)[..., None]
    mortero = col(176, 168, 150) * (0.85 + 0.2 * f2)[..., None]
    bc = lerp(base, mortero, junta)
    h = (1 - junta) * (0.7 + 0.15 * f2 + 0.1 * f3) + junta * 0.1
    h += smooth((d - 5) / 10) * 0.08
    rough = np.clip(0.85 + 0.1 * f3 - 0.05 * f2, 0, 1)
    save_set("ladrillo_poblano", bc, h, rough, 9.0)


# ------------------------------------------------------------------ cantera (gris verdosa de Puebla)
def cantera():
    rng = np.random.default_rng(404)
    bw, bh = 512, 256     # 4 sillares por hilada, 8 hiladas
    rows = N // bh
    ids = rng.uniform(0, 1, (rows, N // bw))
    X, Y = np.meshgrid(np.arange(N), np.arange(N))
    row = Y // bh
    off = (row % 2) * (bw // 2)
    xs = (X + off) % N
    ci = xs // bw
    lx, ly = xs % bw, Y % bh
    tono = ids[row, ci]
    d = np.minimum(np.minimum(lx, bw - 1 - lx), np.minimum(ly, bh - 1 - ly)).astype(float)
    junta = 1 - smooth((d - 3.0) / 3.0)
    bisel = smooth(d / 14.0)
    f_gr, f_md, f_fi = fnoise(rng, 2.4), fnoise(rng, 1.4), fnoise(rng, 0.3)
    vet = norm01(blur(rng.standard_normal((N, N)), 2.0, 18.0))        # vetas/escurrido vertical
    poro = smooth((fnoise(rng, 0.8) - 0.80) * 8)
    c1, c2, c3 = col(150, 152, 140), col(176, 174, 158), col(128, 134, 120)
    base = lerp(lerp(c3, c1, smooth(tono * 2)), c2, smooth(tono * 2 - 1) * 0.8)
    base = base * (0.86 + 0.22 * f_md)[..., None]
    base = lerp(base, base * 0.82, (vet * 0.55)[..., None] if False else vet * 0.5)
    base = base * (0.94 + 0.08 * f_fi)[..., None]
    base = lerp(base, col(96, 100, 88), poro * 0.5)
    mortero = col(168, 160, 142)
    bc = lerp(base, mortero * (0.9 + 0.15 * f_md)[..., None], junta)
    h = bisel * 0.6 + 0.25 * f_md + 0.12 * f_fi - 0.25 * poro
    h = h * (1 - junta) + junta * 0.0
    rough = np.clip(0.8 + 0.1 * f_fi - 0.1 * f_gr + 0.1 * poro, 0, 1)
    save_set("cantera_gris", bc, h, rough, 8.0)


# ------------------------------------------------------------------ aplanado (ocre / rojo almagre)
def aplanado():
    rng = np.random.default_rng(505)
    f_gr, f_md, f_fi = fnoise(rng, 2.6), fnoise(rng, 1.5), fnoise(rng, 0.15)
    hum = norm01(blur(rng.standard_normal((N, N)), 6.0, 40.0))     # humedad que sube/escurre
    desc = smooth((fnoise(rng, 2.0) - 0.78) * 10)                  # desconchados
    grano = norm01(blur(rng.standard_normal((N, N)), 0.8))
    h = 0.45 * f_md + 0.25 * grano + 0.2 * f_fi - 0.45 * desc
    rough = np.clip(0.88 + 0.08 * f_fi - 0.06 * desc, 0, 1)
    interior = col(206, 188, 160)       # aplanado de cal desnudo al desconcharse
    for nombre, pintura, seed in (("ocre", col(206, 156, 70), 1), ("almagre", col(150, 58, 40), 2)):
        base = pintura * (0.88 + 0.22 * f_md)[..., None] * (0.97 + 0.06 * grano)[..., None]
        base = lerp(base, base * 0.78, hum * 0.55)
        base = lerp(base, base * 0.9 + col(40, 40, 36) * 0.1, smooth((f_gr - 0.6) * 3) * 0.4)
        bc = lerp(base, interior * (0.9 + 0.15 * f_fi)[..., None], desc * 0.85)
        if seed == 1:
            write_png(f"{OUT}/T_aplanado_N.png", normal_from_height(h, 7.0))
            write_png(f"{OUT}/T_aplanado_R.png", rough)
        save_extra_bc(f"aplanado_{nombre}", bc)


pasto()
talavera()
ladrillo_poblano()
cantera()
aplanado()
print("LISTO")

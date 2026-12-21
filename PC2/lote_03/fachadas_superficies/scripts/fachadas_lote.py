"""Lote 03 / fachadas_superficies (Claude B, PC-2): 6 muros + 4 decals restantes.
blender -b --python fachadas_lote.py -- <descargas_cc0> <salida_muros> <salida_decals> <previews>
Muros fotograficos CC0 (ambientCG) + muros procedurales (tezontle, talavera) + decals originales.
"""
import sys, os, zlib, struct
import numpy as np
import bpy

SRC, OUT_M, OUT_D, PRE = sys.argv[sys.argv.index("--") + 1:][:4]
for d in (OUT_M, OUT_D, PRE):
    os.makedirs(d, exist_ok=True)


# ----------------------------------------------------------------- utilidades
def write_png(path, a):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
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


def load(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    return np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)[::-1]


def fnoise(rng, beta, h=2048, w=2048):
    z = rng.standard_normal((h, w)); F = np.fft.fft2(z)
    fx = np.fft.fftfreq(w)[None, :]; fy = np.fft.fftfreq(h)[:, None]
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1.0
    F *= f ** (-beta / 2.0); F[0, 0] = 0
    r = np.real(np.fft.ifft2(F)); lo, hi = np.percentile(r, [1, 99])
    return np.clip((r - lo) / (hi - lo), 0, 1)


def blur(a, sx, sy):
    fx = np.fft.fftfreq(a.shape[1])[None, :]; fy = np.fft.fftfreq(a.shape[0])[:, None]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))))


def norm01(a):
    lo, hi = np.percentile(a, [0.5, 99.5]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def noise1d(rng, n, beta):
    z = rng.standard_normal(n); F = np.fft.rfft(z)
    f = np.fft.rfftfreq(n); f[0] = 1
    F *= f ** (-beta / 2); F[0] = 0
    r = np.fft.irfft(F, n); lo, hi = np.percentile(r, [2, 98])
    return np.clip((r - lo) / (hi - lo), 0, 1)


def c(r, g, b):
    return np.array([r, g, b], float) / 255.0


def normal_dx(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    n = np.dstack([-gx * k, -gy * k, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5          # DirectX (Unreal): G = -dh/dfila


def save_set(name, bc, n, r):
    write_png(f"{OUT_M}/T_{name}_BC.png", bc)
    write_png(f"{OUT_M}/T_{name}_N.png", n)
    write_png(f"{OUT_M}/T_{name}_R.png", r)
    print("[OK] muro", name, bc.shape[:2])


# ----------------------------------------------------------------- muros CC0 (ambientCG)
def cc0(aid, name, grade=None):
    base = f"{SRC}/{aid}/ex/{aid}_2K-PNG"
    col_ = load(base + "_Color.png")[..., :3]
    nor = load(base + "_NormalDX.png")[..., :3]
    rou = load(base + "_Roughness.png")[..., 0]
    if grade:
        col_ = grade(col_)
    save_set(name, col_, nor, rou)
    return col_


def grade_chiluca(x):
    lum = (x * np.array([0.30, 0.59, 0.11])).sum(-1, keepdims=True)
    tinted = lum * np.array([1.05, 1.0, 0.88])
    return np.clip((0.35 * x + 0.65 * tinted) * 0.96, 0, 1)


WALLS = {}
WALLS["cantera"] = cc0("Bricks112B", "muro_cantera_calida_cc0")
WALLS["cal"] = cc0("Concrete012", "muro_aplanado_cal_sucio_cc0")
WALLS["estuco"] = cc0("PaintedPlaster006", "muro_estuco_descascarado_cc0")
WALLS["estuco2"] = cc0("PaintedPlaster016", "muro_estuco_ladrillo_expuesto_cc0")
WALLS["chiluca"] = cc0("Rock052", "muro_chiluca_cc0_gradeado", grade_chiluca)


# ----------------------------------------------------------------- muro procedural: tezontle
def tezontle():
    rng = np.random.default_rng(3003)
    H, W = 1024, 2048
    rows = [205, 205, 205, 205, 204]
    lab = np.zeros((H, W), np.int32)
    y0 = 0
    nid = 0
    for ri, rh in enumerate(rows):
        widths = []
        while sum(widths) < W - 300:
            widths.append(int(rng.uniform(300, 560)))
        rem = W - sum(widths)
        widths.append(rem) if rem > 220 else widths.__setitem__(-1, widths[-1] + rem)
        lr = np.repeat(np.arange(len(widths)), widths) + nid
        nid += len(widths)
        lr = np.roll(lr, int(rng.integers(0, W)))
        lab[y0:y0 + rh, :] = lr[None, :]
        y0 += rh
    Y, X = np.mgrid[0:H, 0:W]
    dx = ((fnoise(rng, 3.0, H, W) - 0.5) * 2 * 16).astype(int)
    dy = ((fnoise(rng, 3.0, H, W) - 0.5) * 2 * 9).astype(int)
    lw = lab[(Y + dy) % H, (X + dx) % W]
    J = np.zeros((H, W), bool)
    for s in range(1, 9):
        for ax in (0, 1):
            J |= lw != np.roll(lw, s, ax)
            J |= lw != np.roll(lw, -s, ax)
    Jf = np.clip(blur(J.astype(float), 1.3, 1.3), 0, 1)
    pal = np.array([c(134, 54, 38), c(150, 64, 42), c(112, 46, 36), c(94, 42, 36), c(162, 78, 52), c(122, 50, 40), c(66, 36, 34)])
    pw = np.array([2, 3, 2, 2, 1.5, 2, 0.5]); pw = pw / pw.sum()
    pid = rng.choice(len(pal), size=nid + 1, p=pw)
    bri = rng.uniform(0.85, 1.12, size=nid + 1)
    base = pal[pid[lw]] * bri[lw][..., None]
    n_big = fnoise(rng, 2.6, H, W); n_mid = fnoise(rng, 1.6, H, W); n_fine = fnoise(rng, 0.6, H, W)
    yy_t = np.zeros((H, W))   # sin degradado vertical: el tile debe repetirse sin costuras en Y
    # poros vesiculares (dos escalas)
    p1 = blur(rng.standard_normal((H, W)), 1.6, 1.6); p1 = (p1 - p1.mean()) / p1.std()
    p2 = blur(rng.standard_normal((H, W)), 3.4, 3.4); p2 = (p2 - p2.mean()) / p2.std()
    pore = np.clip(smooth((p1 - 1.55) * 2.2) * 0.9 + smooth((p2 - 1.7) * 2.0), 0, 1)
    rim = np.clip(np.roll(np.roll(pore, 2, 0), 2, 1) - pore, 0, 1)
    col = base * (0.80 + 0.35 * n_mid)[..., None] * (0.92 + 0.16 * n_fine)[..., None]
    dust = smooth((n_big - 0.72) * 4) * 0.28
    col = col * (1 - dust)[..., None] + c(190, 150, 128) * dust[..., None]
    col = col * (1 - 0.82 * pore)[..., None] + c(210, 120, 90) * (0.35 * rim)[..., None]
    col = col * (1 - 0.35 * smooth((n_big - 0.45) * 3) * (1 - yy_t))[..., None]           # hollin / humedad de la parte alta
    mort = c(136, 124, 106)[None, None, :] * (0.70 + 0.40 * n_fine + 0.15 * n_mid)[..., None] * (1 - 0.25 * n_big)[..., None]
    col = col * (1 - Jf)[..., None] + mort * Jf[..., None]
    h = (1 - Jf) * (0.6 + 0.18 * n_fine + 0.10 * n_mid - 0.35 * pore) + Jf * 0.1
    h = blur(h, 0.7, 0.7)
    edge = blur((1 - J).astype(float), 3.0, 3.0)
    h = h * (0.55 + 0.45 * smooth(edge * 1.3))
    rough = np.clip(0.86 + 0.08 * n_fine + 0.12 * pore, 0, 1)
    rough = rough * (1 - Jf) + 0.95 * Jf
    save_set("muro_tezontle_proc", col, normal_dx(h, 7.0), rough)
    return col


# ----------------------------------------------------------------- muro procedural: talavera (paño de azulejos 17 cm)
def talavera():
    rng = np.random.default_rng(4004)
    H, W = 1024, 2048
    cols, rows = 12, 6
    Y, X = np.mgrid[0:H, 0:W]
    tx = X * cols / W; ty = Y * rows / H
    i = np.floor(tx).astype(int); j = np.floor(ty).astype(int)
    u = tx - i; v = ty - j
    du = np.where(i % 2 == 0, 1 - u, u); dv = np.where(j % 2 == 0, 1 - v, v)
    bi, bj = i // 2, j // 2
    vmap = rng.integers(0, 4, size=(rows // 2, cols // 2))[bj, bi]
    wob = (fnoise(rng, 3.2, H, W) - 0.5) * 2
    wob2 = (fnoise(rng, 3.2, H, W) - 0.5) * 2
    du = du + 0.010 * wob; dv = dv + 0.010 * wob2
    r = np.sqrt(du ** 2 + dv ** 2); th = np.arctan2(dv, du)
    Wc, Bc, Yc, Gc = c(240, 238, 228), c(28, 62, 140), c(226, 172, 44), c(46, 120, 96)

    def aa(x, w=0.008):
        return smooth(x / w + 0.5)

    def variante(n, bg, c1, c2, c3, c4):
        img = np.ones((H, W, 3)) * bg
        pet = 0.42 * (0.72 + 0.28 * np.cos(n * th))
        m = aa(pet - r); img = img * (1 - m[..., None]) + c1 * m[..., None]
        m = aa(0.60 * pet - r); img = img * (1 - m[..., None]) + c2 * m[..., None]
        m = aa(0.09 - r); img = img * (1 - m[..., None]) + c3 * m[..., None]
        leaf = np.abs(r - 0.62) - 0.05 * (0.55 + 0.45 * np.cos(n * th + np.pi))
        m = aa(-leaf); img = img * (1 - m[..., None]) + c3 * m[..., None]
        dot = np.abs(r - 0.76) - 0.04 * np.maximum(0, np.cos(2 * n * th))
        m = aa(-dot); img = img * (1 - m[..., None]) + c4 * m[..., None]
        m = aa(-(np.abs(r - 0.88) - 0.016)); img = img * (1 - m[..., None]) + c1 * m[..., None]
        fr = np.maximum(du, dv)
        m = aa(-(np.abs(fr - 0.92) - 0.022)); img = img * (1 - m[..., None]) + c1 * m[..., None]
        return img

    vs = [variante(8, Wc, Bc, Wc, Yc, Bc), variante(12, Wc, Bc, Yc, Bc, Yc),
          variante(16, Yc * 0.35 + Wc * 0.65, Bc, Wc, Gc, Bc), variante(8, Bc, Wc, Bc, Yc, Wc)]
    img = np.zeros((H, W, 3))
    for k in range(4):
        img = np.where((vmap == k)[..., None], vs[k], img)
    tone = (0.95 + 0.07 * rng.random((rows, cols)))[j, i]
    paint = fnoise(rng, 2.2, H, W)
    img = img * tone[..., None] * (0.90 + 0.20 * paint)[..., None]
    # desportillados (terracota) en esquinas
    chip = rng.random((rows, cols)) < 0.14
    cu = rng.integers(0, 2, (rows, cols))[j, i]; cv = rng.integers(0, 2, (rows, cols))[j, i]
    rad = rng.uniform(0.05, 0.13, (rows, cols))[j, i]
    cd = np.sqrt((u - cu) ** 2 + (v - cv) ** 2) + 0.03 * (fnoise(rng, 1.6, H, W) - 0.5)
    chipm = chip[j, i] & (cd < rad)
    img = np.where(chipm[..., None], c(176, 112, 78) * (0.85 + 0.3 * paint)[..., None], img)
    # juntas
    tpx = H / rows
    g = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * tpx
    grout = smooth((2.6 - g) / 1.2)
    gn = fnoise(rng, 0.8, H, W)
    img = img * (1 - grout[..., None]) + (c(168, 162, 148) * (0.8 + 0.35 * gn)[..., None]) * grout[..., None]
    h = smooth(g / 11.0) * 0.45 + 0.55
    h = np.where(chipm, h - 0.22, h) * (1 - grout) + 0.0 * grout
    h = h + 0.012 * wob
    rough = np.clip(0.20 + 0.10 * paint + 0.55 * chipm, 0, 1) * (1 - grout) + 0.92 * grout
    save_set("muro_talavera_proc", img, normal_dx(h, 10.0), rough)
    return img


WALLS["tezontle"] = tezontle()
WALLS["talavera"] = talavera()


# ----------------------------------------------------------------- decals
_disk = {}


def stamp(mask, x, y, r, val=1.0):
    r = int(round(r))
    if r < 1:
        return
    if r not in _disk:
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        _disk[r] = (xx * xx + yy * yy <= r * r)
    H, W = mask.shape
    x = int(round(x)); y = int(round(y))
    x0, x1, y0, y1 = max(0, x - r), min(W, x + r + 1), max(0, y - r), min(H, y + r + 1)
    if x0 >= x1 or y0 >= y1:
        return
    d = _disk[r][y0 - (y - r):y1 - (y - r), x0 - (x - r):x1 - (x - r)]
    sub = mask[y0:y1, x0:x1]
    np.maximum(sub, d * val, out=sub)


def trazo(rng, W, H, x, y, theta, n, step=3.0, wig=0.012, margin=90):
    pts = []
    k = 0.0
    for _ in range(n):
        k = 0.965 * k + rng.normal(0, wig)
        theta += k
        x += step * np.cos(theta); y += step * np.sin(theta)
        if x < margin or x > W - margin or y < margin or y > H - margin:
            theta += 0.25 * np.sign(np.sin(np.arctan2(H / 2 - y, W / 2 - x) - theta) + 1e-6)
        pts.append((x, y))
    return pts


def decal_grafiti():
    rng = np.random.default_rng(5005)
    H, W = 1024, 2048
    comps = []

    def pr_ring(cx, cy, rx, ry, a0=0.0, a1=6.28):
        t = np.linspace(a0, a1, int(abs(a1 - a0) * max(rx, ry) / 2.5) + 2)
        return [(cx + rx * np.cos(a) + 4 * np.sin(3 * a), cy + ry * np.sin(a)) for a in t]

    def pr_line(x0, y0, x1, y1, wob=6.0):
        n = int(np.hypot(x1 - x0, y1 - y0) / 2.5) + 2
        t = np.linspace(0, 1, n)
        return [(x0 + (x1 - x0) * s + wob * np.sin(5 * s), y0 + (y1 - y0) * s) for s in t]

    def pr_s(cx, cy, w, h):
        t = np.linspace(0, 1, int(1.6 * h / 2.5))
        return [(cx + w * 0.5 * np.sin(2 * np.pi * s), cy - h / 2 + h * s) for s in t]

    # pieza grande: formas redondeadas tipo "burbuja" (abstractas, sin letras legibles) + firma rapida con subrayado
    def pr_poly(pts, closed=False):
        pts = list(pts) + ([pts[0]] if closed else [])
        out = []
        for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
            n = int(np.hypot(xb - xa, yb - ya) / 2.5) + 1
            out += [(xa + (xb - xa) * s / n, ya + (yb - ya) * s / n) for s in range(n)]
        return out

    def pr_spiral(cx, cy, r0, r1, turns):
        t = np.linspace(0, turns * 2 * np.pi, int(turns * 2 * np.pi * (r0 + r1) / 5))
        return [(cx + (r0 + (r1 - r0) * a / t[-1]) * np.cos(a), cy + (r0 + (r1 - r0) * a / t[-1]) * np.sin(a)) for a in t]

    # iconos genericos de grafiti (espiral, estrella, corona, rayo): nada que se lea como texto
    star = [(700 + 130 * np.cos(-np.pi / 2 + k * 4 * np.pi / 5), 500 + 130 * np.sin(-np.pi / 2 + k * 4 * np.pi / 5)) for k in range(5)]
    piece = [pr_spiral(420, 520, 18, 120, 2.3), pr_poly(star, True),
             pr_poly([(900, 610), (900, 420), (975, 520), (1050, 400), (1125, 520), (1200, 420), (1200, 610)], True),
             pr_poly([(1330, 380), (1270, 520), (1350, 520), (1290, 660)])]
    tag = [pr_s(1550, 470, 60, 160) + pr_poly([(1590, 470), (1700, 400), (1740, 500), (1820, 420)]),
           pr_line(1480, 640, 1930, 610, 14)]
    for (fx, fy, fr, fo, paths) in [
        (c(236, 72, 140), c(18, 20, 52), 30, 11, piece),
        (c(238, 238, 228), c(26, 26, 36), 8, 3, tag),
    ]:
        F = np.zeros((H, W)); O = np.zeros((H, W)); Hi = np.zeros((H, W))
        allp = paths
        for p in allp:
            for (x, y) in p:
                stamp(O, x, y, fr + fo); stamp(F, x, y, fr)
        for p in allp:
            for (x, y) in p[::2]:
                stamp(Hi, x - 0.30 * fr, y - 0.34 * fr, fr * 0.28)
        # chorreados desde la parte baja de los trazos
        D = np.zeros((H, W))
        for p in allp:
            for k in rng.choice(len(p), size=min(4, len(p)), replace=False):
                x, y = p[k]
                if F[min(H - 1, int(y) + fr + 4), int(x)] > 0.5:
                    continue
                Ld = rng.uniform(25, 190) if fr > 20 else rng.uniform(10, 60)
                rd = rng.uniform(3.5, 7.5) if fr > 20 else rng.uniform(1.8, 3)
                for t in np.arange(0, Ld, 1.5):
                    stamp(D, x + rng.normal(0, 0.15), y + fr + t * 1.0, rd * (1 - 0.25 * t / Ld))
                stamp(D, x, y + fr + Ld, rd * 1.35)
        comps.append((F, O, Hi, D, fx, fy))
    rgb = np.zeros((H, W, 3)); A = np.zeros((H, W))
    for F, O, Hi, D, fx, fy in comps:
        core = np.maximum(O, D)
        rgbc = np.where((np.maximum(F, D) > 0.5)[..., None], fx[None, None, :], fy[None, None, :])
        hi = (Hi > 0.5) & (F > 0.5)
        rgbc = np.where(hi[..., None], np.clip(fx * 1.25 + 0.12, 0, 1)[None, None, :], rgbc)
        a = np.clip(blur(core, 0.9, 0.9), 0, 1)
        halo = np.clip(0.30 * blur(core, 6.0, 6.0), 0, 1) * (1 - a)
        rgb = rgb * (1 - a - halo)[..., None] + (rgbc * a[..., None] + fy[None, None, :] * halo[..., None])
        A = np.clip(A * (1 - a) + a + halo * 0.8, 0, 1)
    cover = norm01(blur(rng.standard_normal((H, W)), 1.2, 1.2))
    A = np.clip(A * (0.86 + 0.14 * cover) * 0.93, 0, 0.93)
    speck = (rng.random((H, W)) < 0.0007)
    A = np.maximum(A, blur(speck.astype(float), 0.9, 0.9) * 4.0 * (A > 0.02) * 0)   # sin sobrespray suelto
    rgb = np.where(A[..., None] > 0.01, rgb / np.maximum(A, 1e-3)[..., None] * 0 + rgb, c(40, 40, 60))
    out = np.dstack([np.clip(rgb, 0, 1), A])
    write_png(f"{OUT_D}/D_grafiti_generico.png", out)
    print("[OK] decal grafiti", round(float(A.mean()), 3))
    return out


def decal_carteles():
    rng = np.random.default_rng(6006)
    H, W = 1024, 2048
    rgb = np.zeros((H, W, 3)); A = np.zeros((H, W))
    N1 = fnoise(rng, 3.0, H, W); N2 = fnoise(rng, 1.6, H, W); WR = fnoise(rng, 2.0, H, W)
    pal = [c(224, 205, 150), c(214, 92, 70), c(88, 140, 160), c(236, 232, 214), c(230, 190, 70), c(120, 160, 110), c(200, 120, 150)]
    specs = [(330, 420, 560, 760, 0.05), (850, 430, 480, 620, -0.04), (1330, 360, 520, 680, 0.03),
             (1720, 560, 430, 560, -0.06), (560, 640, 340, 380, 0.09), (1000, 800, 400, 340, 0.02)]
    union = np.zeros((H, W))
    for k, (cx, cy, w, h, ang) in enumerate(specs):
        R = int(0.5 * np.hypot(w, h)) + 6
        y0, y1, x0, x1 = max(0, cy - R), min(H, cy + R), max(0, cx - R), min(W, cx + R)
        ys, xs = np.mgrid[y0:y1, x0:x1]
        rx, ry = xs - cx, ys - cy
        ca, sa = np.cos(ang), np.sin(ang)
        u = ca * rx + sa * ry; v = -sa * rx + ca * ry
        ins = smooth(1.0 - np.maximum(np.abs(u) - w / 2, np.abs(v) - h / 2) + 0.5)
        # rasgado: esquina + manchones
        sx, sy = rng.choice([-1, 1]), rng.choice([-1, 1])
        g = (u / w) * sx + (v / h) * sy
        T = rng.uniform(0.25, 0.60)
        tv = 1.15 * g + 1.3 * (N1[y0:y1, x0:x1] - 0.5) + 0.14 * (N2[y0:y1, x0:x1] - 0.5)
        holes = (N2[y0:y1, x0:x1] > rng.uniform(0.86, 0.93)).astype(float)
        keep = smooth((T - tv) / 0.02) * (1 - smooth((blur(holes, 3, 3) - 0.3) * 6))
        alive = ins * keep
        rim = np.clip(smooth((T + 0.05 - tv) / 0.03) * (1 - smooth((T - tv) / 0.01)), 0, 1) * ins
        bg = pal[k % len(pal)]
        img = np.ones(u.shape + (3,)) * bg
        kind = k % 3
        if kind == 0:
            m = smooth((0.30 * h - np.hypot(u, v + 0.08 * h)) / 3 + 0.5)
            img = img * (1 - m[..., None]) + pal[(k + 2) % len(pal)] * m[..., None]
        elif kind == 1:
            m = smooth((v + 0.1 * u - 0.1 * h) / 3 + 0.5)
            img = img * (1 - m[..., None]) + pal[(k + 3) % len(pal)] * m[..., None]
        else:
            m = (np.sin(v / (h / 9.0) * np.pi) > 0.2).astype(float) * smooth((0.45 * h - np.abs(v)) / 3)
            img = img * (1 - 0.5 * m[..., None]) + pal[(k + 1) % len(pal)] * 0.5 * m[..., None]
        for b in range(4):  # barras grises = texto ilegible
            by = 0.28 * h + b * 0.065 * h
            bw = w * rng.uniform(0.35, 0.7)
            m = smooth((0.014 * h - np.abs(v - by)) / 1.5 + 0.5) * smooth((bw / 2 - np.abs(u)) / 2 + 0.5)
            img = img * (1 - 0.8 * m[..., None]) + c(60, 56, 52) * 0.8 * m[..., None]
        wr = WR[y0:y1, x0:x1]
        img = img * (0.88 + 0.22 * wr)[..., None]
        edge = np.clip((np.maximum(np.abs(u) - w / 2, np.abs(v) - h / 2) + 14) / 14, 0, 1) * ins
        img = img * (1 - 0.18 * edge[..., None])
        img = img * (1 - rim[..., None]) + c(246, 243, 232) * rim[..., None]
        img = img * (0.78 + 0.22 * smooth(1.2 - 0.9 * np.abs(g)))[..., None]
        a_new = np.clip(alive + rim * 0.95, 0, 1)
        win = (slice(y0, y1), slice(x0, x1))
        rgb[win] = rgb[win] * (1 - a_new[..., None]) + img * a_new[..., None]
        A[win] = np.clip(A[win] * (1 - a_new) + a_new, 0, 1)
        union[win] = np.maximum(union[win], ins)
    # restos de papel y pegamento alrededor
    glue = smooth((N2 - 0.62) * 5) * blur(union, 14, 14).clip(0, 1) * 0.35
    glue_rgb = c(196, 176, 134)
    rgb = rgb * (A / np.maximum(A + glue * (1 - A), 1e-4))[..., None] + glue_rgb * (glue * (1 - A) / np.maximum(A + glue * (1 - A), 1e-4))[..., None]
    A = np.clip(A + glue * (1 - A), 0, 0.97)
    out = np.dstack([np.clip(rgb, 0, 1), A])
    write_png(f"{OUT_D}/D_carteles_rotos.png", out)
    print("[OK] decal carteles", round(float(A.mean()), 3))
    return out


def decal_parches():
    rng = np.random.default_rng(7007)
    H, W = 1024, 2048
    rgb = np.zeros((H, W, 3)); A = np.zeros((H, W))
    Nl = fnoise(rng, 3.4, H, W); Nm = fnoise(rng, 2.0, H, W)
    roll_h = norm01(blur(rng.standard_normal((H, W)), 55.0, 1.0))
    roll_v = norm01(blur(rng.standard_normal((H, W)), 1.0, 55.0))
    grime = fnoise(rng, 2.4, H, W)
    cols = [c(208, 192, 160), c(176, 150, 112), c(190, 196, 190), c(142, 168, 160), c(204, 164, 146), c(150, 130, 104)]
    specs = [("r", 360, 330, 540, 380), ("b", 1020, 250, 520, 300), ("r", 1560, 330, 560, 420),
             ("b", 520, 760, 440, 300), ("r", 1180, 770, 620, 340), ("r", 1760, 800, 400, 300)]
    Y, X = np.mgrid[0:H, 0:W]
    for k, (kind, cx, cy, w, h) in enumerate(specs):
        warp = 0.10 * (Nl - 0.5) * 2 + 0.030 * (Nm - 0.5) * 2
        u = (X - cx) / (w / 2); v = (Y - cy) / (h / 2)
        # "r" = parche rectangular de brocha/rodillo (esquinas casi rectas), "b" = mancha irregular
        d = np.maximum(np.abs(u), np.abs(v)) if kind == "r" else (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6)
        inside = d + warp * (1.0 if kind == "b" else 0.7)
        a = smooth((1.0 - inside) / 0.014)
        if a.max() <= 0:
            continue
        roll = roll_h if k % 2 == 0 else roll_v
        col_ = cols[k % len(cols)]
        img = col_[None, None, :] * (0.90 + 0.16 * roll)[..., None] * (0.90 + 0.18 * grime)[..., None]
        ridge = smooth((1 - inside) / 0.02) * (1 - smooth((1 - inside) / 0.06))     # reborde del rodillo
        img = img * (1 + 0.14 * ridge[..., None] * (1 if k % 2 else -1))
        thin = 0.62 + 0.30 * smooth((Nm - 0.35) * 2.2)                               # pintura delgada: deja ver el muro
        a = a * np.clip(thin + 0.18 * ridge, 0, 0.94)
        rgb = rgb * (1 - a[..., None]) + img * a[..., None]
        A = np.clip(A * (1 - a) + a, 0, 1)
    out = np.dstack([np.clip(rgb, 0, 1), A])
    write_png(f"{OUT_D}/D_parches_pintura.png", out)
    print("[OK] decal parches", round(float(A.mean()), 3))
    return out


def decal_oxido():
    rng = np.random.default_rng(8008)
    H, W = 2048, 1024
    Y, X = np.mgrid[0:H, 0:W]
    yt = Y / H
    St = norm01(blur(rng.standard_normal((H, W)), 2.0, 60.0))
    wobx = (fnoise(rng, 2.6, H, W) - 0.5) * 2 * 14
    acc = np.zeros((H, W)); bloom = np.zeros((H, W))
    srcx = np.sort(rng.uniform(40, W - 40, 11))
    patch = fnoise(rng, 2.6, H, W)
    for sx in srcx:
        wk = rng.uniform(9, 34)
        Lk = rng.uniform(380, 1500)
        wmod = (0.45 + 1.1 * noise1d(rng, H, 2.4))[:, None]                      # el chorro cambia de ancho
        gx = np.exp(-(((X - sx + wobx * (0.6 + 0.8 * yt)) / (wk * wmod)) ** 2))
        fall = smooth((Lk - Y) / (0.55 * Lk))
        acc = np.maximum(acc, gx * fall * (0.25 + 0.95 * St * (0.5 + patch)))
        bloom = np.maximum(bloom, 0.8 * np.exp(-(((X - sx) / (wk * 1.3)) ** 2 + ((Y - 24) / (wk * 1.8)) ** 2)))
    halo = blur(acc, 26.0, 34.0)
    rust = np.clip(acc * 0.85 + bloom * 0.9, 0, 1)
    a = np.clip(0.66 * rust + 0.30 * np.clip(halo * 1.6, 0, 1), 0, 0.78)
    flake = fnoise(rng, 0.7, H, W)
    a = a * (1 - 0.65 * smooth((flake - 0.76) * 7) * (rust > 0.15))
    grain = fnoise(rng, 1.8, H, W)
    tone = np.clip(rust * 0.75 + 0.35 * grain - 0.1, 0, 1)
    rgb = c(52, 28, 18) * (1 - tone[..., None]) + c(142, 70, 34) * tone[..., None]
    fringe = np.clip(halo * 2.0, 0, 1) * (1 - np.clip(rust * 1.4, 0, 1))
    rgb = rgb * (1 - fringe[..., None]) + c(112, 80, 50) * fringe[..., None]
    rgb[a < 0.01] = c(84, 48, 28)
    out = np.dstack([np.clip(rgb, 0, 1), a])
    write_png(f"{OUT_D}/D_oxido_chorreado.png", out)
    print("[OK] decal oxido", round(float(a.mean()), 3))
    return out


D = {"grafiti": decal_grafiti(), "carteles": decal_carteles(), "parches": decal_parches(), "oxido": decal_oxido()}


# ----------------------------------------------------------------- previews
def over(base, dec, y0, x0):
    h, w = dec.shape[:2]
    reg = base[y0:y0 + h, x0:x0 + w]
    a = dec[..., 3:4]
    base[y0:y0 + h, x0:x0 + w] = reg * (1 - a) + dec[..., :3] * a


def tile2048(wall, h=1024, w=2048):
    reps = (h // wall.shape[0] + 1, w // wall.shape[1] + 1, 1)
    return np.tile(wall, reps)[:h, :w].copy()


def thumb(img, w=512, h=256):
    s = max(1, img.shape[1] // w)
    t = img[::s, ::s][:h, :w]
    pad = np.zeros((h, w, 3)); pad[:t.shape[0], :t.shape[1]] = t[..., :3]
    return pad


names = ["tezontle", "cantera", "cal", "talavera", "estuco", "estuco2", "chiluca"]
tiles = [thumb(tile2048(WALLS[n], 512, 1024)[::1, ::1], 512, 256) for n in names]
tiles.append(np.ones((256, 512, 3)) * 0.2)
rows_ = [np.concatenate(tiles[k:k + 2], axis=1) for k in range(0, 8, 2)]
write_png(f"{PRE}/hoja_muros_nuevos.png", np.concatenate(rows_, axis=0))

for nm, dec, wall, pos in [("grafiti", D["grafiti"], WALLS["cal"], (0, 0)), ("carteles", D["carteles"], WALLS["cal"], (0, 0)),
                           ("parches", D["parches"], WALLS["estuco"], (0, 0))]:
    big = tile2048(wall); over(big, dec, *pos); write_png(f"{PRE}/decal_{nm}_sobre_muro.png", big[::2, ::2])
big = tile2048(WALLS["estuco"], 2048, 1024)
over(big, D["oxido"], 0, 0); write_png(f"{PRE}/decal_oxido_sobre_muro.png", big[::2, ::2])
print("LISTO")

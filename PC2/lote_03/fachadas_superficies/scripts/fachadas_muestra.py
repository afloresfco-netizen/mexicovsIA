"""Muestra de fachadas_superficies (Claude B, PC-2): 2 muros fotograficos CC0 + 2 decals procedurales.
blender -b --python fachadas_muestra.py -- <descargas_cc0> <salida_muros> <salida_decals> <previews>
"""
import sys, os, zlib, struct
import numpy as np
import bpy

SRC, OUT_M, OUT_D, PRE = sys.argv[sys.argv.index("--") + 1:][:4]
for d in (OUT_M, OUT_D, PRE):
    os.makedirs(d, exist_ok=True)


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
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)[::-1]
    return px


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


# ------------------------------------------------------------------ muros fotograficos
muros = {"Bricks097": "muro_ladrillo_rojo_sucio_cc0", "Concrete035": "muro_concreto_aparente_cc0"}
brick_bc = conc_bc = None
for aid, name in muros.items():
    base = f"{SRC}/{aid}/ex/{aid}_2K-PNG"
    col_ = load(base + "_Color.png")[..., :3]
    nor = load(base + "_NormalDX.png")[..., :3]
    rou = load(base + "_Roughness.png")[..., 0]
    write_png(f"{OUT_M}/T_{name}_BC.png", col_)
    write_png(f"{OUT_M}/T_{name}_N.png", nor)
    write_png(f"{OUT_M}/T_{name}_R.png", rou)
    print("[OK] muro", name, col_.shape)
    if aid == "Bricks097":
        brick_bc = col_
    else:
        conc_bc = col_


# ------------------------------------------------------------------ decal 1: humedad ascendente (2048x1024, tilea en horizontal)
def decal_humedad():
    rng = np.random.default_rng(1001)
    H, W = 1024, 2048
    yb = 1 - (np.arange(H)[:, None] + 0.5) / H                     # 0 abajo (zoclo) .. 1 arriba
    p1 = noise1d(rng, W, 2.2)[None, :]
    edge = 0.42 + 0.22 * (p1 - 0.5) * 2                            # altura media del frente humedo
    mott = fnoise(rng, 2.4, H, W)                                  # manchas grandes
    mott2 = fnoise(rng, 1.3, H, W)                                 # manchas medianas
    cap = norm01(blur(rng.standard_normal((H, W)), 5.0, 14.0))     # capilares verticales suaves
    # el frente se deforma con ruido 2D (parches), no con una linea de picos
    dist = edge - yb + 0.20 * (mott - 0.5) + 0.07 * (mott2 - 0.5) + 0.04 * (cap - 0.5)
    fall = np.clip(dist / 0.32, 0, 1)
    wet = smooth(fall) * (0.55 + 0.55 * mott2)
    a_d = np.clip(wet * (1.0 - 0.15 * yb) * 0.85, 0, 0.8)
    band = np.exp(-((dist - 0.04) / 0.035) ** 2) * (0.25 + 0.9 * mott2)
    a_s = np.clip(band * 0.4, 0, 0.42) * (dist > -0.01)
    dark = c(96, 82, 68) * (1 - fall)[..., None] + c(58, 50, 42) * fall[..., None]
    moss = smooth((0.14 - yb) / 0.14) * mott
    dark = dark * (1 - 0.5 * moss)[..., None] + c(52, 66, 38) * (0.5 * moss)[..., None]
    salt = c(228, 222, 206)
    a = a_d + a_s * (1 - a_d)
    rgb = (dark * a_d[..., None] + salt * (a_s * (1 - a_d))[..., None]) / np.maximum(a, 1e-4)[..., None]
    rgb[a < 0.01] = c(60, 52, 44)
    out = np.dstack([rgb, a])
    write_png(f"{OUT_D}/D_humedad_ascendente.png", out)
    print("[OK] decal humedad", round(float(a.mean()), 3))
    return out


# ------------------------------------------------------------------ decal 2: escurrimientos de lluvia (1024x2048, tilea en horizontal)
def decal_escurrimientos():
    rng = np.random.default_rng(2002)
    H, W = 2048, 1024
    yt = (np.arange(H)[:, None] + 0.5) / H                           # 0 arriba .. 1 abajo
    st = norm01(blur(rng.standard_normal((H, W)), 3.2, 70.0))
    st2 = norm01(blur(rng.standard_normal((H, W)), 7.0, 120.0))
    thin = 0.7 * smooth((st - 0.55) * 4.5) + 0.8 * smooth((st2 - 0.55) * 3.5)
    p = noise1d(rng, W, 1.6)[None, :]
    length = 0.10 + 0.70 * p ** 1.8
    ragged = 0.06 * (fnoise(rng, 1.5, H, W) - 0.5)
    lenmask = smooth((length - yt + ragged) / 0.18)
    soot = norm01(blur(rng.standard_normal((H, W)), 14.0, 140.0))
    soft = (1 - yt) ** 2.4 * (0.2 + 0.5 * soot)
    a = np.clip(0.72 * np.clip(thin, 0, 1) * lenmask * (1 - 0.3 * yt) + 0.5 * soft, 0, 0.75)
    tone = fnoise(rng, 1.4, H, W)
    rgb = c(40, 37, 34)[None, None, :] * (1 - tone[..., None]) + c(78, 66, 52)[None, None, :] * tone[..., None]
    rgb[a < 0.01] = c(58, 50, 42)
    out = np.dstack([rgb, a])
    write_png(f"{OUT_D}/D_escurrimientos_lluvia.png", out)
    print("[OK] decal escurrimientos", round(float(a.mean()), 3))
    return out


d1 = decal_humedad()
d2 = decal_escurrimientos()


# ------------------------------------------------------------------ previews (composicion 2x2 de muro con decal)
def over(base, dec, y0, x0):
    h, w = dec.shape[:2]
    reg = base[y0:y0 + h, x0:x0 + w]
    a = dec[..., 3:4]
    base[y0:y0 + h, x0:x0 + w] = reg * (1 - a) + dec[..., :3] * a


def prev(name, wall, parts):
    H, W = wall.shape[:2]
    big = np.tile(wall, (2, 1, 1))[:2048, :]                     # 2048 alto
    big = np.tile(big, (1, 2, 1))[:, :2048]
    big = big.copy()
    for dec, y0, x0 in parts:
        over(big, dec, y0, x0)
    write_png(f"{PRE}/{name}.png", big[::2, ::2])


prev("muestra_ladrillo_con_humedad", brick_bc, [(d1, 1024, 0)])
prev("muestra_concreto_con_escurrimientos", conc_bc, [(d2, 0, 0), (d2, 0, 1024)])
prev("muestra_ladrillo_humedad_y_escurrimientos", brick_bc, [(d1, 1024, 0), (d2, 0, 300)])
flat = np.ones((1024, 2048, 3)) * 0.78
over(flat, d1, 0, 0)
write_png(f"{PRE}/decal_humedad_sobre_gris.png", flat)
flat2 = np.ones((2048, 1024, 3)) * 0.78
over(flat2, d2, 0, 0)
write_png(f"{PRE}/decal_escurrimientos_sobre_gris.png", flat2[::2, ::2])
print("LISTO")

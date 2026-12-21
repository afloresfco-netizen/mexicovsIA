"""Texturas y decals del lote 05 (acotamiento y camellon) - Claude B (PC-2). Originales: numpy + PIL, sin descargas.
python3 texturas_lote05.py <texturas> <decals>
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX, DEC = sys.argv[1:3]


def save(path, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, optimize=True)


def blur(a, sx, sy):
    fx = np.fft.fftfreq(a.shape[1])[None, :]; fy = np.fft.fftfreq(a.shape[0])[:, None]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))))


def n01(a):
    lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def noise(rng, h, w, sx, sy):
    return n01(blur(rng.standard_normal((h, w)), sx, sy))


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def normal_dx(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny, nz = -gx * s, -gy * s, np.ones_like(h)
    l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    return np.dstack([nx / l * .5 + .5, ny / l * .5 + .5, nz / l * .5 + .5])


def rgb(*c):
    return np.array(c, float) / 255


# ----------------------------------------------------------------- asfalto de acotamiento (tile 4 m, 2048 px)
def asfalto():
    rng = np.random.default_rng(501)
    N = 2048
    fine = noise(rng, N, N, 0.7, 0.7)
    mid = noise(rng, N, N, 2.0, 2.0)
    big = noise(rng, N, N, 120, 120)
    mot = noise(rng, N, N, 30, 30)
    stones = np.clip((fine - 0.60) * 4.5, 0, 1) * np.clip((mid - 0.30) * 3, 0, 1)
    stones2 = np.clip((noise(rng, N, N, 1.2, 1.2) - 0.72) * 5, 0, 1)
    binder = rgb(64, 64, 66)[None, None, :] * (0.8 + 0.4 * fine)[..., None]
    st_col = (rgb(150, 147, 140)[None, None, :] * (1 - mid[..., None] * 0.5) + rgb(120, 104, 88)[None, None, :] * (mid[..., None] * 0.5))
    col = binder * (1 - stones[..., None]) + st_col * stones[..., None]
    col = col * (1 - 0.5 * stones2[..., None]) + rgb(176, 172, 164)[None, None, :] * 0.5 * stones2[..., None]
    col *= (0.82 + 0.34 * big[..., None]) * (0.92 + 0.16 * mot[..., None])
    col = np.clip(col * 1.05, 0, 1)
    h = 0.6 * fine + 0.5 * stones + 0.3 * stones2
    rough = np.clip(0.80 + 0.12 * (1 - stones) - 0.1 * mot, 0, 1)
    save(f"{TEX}/T_asfalto_acotamiento_BC.png", col)
    save(f"{TEX}/T_asfalto_acotamiento_N.png", normal_dx(blur(h, 0.5, 0.5), 3.0))
    save(f"{TEX}/T_asfalto_acotamiento_R.png", np.dstack([rough] * 3))
    # variante mojada: mas oscuro, charcos con rugosidad muy baja
    puddle = sm(0.52, 0.62, noise(rng, N, N, 55, 55) * 0.8 + 0.2 * noise(rng, N, N, 14, 14))
    wet = col * (0.62 - 0.12 * puddle[..., None])
    wr = np.clip(0.38 * (1 - puddle) + 0.04 * puddle + 0.1 * (1 - stones) * (1 - puddle), 0.03, 1)
    save(f"{TEX}/T_asfalto_acotamiento_mojado_BC.png", np.clip(wet, 0, 1))
    save(f"{TEX}/T_asfalto_acotamiento_mojado_R.png", np.dstack([wr] * 3))
    print("[OK] asfalto")


# ----------------------------------------------------------------- grava / tierra de borde (tile 2 m, 1024 px)
def stones_layer(rng, W, H, n, rmin, rmax, bias=None, base=None, tile=True, tile_y=True):
    """Devuelve (color RGBA 8x supersample reducido, altura L). Piedras elipticas con sombra, tileables."""
    S = 2
    col = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    hei = Image.new("L", (W * S, H * S), 0)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hei)
    pal = [(150, 142, 128), (120, 112, 100), (170, 158, 136), (98, 92, 84), (140, 120, 96), (180, 170, 150), (110, 98, 82)]
    for _ in range(n):
        x = rng.uniform(0, W)
        y = rng.uniform(0, H) if bias is None else H - bias(rng) * H
        r = rng.uniform(rmin, rmax) ** 1.0
        rx, ry = r * rng.uniform(0.7, 1.2), r * rng.uniform(0.6, 1.0)
        c = pal[rng.integers(len(pal))]
        k = rng.uniform(0.75, 1.1)
        cc = tuple(int(min(255, v * k)) for v in c)
        for dx in (-W, 0, W) if tile else (0,):
            for dy in (-H, 0, H) if (tile and tile_y) else (0,):
                X, Y = (x + dx) * S, (y + dy) * S
                if -50 < X < W * S + 50 and -50 < Y < H * S + 50:
                    dc.ellipse([X - rx * S + 2, Y - ry * S + 3, X + rx * S + 2, Y + ry * S + 3], fill=(20, 16, 12, 140))   # sombra
                    dc.ellipse([X - rx * S, Y - ry * S, X + rx * S, Y + ry * S], fill=cc + (255,))
                    dc.ellipse([X - rx * S * 0.55, Y - ry * S * 0.7, X + rx * S * 0.35, Y + ry * S * 0.2], fill=tuple(min(255, int(v * 1.18)) for v in cc) + (255,))
                    dh.ellipse([X - rx * S, Y - ry * S, X + rx * S, Y + ry * S], fill=int(120 + 120 * rng.random()))
    return col.resize((W, H), Image.LANCZOS), hei.resize((W, H), Image.LANCZOS)


def grava():
    rng = np.random.default_rng(502)
    N = 1024
    dirt_n = noise(rng, N, N, 6, 6)
    dirt = rgb(112, 88, 62)[None, None, :] * (0.7 + 0.5 * dirt_n)[..., None] * (0.85 + 0.3 * noise(rng, N, N, 1.2, 1.2))[..., None]
    img = Image.fromarray((np.clip(dirt, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    big_c, big_h = stones_layer(rng, N, N, 520, 4, 12)
    small_c, small_h = stones_layer(rng, N, N, 1700, 2, 5)
    img = Image.alpha_composite(img, big_c); img = Image.alpha_composite(img, small_c)
    col = np.asarray(img.convert("RGB")).astype(float) / 255
    h = np.maximum(np.asarray(big_h).astype(float), np.asarray(small_h).astype(float)) / 255 + 0.2 * dirt_n
    rough = np.clip(0.88 - 0.1 * (h > 0.5), 0, 1)
    save(f"{TEX}/T_grava_borde_BC.png", col)
    save(f"{TEX}/T_grava_borde_N.png", normal_dx(blur(h, 0.7, 0.7), 4.0))
    save(f"{TEX}/T_grava_borde_R.png", np.dstack([rough] * 3))
    print("[OK] grava")


# ----------------------------------------------------------------- lineas de pintura (RGBA 2048x80 = 4.0 x 0.156 m)
def linea(name, color, seed, wear=0.42):
    rng = np.random.default_rng(seed)
    W, H = 2048, 80
    ey = 5 + 4 * noise(rng, 1, W, 20, 1)[0]
    ey2 = H - 5 - 4 * noise(rng, 1, W, 20, 1)[0]
    yy = np.arange(H)[:, None]
    edge = sm(0, 1.5, yy - ey[None, :]) * sm(0, 1.5, ey2[None, :] - yy)
    big = noise(rng, H, W, 90, 6)
    chip = noise(rng, H, W, 3, 2.5)
    fine = noise(rng, H, W, 0.8, 0.8)
    worn = np.clip(sm(0.5, 0.72, big) * 0.9 + sm(1 - wear * 0.45, 1 - wear * 0.45 + 0.12, chip) * 0.8, 0, 1)
    alpha = edge * (1 - worn * 0.92) * (0.88 + 0.12 * fine)
    c = np.array(color)[None, None, :] / 255 * (0.82 + 0.2 * fine[..., None]) * (0.9 + 0.1 * noise(rng, H, W, 50, 5)[..., None])
    save(f"{TEX}/{name}.png", np.dstack([np.clip(c, 0, 1), np.clip(alpha, 0, 1)]))


# ----------------------------------------------------------------- decals
def ss_canvas(W, H, S=2):
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); return img, ImageDraw.Draw(img), S


def grietas(name, seed, W=1024, H=1024):
    rng = np.random.default_rng(seed)
    S = 2
    m = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(m)

    def crack(x, y, ang, length, wd, depth=0):
        pts = [(x, y)]
        steps = int(length / 9)
        for i in range(steps):
            ang += rng.normal(0, 0.28)
            x += math.cos(ang) * rng.uniform(6, 12); y += math.sin(ang) * rng.uniform(6, 12)
            pts.append((x, y))
            w = max(1.0, wd * (1 - i / max(steps, 1) * 0.8))
            d.line([pts[-2], pts[-1]], fill=255, width=int(w * S))
            if depth < 3 and rng.random() < 0.07:
                crack(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.2), length * rng.uniform(0.25, 0.5), wd * 0.6, depth + 1)
    for _ in range(3):
        crack(rng.uniform(0.2, 0.8) * W * S, rng.uniform(0.0, 0.08) * H * S, math.pi / 2 + rng.normal(0, 0.45), rng.uniform(0.9, 1.3) * H * S * 0.85, 6.0)
    a = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(float) / 255
    a = np.clip(blur(a, 0.5, 0.5) * 1.35, 0, 1) * (0.7 + 0.3 * noise(rng, H, W, 3, 3))
    col = np.dstack([np.full((H, W), 22 / 255), np.full((H, W), 21 / 255), np.full((H, W), 23 / 255)])
    save(f"{DEC}/{name}.png", np.dstack([col, np.clip(a * 0.95, 0, 1)]))


def aceite(name, seed, W=512, H=512):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    f = np.zeros((H, W))
    for _ in range(rng.integers(5, 9)):
        cx, cy = rng.normal(W / 2, W * 0.1), rng.normal(H / 2, H * 0.1)
        r = rng.uniform(40, 95)
        f += np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
    f = f / f.max() + 0.35 * (noise(rng, H, W, 6, 6) - 0.5)
    a = sm(0.35, 0.62, f) * (0.5 + 0.4 * sm(0.3, 0.9, f))
    a *= sm(0, 40, np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(float))
    col = np.dstack([np.full((H, W), 14 / 255), np.full((H, W), 12 / 255), np.full((H, W), 11 / 255)])
    save(f"{DEC}/{name}.png", np.dstack([col, np.clip(a * 0.75, 0, 1)]))


def parche(name, seed, W=1024, H=512):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    ed = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(float)
    jag = ed + 14 * (noise(rng, H, W, 5, 5) - 0.5)
    inside = sm(26, 29, jag)
    seal = sm(21, 23, jag) * (1 - sm(30, 33, jag))                 # sello negro del contorno
    fine = noise(rng, H, W, 0.7, 0.7); mid = noise(rng, H, W, 2, 2)
    st = np.clip((fine - 0.62) * 4.5, 0, 1) * mid
    col = rgb(46, 46, 49)[None, None, :] * (0.8 + 0.4 * fine[..., None]) * (1 - st[..., None]) + rgb(125, 122, 116)[None, None, :] * st[..., None]
    col *= (0.9 + 0.2 * noise(rng, H, W, 40, 40)[..., None])
    col = col * (1 - seal[..., None] * 0.7) + rgb(16, 16, 18)[None, None, :] * seal[..., None] * 0.7
    a = sm(20, 24, jag)
    save(f"{DEC}/{name}.png", np.dstack([np.clip(col, 0, 1), np.clip(a, 0, 1)]))


def frenado(name, seed, W=512, H=2048):
    rng = np.random.default_rng(seed)
    S = 2
    m = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(m)
    for cx in (W * 0.34, W * 0.66):
        pts = []
        for i in range(0, H + 1, 16):
            t = i / H
            pts.append((cx + 55 * math.sin(t * 2.2) * t + rng.normal(0, 0.6), i))
        d.line([(x * S, y * S) for x, y in pts], fill=255, width=int(30 * S), joint="curve")
    a = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(float) / 255
    t = np.linspace(0, 1, H)[:, None]
    streak = noise(rng, H, W, 0.8, 30) * 0.7 + noise(rng, H, W, 3, 3) * 0.3
    a = a * sm(0.0, 0.12, t) * (1 - sm(0.8, 1.0, t)) * sm(0.28, 0.6, streak) * 0.75
    a = blur(a, 1.2, 1.2)
    col = np.dstack([np.full((H, W), 10 / 255), np.full((H, W), 10 / 255), np.full((H, W), 11 / 255)])
    save(f"{DEC}/{name}.png", np.dstack([col, np.clip(a, 0, 1)]))


def pasto_borde(name, seed, W=2048, H=512):
    """Maleza que invade el pavimento desde abajo (la base del decal se pega al borde). Tilea en X."""
    rng = np.random.default_rng(seed)
    S = 2
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # banda de tierra en la base
    dirt = noise(rng, H, W, 4, 4)
    band = np.clip(1 - np.arange(H)[::-1][:, None] / (H * 0.22) * (0.8 + 0.5 * noise(rng, H, W, 30, 6)), 0, 1)
    dcol = rgb(96, 76, 54)[None, None, :] * (0.7 + 0.5 * dirt)[..., None]
    bimg = Image.fromarray((np.dstack([dcol, band * 0.9]) * 255).astype(np.uint8), "RGBA").resize((W * S, H * S), Image.LANCZOS)
    img = Image.alpha_composite(img, bimg); d = ImageDraw.Draw(img)
    greens = [(62, 98, 36), (88, 122, 44), (118, 138, 52), (150, 146, 64), (172, 150, 84), (70, 108, 50)]
    blades = []
    for _ in range(3200):
        x = rng.uniform(0, W)
        yb = H - (rng.beta(1.0, 3.2) * H * 0.55) - 2
        ln = rng.uniform(25, 120) * (1.0 - 0.45 * (H - yb) / H)
        blades.append((yb, x, ln, rng.normal(0, 0.28), rng.integers(len(greens)), rng.uniform(1.4, 3.2)))
    blades.sort()
    for yb, x, ln, lean, ci, wd in blades:
        c = greens[ci]; k = rng.uniform(0.8, 1.15)
        cc = tuple(int(min(255, v * k)) for v in c) + (255,)
        for dx in (-W, 0, W):
            pts = []
            for t in np.linspace(0, 1, 6):
                pts.append(((x + dx + lean * ln * t * t * 1.4 + rng.normal(0, 0.15)) * S, (yb - ln * t) * S))
            if -20 < pts[0][0] < W * S + 20:
                d.line(pts, fill=cc, width=max(1, int(wd * S * (1 - 0.0))), joint="curve")
    out = img.resize((W, H), Image.LANCZOS)
    out.save(f"{DEC}/{name}.png", optimize=True)


def grava_borde(name, seed, W=2048, H=512):
    rng = np.random.default_rng(seed)
    big_c, _ = stones_layer(rng, W, H, 1100, 5, 16, bias=lambda r: r.beta(1.0, 2.6) * 0.62, tile_y=False)
    mid_c, _ = stones_layer(rng, W, H, 4200, 2, 6, bias=lambda r: r.beta(1.0, 2.0) * 0.6, tile_y=False)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dust = noise(rng, H, W, 25, 6)
    ramp = np.clip(1 - (H - 1 - np.arange(H))[:, None] / (H * 0.38), 0, 1) ** 1.4
    da = ramp * (0.35 + 0.5 * dust) * 0.75
    dcol = rgb(150, 126, 96)[None, None, :] * (0.8 + 0.4 * noise(rng, H, W, 3, 3))[..., None]
    img = Image.alpha_composite(img, Image.fromarray((np.dstack([dcol, da]) * 255).astype(np.uint8), "RGBA"))
    img = Image.alpha_composite(img, mid_c); img = Image.alpha_composite(img, big_c)
    img.save(f"{DEC}/{name}.png", optimize=True)


asfalto(); grava()
linea("T_linea_blanca_A_BC", (236, 234, 226), 511); linea("T_linea_blanca_B_BC", (236, 234, 226), 512, 0.55)
linea("T_linea_amarilla_A_BC", (232, 176, 24), 513); linea("T_linea_amarilla_B_BC", (232, 176, 24), 514, 0.55)
print("[OK] lineas")
grietas("D_grietas_asfalto_A", 521); grietas("D_grietas_asfalto_B", 522)
aceite("D_mancha_aceite_A", 531); aceite("D_mancha_aceite_B", 532)
parche("D_parche_asfalto_A", 541)
frenado("D_marcas_frenado_A", 551)
print("[OK] decals asfalto")
pasto_borde("D_pasto_borde_A", 561); pasto_borde("D_pasto_borde_B", 562)
grava_borde("D_grava_borde_A", 571); grava_borde("D_grava_borde_B", 572)
print("[OK] decals de borde")

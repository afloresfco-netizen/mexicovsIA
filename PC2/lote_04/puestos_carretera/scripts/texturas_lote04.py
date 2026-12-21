"""Texturas del lote 04 (puestos de carretera) - Claude B (PC-2). Originales, generadas por script (numpy + PIL).
python3 texturas_lote04.py <carpeta_texturas>
Salidas: T_madera_vieja_{BC,N,R}, T_lamina_corrugada_{BC,N,R}, T_lona_puestos_{BC,R}, T_paleta_puestos_BC, T_letreros_BC, letreros_uv.json
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TEX = sys.argv[1]
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FL = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FN = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"


def save(path, a, mode=None):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(a).save(path, optimize=True)


def blur(a, sx, sy):
    fx = np.fft.fftfreq(a.shape[1])[None, :]; fy = np.fft.fftfreq(a.shape[0])[:, None]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))))


def n01(a):
    lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def noise(rng, h, w, sx, sy):
    return n01(blur(rng.standard_normal((h, w)), sx, sy))


def normal_dx(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny, nz = -gx * s, -gy * s, np.ones_like(h)          # DirectX: verde invertido
    l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    return np.dstack([nx / l * .5 + .5, ny / l * .5 + .5, nz / l * .5 + .5])


def rgb(*c):
    return np.array(c, float) / 255


# ---------------------------------------------------------------- madera vieja (tablones horizontales, tilea)
def madera():
    rng = np.random.default_rng(404)
    N = 1024; P = 6; ph = N // P
    base = np.zeros((N, N, 3)); height = np.zeros((N, N))
    woods = [rgb(150, 112, 74), rgb(128, 92, 60), rgb(168, 130, 90), rgb(110, 80, 54), rgb(140, 104, 70), rgb(158, 120, 82)]
    paints = [rgb(70, 110, 140), rgb(60, 120, 90), rgb(160, 60, 50), rgb(190, 170, 110)]
    grain_big = noise(rng, N, N, 40, 1.4)
    grain_fine = noise(rng, N, N, 10, 0.8)
    patch = noise(rng, N, N, 22, 22)
    chip = noise(rng, N, N, 3, 3)
    for i in range(P):
        y0, y1 = i * ph, (i + 1) * ph
        w = woods[i % len(woods)] * rng.uniform(0.85, 1.1)
        g = (0.55 * grain_big[y0:y1] + 0.45 * grain_fine[y0:y1])[..., None]
        col = w[None, None, :] * (0.65 + 0.7 * g)
        if i % 3 == 1 or i == 4:                                    # tablon pintado y descascarado
            pc = paints[(i * 7) % len(paints)]
            m = np.clip((patch[y0:y1] - 0.30) * 5, 0, 1) * np.clip((chip[y0:y1] - 0.18) * 3.2, 0, 1)
            pcol = pc[None, None, :] * (0.8 + 0.3 * grain_fine[y0:y1][..., None])
            col = col * (1 - m[..., None]) + pcol * m[..., None]
        base[y0:y1] = col
        height[y0:y1] = 0.5 + 0.25 * grain_big[y0:y1]
        # juntas oscuras
        e = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1])
        gap = np.clip(1 - e / 5.0, 0, 1)[:, None]
        base[y0:y1] *= (1 - 0.7 * gap)[..., None]
        height[y0:y1] -= 0.6 * gap
    dirt = noise(rng, N, N, 30, 30)[..., None]
    base *= (0.85 + 0.3 * dirt)
    rough = np.clip(0.72 + 0.2 * grain_fine - 0.1 * (base.mean(2) > 0.5), 0, 1)
    save(f"{TEX}/T_madera_vieja_BC.png", np.clip(base, 0, 1))
    save(f"{TEX}/T_madera_vieja_N.png", normal_dx(blur(height, 0.6, 0.6), 5.0))
    save(f"{TEX}/T_madera_vieja_R.png", np.dstack([rough] * 3))
    print("[OK] madera")


# ---------------------------------------------------------------- lamina corrugada (8 ondas por tile)
def lamina():
    rng = np.random.default_rng(405)
    N = 1024; period = N / 8
    u = np.arange(N)[None, :] + 0.5
    wave = np.sin(2 * np.pi * u / period) * np.ones((N, 1))
    height = 0.5 + 0.5 * wave
    dirt = noise(rng, N, N, 40, 40)
    streak = noise(rng, N, N, 3, 70)
    rust_m = np.clip((streak - 0.55) * 3.0, 0, 1) * np.clip((dirt - 0.25) * 2.5, 0, 1)
    spots = np.clip((noise(rng, N, N, 6, 6) - 0.72) * 5, 0, 1)
    rust_m = np.clip(rust_m + spots * 0.9, 0, 1)
    zinc = rgb(158, 164, 166) * (0.75 + 0.35 * noise(rng, N, N, 80, 20))[..., None]
    rust = rgb(142, 72, 38) * (0.7 + 0.5 * noise(rng, N, N, 4, 4))[..., None]
    col = zinc * (1 - rust_m[..., None]) + rust * rust_m[..., None]
    col *= (0.72 + 0.28 * (0.5 + 0.5 * wave))[..., None]
    col *= (0.88 + 0.2 * dirt)[..., None]
    rough = np.clip(0.38 + 0.4 * rust_m + 0.12 * dirt, 0, 1)
    save(f"{TEX}/T_lamina_corrugada_BC.png", np.clip(col, 0, 1))
    save(f"{TEX}/T_lamina_corrugada_N.png", normal_dx(height, 9.0))
    save(f"{TEX}/T_lamina_corrugada_R.png", np.dstack([rough] * 3))
    print("[OK] lamina")


# ---------------------------------------------------------------- lonas (4 franjas de 256 px, rayas de 128 px)
def lonas():
    rng = np.random.default_rng(406)
    W, B = 1024, 256
    pairs = [(rgb(188, 36, 34), rgb(232, 222, 200)), (rgb(34, 82, 160), rgb(232, 224, 205)),
             (rgb(240, 190, 40), rgb(234, 226, 206)), (rgb(40, 130, 74), rgb(232, 224, 205))]
    out = np.zeros((4 * B, W, 3)); rough = np.zeros((4 * B, W))
    for b, (c1, c2) in enumerate(pairs):
        stripe = ((np.arange(W) // 128) % 2)[None, :] * np.ones((B, 1))
        col = c1[None, None, :] * (1 - stripe[..., None]) + c2[None, None, :] * stripe[..., None]
        weave = noise(rng, B, W, 0.5, 0.5)
        wr = noise(rng, B, W, 36, 9)
        dirt = noise(rng, B, W, 25, 25)
        fade = noise(rng, B, W, 60, 60)
        col = col * (0.82 + 0.16 * weave[..., None]) * (0.78 + 0.4 * wr[..., None]) * (0.86 + 0.22 * dirt[..., None])
        col = col * (1 - 0.28 * fade[..., None]) + 0.28 * fade[..., None] * np.array([0.78, 0.76, 0.7])
        edge = np.minimum(np.arange(W) % 128, 127 - np.arange(W) % 128)[None, :]
        col *= (1 - 0.25 * np.clip(1 - edge / 3.0, 0, 1))[..., None]
        out[b * B:(b + 1) * B] = col
        rough[b * B:(b + 1) * B] = 0.8 + 0.15 * weave
    save(f"{TEX}/T_lona_puestos_BC.png", np.clip(out, 0, 1))
    save(f"{TEX}/T_lona_puestos_R.png", np.dstack([rough] * 3))
    print("[OK] lonas")


# ---------------------------------------------------------------- paleta 8x4 (celdas de 64 px)
PAL = [(228, 118, 22), (190, 38, 28), (128, 168, 40), (236, 192, 44), (46, 98, 44), (112, 52, 100), (108, 70, 42), (228, 218, 196),
       (32, 82, 164), (202, 42, 40), (150, 152, 156), (30, 30, 33), (52, 122, 62), (172, 32, 72), (184, 74, 32), (148, 146, 138),
       (176, 92, 56), (40, 140, 70), (240, 238, 232), (52, 56, 62), (240, 205, 60), (164, 120, 78), (30, 140, 160), (214, 44, 110),
       (235, 120, 40), (240, 170, 40), (72, 92, 40), (150, 190, 120), (120, 26, 26), (24, 44, 92), (180, 128, 60), (22, 22, 24)]


def paleta():
    rng = np.random.default_rng(407)
    img = np.zeros((256, 512, 3))
    for i, c in enumerate(PAL):
        r, k = divmod(i, 8)
        cell = rgb(*c)[None, None, :] * (0.96 + 0.08 * noise(rng, 64, 64, 6, 6))[..., None]
        img[r * 64:(r + 1) * 64, k * 64:(k + 1) * 64] = cell
    save(f"{TEX}/T_paleta_puestos_BC.png", np.clip(img, 0, 1))
    print("[OK] paleta")


# ---------------------------------------------------------------- letreros pintados a mano (atlas 2048x2048)
BANNERS = [  # clave, texto, fondo, texto, borde
    ("elotes", "ELOTES Y ESQUITES", (240, 200, 50), (170, 30, 30), (170, 30, 30)),
    ("fruta", "FRUTA FRESCA", (36, 120, 52), (240, 236, 220), (240, 200, 50)),
    ("fonda", "FONDA DOÑA LUPE", (170, 36, 36), (242, 232, 210), (242, 232, 210)),
    ("tacos", "TACOS AL PASTOR", (238, 230, 208), (160, 30, 30), (160, 30, 30)),
    ("aguas", "AGUAS FRESCAS", (30, 134, 152), (244, 240, 226), (244, 240, 226)),
    ("comida", "COMIDA CORRIDA", (242, 200, 50), (30, 30, 30), (30, 30, 30)),
    ("barbacoa", "BARBACOA Y CONSOMÉ", (110, 72, 44), (240, 226, 196), (240, 226, 196)),
    ("tamales", "TAMALES · ATOLE", (50, 120, 70), (244, 206, 60), (244, 206, 60)),
    ("quesadillas", "QUESADILLAS", (228, 110, 36), (250, 244, 230), (250, 244, 230)),
    ("nopales", "NOPALES · TUNAS", (150, 190, 100), (150, 30, 40), (150, 30, 40)),
    ("cafe", "CAFÉ DE OLLA", (236, 222, 190), (96, 58, 34), (96, 58, 34)),
    ("jugos", "JUGOS · LICUADOS", (206, 62, 112), (250, 244, 230), (250, 244, 230)),
    ("micheladas", "MICHELADAS", (240, 196, 46), (170, 30, 30), (170, 30, 30)),
    ("gorditas", "GORDITAS", (180, 80, 40), (250, 236, 200), (250, 236, 200)),
    ("miel", "MIEL Y QUESO", (236, 170, 40), (84, 44, 24), (84, 44, 24)),
    ("bienvenidos", "BIENVENIDOS", (34, 82, 160), (250, 244, 230), (240, 190, 40)),
    ("pan", "PAN DE PUEBLO", (232, 214, 176), (120, 50, 30), (120, 50, 30)),
    ("carnitas", "CARNITAS", (196, 96, 36), (250, 242, 220), (250, 242, 220)),
    ("abierto", "ABIERTO", (40, 140, 74), (250, 250, 240), (250, 250, 240)),
    ("banos", "BAÑOS $5", (230, 230, 220), (30, 70, 140), (30, 70, 140)),
]
MENUS = [
    ("menu_comida", "COMIDA DEL DÍA", [("Sopa de fideo", ""), ("Arroz y frijoles", ""), ("Mole con pollo", "$75"), ("Bistec ranchero", "$80"),
                                       ("Chiles rellenos", "$85"), ("Agua de sabor", "$15")], "chalk"),
    ("menu_tacos", "TACOS", [("Pastor", "$15"), ("Suadero", "$18"), ("Campechano", "$20"), ("Gringa", "$35"), ("Refresco", "$20"), ("Agua fresca", "$15")], "chalk"),
    ("menu_fruta", "FRUTA", [("Naranja kg", "$18"), ("Limón kg", "$25"), ("Mango kg", "$35"), ("Sandía pza", "$60"), ("Plátano kg", "$22"), ("Piña pza", "$40")], "paper"),
    ("menu_aguas", "AGUAS", [("Jamaica", "$20"), ("Horchata", "$20"), ("Limón con chía", "$20"), ("Tamarindo", "$20"), ("Litro", "$35"), ("Vaso grande", "$25")], "paper"),
]


def fit_font(path, text, maxw, maxh, start=150):
    s = start
    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while s > 8:
        f = ImageFont.truetype(path, s)
        b = dummy.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= maxw and b[3] - b[1] <= maxh:
            return f, b
        s -= 2
    return ImageFont.truetype(path, 8), dummy.textbbox((0, 0), text, font=ImageFont.truetype(path, 8))


def weather(img, rng, strength=1.0):
    a = np.asarray(img).astype(float) / 255
    h, w = a.shape[:2]
    dirt = noise(rng, h, w, 18, 18)[..., None]
    streak = noise(rng, h, w, 2, 38)[..., None]
    a = a * (0.88 + 0.16 * dirt) * (1 - 0.18 * strength * np.clip(streak - 0.55, 0, 1) * 2.2)
    chip = np.clip((noise(rng, h, w, 2.5, 2.5) - 0.86) * 8, 0, 1)[..., None] * strength
    a = a * (1 - chip) + np.array([0.43, 0.32, 0.22]) * chip
    edge = np.minimum(np.minimum(np.arange(h)[:, None], h - 1 - np.arange(h)[:, None]),
                      np.minimum(np.arange(w)[None, :], w - 1 - np.arange(w)[None, :]))
    a *= (1 - 0.35 * np.clip(1 - edge / 6.0, 0, 1))[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def letreros():
    rng = np.random.default_rng(408)
    W = H = 2048
    atlas = Image.new("RGB", (W, H), (60, 60, 60))
    uv = {}

    def rect(key, x0, y0, w, h):
        uv[key] = dict(u0=x0 / W, u1=(x0 + w) / W, v0=1 - (y0 + h) / H, v1=1 - y0 / H, aspect=w / h)

    for i, (key, text, bg, fg, bd) in enumerate(BANNERS):
        col, row = divmod(i, 12)
        x0, y0, w, h = col * 1024, row * 128, 1024, 128
        cell = Image.new("RGB", (w, h), bg)
        d = ImageDraw.Draw(cell)
        d.rectangle([5, 5, w - 6, h - 6], outline=bd, width=5)
        d.rectangle([13, 13, w - 14, h - 14], outline=bd, width=2)
        f, b = fit_font(FB, text, w - 90, h - 46, 110)
        tw, th = b[2] - b[0], b[3] - b[1]
        pos = ((w - tw) / 2 - b[0] + rng.uniform(-2, 2), (h - th) / 2 - b[1])
        d.text((pos[0] + 3, pos[1] + 3), text, font=f, fill=tuple(int(c * 0.45) for c in bg))      # sombra de pintura
        d.text(pos, text, font=f, fill=fg)
        atlas.paste(weather(cell, rng), (x0, y0))
        rect(key, x0, y0, w, h)
    for j, (key, title, items, style) in enumerate(MENUS):
        x0, y0, w, h = j * 512, 1536, 512, 512
        bg = (34, 52, 44) if style == "chalk" else (238, 232, 212)
        fg = (240, 238, 226) if style == "chalk" else (40, 40, 40)
        acc = (246, 214, 90) if style == "chalk" else (170, 30, 30)
        cell = Image.new("RGB", (w, h), bg)
        d = ImageDraw.Draw(cell)
        d.rectangle([8, 8, w - 9, h - 9], outline=acc, width=6)
        ft, bt = fit_font(FB, title, w - 120, 70, 70)
        d.text(((w - (bt[2] - bt[0])) / 2 - bt[0], 28 - bt[1]), title, font=ft, fill=acc)
        d.line([40, 112, w - 40, 112], fill=acc, width=3)
        fi = ImageFont.truetype(FB, 31)
        for k, (n, p) in enumerate(items):
            y = 132 + k * 58
            d.text((38, y), n, font=fi, fill=fg)
            if p:
                pb = d.textbbox((0, 0), p, font=fi)
                d.text((w - 38 - (pb[2] - pb[0]), y), p, font=fi, fill=acc)
                nb = d.textbbox((0, 0), n, font=fi)
                for xx in range(38 + nb[2] + 10, w - 38 - (pb[2] - pb[0]) - 10, 12):
                    d.point((xx, y + 30), fill=fg)
        atlas.paste(weather(cell, rng, 1.2), (x0, y0))
        rect(key, x0, y0, w, h)
    atlas.save(f"{TEX}/T_letreros_BC.png", optimize=True)
    json.dump(uv, open(f"{TEX}/letreros_uv.json", "w"), indent=1)
    print("[OK] letreros", len(uv))


madera(); lamina(); lonas(); paleta(); letreros()

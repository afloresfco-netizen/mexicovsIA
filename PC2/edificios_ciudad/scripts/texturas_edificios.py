"""Texturas originales para los edificios de ciudad (Claude B1, PC-2). python3 texturas_edificios.py <salida>
T_ventanas_ciudad (BC,R,E): atlas 4x4 de vidrios con interior. T_cortina_metalica (BC,N,R): tilea, 1.6 m.
T_detalle_ciudad (BC,R): atlas 4x4 de materiales chicos. T_rotulos_ciudad (BC): los 40 letreros ficticios del juego.
Uso: python3 texturas_edificios.py <salida> <carpeta LAPTOP/referencias/letreros con los JPG reales>"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fbm(n, seed, octs=6, base=4):
    r = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1; tot = 0
    for o in range(octs):
        k = base * 2 ** o
        if k > n:
            break
        g = np.pad((r.random((k, k)) * 255).astype(np.uint8), 2, mode="wrap")
        a = np.asarray(Image.fromarray(g).resize((int(n * (k + 4) / k),) * 2, Image.BICUBIC), float) / 255
        m = (a.shape[0] - n) // 2; out += amp * a[m:m + n, m:m + n]; tot += amp; amp *= .55
    return out / tot


def save(a, n):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{OUT}/{n}.png")


# ---------------------------------------------------------------- ventanas
N = 512; rng = np.random.default_rng(26)
BC = np.zeros((2048, 2048, 3)); RO = np.zeros((2048, 2048)); EM = np.zeros((2048, 2048, 3))
yy, xx = np.mgrid[0:1:N * 1j, 0:1:N * 1j]
TELA = [(196, 184, 160), (168, 150, 128), (150, 96, 84), (122, 140, 150), (205, 200, 190), (186, 174, 146), (110, 128, 108), (188, 168, 172)]
LIT = {1, 4, 7, 10, 13}
for i in range(16):
    amb = np.array((34, 36, 40.)); wall = np.array(TELA[(i * 3) % 8], float) * .28
    room = amb + (wall - amb) * np.clip(1.2 - np.abs(yy - .45) * 1.4, 0, 1)[..., None]
    room = room * (1.15 - .75 * yy[..., None])                                            # fondo del cuarto
    im = Image.fromarray(np.clip(room, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    x0 = int(rng.uniform(.2, .55) * N)                                                    # mueble, cuadro, lampara
    d.rectangle((x0, 330, x0 + 170, 512), fill=(30, 25, 21)); d.rectangle((x0 + 20, 150, x0 + 105, 225), fill=(62, 56, 48))
    d.rectangle((x0 + 28, 158, x0 + 97, 217), fill=(44, 52, 56))
    if i in LIT:
        d.ellipse((236, 40, 276, 80), fill=(230, 200, 150))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), float).copy()
    tipo = i % 4; c = np.array(TELA[rng.integers(8)], float); mask = np.zeros((N, N))
    ph = fbm(N, 100 + i, 4, 3)
    fold = .62 + .30 * np.sin((xx * rng.uniform(13, 20) + ph * .45) * 2 * np.pi) * (.55 + .45 * ph) + .08 * np.sin(xx * 97 + ph * 5)
    if tipo == 0:                                                                         # dos cortinas abiertas
        w = rng.uniform(.18, .32); mask = ((xx < w + .03 * np.sin(yy * 5)) | (xx > 1 - w * rng.uniform(.6, 1.2))).astype(float)
    elif tipo == 1:                                                                       # visillo corrido
        mask = np.full((N, N), .80)
    elif tipo == 2:                                                                       # persiana
        h = rng.uniform(.45, .95); mask = (yy < h) * 1.; fold = .55 + .45 * ((yy * 34) % 1) ** .6
    else:                                                                                 # una cortina de lado
        w = rng.uniform(.45, .7); mask = ((xx < w) if i % 8 < 4 else (xx > 1 - w)) * 1.
    mask = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    tela = c * fold[..., None] * (.78 - .22 * yy[..., None]) * .72
    a = a * (1 - mask[..., None]) + tela * mask[..., None]
    s = np.clip((fbm(N, 200 + i) - .45) * 3, 0, 1); borde = np.clip(1 - np.minimum.reduce([xx, 1 - xx, 1 - yy]) * 14, 0, 1)
    polvo = np.clip(.10 * s + .30 * borde * s + .05, 0, .5)
    a = a * (1 - polvo[..., None]) + np.array((132, 122, 106)) * polvo[..., None]
    r, k = divmod(i, 4); sl = np.s_[r * N:(r + 1) * N, k * N:(k + 1) * N]
    BC[sl] = a; RO[sl] = 14 + 150 * polvo
    if i in LIT:
        glow = np.exp(-(((xx - .5) / .55) ** 2 + ((yy - .2) / .7) ** 2))
        EM[sl] = np.clip((a * .5 + 45) * glow[..., None] * np.array((1.5, 1.08, .62)) * (1 + 1.1 * mask[..., None]), 0, 255)
save(BC, "T_ventanas_ciudad_BC"); save(RO, "T_ventanas_ciudad_R"); save(EM, "T_ventanas_ciudad_E")

# ---------------------------------------------------------------- cortina metalica (lamas de 8 cm, tile 1.28 m)
S = 1024; y, x = np.mgrid[0:S, 0:S] / S; t = (y * 16) % 1
hgt = np.sin(np.pi * np.clip(t / .82, 0, 1)) ** .6; n1, n2, n3 = fbm(S, 1), fbm(S, 2, base=12), fbm(S, 3, base=3)
gris = np.array((150, 152, 150.)) * (.80 + .3 * n2)[..., None] * (.66 + .34 * hgt)[..., None]
ox = np.clip((n1 * .7 + n3 * .3 - .53 + .10 * (t > .82)) * 6, 0, 1)
oxc = np.array((108, 62, 36.)) * (.6 + .8 * n2)[..., None]
cb = gris * (1 - ox[..., None] * .8) + oxc * ox[..., None] * .8; cb *= (1 - .35 * (t > .84))[..., None]
save(cb, "T_cortina_metalica_BC"); save(110 + 100 * ox + 30 * n2, "T_cortina_metalica_R")
hh = hgt * 10 + n2 * 1.2
gx = np.roll(hh, -1, 1) - np.roll(hh, 1, 1); gy = np.roll(hh, -1, 0) - np.roll(hh, 1, 0)
nn = np.dstack((-gx, -gy, np.full_like(gx, 1.6))); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
save((nn * .5 + .5) * 255, "T_cortina_metalica_N")                                          # DirectX (verde hacia abajo)

# ---------------------------------------------------------------- detalle: celdas con desgaste
CEL = [("aluminio", (146, 148, 148), .4), ("herreria", (34, 34, 36), .55), ("tinaco_negro", (30, 31, 33), .6), ("tinaco_beige", (186, 168, 134), .6),
       ("varilla", (112, 62, 38), .85), ("imper_rojo", (142, 62, 46), .85), ("losa", (128, 124, 116), .9), ("concreto", (148, 143, 133), .9),
       ("puerta_verde", (44, 74, 62), .5), ("puerta_cafe", (78, 50, 34), .5), ("blanco", (196, 192, 182), .6), ("gas", (150, 154, 156), .45),
       ("zoclo", (92, 62, 54), .7), ("cantera", (150, 138, 124), .85), ("block", (134, 132, 126), .95), ("toldo", (120, 44, 40), .85)]
BC = np.zeros((2048, 2048, 3)); RO = np.zeros((2048, 2048))
for i, (_, c, ro) in enumerate(CEL):
    a1, a2, a3 = fbm(N, 300 + i), fbm(N, 340 + i, base=20), fbm(N, 380 + i, 5, 3)
    m = np.clip((a1 - .5) * 4, 0, 1); cc = np.array(c, float) * (.74 + .5 * a2)[..., None]
    dirt = np.array((92, 80, 64.)) if sum(c) > 200 else np.array((86, 80, 72.))
    cc = cc * (1 - .42 * m[..., None]) + dirt * .42 * m[..., None]
    if _ in ("herreria", "puerta_verde", "puerta_cafe", "aluminio", "gas", "blanco"):
        o = np.clip((a3 * .6 + a2 * .4 - .62) * 9, 0, 1)[..., None] * dict(aluminio=.15, blanco=.12, gas=.35).get(_, .7); cc = cc * (1 - o) + np.array((112, 60, 34.)) * o
    if _ == "block":                                                                        # hiladas de block
        jy = (np.mgrid[0:N, 0:N][0] % 64) < 5; row = np.mgrid[0:N, 0:N][0] // 64
        jx = ((np.mgrid[0:N, 0:N][1] + (row % 2) * 64) % 128) < 5; cc = np.where((jy | jx)[..., None], cc * .72, cc)
    r, k = divmod(i, 4); sl = np.s_[r * N:(r + 1) * N, k * N:(k + 1) * N]; BC[sl] = cc; RO[sl] = 255 * np.clip(ro + .25 * m - .1 * a2, 0, 1)
save(BC, "T_detalle_ciudad_BC"); save(RO, "T_detalle_ciudad_R")

# ---------------------------------------------------------------- rotulos: los 40 letreros del juego (laptop), 4 x 16 celdas de 512x128
import glob
L = sys.argv[2]; fs = sorted(glob.glob(f"{L}/centro/*.jpg")) + sorted(glob.glob(f"{L}/polanco/*.jpg")); assert len(fs) == 40, len(fs)
im = Image.new("RGB", (2048, 2048), (150, 144, 132))
for i, f in enumerate(fs):
    im.paste(Image.open(f).convert("RGB").resize((512, 128), Image.LANCZOS), ((i % 4) * 512, (i // 4) * 128))
a = np.asarray(im, float); w, w2 = fbm(2048, 7), fbm(2048, 8, base=24); k = np.clip((w - .5) * 5, 0, 1)[..., None] * .22
a = a * (1 - k) + np.array((140, 126, 106)) * k; a *= (.82 + .22 * w2)[..., None]
save(a, "T_rotulos_ciudad_BC")
print("texturas ok")

"""Texturas originales de la caseta (Claude B, PC-2): atlas de rotulos + humo. python3 texturas_caseta.py <salida>"""
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
S = 2048
F = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",) if os.path.exists(p))


def fbm(n, seed, octs=6, base=4):
    r = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1; tot = 0
    for o in range(octs):
        k = base * 2 ** o
        if k > n:
            break
        g = (r.random((k, k)) * 255).astype(np.uint8)
        g = np.pad(g, 2, mode="wrap")
        im = Image.fromarray(g).resize((int(n * (k + 4) / k),) * 2, Image.BICUBIC)
        a = np.asarray(im, float) / 255; m = (a.shape[0] - n) // 2
        out += amp * a[m:m + n, m:m + n]; tot += amp; amp *= .55
    return out / tot


img = Image.new("RGB", (S, S), (90, 90, 90)); d = ImageDraw.Draw(img); UV = {}


def sign(key, x, y, w, h, bg, lines, fg=(245, 245, 238), border=True):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg)
    if border:
        d.rounded_rectangle((x + 8, y + 8, x + w - 9, y + h - 9), radius=16, outline=fg, width=5)
    for txt, cy, size, *al in lines:
        f = ImageFont.truetype(F, size)
        while d.textlength(txt, font=f) > w - 50:
            size -= 2; f = ImageFont.truetype(F, size)
        a = al[0] if al else "mm"
        px = {"mm": x + w / 2, "lm": x + 34, "rm": x + w - 34}[a]
        d.text((px, y + h * cy), txt, font=f, fill=fg, anchor=a)
    UV[key] = dict(u0=x / S, u1=(x + w) / S, v0=1 - (y + h) / S, v1=1 - y / S, aspecto=round(w / h, 3))


VERDE = (8, 88, 58); GUINDA = (110, 22, 40); AZUL = (18, 62, 122); MOR = (84, 40, 120)
sign("fascia", 0, 0, 2048, 256, VERDE, [("PLAZA DE COBRO  EL MIRADOR", .5, 118)])
sign("efectivo", 0, 256, 512, 200, VERDE, [("EFECTIVO", .5, 78)])
sign("telepeaje", 512, 256, 512, 200, MOR, [("TELEPEAJE", .5, 72)])
sign("cerrado", 1024, 256, 512, 200, (150, 22, 22), [("CERRADO", .5, 76)])
sign("todopago", 1536, 256, 512, 200, AZUL, [("TODO PAGO", .5, 72)])
T = [("TARIFAS", .1, 72)] + [(a, .27 + i * .15, 40, "lm") for i, a in enumerate(("MOTO", "AUTO", "AUTOBÚS", "CAMIÓN 2-4", "CAMIÓN 5-9"))] \
    + [(a, .27 + i * .15, 44, "rm") for i, a in enumerate(("$45", "$89", "$164", "$178", "$312"))]
sign("tarifas", 0, 456, 512, 700, VERDE, T)
sign("alto", 512, 456, 350, 350, (176, 20, 24), [("ALTO", .5, 110)])
sign("vel30", 862, 456, 350, 350, (238, 238, 230), [("30", .42, 170), ("km/h", .8, 60)], fg=(170, 20, 24))
sign("memelas", 1212, 456, 836, 175, (222, 172, 40), [("MEMELAS Y QUESADILLAS", .5, 60)], fg=(120, 20, 24))
sign("comal", 1212, 631, 836, 175, (196, 40, 44), [("DEL COMAL", .5, 96)], fg=(250, 236, 200))
sign("placa_a", 512, 806, 350, 175, (236, 236, 228), [("PUE", .18, 30), ("TXM-26-14", .58, 58)], fg=(24, 60, 44))
sign("placa_b", 862, 806, 350, 175, (236, 236, 228), [("CDMX", .18, 30), ("MGC-07-24", .58, 58)], fg=(90, 20, 46))
sign("buenviaje", 1212, 806, 836, 175, AZUL, [("BUEN VIAJE  ·  GRACIAS", .5, 60)])
# franjas amarillo/negro (diagonales)
yy, xx = np.mgrid[0:175, 0:1536]
st = (((xx + yy) // 64) % 2).astype(bool)
a = np.array(img); a[981:1156, 512:2048] = np.where(st[..., None], (232, 176, 20), (24, 24, 24))
UV["franjas"] = dict(u0=512 / S, u1=1., v0=1 - 1156 / S, v1=1 - 981 / S, aspecto=8.777)
# suciedad y desgaste
n = fbm(S, 5); s2 = fbm(S, 9, base=16)
dirt = np.clip((n - .5) * 5, 0, 1)[..., None] * .28
b = a * (1 - dirt) + np.array((96, 78, 58)) * dirt
b *= (.86 + .28 * s2)[..., None]
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(f"{OUT}/T_rotulos_caseta_BC.png")
json.dump(UV, open(f"{OUT}/rotulos_uv.json", "w"), indent=1)

# humo: atlas 2x2 de sprites suaves, RGBA (color blanco, forma en alpha)
N = 1024; at = np.zeros((N * 2 // 2, N, 4), np.uint8); at[..., :3] = 255; h = N // 2
for i in range(4):
    f = fbm(h, 30 + i, 6, 3); w = fbm(h, 60 + i, 4, 3)
    y, x = np.mgrid[-1:1:h * 1j, -1:1:h * 1j]
    r = np.sqrt((x + (w - .5) * .7) ** 2 + (y + (f - .5) * .7) ** 2)
    al = np.clip(1 - r / .82, 0, 1) ** 1.3 * np.clip((f - .34) * 3.2, 0, 1)
    al *= np.clip((1 - np.maximum(abs(x), abs(y))) * 8, 0, 1)
    q, c = divmod(i, 2); at[q * h:(q + 1) * h, c * h:(c + 1) * h, 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8)
Image.fromarray(at).save(f"{OUT}/T_humo_comal_2x2.png")
print("texturas OK")

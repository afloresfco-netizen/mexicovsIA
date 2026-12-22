"""Atlas de rotulos del lote 06 (Claude B, PC-2). python3 texturas_lote06.py <salida>. Marcas y precios ficticios."""
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); S = 2048; UV = {}
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
img = Image.new("RGB", (S, S), (120, 118, 112)); d = ImageDraw.Draw(img)


def reg(k, x, y, w, h):
    UV[k] = dict(u0=(x + 1) / S, u1=(x + w - 1) / S, v0=1 - (y + h - 1) / S, v1=1 - (y + 1) / S, aspecto=round(w / h, 3))


def sign(k, x, y, w, h, bg, lines, fg=(245, 245, 238), borde=True):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg)
    if borde:
        d.rounded_rectangle((x + 8, y + 8, x + w - 9, y + h - 9), 14, outline=fg, width=5)
    for t, cy, sz, *o in lines:
        al = o[0] if o else "mm"; c = o[1] if len(o) > 1 else fg; f = ImageFont.truetype(F, sz)
        while d.textlength(t, font=f) > w - 44:
            sz -= 2; f = ImageFont.truetype(F, sz)
        d.text(({"mm": x + w / 2, "lm": x + 30, "rm": x + w - 30}[al], y + h * cy), t, font=f, fill=c, anchor=al)
    reg(k, x, y, w, h)


AZ, NAR, ROJ, AMA, NEG = (14, 52, 104), (226, 104, 22), (176, 24, 26), (240, 184, 22), (22, 22, 24)
sign("gas_fascia", 0, 0, 2048, 200, AZ, [("GASOLINERA EL COLIBRÍ", .5, 124)], borde=False); d.rectangle((0, 176, 2047, 199), fill=NAR)
sign("gas_totem", 0, 200, 512, 900, AZ, [("EL COLIBRÍ", .07, 70), ("REGULAR", .22, 44), ("$23.49", .32, 104, "mm", AMA), ("SÚPER", .45, 44), ("$25.19", .55, 104, "mm", AMA), ("DIÉSEL", .68, 44), ("$26.39", .78, 104, "mm", AMA), ("BAÑOS · TIENDA · AIRE", .93, 36)])
sign("tienda", 512, 200, 768, 170, NAR, [("TIENDA 24 HORAS", .5, 78)])
sign("banos", 1280, 200, 384, 170, AZ, [("BAÑOS", .5, 80)])
sign("aire", 1664, 200, 384, 170, AZ, [("AIRE Y AGUA", .5, 56)])
sign("bomba", 512, 370, 384, 384, (232, 232, 226), [("REGULAR", .13, 38), ("23.49", .3, 84), ("LITROS  38.314", .52, 34), ("TOTAL  $900.00", .66, 34), ("PAGUE AL DESPACHADOR", .88, 26)], fg=NEG)
sign("vulca", 896, 370, 1152, 192, AMA, [("VULCANIZADORA EL GÜERO", .5, 90)], fg=ROJ)
sign("llantera", 896, 562, 768, 192, ROJ, [("LLANTERA 24 HRS", .5, 84)], fg=(250, 226, 90))
sign("talacha", 1664, 562, 384, 192, (236, 234, 224), [("TALACHAS", .32, 60), ("DESDE $80", .7, 48)], fg=ROJ)
sign("fletes", 512, 754, 1536, 200, (238, 238, 232), [("TRANSPORTES SIERRA MADRE", .5, 100)], fg=AZ, borde=False)
sign("pipa", 512, 954, 768, 146, (238, 238, 232), [("DIÉSEL  ·  INFLAMABLE", .5, 58)], fg=ROJ)
sign("lodera", 1280, 954, 384, 146, NEG, [("DIOS Y MI", .3, 42), ("BUENA SUERTE", .7, 42)], fg=(236, 236, 230))
sign("placa", 1664, 954, 384, 146, (236, 236, 228), [("CARGA · PUE", .2, 26), ("48-TX-7M", .62, 66)], fg=NEG)
# senal de tope: el rombo se recorta por geometria (la malla es un cuadrado girado 45), aqui va derecho
x0, y0 = 0, 1100
t = Image.new("RGB", (400, 400), AMA); q = ImageDraw.Draw(t); q.chord((90, 170, 310, 330), 180, 360, fill=NEG); q.rectangle((60, 246, 340, 262), fill=NEG); t = t.rotate(-45, fillcolor=AMA, resample=Image.BICUBIC)
ImageDraw.Draw(t).rounded_rectangle((12, 12, 387, 387), 26, outline=NEG, width=9); img.paste(t, (x0, y0)); reg("rombo_tope", x0, y0, 400, 400)
sign("tope_txt", 400, 1100, 400, 200, AMA, [("TOPE", .5, 120)], fg=NEG)
sign("tope_100", 400, 1300, 400, 200, AMA, [("TOPE A 100 m", .5, 54)], fg=NEG)
sign("exceso", 800, 1100, 624, 130, AMA, [("VEHÍCULO LARGO", .5, 60)], fg=NEG)
sign("refrescos", 1424, 1100, 624, 400, (22, 110, 84), [("AGUA FRÍA", .25, 90), ("CAFÉ · TORTAS", .55, 60), ("HIELO $35", .82, 60, "mm", AMA)])
# franja roja/blanca reflejante y pintura de tope gastada
a = np.array(img); yy, xx = np.mgrid[0:60, 0:624]
a[1230:1290, 800:1424] = np.where(((xx // 78) % 2)[..., None] == 0, (196, 22, 24), (238, 238, 234)); reg("reflejante", 800, 1230, 624, 60)
rng = np.random.default_rng(6)


def ruido(h, w, k):
    o = np.zeros((h, w)); am = 1; tt = 0
    for i in range(6):
        n = max(2, k * 2 ** i); m = Image.fromarray((rng.random((max(2, n * h // w), n)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); o += am * np.asarray(m) / 255; tt += am; am *= .6
    return o / tt


h, w = 420, 2048; yy, xx = np.mgrid[0:h, 0:w]; fr = ((xx - yy * .55) // 128 % 2).astype(int); base = np.where(fr[..., None] == 0, (228, 172, 24), (38, 37, 36)).astype(float)
con = np.array((112, 108, 102)) * (.75 + .5 * ruido(h, w, 40))[..., None]; g = ruido(h, w, 14) + .16 * np.exp(-((xx / w * 2 % 1 - .5) / .16) ** 2)      # desgaste mayor en las rodadas
k = np.clip((g - .53) * 9, 0, 1)[..., None]; a[1628:2048] = np.clip(base * (1 - k) + con * k, 0, 255); reg("tope_pintura", 0, 1628, w, h)
b = a.astype(float); dirt = np.clip((ruido(S, S, 5) - .5) * 5, 0, 1)[..., None] * .22; b = (b * (1 - dirt) + np.array((92, 76, 58)) * dirt) * (.88 + .24 * ruido(S, S, 24))[..., None]
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(f"{OUT}/T_rotulos_paradero_BC.png"); json.dump(UV, open(f"{OUT}/rotulos_uv.json", "w"), indent=1); print("texturas OK")

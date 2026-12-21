"""Hoja de previews de texturas/decals del lote 05. python3 hoja_tex.py <carpeta_lote>"""
import sys
from PIL import Image, ImageDraw, ImageFont

R = sys.argv[1]
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
asf = Image.open(f"{R}/texturas/T_asfalto_acotamiento_BC.png").convert("RGB")
items = [("D_grietas_asfalto_A", (512, 512)), ("D_grietas_asfalto_B", (512, 512)), ("D_mancha_aceite_A", (512, 512)),
         ("D_parche_asfalto_A", (512, 256)), ("D_marcas_frenado_A", (256, 1024)), ("D_pasto_borde_A", (1024, 256)),
         ("D_grava_borde_A", (1024, 256))]
W = 1536
sheet = Image.new("RGB", (W, 1500), (20, 20, 20))
d = ImageDraw.Draw(sheet); f = ImageFont.truetype(F, 18)
y = 0
# fondo de asfalto + decals
bg = asf.resize((1536, 1536)).crop((0, 0, 1536, 1500))
sheet.paste(bg, (0, 0))
pos = [(10, 10), (540, 10), (1070, 10), (10, 560), (800, 560), (10, 860), (10, 1170)]
for (n, sz), p in zip(items, pos):
    im = Image.open(f"{R}/decals/{n}.png").convert("RGBA").resize(sz, Image.LANCZOS)
    sheet.paste(im, p, im)
    d.text((p[0] + 4, p[1] + 2), n, font=f, fill=(255, 255, 0))
# lineas
for k, n in enumerate(["T_linea_blanca_A_BC", "T_linea_amarilla_B_BC"]):
    im = Image.open(f"{R}/texturas/{n}.png").convert("RGBA").resize((760, 30), Image.LANCZOS)
    sheet.paste(im, (10, 1450 + k * 0), im) if False else None
sheet.save(f"{R}/previews/_hoja_decals.png", optimize=True)
g = Image.open(f"{R}/texturas/T_grava_borde_BC.png").convert("RGB")
g2 = Image.open(f"{R}/texturas/T_asfalto_acotamiento_mojado_BC.png").convert("RGB").resize((1024, 1024))
out = Image.new("RGB", (3072, 1024)); out.paste(asf.resize((1024, 1024)), (0, 0)); out.paste(g2, (1024, 0)); out.paste(g, (2048, 0))
out.save(f"{R}/previews/_hoja_texturas.png", optimize=True)
print("ok")

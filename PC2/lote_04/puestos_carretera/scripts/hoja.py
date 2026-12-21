"""Hoja resumen de previews del lote 04. python3 hoja.py <carpeta_previews>"""
import sys
from PIL import Image, ImageDraw, ImageFont

P = sys.argv[1]
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
puestos = ["SM_Puesto_Elotes", "SM_Puesto_Fruta", "SM_Fonda_Carretera", "SM_Puesto_Tacos", "SM_Puesto_Aguas"]
props = ["SM_Silla_Plastico_Roja", "SM_Mesa_Plastico_Blanca", "SM_Sombrilla_Roja", "SM_Cartel_Pie", "SM_Tanque_Gas",
         "SM_Papel_Picado", "SM_Cajon_Naranjas", "SM_Cajon_Limones", "SM_Cajon_Jitomates", "SM_Cajon_Madera"]
W, H = 600, 480
TW, TH = 360, 240
sheet = Image.new("RGB", (W * 3, H * 2 + TH * 2), (28, 28, 28))
for i, n in enumerate(puestos):
    im = Image.open(f"{P}/{n}.png").convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 34, W, H], fill=(0, 0, 0)); d.text((10, H - 30), n, font=ImageFont.truetype(F, 20), fill=(255, 255, 255))
    sheet.paste(im, ((i % 3) * W, (i // 3) * H))
for j, n in enumerate(props):
    im = Image.open(f"{P}/{n}.png").convert("RGB").resize((W * 3 // 5, (W * 3 // 5) * 720 // 900), Image.LANCZOS)
    top = (im.height - TH) // 2
    im = im.crop((0, top, im.width, top + TH))
    d = ImageDraw.Draw(im); d.text((8, 6), n.replace("SM_", ""), font=ImageFont.truetype(F, 16), fill=(255, 255, 255))
    r, c = divmod(j, 5)
    sheet.paste(im, (c * (W * 3 // 5), H * 2 + r * TH))
sheet.save(f"{P}/_hoja_resumen.png", optimize=True)
print("ok")

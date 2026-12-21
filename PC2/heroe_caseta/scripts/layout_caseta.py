"""Genera layout_caseta.json: fuente unica del montaje (Blender y Unreal). python3 layout_caseta.py <mallas> <medidas_lote04.json> <salida.json>
Coordenadas Blender: metros, +Z arriba, transito hacia +X, explanada de puestos en +Y. rot = grados (x,y,z)."""
import sys, json, math, random
MED = json.load(open(f"{sys.argv[1]}/_medidas_caseta.json")); M4 = json.load(open(sys.argv[2])); rng = random.Random(12)
P, LU, HU = [], [], []


def put(m, x, y, z=0, yaw=0, rot=None, esc=(1, 1, 1), color=None):
    P.append(dict(malla=m, pos=[round(x, 3), round(y, 3), round(z, 3)], rot=list(rot or (0, 0, yaw)), escala=list(esc), **({"color": color} if color else {})))


def luz(x, y, z, w, col, r=.06, tipo="punto"):
    LU.append(dict(tipo=tipo, pos=[round(x, 3), round(y, 3), round(z, 3)], watts=w, color=col, radio=r))


CAL, FRIA, ROJA, VERDE = [1, .60, .27], [.85, .92, 1], [1, .05, .03], [.1, 1, .3]
X = 16; LANES = [-7.8, -2.6, 2.6, 7.8]; ISL = [-10.4, -5.2, 0, 5.2, 10.4]
for y, pan in zip(LANES, ("Cerrado", "Telepeaje", "TodoPago", "Efectivo")):
    put("SM_Caseta_Techo_Modulo", X, y); put(f"SM_Caseta_Panel_{pan}", X - 5.1, y, 5.7)
    for dx in (-3.4, 0, 3.4):
        luz(X + dx, y, 5.5, 60, FRIA, .5)
    luz(X - 5.5, y + .98, 5.05, 4, ROJA if pan == "Cerrado" else VERDE)
put("SM_Caseta_Techo_Remate", X, 10.4); put("SM_Caseta_Techo_Remate", X, -10.4, yaw=180)
put("SM_Caseta_Rotulo_Principal", X - 5.2, 0, 6.98)
for y in (-5, 0, 5):
    luz(X - 6.5, y, 8.5, 170, FRIA, .2)
for i, y in enumerate(ISL):
    put("SM_Caseta_Isla", X, y)
    if i:
        put("SM_Caseta_Cabina", X + .3, y, .22); luz(X + .3, y, 2.4, 22, CAL, .15)
        put("SM_Caseta_Pluma_Base", X + 2.75, y - .42, .22)
        sube = (i == 2)
        put("SM_Caseta_Pluma_Brazo", X + 2.75, y - .66, 1.17, rot=(-78 if sube else 0, 0, 0))
# coches detenidos: (malla, x, y, giro, color)
COL = dict(rojo=[.42, .02, .015, 1], blanco=[.62, .61, .57, 1], azul=[.02, .07, .22, 1], verde=[.03, .16, .09, 1], plata=[.36, .37, .38, 1], arena=[.42, .30, .15, 1], negro=[.015, .015, .018, 1], turquesa=[.03, .27, .28, 1])
CARS = [("SM_Auto_Sedan", 15.6, 7.6, 0, "blanco"), ("SM_Combi_Pasaje", 9.0, 7.75, .6, "turquesa"), ("SM_Camioneta_Redilas", 2.3, 7.8, -.5, "rojo"), ("SM_Auto_Compacto", -4.2, 7.65, .8, "arena"),
        ("SM_Auto_Sedan", -11.2, 7.9, 0, "azul"), ("SM_Camion_Caja", 11.6, 2.6, 0, "azul"), ("SM_Auto_Sedan", 3.0, 2.5, -.6, "plata"), ("SM_Auto_Compacto", -3.4, 2.7, .7, "rojo"), ("SM_Combi_Pasaje", -10.5, 2.55, 0, "blanco"),
        ("SM_Auto_Compacto", 24.5, -2.6, 0, "verde"), ("SM_Auto_Sedan", 6.0, -2.55, 0, "negro"), ("SM_Camion_Caja", -4.5, -2.6, 0, "rojo"),
        ("SM_Camioneta_Redilas", 8.2, 14.9, 171, "verde"), ("SM_Auto_Sedan", -24.5, 21.5, 62, "arena")]
for m, x, y, yaw, c in CARS:
    put(m, x, y, 0, yaw, color=COL[c])
    if x < 15 and abs(yaw) < 2:                                       # encendidos en la fila
        for k, p in MED[m]["sockets"].items():
            if k.startswith("calavera"):
                luz(x + p[0], y + p[1], p[2], 2.2, ROJA, .08)
for x in (3, 4.2, 5.4):
    for d in (-1.2, 0, 1.2):
        if abs(d) < 1 or x == 5.4:
            put("SM_Cono", x + 1.4, -7.8 + d + rng.uniform(-.1, .1), yaw=rng.uniform(0, 90))
put("SM_Senal_Vel30", -2.5, 11.35)
for x in range(-30, 7, 6):
    put("SM_Poste_Delineador_Ambar", x, 11.3, yaw=-90)
# ------------------------------------------------ puestos (frente hacia -Y)
put("SM_Puesto_Comal", -12.5, 14.9, yaw=-12); put("SM_Lona_Tendida", -11.9, 15.3, yaw=-6)
put("SM_Fonda_Carretera", -1.4, 19.2, yaw=2); put("SM_Puesto_Tacos", 3.9, 17.4, yaw=-4)
put("SM_Puesto_Fruta", -17.2, 19.2, yaw=6); put("SM_Puesto_Elotes", -6.8, 16.6, yaw=-14); put("SM_Puesto_Aguas", -22.2, 18.4, yaw=8)


def w(mx, my, yaw, p):
    a = math.radians(yaw); return mx + p[0] * math.cos(a) - p[1] * math.sin(a), my + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]


for n, x, y, yaw in (("SM_Fonda_Carretera", -1.4, 19.2, 2), ("SM_Puesto_Tacos", 3.9, 17.4, -4)):
    for p in M4[n]["sockets"].values():
        luz(*w(x, y, yaw, p), 46, CAL, .05)
for x, y, z, e in ((-17.2, 18.7, 2.05, 60), (-6.8, 16.4, 2.0, 26), (-22.2, 18.0, 2.05, 40), (-11.7, 15.5, 2.0, 60)):
    luz(x, y, z, e, CAL, .05); put("SM_Foco_Colgante", x, y, z)
luz(-12.63, 14.26, .38, 14, [1, .28, .06], .1)
HU += [dict(pos=[-12.5, 14.9, .88], alto=1.8, ancho=.34, n=15), dict(pos=[4.6, 17.1, 1.3], alto=2.0, ancho=.4, n=8), dict(pos=[-7.2, 16.7, 1.5], alto=1.5, ancho=.3, n=7), dict(pos=[-.6, 20.0, 1.3], alto=1.6, ancho=.4, n=6)]
for i, (tx, ty, c) in enumerate(((-3.7, 15.4, "Blanca"), (-1.0, 14.5, "Roja"), (1.6, 15.1, "Blanca"), (-8.0, 14.1, "Roja"), (-19.0, 16.3, "Blanca"))):
    put(f"SM_Mesa_Plastico_{c}", tx, ty, yaw=rng.uniform(-14, 14))
    for k in range(4):
        if rng.random() < .85:
            a = k * 90 + rng.uniform(-14, 14); r = rng.uniform(.62, .85); q = math.radians(a)
            put(f"SM_Silla_Plastico_{('Roja', 'Azul', 'Blanca')[(i + (k > 1)) % 3]}", tx + r * math.cos(q), ty + r * math.sin(q), yaw=a + 90 + rng.uniform(-16, 16))
put("SM_Sombrilla_Roja", -19.0, 16.3); put("SM_Sombrilla_Azul", 1.6, 15.1, yaw=20)
put("SM_Cartel_Pie", -13.3, 12.75, yaw=-62); put("SM_Tanque_Gas", -10.4, 16.6); put("SM_Tanque_Gas", 5.9, 17.9)
for x, y, m, a in ((-16.4, 17.3, "Naranjas", 8), (-15.6, 17.4, "Limones", -5), (-9.3, 17.0, "Jitomates", 30), (-13.4, 17.6, "Madera", 12), (-13.35, 17.65, "Madera", 40), (2.0, 17.3, "Madera", 5)):
    put(f"SM_Cajon_{m}", x, y, .28 if a == 40 else 0, a)
put("SM_Papel_Picado", -1.33, 17.3, .12, 2, esc=(1.55, 1, 1))
# postes y foquitos: zigzag sobre la explanada
H = 3.55
A = [(-22.5 + 6 * i, 12.75) for i in range(6)]; B = [(-19.5 + 6 * i, 20.6 if i in (2, 3) else 19.9) for i in range(5)]
B = [(x, y + (1.9 if i == 3 else 0)) for i, (x, y) in enumerate(B)]
for x, y in A + B:
    put("SM_Poste_Madera", x, y, yaw=rng.uniform(0, 360))
pares = [(A[i], A[i + 1]) for i in range(5)] + [z for i in range(5) for z in ((A[i], B[i]), (B[i], A[i + 1]))]
for (x0, y0), (x1, y1) in pares:
    d = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0)); put("SM_Foquitos_6m", x0, y0, H, a, esc=(round(d / 6, 4), 1, 1))
    for t in (.25, .5, .75):
        luz(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, H - .5, 14, CAL, .25)
json.dump(dict(unidades="metros, Z arriba, Blender (mano derecha). Unreal: (x*100, -y*100, z*100), yaw = -yaw, roll = rot x (sin cambio de signo)",
               sol=dict(hacia_azimut=-27, elevacion=4.5, color=[1, .52, .22], nota="azimut medido de +X hacia +Y; el sol queda detras de la caseta"),
               camaras=dict(heroe=dict(pos=[-22.6, 10.95, 1.65], mira=[2, 11.4, 2.75], lente=26, foco=12),
                            comal=dict(pos=[-15.1, 16.15, 1.36], mira=[-8, 12.75, 1.62], lente=25, foco=3.0),
                            vista=dict(pos=[-31, -9, 9.5], mira=[4, 7.5, 1.2], lente=30, foco=0)),
               piezas=P, luces=LU, humo=HU), open(sys.argv[3], "w"), indent=0)
print("layout:", len(P), "piezas,", len(LU), "luces")

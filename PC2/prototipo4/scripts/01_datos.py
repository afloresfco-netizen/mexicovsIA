"""Prototipo 4 estados: alarga la ruta Polanco-Puebla hasta Veracruz (comprimida) y decide donde van
edificios, props, palmeras y letreros. No toca los datos originales de World/MundoAbierto.
Uso (WSL): python3 -I 01_datos.py
"""
import json, math, pathlib, shutil
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

Image.MAX_IMAGE_PIXELS = None
ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parents[1]
MA = BASE / "World" / "MundoAbierto" / "data"
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
HDR = BASE / "MexicoMagico" / "Source" / "MexicoMagico" / "Mundo" / "MMRutaData.h"
if not (DATA / "MMRutaData.h.original").exists():
    shutil.copy(HDR, DATA / "MMRutaData.h.original")

META = json.loads((MA / "mundo.json").read_text(encoding="utf-8"))
T = np.load(MA / "terreno.npz")
OZ, OX0, OY0, D = T["z"], float(T["xmin"]), float(T["ymin"]), float(T["d"])
RNG = np.random.default_rng(22)
MAIN = np.array(META["rutas"][0]["p"])
MKIND = META["rutas"][0]["tipo"]
SPUR = np.array(META["rutas"][1]["p"])
HALF = {"urbana": 8.0, "autopista": 11.3, "sierra": 4.5}

XMIN, XMAX, YMIN, YMAX = 23000.0, 37000.0, -15000.0, -7000.0
XOLD = 27000.0                      # hasta aqui existe el terreno original
END = MAIN[-1]                      # fin de la ruta original (Puebla)
ZP = float(END[2])
ZS = ZP - 220.0                     # nivel del mar (comprimido)
XCOAST = 34450.0


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ ruta Puebla -> Veracruz
ey = float(END[1])
ctrl = [(float(END[0]), ey, "urbana"), (END[0] + 500, ey, "autopista"), (26500, ey - 150, "autopista"), (27400, ey - 420, "autopista"),
        # Cumbres de Maltrata: eses
        (28050, ey + 150, "sierra"), (28650, ey - 620, "sierra"), (29300, ey + 120, "sierra"), (29950, ey - 560, "sierra"),
        (30650, ey - 80, "sierra"), (31500, ey - 250, "autopista"), (32500, ey - 60, "autopista"),
        (33100, ey, "urbana"), (33700, ey, "urbana"), (34330, ey, "urbana")]


def catmull(P, step):
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        n = max(2, int(np.linalg.norm(p2 - p1)))
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    out.append(P[-2])
    P = np.array(out)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0, d[-1], step)
    return np.stack([np.interp(s, d, P[:, i]) for i in range(2)], 1)


ctrl_xy = np.array([c[:2] for c in ctrl], float)
E = catmull(ctrl_xy, 5.0)
ekind = [ctrl[i][2] for i in cKDTree(ctrl_xy).query(E)[1]]


def profile(x):
    return ZP + (ZS + 3.0 - ZP) * smooth((np.asarray(x) - 27000.0) / 5800.0)


ez = profile(E[:, 0]).astype(float)
ez[:200] = ZP + (ez[:200] - ZP) * np.linspace(0, 1, 200)
ez = ndimage.gaussian_filter1d(ez, 8, mode="nearest")
ez[0] = ZP
EXT = np.c_[E, ez][1:]
ekind = ekind[1:]
print("ramal Veracruz km", round(len(EXT) * 5 / 1000, 2), "bajada m", round(ZP - float(ez[-1])), "pendiente max", round(float(np.abs(np.diff(ez)).max() / 5), 3))

# ------------------------------------------------------------------ terreno extendido
NX, NY = int((XMAX - XMIN) / D) + 1, int((YMAX - YMIN) / D) + 1
xs, ys = XMIN + D * np.arange(NX), YMIN + D * np.arange(NY)
X, Y = np.meshgrid(xs, ys)
j0, i0 = int(round((YMIN - OY0) / D)), int(round((XMIN - OX0) / D))
ni_old = int((XOLD - XMIN) / D) + 1
old = OZ[j0:j0 + NY, i0:i0 + ni_old]
Z = np.empty((NY, NX), np.float32)
Z[:, :ni_old] = old
tree = cKDTree(EXT[:, :2])
dist, idx = tree.query(np.c_[X.ravel(), Y.ravel()], workers=-1)
dist, idx = dist.reshape(X.shape), idx.reshape(X.shape)


def fbm(sig):
    n = ndimage.gaussian_filter(RNG.standard_normal(X.shape), sig)
    return (n / n.std()).astype(np.float32)


n_big, n_mid, n_fine = fbm(22), fbm(7), fbm(1.2)
sierra = smooth((X - 27200) / 900) * (1 - smooth((X - 31200) / 1100))
new = profile(X) + sierra * smooth((dist - 40) / 380) * (95 + 55 * n_big + 14 * n_mid) + n_mid * 1.5 * (1 - sierra)
# Pico de Orizaba al norte de las cumbres
r = np.hypot(X - 30300, Y - (ey + 1900))
new += np.clip(1 - r / 1700.0, 0, 1) ** 1.6 * 820.0
new = np.where(X > XCOAST - 60, np.minimum(new, ZS + 3.0 - 16.0 * smooth((X - XCOAST) / 90.0)), new)
new = np.where((X > XCOAST - 700) & (X <= XCOAST), ZS + 2.4, new)     # ciudad y malecon planos
blend = smooth((X - XOLD) / 800.0)
edge = old[:, -1][:, None]
rest = edge * (1 - blend) + new * blend
Z[:, ni_old:] = rest[:, ni_old:]
# excavar el camino nuevo (sin pisar el camino viejo ni la cuadra de Puebla)
rz = EXT[idx, 2] - 0.35
rh = np.array([HALF[k] for k in ekind])[idx]
w = smooth((dist - (rh + 14)) / 80.0)
carve = (X > END[0] + 30) | (dist < 25)
Z = np.where(carve, rz * (1 - w) + Z * w, Z).astype(np.float32)
Z = np.where(X > XCOAST + 5, np.minimum(Z, ZS - 2.0), Z).astype(np.float32)
np.savez_compressed(DATA / "terreno_ext.npz", z=Z, dist=dist.astype(np.float32), xmin=XMIN, ymin=YMIN, d=D)

# ------------------------------------------------------------------ color del terreno
gy, gx = np.gradient(Z, D)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
c = lambda *v: np.array(v, np.float32)
img = np.empty((NY, NX, 3), np.float32)
img[:] = c(112, 104, 62)
lush = smooth((X - 27600) / 1500)[..., None]
img = img * (1 - lush) + c(58, 92, 46) * lush                      # tropico veracruzano
img[(n_mid > 0.9)] *= 0.82
img[slope > 36] = c(104, 96, 86)
snow = (Z > ZP + 430 + 40 * n_mid)
img[(Z > ZP + 300) & (slope < 60)] = c(120, 108, 96)
img[snow] = c(232, 236, 242)
img[(Z < ZS + 4.5) & (X > XCOAST - 90)] = c(188, 164, 116)          # arena
city = (X > XCOAST - 720) & (X <= XCOAST) & (np.abs(Y - ey) < 420)
img[city] = c(150, 138, 118)
img[dist < 26] = img[dist < 26] * 0.4 + c(132, 118, 92) * 0.6
img *= (1 + 0.08 * n_fine + 0.05 * n_mid)[..., None]
# lo que ya existia conserva su textura original
alb = Image.open(MA / "albedo.png").convert("RGB")
EX = META["ext"]
to_px = lambda x, y: ((x - EX[0]) / (EX[1] - EX[0]) * alb.width, (EX[3] - y) / (EX[3] - EX[2]) * alb.height)
crop = alb.crop((*map(int, to_px(XMIN, YMAX)), *map(int, to_px(XOLD, YMIN)))).resize((ni_old, NY), Image.BILINEAR)
oimg = np.array(crop, np.float32)[::-1]
m = np.zeros((NY, ni_old), bool) | ((dist[:, :ni_old] < 26) & carve[:, :ni_old])
oimg[m] = img[:, :ni_old][m]
a = smooth((X[:, :ni_old] - (XOLD - 600)) / 600.0)[..., None]
img[:, :ni_old] = oimg * (1 - a) + img[:, :ni_old] * a
Image.fromarray(np.clip(img[::-1], 0, 255).astype(np.uint8)).resize((4096, 2340), Image.BILINEAR).save(DATA / "albedo_ext.png")

# ------------------------------------------------------------------ ruta completa
FULL = np.vstack([MAIN, EXT])
FKIND = MKIND + ekind
n0 = len(MAIN)
ftree = cKDTree(FULL[:, :2])
stree = cKDTree(SPUR[:, :2])


def ground(x, y):
    if x >= XMIN and YMIN <= y <= YMAX:
        return float(ndimage.map_coordinates(Z, [[(y - YMIN) / D], [(x - XMIN) / D]], order=1, mode="nearest")[0])
    return float(ndimage.map_coordinates(OZ, [[(y - OY0) / D], [(x - OX0) / D]], order=1, mode="nearest")[0])


def arc(i):
    j = min(i + 1, len(FULL) - 1)
    k = max(i - 1, 0)
    t = FULL[j, :2] - FULL[k, :2]
    t /= np.linalg.norm(t)
    return t, np.array([-t[1], t[0]])


RECTS = [META["cuadras"]["polanco"], META["cuadras"]["centro"]]


def blocked(x, y, m=30):
    return any(r[0] - m < x < r[2] + m and r[1] - m < y < r[3] + m for r in RECTS)


# ------------------------------------------------------------------ edificios (piezas modulares de PC2/edificios_ciudad)
SIZES = {"S": (10, 10), "M": (14, 12), "L": (17, 15)}
ZONES = {  # familias, pisos, tintes, probabilidad de 2a fila
    "cdmx": (["Comercio", "Depa70", "Vecindad", "Oficina", "Condominio"], (2, 6), ["crema", "ocre", "azul", "coral"], 0.7),
    "edomex": (["Autoconstruido", "Autoconstruido", "Autoconstruido", "Comercio", "Vecindad"], (0, 2), ["crema", "ocre", "coral"], 0.8),
    "puebla": (["Vecindad", "Vecindad", "Comercio"], (1, 2), ["ocre", "rojo", "azul", "crema"], 0.6),
    "veracruz": (["Comercio", "Vecindad"], (0, 2), ["coral", "turquesa", "crema", "azul"], 0.6),
}


def x_at(lon):
    return (lon + 99.140060) * 104990 * 0.25


SPANS = [("cdmx", 250.0, x_at(-98.99)), ("edomex", x_at(-98.99), META["caseta"][0] - 120),
         ("puebla", META["puebla"][0] - 1500, META["puebla"][0] - 200), ("puebla", META["puebla"][0] - 190, META["puebla"][0] + 700),
         ("veracruz", XCOAST - 700, XCOAST - 70)]
builds, taken = [], []


def free(x, y, rad):
    return all((x - a) ** 2 + (y - b) ** 2 > (rad + c) ** 2 for a, b, c in taken)


for zone, xa, xb in SPANS:
    fams, pisos, tints, second = ZONES[zone]
    for row in (0, 1):
        for side in (-1, 1):
            run = 0.0
            for i in range(1, len(FULL)):
                x, y = FULL[i, :2]
                if not xa <= x <= xb or blocked(x, y):
                    continue
                run -= np.linalg.norm(FULL[i, :2] - FULL[i - 1, :2])
                if run > 0:
                    continue
                size = str(RNG.choice(["S", "M", "L"], p=[0.45, 0.4, 0.15]))
                fx, fy = SIZES[size]
                run = fx + float(RNG.choice([0.3, 0.3, 0.3, 4.0]))
                if row == 1 and RNG.random() > second:
                    continue
                t, nrm = arc(i)
                off = HALF[FKIND[i]] + 4.5 + fy / 2 + row * 26
                p = FULL[i, :2] + nrm * side * off
                rad = min(fx, fy) * 0.5
                if blocked(*p) or ftree.query(p)[0] < off - 2.5 or stree.query(p)[0] < HALF["sierra"] + fy:
                    continue
                if not free(p[0], p[1], rad):
                    continue
                taken.append((p[0], p[1], rad))
                face = -side * nrm
                yaw = math.degrees(math.atan2(face[0], -face[1]))
                z = min(ground(*p), FULL[i, 2] - 0.1) if row == 0 else ground(*p)
                builds.append([str(RNG.choice(fams)), size, int(RNG.integers(pisos[0], pisos[1] + 1)), str(RNG.choice(tints)),
                               round(float(p[0]), 2), round(float(p[1]), 2), round(float(z), 2), round(yaw, 1), zone])
print("edificios", len(builds), {z: sum(1 for b in builds if b[8] == z) for z in ZONES})

# ------------------------------------------------------------------ puestos, arboles, palmeras, letreros
puestos, arboles, palmas = [], [], []
for zone, xa, xb in SPANS:
    sel = [i for i in range(n0 + len(EXT)) if xa <= FULL[i, 0] <= xb and not blocked(*FULL[i, :2])]
    for k, i in enumerate(sel):
        t, nrm = arc(i)
        side = 1 if (k // 9) % 2 else -1
        off = HALF[FKIND[i]] + 2.6
        p = FULL[i, :2] + nrm * side * off
        if stree.query(p)[0] < 8:
            continue
        rec = [round(float(p[0]), 2), round(float(p[1]), 2), round(float(FULL[i, 2] - 0.15), 2), round(math.degrees(math.atan2(-side * nrm[0], side * nrm[1])), 1)]
        if k % 23 == 11:
            puestos.append(rec)
        elif k % 5 == 2:
            (palmas if zone == "veracruz" else arboles).append(rec)
# palmeras del camino de bajada y del malecon
for i in range(n0, len(FULL), 7):
    if FULL[i, 0] > 31200 and FULL[i, 0] < XCOAST - 700:
        t, nrm = arc(i)
        for side in (-1, 1):
            p = FULL[i, :2] + nrm * side * (HALF[FKIND[i]] + RNG.uniform(5, 30))
            palmas.append([round(float(p[0]), 2), round(float(p[1]), 2), round(ground(*p), 2), float(RNG.integers(0, 360))])
for yy in np.arange(ey - 390, ey + 391, 14.0):
    palmas.append([XCOAST - 24.0, float(yy), ZS + 2.4, float(RNG.integers(0, 360))])


def at_x(x, start=0):
    i = start + int(np.argmin(np.abs(FULL[start:, 0] - x)))
    t, nrm = arc(i)
    return i, t


signs = []
for name, x in (("CIUDAD DE MÉXICO", 330.0), ("ESTADO DE MÉXICO", x_at(-98.99)), ("PUEBLA", x_at(-98.62)), ("VERACRUZ", 29300.0)):
    cand = [i for i in range(len(FULL)) if abs(FULL[i, 0] - x) < 60]
    i = cand[0] if cand else int(np.argmin(np.abs(FULL[:, 0] - x)))
    t, nrm = arc(i)
    signs.append({"texto": name, "p": [round(float(v), 2) for v in FULL[i]], "yaw": round(math.degrees(math.atan2(t[1], t[0])), 1), "half": HALF[FKIND[i]]})

# ------------------------------------------------------------------ cajas originales: quitar las que estorban a los edificios nuevos
btree = cKDTree(np.array([[b[4], b[5]] for b in builds]))
casas = [h for h in META["casas"] if btree.query((h[0], h[1]))[0] > 22 and ftree.query((h[0], h[1]))[0] > 34
         and not (h[0] > XOLD - 200 and tree.query((h[0], h[1]))[0] < 40)]
print("cajas originales que quedan", len(casas), "de", len(META["casas"]))

meta = {"xcoast": XCOAST, "zmar": ZS, "ey": ey, "ext": [XMIN, XMAX, YMIN, YMAX], "xold": XOLD,
        "ramal": {"p": [[round(float(v), 2) for v in p] for p in EXT], "tipo": ekind},
        "edificios": builds, "puestos": puestos, "arboles": arboles, "palmas": palmas, "letreros": signs, "casas": casas}
(DATA / "proto.json").write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")

# ------------------------------------------------------------------ cabecera C++: la ruta principal ahora llega a Veracruz
orig = (DATA / "MMRutaData.h.original").read_text(encoding="utf-8")
rows = ",\n".join("{%.0f,%.0f,%.0f,%d}" % (EXT[i, 0] * 100, -EXT[i, 1] * 100, EXT[i, 2] * 100, ["urbana", "autopista", "sierra"].index(ekind[i]))
                  for i in list(range(2, len(EXT), 3)) + [len(EXT) - 1])
mark = "\n};\nstatic const FMMRoadPoint GMMSpur[]"
assert orig.count(mark) == 1
HDR.write_text(orig.replace(mark, ",\n" + rows + mark), encoding="utf-8")
print("cabecera ok; puestos", len(puestos), "arboles", len(arboles), "palmas", len(palmas))

# mapa de control
from PIL import ImageDraw
prev = Image.open(DATA / "albedo_ext.png").resize((1400, 800))
dr = ImageDraw.Draw(prev)
dr.line([((x - XMIN) / (XMAX - XMIN) * 1400, (YMAX - y) / (YMAX - YMIN) * 800) for x, y in EXT[:, :2]], fill=(255, 60, 40), width=3)
prev.save(DATA / "mapa_ext.png")

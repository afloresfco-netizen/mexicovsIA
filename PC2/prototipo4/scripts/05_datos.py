"""Segunda tanda: convierte las cajas cercanas en edificios y calcula donde van caseta, paradero, tacos,
orillas de carretera y paisaje. Se corre despues de 01_datos.py. Uso: python3 -P 05_datos.py
"""
import json, math, pathlib
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parents[1]
MA = BASE / "World" / "MundoAbierto" / "data"
DATA = ROOT / "data"
META = json.loads((MA / "mundo.json").read_text(encoding="utf-8"))
P = json.loads((DATA / "proto.json").read_text(encoding="utf-8"))
T0, T1 = np.load(MA / "terreno.npz"), np.load(DATA / "terreno_ext.npz")
PAIS = json.loads((ROOT / "fuentes" / "paisaje_carretera" / "layout_tramo.json").read_text(encoding="utf-8"))
RNG = np.random.default_rng(31)
FULL = np.array(META["rutas"][0]["p"] + P["ramal"]["p"])
KIND = META["rutas"][0]["tipo"] + P["ramal"]["tipo"]
HALF = {"urbana": 8.0, "autopista": 11.3, "sierra": 4.5}
ftree = cKDTree(FULL[:, :2])
stree = cKDTree(np.array(META["rutas"][1]["p"])[:, :2])
TAN = np.gradient(FULL[:, :2], axis=0)
TAN /= np.linalg.norm(TAN, axis=1)[:, None]
LEFT = np.c_[-TAN[:, 1], TAN[:, 0]]


def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = np.empty(x.shape, np.float32)
    ext = (x >= 27000) & (y >= float(T1["ymin"])) & (y <= -7000)
    for mask, T in ((ext, T1), (~ext, T0)):
        if mask.any():
            out[mask] = ndimage.map_coordinates(T["z"], [(y[mask] - float(T["ymin"])) / 10, (x[mask] - float(T["xmin"])) / 10], order=1, mode="nearest")
    return out


def r2(*v):
    return [round(float(a), 2) for a in v]


# ------------------------------------------------------------------ cajas cercanas -> edificios de verdad
SIZES = {"S": 10.0, "M": 13.0, "L": 16.0}
casas, nuevos = [], 0
for h in P["casas"]:
    x, y, z, w, l, hh = h[:6]
    d, i = ftree.query((x, y))
    if d > 160:
        casas.append(h)
        continue
    size = min(SIZES, key=lambda k: abs(SIZES[k] - (w + l) / 2))
    to = FULL[i, :2] - (x, y)
    fam = str(RNG.choice(["Depa70", "Condominio", "Oficina"] if hh > 14 else ["Vecindad", "Autoconstruido", "Comercio"]))
    P["edificios"].append([fam, size, int(np.clip(round(hh / 3.2) - 1, 0, 8)), str(RNG.choice(["ocre", "crema", "azul", "coral", "rojo"])),
                           *r2(x, y, z + 1.0), round(math.degrees(math.atan2(to[0], -to[1])), 1), "fondo"])
    nuevos += 1
P["casas"] = casas
print("cajas convertidas", nuevos, "quedan lejos", len(casas))

# ------------------------------------------------------------------ autopista: orillas y paisaje
auto = np.array([k == "autopista" for k in KIND])
S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(FULL[:, :2], axis=0), axis=1))]


def at(s):
    return (np.stack([np.interp(s, S, FULL[:, c]) for c in range(3)], -1), np.stack([np.interp(s, S, TAN[:, c]) for c in range(2)], -1),
            np.interp(s, S, np.arange(len(S))).astype(int))


s = np.arange(0, S[-1] - 4, 4.0)
pos, tan, idx = at(s)
pos2 = at(s + 4)[0]
sel = auto[idx]
P["orillas"] = [r2(*a, *(b - a)) for a, b in zip(pos[sel], pos2[sel])]
print("orillas", len(P["orillas"]))

caseta = np.array(META["caseta"])
i_cas = int(np.argmin(((FULL[:, :2] - caseta) ** 2).sum(1))) + 30
# paradero: el punto mas plano a un lado de la autopista de Puebla
best = None
for i in np.where(auto)[0][::20]:
    if not 14000 < FULL[i, 0] < 22000:
        continue
    for side in (-1, 1):
        o = FULL[i, :2] + side * LEFT[i] * 30
        xs, ys = np.meshgrid(np.linspace(-22, 34, 8), np.linspace(-10, 18, 5))
        q = o + xs.ravel()[:, None] * TAN[i] + ys.ravel()[:, None] * side * LEFT[i]
        z = ground(q[:, 0], q[:, 1])
        score = float(np.abs(z - FULL[i, 2]).max())
        if stree.query(o)[0] > 80 and (best is None or score < best[0]):
            best = (score, i, side)
score, i_gas, side_gas = best
print("paradero desnivel", round(score, 2), "en x", round(float(FULL[i_gas, 0])))
P["paradero"] = {"p": r2(*FULL[i_gas]), "t": r2(*TAN[i_gas]), "lado": int(side_gas)}
P["caseta_i"] = {"p": r2(*FULL[i_cas]), "t": r2(*TAN[i_cas])}

# tacos: mesas a un lado de la calle en cada estado
tacos = []
for x in (1700, 4800, 5600, 23400, 24900, 33800):
    i = int(np.argmin(np.abs(FULL[:, 0] - x)))
    for side in (1,):
        o = FULL[i, :2] - side * LEFT[i] * (HALF[KIND[i]] + 2.9)
        tacos.append({"p": r2(o[0], o[1], FULL[i, 2] - 0.15), "t": r2(*TAN[i]), "n": r2(*(-side * LEFT[i]))})
P["tacos"] = tacos

# paisaje: el tramo de 240 m repetido a lo largo de la autopista, pegado al terreno
KEEP = {"SM_Zacate_Seco": 0.22, "SM_Milpa_Seca": 0.30, "SM_Mogote_Rastrojo": 1.0}
out = {k: [] for k in KEEP}
piezas = [p for p in PAIS["piezas"] if p[0] in KEEP]
tramo = PAIS["tramo_m"]
for s0 in np.arange(0, S[-1], tramo):
    mid = at(s0 + tramo / 2)[2]
    if not auto[mid] or FULL[mid, 0] > 30800 or np.linalg.norm(FULL[mid, :2] - caseta) < 260 or abs(mid - i_gas) < 40:
        continue
    for name, lat, along, yaw, sc in piezas:
        if RNG.random() > KEEP[name]:
            continue
        p, t, k = at(s0 + along)
        n = np.array([t[1], -t[0]])                        # derecha
        q = p[:2] + n * lat
        out[name].append((q[0], q[1], math.degrees(math.atan2(t[1], t[0])) + yaw, sc))
for name, lst in out.items():
    a = np.array(lst)
    q = a[:, :2]
    ok = (ftree.query(q)[0] > 15.0) & (stree.query(q)[0] > 9.0)
    a = a[ok]
    z = ground(a[:, 0], a[:, 1])
    llano = np.abs(z - FULL[ftree.query(a[:, :2])[1], 2]) < 2.5          # nada de milpa trepada en los cerros
    a, z = a[llano], z[llano]
    P.setdefault("paisaje", {})[name] = [[round(float(x), 1), round(float(y), 1), round(float(h), 2), round(float(w)), round(float(c), 2)]
                                         for (x, y, w, c), h in zip(a, z)]
    print(name, len(a))
(DATA / "proto.json").write_text(json.dumps(P, separators=(",", ":")), encoding="utf-8")

"""Mallas nuevas del prototipo: terreno y camino a Veracruz, mar, malecon, faro, lanchas, palmera y letreros.
Uso (WSL): blender -b --factory-startup -P 02_mallas.py
"""
import json, math, pathlib, random
import bpy
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parents[1]
OUT = ROOT / "meshes"
OUT.mkdir(exist_ok=True)
META = json.loads((ROOT / "data" / "proto.json").read_text(encoding="utf-8"))
T = np.load(ROOT / "data" / "terreno_ext.npz")
Z, DIST, XMIN, YMIN, D = T["z"], T["dist"], float(T["xmin"]), float(T["ymin"]), float(T["d"])
XMAX, YMAX = META["ext"][1], META["ext"][3]
random.seed(5)

# constructor y exportador del generador original (mismo FBX, misma orientacion)
src = (BASE / "World" / "MundoAbierto" / "scripts" / "02_blender.py").read_text(encoding="utf-8")
src = src[src.index("pieces = []"):src.index("# ------------------------------------------------------------------ terreno")]
exec(src)
ZS, XC, EY = META["zmar"], META["xcoast"], META["ey"]

# ------------------------------------------------------------------ terreno
N, TILE, X0, Y0 = 200, 2000.0, -3000.0, -15000.0
for ti in range(13, 20):
    for tj in range(4):
        i0 = int(round((X0 + ti * TILE - XMIN) / D))
        block = Z[tj * N: (tj + 1) * N + 1, i0: i0 + N + 1]
        near = DIST[tj * N: (tj + 1) * N + 1, i0: i0 + N + 1].min() < 600 or ti <= 14
        st = 1 if near else 4
        h = block[::st, ::st]
        k = h.shape[0]
        cell = D * st
        ox, oy = X0 + ti * TILE, Y0 + tj * TILE
        gx, gy = np.meshgrid(np.arange(k) * cell, np.arange(k) * cell)
        verts = np.stack([gx, gy, h], -1).reshape(-1, 3)
        ids = np.arange(k * k).reshape(k, k)
        faces = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], -1).reshape(-1, 4)
        rim = np.concatenate([ids[0, :-1], ids[:-1, -1], ids[-1, :0:-1], ids[:0:-1, 0]])
        low = verts[rim] - np.array([0, 0, 20.0])
        base = len(verts)
        verts = np.vstack([verts, low])
        m = len(rim)
        skirt = np.array([(rim[(i + 1) % m], rim[i], base + i, base + (i + 1) % m) for i in range(m)])
        faces = np.vstack([faces, skirt])
        xy = verts[faces.ravel(), :2]
        uv = np.stack([(xy[:, 0] + ox - XMIN) / (XMAX - XMIN), (xy[:, 1] + oy - YMIN) / (YMAX - YMIN)], 1)
        finish("SM_P4_Terreno_%02d_%02d" % (ti, tj), verts.tolist(), faces.tolist(), ["M_P4_Terreno"], np.zeros(len(faces)), uv, (ox, oy, 0.0), smooth=True)

# ------------------------------------------------------------------ camino
META0 = json.loads((BASE / "World" / "MundoAbierto" / "data" / "mundo.json").read_text(encoding="utf-8"))
P = np.vstack([META0["rutas"][0]["p"][-1], META["ramal"]["p"]])
kinds = [META["ramal"]["tipo"][0]] + META["ramal"]["tipo"]
HALF = {"urbana": 8.0, "autopista": 11.3, "sierra": 4.5}
tan = np.gradient(P[:, :2], axis=0)
tan /= np.linalg.norm(tan, axis=1)[:, None]
nrm = np.stack([-tan[:, 1], tan[:, 0]], 1)


def at(i, o, dz=0.0):
    return (float(P[i, 0] + nrm[i, 0] * o), float(P[i, 1] + nrm[i, 1] * o), float(P[i, 2] + 0.03 + dz))


for c0 in range(0, len(P) - 1, 100):
    b = Builder()
    for i in range(c0, min(c0 + 100, len(P) - 1)):
        j = i + 1
        k = kinds[i]
        h = HALF[k]

        def strip(o0, o1, dz, name):
            b.quad(at(i, o1, dz), at(i, o0, dz), at(j, o0, dz), at(j, o1, dz), name)

        strip(-h, h, 0.0, "M_MA_Asfalto")
        b.quad(at(i, h + 1.6, -0.9), at(i, h), at(j, h), at(j, h + 1.6, -0.9), "M_MA_Tierra")
        b.quad(at(i, -h), at(i, -h - 1.6, -0.9), at(j, -h - 1.6, -0.9), at(j, -h), "M_MA_Tierra")
        edge = {"urbana": 7.5, "autopista": 8.2, "sierra": 4.2}[k]
        for s in (-1, 1):
            strip(s * 0.18 - 0.06, s * 0.18 + 0.06, 0.015, "M_MA_Amarillo")
            strip(s * edge - 0.07, s * edge + 0.07, 0.015, "M_MA_Blanco")
            if k != "sierra" and i % 3 == 0:
                strip(s * 4.3 - 0.07, s * 4.3 + 0.07, 0.015, "M_MA_Blanco")
            if k == "sierra":                          # defensa en las curvas de las cumbres
                o = s * 5.6
                b.quad(at(i, o, 0.45), at(i, o, 0.8), at(j, o, 0.8), at(j, o, 0.45), "M_MA_Metal")
                b.quad(at(j, o, 0.45), at(j, o, 0.8), at(i, o, 0.8), at(i, o, 0.45), "M_MA_Metal")
                b.box(at(i, o + s * 0.08, 0.35), (0.06, 0.06, 0.4), 0.0, "M_MA_Metal")
    emit("SM_P4_Camino_%03d" % (c0 // 100), b, (float(P[c0, 0]), float(P[c0, 1]), float(P[c0, 2])))

# ------------------------------------------------------------------ mar (origen en la costa)
b = Builder()
x0, x1, y0, y1 = -30.0, 9000.0, -7000.0, 7000.0
b.quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), "M_P4_Agua")
emit("SM_P4_Mar", b, (0, 0, 0))

# ------------------------------------------------------------------ malecon: piso, muro, barandal y muelle
b = Builder()
for yy in np.arange(-400, 400, 20.0):
    b.box((-20.0, yy + 10, 0.05), (22.0, 10.0, 0.12), 0.0, "M_P4_Piso")
    b.box((2.4, yy + 10, -5.0), (0.6, 10.0, 5.4), 0.0, "M_MA_Concreto")
    b.box((1.8, yy + 10, 1.25), (0.09, 10.0, 0.07), 0.0, "M_P4_Blanco")
for yy in np.arange(-400, 401, 2.5):
    b.box((1.8, yy, 0.7), (0.07, 0.07, 0.55), 0.0, "M_P4_Blanco")
for xx in np.arange(3.0, 123.0, 6.0):                  # muelle
    b.box((xx + 3, 120.0, 0.0), (3.0, 4.0, 0.2), 0.0, "M_P4_Madera")
    for s in (-3.6, 3.6):
        b.box((xx, 120.0 + s, -4.0), (0.25, 0.25, 4.2), 0.0, "M_P4_Madera")
emit("SM_P4_Malecon", b, (0, 0, 0))


# ------------------------------------------------------------------ piezas sueltas
def cyl(b, c, r0, r1, z0, z1, name, n=12):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = lambda r, a, z: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)
        b.quad(p(r0, a0, z0), p(r0, a1, z0), p(r1, a1, z1), p(r1, a0, z1), name)
    top = [(c[0], c[1], z1)]
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        b.quad(top[0], (c[0] + r1 * math.cos(a0), c[1] + r1 * math.sin(a0), z1),
               (c[0] + r1 * math.cos(a1), c[1] + r1 * math.sin(a1), z1), top[0], name)


b = Builder()                                          # faro
cyl(b, (0, 0), 7.0, 6.4, 0.0, 3.0, "M_MA_Concreto", 16)
for k in range(6):
    cyl(b, (0, 0), 4.2 - k * 0.32, 4.2 - (k + 1) * 0.32, 3.0 + k * 4.5, 7.5 + k * 4.5, "M_P4_Blanco" if k % 2 == 0 else "M_P4_Rojo", 16)
cyl(b, (0, 0), 3.2, 3.2, 30.0, 30.5, "M_MA_Metal", 16)
cyl(b, (0, 0), 1.8, 1.8, 30.5, 33.0, "M_P4_Luz", 12)
cyl(b, (0, 0), 2.4, 0.1, 33.0, 35.0, "M_P4_Rojo", 16)
emit("SM_P4_Faro", b, (0, 0, 0))


def boat(name, color):
    b = Builder()
    L, W = 9.0, 2.8
    sec = []                                           # (x, semiancho, z quilla, z borda)
    for u in np.linspace(0, 1, 9):
        w = W / 2 * (1 - max(0, u - 0.55) ** 2 / 0.2025) if u < 1 else 0.03
        sec.append((-L / 2 + L * u, max(w, 0.03), -0.45 + 0.5 * max(0, u - 0.7), 0.75 + 0.35 * u * u))
    for (xa, wa, ka, ga), (xb, wb, kb, gb) in zip(sec, sec[1:]):
        for s in (-1, 1):
            q = [(xa, 0, ka), (xb, 0, kb), (xb, s * wb, gb), (xa, s * wa, ga)]
            b.quad(*(q if s < 0 else q[::-1]), color)
            q = [(xa, 0, 0.1), (xb, 0, 0.1), (xb, s * wb * 0.9, gb), (xa, s * wa * 0.9, ga)]
            b.quad(*(q[::-1] if s < 0 else q), "M_P4_Madera")
    xa, wa, ka, ga = sec[0]
    b.quad((xa, -wa, ga), (xa, 0, ka), (xa, wa, ga), (xa, 0, ga), color)
    for x in (-2.6, -0.6, 1.4):
        b.box((x, 0, 0.55), (0.22, 1.15, 0.05), 0.0, "M_P4_Blanco")
    b.box((-4.7, 0, 0.6), (0.25, 0.2, 0.5), 0.0, "M_MA_Metal")
    emit(name, b, (0, 0, 0))


boat("SM_P4_LanchaRoja", "M_P4_Rojo")
boat("SM_P4_LanchaAzul", "M_P4_Azul")

b = Builder()                                          # palmera de 9 m
prev = (0.0, 0.0, 0.0)
for k in range(1, 10):
    cur = (0.012 * k * k, 0.0, k * 1.0)
    for s in range(8):
        a0, a1 = s * math.pi / 4, (s + 1) * math.pi / 4
        r0, r1 = 0.30 - 0.014 * (k - 1), 0.30 - 0.014 * k
        p = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2])
        b.quad(p(prev, r0 * 1.12, a0), p(prev, r0 * 1.12, a1), p(cur, r1, a1), p(cur, r1, a0), "M_P4_Tronco")
    prev = cur
top = prev
for f in range(11):
    a = f * 2 * math.pi / 11 + random.uniform(-0.2, 0.2)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    rise = random.uniform(0.7, 1.7)
    pts = []
    for u in np.linspace(0, 1, 9):
        r = 4.6 * u
        z = top[2] + rise * math.sin(u * 2.4) - 1.6 * u * u
        w = 0.75 * math.sin(math.pi * min(u * 0.9 + 0.08, 1.0))
        pts.append((top[0] + d[0] * r, top[1] + d[1] * r, z, w))
    for k, (p0, p1) in enumerate(zip(pts, pts[1:])):
        for s in (-1, 1):                              # foliolos separados: dos por tramo
            for h0, h1 in ((0.0, 0.42), (0.52, 0.94)):
                m = [tuple(p0[c] + (p1[c] - p0[c]) * h for c in range(4)) for h in (h0, h1, (h0 + h1) / 2 + 0.55)]
                q = [(m[0][0], m[0][1], m[0][2]), (m[1][0], m[1][1], m[1][2]),
                     (m[2][0] + n[0] * s * m[2][3], m[2][1] + n[1] * s * m[2][3], m[2][2] - 0.3 * m[2][3])]
                tri = [q[0], q[1], q[2], q[2]]
                b.quad(*tri, "M_P4_Hoja")
                b.quad(*tri[::-1], "M_P4_Hoja")
cyl(b, (top[0], top[1]), 0.34, 0.2, top[2] - 0.35, top[2] + 0.25, "M_P4_Tronco", 8)
emit("SM_P4_Palma", b, (0, 0, 0))


# ------------------------------------------------------------------ letreros con texto
def text_mesh(b, text, size, extrude, place, name):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = text, size, extrude, "CENTER", "CENTER"
    ob = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for poly in me.polygons:
        pts = [place(me.vertices[i].co) for i in poly.vertices]
        for k in range(1, len(pts) - 1):
            b.quad(pts[0], pts[k], pts[k + 1], pts[k + 1], name)
    bpy.data.objects.remove(ob)


for n, s in enumerate(META["letreros"]):
    b = Builder()
    half = s["half"] + 1.5
    w = max(9.0, len(s["texto"]) * 0.78)
    for y in (-half, half):                            # portico sobre el camino; el transito va hacia +X
        b.box((0, y, 3.6), (0.18, 0.18, 3.6), 0.0, "M_MA_Metal")
    b.box((0, 0, 7.2), (0.15, half, 0.15), 0.0, "M_MA_Metal")
    b.box((0, 0, 7.2), (0.10, w / 2, 1.1), 0.0, "M_P4_Verde")
    for face in (-1, 1):
        text_mesh(b, s["texto"], 1.15, 0.0, lambda c, f=face: (f * 0.12, f * c.x, 7.2 + c.y), "M_P4_Blanco")
    emit("SM_P4_Letrero_%d" % n, b, (0, 0, 0))

b = Builder()                                          # letras gigantes del malecon, miran al poniente
for i, ch in enumerate("VERACRUZ"):
    col = ("M_P4_Rojo", "M_P4_Azul", "M_P4_Verde", "M_P4_Amarillo")[i % 4]
    text_mesh(b, ch, 3.4, 0.35, lambda c, i=i: (c.z, -(i - 3.5) * 2.7 - c.x, 1.9 + c.y), col)
emit("SM_P4_Letras", b, (0, 0, 0))
(ROOT / "data" / "piezas.json").write_text(json.dumps(pieces), encoding="utf-8")
print("ok piezas", len(pieces))

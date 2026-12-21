"""Puestos de comida de carretera y props - lote 04 (Claude B, PC-2).
blender -b --python puestos_lote04.py -- <mallas> <texturas> <previews> [solo_nombre]
Metros, +Z arriba, pivote en el suelo al centro, el frente (cliente) mira hacia -Y (vista frontal de Blender).
Ranuras (solo nombres): M_MA_Madera, M_MA_Lamina, M_MA_Lona, M_MA_Paleta, M_MA_Letrero (solo las que usa cada malla).
"""
import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import mats_lote04 as ML

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, TEX, PRE = ARGS[:3]
ONLY = ARGS[3] if len(ARGS) > 3 else None
UVJ = json.load(open(f"{TEX}/letreros_uv.json"))
SIGNKEYS = sorted(UVJ.keys())
SLOT = ["M_MA_Madera", "M_MA_Lamina", "M_MA_Lona", "M_MA_Paleta", "M_MA_Letrero"]
MAD, LAM, LON, PAL, LET = range(5)
TILE = {MAD: 1.0, LAM: 0.6}
C = dict(naranja=0, rojo=1, limon=2, amarillo=3, hoja=4, morado=5, cafe=6, crema=7, azul=8, rojoP=9, acero=10, negro=11,
         sandia=12, jamaica=13, pastor=14, concreto=15, barro=16, verdeP=17, blanco=18, tinaco=19, amarilloP=20, maderaP=21,
         turquesa=22, rosa=23, naranjaP=24, mango=25, aguacate=26, verdeP2=27, rojoOsc=28, azulOsc=29, laton=30, hule=31)
INFO = {}


def rotm(rot):
    return Euler([math.radians(a) for a in rot], 'XYZ').to_matrix().to_4x4()


class Mesh:
    def __init__(s, name):
        s.name = name
        s.bm = bmesh.new()
        s.rule = s.bm.faces.layers.int.new("rule")
        s.arg = s.bm.faces.layers.int.new("arg")
        s.sockets = {}

    # ---- etiquetas
    def _rl(s, mat, cell, band):
        return (1, cell) if mat == PAL else (2, band) if mat == LON else (0, 0)

    def _tag(s, faces, mat, cell=0, band=0, smooth=False):
        r, a = s._rl(mat, cell, band)
        for f in faces:
            f.material_index = mat; f[s.rule] = r; f[s.arg] = a; f.smooth = smooth

    def _faces(s, res):
        fs = set()
        for v in res['verts']:
            fs.update(v.link_faces)
        return fs

    # ---- primitivas
    def box(s, c, size, rot=(0, 0, 0), mat=MAD, cell=0, band=0):
        M = Matrix.Translation(c) @ rotm(rot) @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        r = bmesh.ops.create_cube(s.bm, size=1.0, matrix=M)
        s._tag(s._faces(r), mat, cell, band)

    def cyl(s, c, r, h, seg=12, rot=(0, 0, 0), mat=PAL, cell=0, r2=None, caps=True, band=0):
        M = Matrix.Translation(c) @ rotm(rot)
        res = bmesh.ops.create_cone(s.bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r,
                                    radius2=(r if r2 is None else r2), depth=h, matrix=M)
        fs = s._faces(res)
        s._tag(fs, mat, cell, band)
        for f in fs:
            if len(f.verts) <= 4:
                f.smooth = True

    def sph(s, c, r, scale=(1, 1, 1), useg=6, vseg=4, mat=PAL, cell=0, rot=(0, 0, 0)):
        M = Matrix.Translation(c) @ rotm(rot) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1))
        res = bmesh.ops.create_uvsphere(s.bm, u_segments=useg, v_segments=vseg, radius=r, matrix=M)
        s._tag(s._faces(res), mat, cell, 0, smooth=True)

    def beam(s, p0, p1, w=0.06, w2=None, mat=MAD, cell=0, band=0):
        a, b = Vector(p0), Vector(p1)
        d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((w, w2 or w, d.length, 1))
        r = bmesh.ops.create_cube(s.bm, size=1.0, matrix=M)
        s._tag(s._faces(r), mat, cell, band)

    def poly(s, pts, mat, cell=0, band=0):
        vs = [s.bm.verts.new(p) for p in pts]
        f = s.bm.faces.new(vs)
        s._tag([f], mat, cell, band)
        return f

    def poly2(s, pts, mat, cell=0, band=0, off=0.002):
        """Cara doble (frente y revés separados 2*off) para telas y banderines."""
        p = [Vector(x) for x in pts]
        n = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
        s.poly([x + n * off for x in p], mat, cell, band)
        s.poly([x - n * off for x in reversed(p)], mat, cell, band)

    def plate(s, key, c, size, rot=(0, 0, 0)):
        """Tabla de madera cuya cara frontal (-Y local) lleva el letrero `key` del atlas."""
        rm = rotm(rot)
        M = Matrix.Translation(c) @ rm @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        r = bmesh.ops.create_cube(s.bm, size=1.0, matrix=M)
        fs = list(s._faces(r))
        s._tag(fs, MAD)
        tgt = rm.to_3x3() @ Vector((0, -1, 0))
        for f in fs:
            f.normal_update()
        f = max(fs, key=lambda f: f.normal.dot(tgt))
        f.material_index = LET; f[s.rule] = 3; f[s.arg] = SIGNKEYS.index(key)

    # ---- UV
    def finalize_uv(s):
        uvl = s.bm.loops.layers.uv.new("UVMap")
        for f in s.bm.faces:
            f.normal_update()
            n = f.normal
            rule, arg, mat = f[s.rule], f[s.arg], f.material_index
            if rule == 1:                                    # paleta 8x4
                r_, k = divmod(arg, 8)
                uc, vc = (k + 0.5) / 8, 1 - (r_ + 0.5) / 4
                for l in f.loops:
                    l[uvl].uv = (uc, vc)
            elif rule == 2:                                  # lona: rayas segun x (o y), franja por 'arg'
                for l in f.loops:
                    p = l.vert.co
                    along = p.y if abs(n.x) > 0.7 else p.x
                    other = p.z if abs(n.y) > 0.7 or abs(n.x) > 0.7 else p.y
                    t = min(1.0, max(0.0, (other + 3.0) / 6.0))
                    l[uvl].uv = (along / 1.0, 1 - 0.25 * arg - 0.03 - 0.19 * t)
            elif rule == 3:                                  # letrero
                R = UVJ[SIGNKEYS[arg]]
                right = Vector((0, 0, 1)).cross(n)
                if right.length < 1e-4:
                    right = Vector((1, 0, 0))
                right.normalize()
                up = n.cross(right).normalized()
                us = [l.vert.co.dot(right) for l in f.loops]; vs = [l.vert.co.dot(up) for l in f.loops]
                u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
                for l, uu, vv in zip(f.loops, us, vs):
                    l[uvl].uv = (R['u0'] + (R['u1'] - R['u0']) * (uu - u0) / (u1 - u0 + 1e-9),
                                 R['v0'] + (R['v1'] - R['v0']) * (vv - v0) / (v1 - v0 + 1e-9))
            else:                                            # proyeccion cubica en metros
                tl = TILE.get(mat, 1.0)
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                for l in f.loops:
                    p = l.vert.co
                    if az >= ax and az >= ay:
                        uv = (p.x, p.y)
                    elif ay >= ax:
                        uv = (p.x, p.z)
                    else:
                        uv = (p.y, p.z)
                    l[uvl].uv = (uv[0] / tl, uv[1] / tl)

    def build(s):
        s.finalize_uv()
        me = bpy.data.meshes.new(s.name)
        s.bm.to_mesh(me)
        used = sorted({p.material_index for p in me.polygons})
        remap = {o: i for i, o in enumerate(used)}
        for p in me.polygons:
            p.material_index = remap[p.material_index]
        ob = bpy.data.objects.new(s.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for o in used:
            me.materials.append(ML.get_mat(SLOT[o], TEX))
        s.bm.free()
        return ob


# ---------------------------------------------------------------- piezas compartidas
def canopy(m, cx, w, yf, yb, zf, zb, band, thick=0.03, drop=0.26, rafters=True):
    """Lona inclinada: borde frontal (yf, zf), borde trasero (yb, zb). Festones en el frente (doble cara)."""
    dy, dz = yb - yf, zb - zf
    L = math.hypot(dy, dz)
    th = math.atan2(dz, dy)
    m.box((cx, (yf + yb) / 2, (zf + zb) / 2), (w, L, thick), rot=(math.degrees(th), 0, 0), mat=LON, band=band)
    # festones
    n = max(3, round(w / 0.24))
    x0 = cx - w / 2
    y = yf - 0.02
    band_h = 0.10
    m.poly2([(x0, y, zf - 0.01), (x0 + w, y, zf - 0.01), (x0 + w, y, zf - band_h), (x0, y, zf - band_h)], LON, band=band)
    for i in range(n):
        xa, xb = x0 + w * i / n, x0 + w * (i + 1) / n
        m.poly2([(xa, y, zf - band_h), (xb, y, zf - band_h), ((xa + xb) / 2, y, zf - drop)], LON, band=band)


def umbrella(m, c, R, n, ca, cb, pole_h=2.4, rim_drop=0.45, skirt=0.10):
    cx, cy, z0 = c
    apex_z = z0 + pole_h + 0.1
    rim_z = apex_z - rim_drop
    m.cyl((cx, cy, z0 + pole_h / 2 + 0.05), 0.022, pole_h + 0.1, seg=8, mat=PAL, cell=C['acero'])
    m.sph((cx, cy, apex_z + 0.03), 0.04, useg=6, vseg=4, cell=C['acero'])
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0), rim_z)
        p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1), rim_z)
        cell = ca if i % 2 == 0 else cb
        m.poly([(cx, cy, apex_z), p0, p1], PAL, cell)
        m.poly([(cx, cy, apex_z - 0.012), p1, p0], PAL, cell)
        m.poly2([p0, p1, (p1[0], p1[1], rim_z - skirt), (p0[0], p0[1], rim_z - skirt)], PAL, cell, off=0.0015)
    for i in range(0, n, 2):                                       # varillas
        a = 2 * math.pi * i / n
        m.beam((cx, cy, apex_z - 0.02), (cx + R * 0.985 * math.cos(a), cy + R * 0.985 * math.sin(a), rim_z - 0.02), 0.012, mat=PAL, cell=C['acero'])


def pile(m, rng, cx, cy, z0, rx, ry, n, cells, rr=(0.05, 0.065), useg=5, vseg=3):
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); d = math.sqrt(rng.random())
        r = rng.uniform(*rr)
        m.sph((cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry, z0 + r * 0.6 + (1 - d * d) * 0.07 + rng.uniform(0, 0.015)),
              r, useg=useg, vseg=vseg, cell=rng.choice(cells), scale=(1, 1, 0.92))


def crate(m, c, size=(0.6, 0.45, 0.26)):
    x, y, z = c
    w, d, h = size
    t = 0.022
    m.box((x, y, z - h / 2 + t / 2), (w, d, t), mat=MAD)
    for sy in (-1, 1):
        m.box((x, y + sy * (d / 2 - t / 2), z), (w, t, h), mat=MAD)
    for sx in (-1, 1):
        m.box((x + sx * (w / 2 - t / 2), y, z), (t, d - 2 * t, h), mat=MAD)


def tank(m, c, r=0.16, h=0.55, cell=None):
    x, y, z = c
    cell = C['naranjaP'] if cell is None else cell
    m.cyl((x, y, z + h / 2), r, h, seg=12, cell=cell)
    m.sph((x, y, z + h), r, scale=(1, 1, 0.45), useg=12, vseg=4, cell=cell)
    m.cyl((x, y, z + h + 0.09), 0.05, 0.05, seg=8, cell=C['laton'])
    m.cyl((x, y, z + 0.035), r * 1.02, 0.07, seg=12, cell=C['acero'])
    for a in (0, 120, 240):
        m.box((x + math.cos(math.radians(a)) * r * 0.9, y + math.sin(math.radians(a)) * r * 0.9, z + 0.03), (0.03, 0.03, 0.06), mat=PAL, cell=C['acero'])


def bulbs(m, pts, ztop):
    for i, p in enumerate(pts):
        m.beam((p[0], p[1], ztop), (p[0], p[1], p[2] + 0.07), 0.008, mat=PAL, cell=C['negro'])
        m.sph((p[0], p[1], p[2]), 0.05, useg=6, vseg=4, cell=C['amarillo'])
        m.sockets[f"foco_{i}"] = [round(p[0], 3), round(p[1], 3), round(p[2], 3)]


# ---------------------------------------------------------------- PUESTOS
def puesto_elotes():
    m = Mesh("SM_Puesto_Elotes"); rng = random.Random(1)
    m.box((0, 0, 0.58), (1.5, 0.72, 0.66), mat=PAL, cell=C['rojoP'])                       # cuerpo del carrito
    m.box((0, 0, 0.965), (1.62, 0.84, 0.06), mat=MAD)                                       # cubierta de madera
    for sx in (-1, 1):                                                                      # llantas de bicicleta
        m.cyl((sx * 0.80, 0.0, 0.27), 0.27, 0.05, seg=14, rot=(0, 90, 0), cell=C['hule'])
        m.cyl((sx * 0.80, 0.0, 0.27), 0.12, 0.07, seg=10, rot=(0, 90, 0), cell=C['acero'])
        m.cyl((sx * 0.80, 0.0, 0.27), 0.03, 0.12, seg=8, rot=(0, 90, 0), cell=C['negro'])
    m.beam((-0.75, 0.0, 0.3), (0.75, 0.0, 0.3), 0.04, mat=PAL, cell=C['negro'])
    for sx in (-1, 1):                                                                      # manubrio
        m.beam((sx * 0.68, 0.36, 0.72), (sx * 0.68, 0.78, 0.9), 0.035, mat=PAL, cell=C['negro'])
    m.beam((-0.68, 0.78, 0.9), (0.68, 0.78, 0.9), 0.035, mat=PAL, cell=C['negro'])
    m.plate("elotes", (0, -0.375, 0.62), (1.38, 0.03, 0.1725))
    # olla de vapor y esquites
    m.cyl((-0.42, 0.05, 1.19), 0.3, 0.42, seg=16, cell=C['acero'])
    m.cyl((-0.42, 0.05, 1.42), 0.315, 0.05, seg=16, cell=C['acero'], r2=0.28)
    m.sph((-0.42, 0.05, 1.47), 0.04, cell=C['negro'])
    for sx in (-1, 1):
        m.sph((-0.42 + sx * 0.33, 0.05, 1.3), 0.035, scale=(1, 0.6, 1), cell=C['negro'])
    m.cyl((0.25, 0.12, 1.08), 0.2, 0.2, seg=14, cell=C['acero'])
    m.cyl((0.25, 0.12, 1.185), 0.18, 0.02, seg=14, cell=C['amarillo'])                     # esquites
    # charola de elotes
    m.box((0.5, -0.17, 1.02), (0.5, 0.32, 0.05), mat=MAD)
    for j in range(2):
        for i in range(4):
            m.cyl((0.5, -0.29 + i * 0.075 + 0.0, 1.075 + j * 0.07), 0.04, 0.3, seg=8, rot=(0, 90, 0), cell=C['amarillo'] if (i + j) % 3 else C['limon'])
    # frascos de mayonesa, chile, limon, queso
    for k, cell in enumerate((C['crema'], C['rojo'], C['limon'], C['crema'])):
        m.cyl((-0.1 + k * 0.17, -0.3, 1.04), 0.05, 0.12, seg=10, cell=cell)
        m.cyl((-0.1 + k * 0.17, -0.3, 1.105), 0.052, 0.025, seg=10, cell=C['rojoP'] if k != 2 else C['negro'])
    tank(m, (-0.55, 0.45, 0.28), r=0.14, h=0.5)
    umbrella(m, (0.0, 0.18, 0.0), 1.45, 10, C['rojoP'], C['crema'], pole_h=2.25)
    return m


def puesto_fruta():
    m = Mesh("SM_Puesto_Fruta"); rng = random.Random(11)
    XW, yf, yb, zf, zb = 1.55, -1.0, 0.95, 2.3, 1.95
    for x in (-XW, XW):
        m.beam((x, yf, 0), (x, yf, zf), 0.07)
        m.beam((x, yb, 0), (x, yb, zb), 0.07)
        m.beam((x, yf, zf - 0.05), (x, yb, zb - 0.05), 0.05)
    for x in (-0.5, 0.5):
        m.beam((x, yf, zf - 0.05), (x, yb, zb - 0.05), 0.04)
    m.beam((-XW, yf, zf - 0.05), (XW, yf, zf - 0.05), 0.05)
    s = (zb - zf) / (yb - yf)
    canopy(m, 0, 3.5, yf - 0.28, yb + 0.28, zf - s * 0.28 + 0.05, zb + s * 0.28 + 0.05, band=1)
    # dos niveles de mesa
    m.box((0, -0.6, 0.78), (3.1, 0.78, 0.05), mat=MAD)
    m.box((0, 0.12, 1.12), (3.1, 0.62, 0.05), mat=MAD)
    for x in (-XW, XW):
        m.beam((x, -0.95, 0), (x, -0.95, 0.755), 0.05)
        m.beam((x, -0.28, 0), (x, -0.28, 0.755), 0.05)
        m.beam((x, 0.36, 0), (x, 0.36, 1.095), 0.05)
        m.beam((x, -0.2, 0.78), (x, 0.36, 1.095), 0.04)
    for x, cells in zip((-1.12, -0.38, 0.38, 1.12), ([C['naranja']], [C['rojo']], [C['limon']], [C['mango'], C['naranja']])):
        crate(m, (x, -0.6, 0.805 + 0.13)); pile(m, rng, x, -0.6, 0.805 + 0.2, 0.25, 0.18, 14, cells)
    for x, cells in zip((-1.12, -0.38, 0.38, 1.12), ([C['aguacate']], [C['amarillo']], [C['naranja'], C['amarillo']], [C['rojo']])):
        crate(m, (x, 0.12, 1.145 + 0.13)); pile(m, rng, x, 0.12, 1.145 + 0.2, 0.25, 0.15, 14, cells)
    # sandias en el piso
    for (x, y, z) in ((-1.15, -1.5, 0.2), (-0.62, -1.5, 0.2), (-0.88, -1.5, 0.57), (1.2, -1.5, 0.2), (0.7, -1.45, 0.2)):
        m.sph((x, y, z), 0.23, scale=(1.15, 1.0, 0.95), useg=8, vseg=6, cell=C['sandia'] if int(x * 10) % 2 else C['hoja'])
    # platanos colgando
    xb = 1.0
    m.beam((xb, -0.9, zf - 0.07), (xb, -0.9, 1.9), 0.012, mat=PAL, cell=C['hule'])
    m.cyl((xb, -0.9, 1.84), 0.022, 0.16, seg=6, cell=C['hoja'])
    for i in range(8):
        a = 2 * math.pi * i / 8
        m.sph((xb + 0.085 * math.cos(a), -0.9 + 0.085 * math.sin(a), 1.62), 0.03, scale=(0.8, 0.8, 4.2), useg=6, vseg=4,
              cell=C['amarillo'] if i % 4 else C['limon'], rot=(12 * math.sin(a), -12 * math.cos(a), 0))
    # letrero, menu y fondo
    for x in (-0.8, 0.8):
        m.beam((x, yf - 0.28, zf - 0.3), (x, yf - 0.28, 1.97), 0.01, mat=PAL, cell=C['hule'])
    m.plate("fruta", (0, yf - 0.30, 1.855), (1.8, 0.03, 0.225))
    m.plate("menu_fruta", (1.22, -0.2, 1.43), (0.5, 0.025, 0.5), rot=(-12, 0, 0))
    for (x, y, z) in ((1.1, 0.75, 0.14), (1.1, 0.75, 0.42), (0.45, 0.78, 0.14)):
        crate(m, (x, y, z), size=(0.62, 0.46, 0.28))
    return m


def fonda():
    m = Mesh("SM_Fonda_Carretera"); rng = random.Random(21)
    XW, yf, yb, zf, zb = 2.3, -1.8, 1.7, 2.85, 2.45
    m.box((0, 0, 0.04), (5.2, 4.0, 0.08), mat=PAL, cell=C['concreto'])                    # plancha de concreto
    for x in (-XW, -0.77, 0.77, XW):
        m.beam((x, yf, 0.08), (x, yf, zf), 0.10)
    for x in (-XW, XW):
        m.beam((x, yb, 0.08), (x, yb, zb), 0.10)
    m.box((0, yb + 0.03, 1.3), (4.7, 0.04, 2.3), mat=LAM)                                  # muro trasero de lamina
    m.box((-XW - 0.03, 0, 1.3), (0.04, 3.45, 2.3), mat=LAM)                                # muro izquierdo
    m.box((XW + 0.03, 0.9, 1.3), (0.04, 1.65, 2.3), mat=LAM)                               # muro derecho parcial
    for z in (0.45, 1.3, 2.1):
        m.beam((-XW, yb, z), (XW, yb, z), 0.06)
    s = (zb - zf) / (yb - yf)
    # techo de lamina a una agua
    dy, dz = (yb + 0.5) - (yf - 0.5), (zb + s * 0.5) - (zf - s * 0.5)
    m.box((0, (yb + yf) / 2, (zf + zb) / 2 + 0.07), (5.5, math.hypot(dy, dz), 0.04), rot=(math.degrees(math.atan2(dz, dy)), 0, 0), mat=LAM)
    for x in (-2.2, -1.1, 0, 1.1, 2.2):
        m.beam((x, yf, zf - 0.02), (x, yb, zb - 0.02), 0.06)
    m.beam((-XW, yf, zf - 0.02), (XW, yf, zf - 0.02), 0.08)
    # festones de lona al frente
    n = 20
    for i in range(n):
        xa = -2.5 + 5.0 * i / n; xb2 = -2.5 + 5.0 * (i + 1) / n
        yy = yf - 0.02
        m.poly2([(xa, yy, zf - 0.09), (xb2, yy, zf - 0.09), ((xa + xb2) / 2, yy, zf - 0.34)], LON, band=0 if i % 2 == 0 else 1)
    m.poly2([(-2.5, yf - 0.02, zf - 0.02), (2.5, yf - 0.02, zf - 0.02), (2.5, yf - 0.02, zf - 0.09), (-2.5, yf - 0.02, zf - 0.09)], LON, band=0)
    # barra
    m.box((0, -0.55, 0.47), (4.0, 0.62, 0.86), mat=MAD)
    m.box((0, -0.55, 0.915), (4.2, 0.78, 0.05), mat=MAD)
    m.box((0, 1.62, 0.52), (4.4, 0.04, 0.04), mat=MAD)
    m.box((0, 1.45, 1.1), (4.4, 0.42, 0.05), mat=MAD)                                       # repisa trasera
    for x in (-2.15, 2.15):
        m.beam((x, 1.45, 0.08), (x, 1.45, 1.1), 0.05)
    # estufa, comal, ollas
    m.box((-1.25, 0.95, 0.5), (1.3, 0.55, 0.84), mat=PAL, cell=C['negro'])
    m.cyl((-1.55, 0.95, 0.93), 0.32, 0.04, seg=16, cell=C['hule'])                          # comal
    m.cyl((-0.95, 0.95, 0.93), 0.22, 0.03, seg=14, cell=C['acero'])
    for (x, y, r, h, cell) in ((-0.2, -0.4, 0.26, 0.34, C['acero']), (0.5, -0.3, 0.22, 0.3, C['barro']), (1.15, -0.4, 0.27, 0.36, C['acero']),
                              (1.75, -0.35, 0.2, 0.26, C['barro'])):
        m.cyl((x, y, 0.94 + h / 2), r, h, seg=14, cell=cell, r2=r * 0.92)
        m.cyl((x, y, 0.94 + h + 0.015), r * 0.95, 0.03, seg=14, cell=cell)
    for x in (-1.9, 1.6, -0.6, 0.4):                                                        # ollas/jarras en repisa
        m.cyl((x, 1.45, 1.2), 0.11, 0.15, seg=10, cell=C['barro'], r2=0.07)
    tank(m, (0.0, 1.35, 0.08), r=0.15, h=0.56)
    tank(m, (0.45, 1.35, 0.08), r=0.15, h=0.56, cell=C['verdeP2'])
    # tinaco en el techo
    zt = zf + s * (1.0 - yf) + 0.06
    m.cyl((1.5, 1.0, zt + 0.5), 0.52, 0.95, seg=14, cell=C['tinaco'])
    m.sph((1.5, 1.0, zt + 0.95), 0.52, scale=(1, 1, 0.3), useg=14, vseg=4, cell=C['tinaco'])
    m.cyl((1.5, 1.0, zt + 1.12), 0.08, 0.06, seg=8, cell=C['negro'])
    # focos
    bulbs(m, [(-1.5, -0.9, 2.3), (0.0, -0.9, 2.3), (1.5, -0.9, 2.3), (-1.5, 0.6, 2.3), (1.5, 0.6, 2.3)], zf - 0.1)
    # letreros
    m.plate("fonda", (0, yf - 0.06, 2.45), (3.2, 0.04, 0.4))
    m.plate("comida", (-1.45, yf - 0.06, 1.93), (1.6, 0.04, 0.2))
    m.plate("menu_comida", (XW + 0.02, yf - 0.1, 1.45), (0.62, 0.03, 0.62))
    m.plate("abierto", (1.2, yf - 0.06, 1.93), (1.0, 0.03, 0.125))
    # costales / jaba
    crate(m, (-2.0, -1.5, 0.22), size=(0.6, 0.45, 0.28)); crate(m, (-2.0, -1.5, 0.5), size=(0.6, 0.45, 0.28))
    return m


def tacos():
    m = Mesh("SM_Puesto_Tacos"); rng = random.Random(31)
    XW, yf, yb, zf, zb = 1.45, -1.0, 0.9, 2.3, 2.05
    for x in (-XW, XW):
        m.cyl((x, yf, zf / 2), 0.028, zf, seg=8, cell=C['acero'])
        m.cyl((x, yb, zb / 2), 0.028, zb, seg=8, cell=C['acero'])
        m.beam((x, yf, zf - 0.02), (x, yb, zb - 0.02), 0.04, mat=PAL, cell=C['acero'])
    m.beam((-XW, yf, zf - 0.02), (XW, yf, zf - 0.02), 0.04, mat=PAL, cell=C['acero'])
    m.beam((-XW, yb, zb - 0.02), (XW, yb, zb - 0.02), 0.04, mat=PAL, cell=C['acero'])
    s = (zb - zf) / (yb - yf)
    canopy(m, 0, 3.4, yf - 0.3, yb + 0.3, zf - s * 0.3 + 0.03, zb + s * 0.3 + 0.03, band=2)
    m.box((0, -0.25, 0.46), (2.7, 0.8, 0.88), mat=PAL, cell=C['crema'])                      # mostrador pintado
    m.box((0, -0.25, 0.915), (2.8, 0.88, 0.04), mat=PAL, cell=C['acero'])
    m.plate("tacos", (0, -0.665, 0.55), (1.9, 0.025, 0.2375))
    m.box((0, -0.665, 0.18), (2.7, 0.02, 0.06), mat=PAL, cell=C['rojoOsc'])
    # trompo de pastor
    tx, ty = 0.72, 0.1
    m.cyl((tx, ty, 0.94), 0.2, 0.05, seg=12, cell=C['acero'])
    m.cyl((tx, ty, 1.3), 0.15, 0.62, seg=12, cell=C['pastor'], r2=0.1)
    for k in range(5):
        m.cyl((tx, ty, 1.05 + k * 0.12), 0.16 - 0.012 * k, 0.025, seg=12, cell=C['rojoOsc'])
    m.beam((tx, ty, 0.95), (tx, ty, 1.85), 0.012, mat=PAL, cell=C['acero'])
    m.cyl((tx, ty, 1.67), 0.07, 0.11, seg=8, cell=C['amarillo'], r2=0.045)
    m.cyl((tx, ty, 1.75), 0.03, 0.08, seg=6, cell=C['hoja'], r2=0.005)
    m.box((tx, ty + 0.22, 1.28), (0.5, 0.03, 0.75), mat=PAL, cell=C['negro'])                # parrilla de gas
    # comal y utensilios
    m.cyl((-0.55, 0.0, 0.96), 0.42, 0.04, seg=18, cell=C['hule'])
    m.box((-1.1, -0.45, 0.96), (0.4, 0.3, 0.05), mat=PAL, cell=C['maderaP'])
    for k, cell in enumerate((C['rojo'], C['limon'], C['hoja'], C['crema'])):                 # salsas y toppings
        m.cyl((-0.25 + k * 0.2, -0.62, 0.955), 0.07, 0.05, seg=10, cell=C['barro'], r2=0.08)
        m.cyl((-0.25 + k * 0.2, -0.62, 0.985), 0.062, 0.015, seg=10, cell=cell)
    m.cyl((0.75, -0.55, 0.985), 0.17, 0.09, seg=12, cell=C['crema'])                          # tortillero
    m.box((1.15, -0.4, 0.99), (0.3, 0.22, 0.07), mat=PAL, cell=C['acero'])
    pile(m, rng, 1.15, -0.4, 1.02, 0.11, 0.07, 5, [C['hoja']], rr=(0.03, 0.04))
    tank(m, (-1.15, 0.5, 0.0), r=0.15, h=0.58)
    bulbs(m, [(-0.9, -0.4, 2.0), (0.0, -0.4, 2.0), (0.9, -0.4, 2.0)], zf - 0.05)
    for x in (-1.2, 1.2):
        m.beam((x, yf - 0.3, zf - 0.35), (x, yf - 0.3, 1.97), 0.01, mat=PAL, cell=C['hule'])
    m.plate("menu_tacos", (XW + 0.03, -0.95, 1.45), (0.55, 0.025, 0.55), rot=(0, 0, 0))
    return m


def aguas():
    m = Mesh("SM_Puesto_Aguas"); rng = random.Random(41)
    m.box((0, 0, 0.78), (1.9, 0.9, 0.05), mat=MAD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.beam((sx * 0.85, sy * 0.38, 0), (sx * 0.85, sy * 0.38, 0.755), 0.06)
    m.beam((-0.85, 0, 0.3), (0.85, 0, 0.3), 0.04)
    # mantel de lona con festones
    m.box((0, 0, 0.812), (1.96, 0.96, 0.012), mat=LON, band=2)
    n = 9
    for i in range(n):
        xa, xb = -0.98 + 1.96 * i / n, -0.98 + 1.96 * (i + 1) / n
        m.poly2([(xa, -0.485, 0.812), (xb, -0.485, 0.812), (xb, -0.485, 0.7), (xa, -0.485, 0.7)], LON, band=2)
        m.poly2([(xa, -0.485, 0.7), (xb, -0.485, 0.7), ((xa + xb) / 2, -0.485, 0.6)], LON, band=2)
    # vitroleros
    for k, cell in enumerate((C['jamaica'], C['crema'], C['verdeP2'], C['barro'])):
        x = -0.68 + k * 0.45
        m.cyl((x, 0.1, 1.05), 0.19, 0.42, seg=14, cell=cell, r2=0.185)
        m.sph((x, 0.1, 1.26), 0.19, scale=(1, 1, 0.45), useg=14, vseg=4, cell=cell)
        m.cyl((x, 0.1, 1.33), 0.1, 0.1, seg=12, cell=cell, r2=0.075)
        m.cyl((x, 0.1, 0.84), 0.2, 0.03, seg=14, cell=C['blanco'])                           # base de vidrio claro
        m.cyl((x, 0.1, 1.43), 0.095, 0.04, seg=10, cell=C['acero'])
        m.cyl((x, -0.1, 0.92), 0.02, 0.1, seg=6, rot=(90, 0, 0), cell=C['acero'])          # llave
    # hielera, vasos, limones
    m.box((0.58, -0.25, 0.88), (0.42, 0.28, 0.2), mat=PAL, cell=C['azul'])
    m.box((0.58, -0.25, 0.995), (0.44, 0.3, 0.03), mat=PAL, cell=C['blanco'])
    for k in range(4):
        m.cyl((-0.55 + k * 0.06, -0.3, 0.88 + k * 0.012), 0.032, 0.16, seg=8, r2=0.024, cell=C['blanco'])
    pile(m, rng, -0.1, -0.28, 0.805, 0.1, 0.07, 8, [C['limon']])
    m.plate("aguas", (0, -0.5, 0.44), (1.5, 0.03, 0.1875))
    umbrella(m, (0, 0.55, 0), 1.5, 12, C['amarilloP'], C['crema'], pole_h=2.35)
    return m


# ---------------------------------------------------------------- PROPS
def silla(name, cell):
    m = Mesh(name)
    m.box((0, 0, 0.45), (0.44, 0.42, 0.035), mat=PAL, cell=cell)
    m.box((0, 0.2, 0.46), (0.44, 0.04, 0.05), mat=PAL, cell=cell)
    for i, z in enumerate((0.60, 0.70, 0.80)):
        m.box((0, 0.215 + i * 0.012, z), (0.40, 0.025, 0.07), rot=(-8, 0, 0), mat=PAL, cell=cell)
    for sx in (-1, 1):
        m.box((sx * 0.2, 0.215, 0.7), (0.03, 0.03, 0.3), rot=(-8, 0, 0), mat=PAL, cell=cell)
        for sy in (-1, 1):
            m.cyl((sx * 0.19, sy * 0.17, 0.225), 0.019, 0.45, seg=8, cell=cell, r2=0.015)
    for sx in (-1, 1):
        m.beam((sx * 0.19, -0.17, 0.2), (sx * 0.19, 0.17, 0.2), 0.02, mat=PAL, cell=cell)
    return m


def mesa(name, cell):
    m = Mesh(name)
    m.box((0, 0, 0.745), (0.8, 0.8, 0.035), mat=PAL, cell=cell)
    m.box((0, 0, 0.71), (0.72, 0.72, 0.04), mat=PAL, cell=cell)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.cyl((sx * 0.33, sy * 0.33, 0.36), 0.032, 0.72, seg=8, cell=cell, r2=0.026)
    return m


def sombrilla(name, ca):
    m = Mesh(name)
    umbrella(m, (0, 0, 0), 1.6, 12, ca, C['crema'], pole_h=2.3)
    m.cyl((0, 0, 0.04), 0.32, 0.07, seg=12, cell=C['concreto'], r2=0.26)
    return m


def cartel():
    m = Mesh("SM_Cartel_Pie")
    m.plate("menu_comida", (0, -0.17, 0.5), (0.62, 0.025, 0.95), rot=(-14, 0, 0))
    m.box((0, 0.17, 0.5), (0.62, 0.025, 0.95), rot=(14, 0, 0), mat=MAD)
    m.box((0, 0.0, 0.97), (0.64, 0.06, 0.04), mat=MAD)
    return m


def tanque():
    m = Mesh("SM_Tanque_Gas"); tank(m, (0, 0, 0)); return m


def papel_picado():
    m = Mesh("SM_Papel_Picado"); L, z0, sag = 3.2, 2.4, 0.22
    cells = [C['rosa'], C['amarilloP'], C['verdeP'], C['azul'], C['naranjaP'], C['rojoP'], C['morado'], C['turquesa']]
    zf = lambda x: z0 - sag * (1 - (2 * x / L) ** 2)
    pts = [(-L / 2 + L * i / 12, 0, zf(-L / 2 + L * i / 12)) for i in range(13)]
    for a, b in zip(pts, pts[1:]):
        m.beam(a, b, 0.009, mat=PAL, cell=C['hule'])
    for k in range(12):
        x = -L / 2 + L * (k + 0.5) / 12
        z = zf(x) - 0.01
        w, h = 0.2, 0.12
        cell = cells[k % len(cells)]
        m.poly2([(x - w / 2, 0, z), (x + w / 2, 0, z), (x + w / 2, 0, z - h), (x - w / 2, 0, z - h)], PAL, cell)
        for t in range(3):
            xa = x - w / 2 + w * t / 3; xb = x - w / 2 + w * (t + 1) / 3
            m.poly2([(xa, 0, z - h), (xb, 0, z - h), ((xa + xb) / 2, 0, z - h - 0.06)], PAL, cell)
    return m


def cajon(name, cells=None, seed=0):
    m = Mesh(name); rng = random.Random(seed)
    crate(m, (0, 0, 0.14), size=(0.6, 0.42, 0.28))
    if cells:
        pile(m, rng, 0, 0, 0.22, 0.24, 0.15, 13, cells)
    return m


JOBS = [
    puesto_elotes, puesto_fruta, fonda, tacos, aguas,
    lambda: silla("SM_Silla_Plastico_Roja", C['rojoP']), lambda: silla("SM_Silla_Plastico_Azul", C['azul']),
    lambda: silla("SM_Silla_Plastico_Blanca", C['blanco']),
    lambda: mesa("SM_Mesa_Plastico_Blanca", C['blanco']), lambda: mesa("SM_Mesa_Plastico_Roja", C['rojoP']),
    lambda: sombrilla("SM_Sombrilla_Roja", C['rojoP']), lambda: sombrilla("SM_Sombrilla_Azul", C['azul']),
    cartel, tanque, papel_picado,
    lambda: cajon("SM_Cajon_Madera"), lambda: cajon("SM_Cajon_Naranjas", [C['naranja']], 1),
    lambda: cajon("SM_Cajon_Limones", [C['limon']], 2), lambda: cajon("SM_Cajon_Jitomates", [C['rojo']], 3),
]


def export_and_preview(ob):
    name = ob.name
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{name}.fbx", use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    vs = [v.co for v in ob.data.vertices]
    mn = Vector((min(v[i] for v in vs) for i in range(3))); mx = Vector((max(v[i] for v in vs) for i in range(3)))
    d = mx - mn
    bm = bmesh.new(); bm.from_mesh(ob.data)
    tris = len(bmesh.ops.triangulate(bm, faces=bm.faces[:])['faces']); bm.free()
    INFO[name] = dict(ancho_x=round(d.x, 2), fondo_y=round(d.y, 2), alto_z=round(d.z, 2), tris=tris, z_min=round(mn.z, 2),
                      slots=[m.name for m in ob.data.materials])
    print(f"[OK] {name}: {d.x:.2f} x {d.y:.2f} x {d.z:.2f} m, {tris} tris, slots {INFO[name]['slots']}")
    return mn, mx


def preview(ob, mn, mx):
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.01))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("suelo"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.20, 0.16, 0.11, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs['Roughness'].default_value = 0.95
    g.data.materials.append(gm)
    ML.sun_world(sc, elev=42, azim=-35, energy=3.2)
    ML.render_setup(sc, 900, 720, 48)
    ctr = (mn + mx) / 2
    size = max((mx - mn).x, (mx - mn).y * 1.2, (mx - mn).z * 1.25)
    cam = bpy.data.cameras.new("c"); cam.lens = 38
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    az, el = math.radians(28), math.radians(13)
    co.location = ctr + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * size * 1.7
    ML.look_at(co, ctr)
    sc.camera = co
    sc.render.filepath = f"{PRE}/{ob.name}.png"
    bpy.ops.render.render(write_still=True)


sockets_all = {}
for job in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    mesh = job()
    if ONLY and ONLY not in mesh.name:
        mesh.bm.free()
        continue
    ob = mesh.build()
    mn, mx = export_and_preview(ob)
    if mesh.sockets:
        INFO[ob.name]['sockets'] = mesh.sockets
    preview(ob, mn, mx)
suf = f"_{ONLY}" if ONLY else ""
json.dump(INFO, open(f"{OUT}/_medidas_puestos{suf}.json", "w"), indent=1, ensure_ascii=False)
print("LISTO")

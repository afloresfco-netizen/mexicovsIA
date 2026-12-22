"""Lote 06: trailers, gasolinera, llantera y topes (Claude B, PC-2).
blender -b --python piezas_lote06.py -- <mallas> <texturas> <PC2/heroe_caseta/scripts>
Metros, +Z arriba, pivote en el suelo. Vehiculos miran a +X. Locales: frente hacia -Y."""
import sys, math, json, random
AR = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, AR[2])
import piezas_caseta as P                                                # generador compartido (lee mallas y rotulos_uv.json de los mismos argumentos)
from piezas_caseta import C, loft, arches, wheel, cabin, rad
from mathutils import Vector


class M(P.M):
    def sign(s, key, c, w, h, face, rep=1):
        i = s.mi("M_MA_Rotulo_Paradero"); n = len(s.bm.faces); super().sign(key, c, w, h, face); s.bm.faces.ensure_lookup_table(); s.bm.faces[n].material_index = i

    def done(s, mods=None):                                              # quita M_MA_Rotulo (vacia) y reordena
        if "M_MA_Rotulo" in s.mats:
            k = s.mats.index("M_MA_Rotulo"); s.mats.pop(k)
            for f in s.bm.faces:
                if f.material_index > k:
                    f.material_index -= 1
        super().done()


def dual(m, x, r=.5):
    for s in (-1, 1):
        wheel(m, x, s * 1.08, r, .28); wheel(m, x, s * .74, r, .28)
    m.cyl((x, 0, r), .09, 1.7, cell=C['negro'], rot=(90, 0, 0), seg=10)


def loderas(m, x):
    for s in (-1, 1):
        m.box((x, s * .92, .62), (.02, .66, .72), cell=C['negro']); m.sign("lodera", (x - .013, s * .92, .62), .6, .23, '-x')


# ================================================================ TRAILERS
def tracto():
    m = M("SM_Tractocamion")                                              # trompudo con dormitorio; quinta rueda en x=-1.95
    for s in (-1, 1):
        m.box((3.05, s * .98, .86), (1.75, .50, .62), "Pintura", bev=.13)
    m.tag(loft(m, [(1.75, .80, .80, 1.93), (2.3, .80, .78, 1.92), (3.2, .77, .78, 1.80), (3.8, .74, .78, 1.68), (3.98, .68, .82, 1.56)]), "Pintura", smooth=True)
    arches(m, [(3.05, s * .98, .5) for s in (-1, 1)], .60)
    m.box((1.0, 0, 1.28), (1.75, 2.08, .98), "Pintura", bev=.06); m.box((-.62, 0, 1.92), (1.55, 2.22, 2.26), "Pintura", bev=.10)
    cabin(m, (.12, 1.86), (.14, 1.5), 1.74, 2.78, 1.03, .95, (), ())
    m.box((-.45, 0, 3.12), (1.5, 1.9, .5), "Pintura", rot=(0, 14, 0), bev=.16)                                    # deflector
    m.box((1.72, 0, 2.70), (.42, 1.95, .05), cell=C['negro'], rot=(0, 14, 0))                                    # visera
    for y in (-.75, -.38, 0, .38, .75):
        m.box((1.42, y, 2.82), (.10, .12, .06), "Luz_Calida")
    m.box((4.0, 0, 1.2), (.08, 1.05, .84), cell=C['acero'], bev=.03)
    for k in range(7):
        m.box((4.045, -.42 + k * .14, 1.2), (.02, .05, .74), cell=C['negro'])
    m.box((4.08, 0, .58), (.24, 2.42, .38), cell=C['acero'], bev=.07); m.sign("placa", (4.205, 0, .58), .42, .16, '+x')
    for s, q in ((-1, 'd'), (1, 'i')):
        m.box((3.93, s * .98, 1.0), (.10, .34, .22), "Luz_Faro", bev=.03); m.sock["faro_" + q] = [4.05, s * .98, 1.0]
        m.cyl((.55, s * .96, .74), .33, 1.7, cell=C['acero'], rot=(0, 90, 0), seg=20)
        for x in (0, .55, 1.1):
            m.cyl((x, s * .96, .74), .337, .05, cell=C['negro'], rot=(0, 90, 0), seg=20)
        m.box((.95, s * 1.12, .98), (.7, .22, .05), cell=C['acero'])
        m.cyl((-1.52, s * 1.02, 2.15), .085, 2.6, cell=C['acero'], seg=14); m.cyl((-1.52, s * 1.02, 1.9), .12, 1.0, cell=C['acero'], seg=14); m.cyl((-1.52, s * 1.02, 3.46), .088, .04, cell=C['negro'], seg=14)
        m.beam((1.55, s * 1.03, 2.05), (1.72, s * 1.36, 2.12), .03, cell=C['acero']); m.box((1.74, s * 1.38, 2.12), (.09, .24, .48), cell=C['negro'], bev=.03)
        for x in (.18, 1.72):
            m.box((x, s * 1.043, 1.30), (.012, .012, .86), cell=C['negro'])
        m.box((.42, s * 1.055, 1.62), (.2, .03, .04), cell=C['acero']); m.box((-3.42, s * .82, .82), (.05, .22, .12), "Luz_Roja"); m.sock["calavera_" + q] = [-3.55, s * .82, .82]
        m.box((-2.0, s * .42, .92), (3.0, .10, .24), cell=C['negro'])
        for x in (-2.75, -1.42):
            for a in range(-3, 4):                                         # salpicaderas curvas
                q_ = rad(a * 22); m.box((x + .585 * math.sin(q_), s * .91, .5 + .585 * math.cos(q_)), (.24, .66, .02), cell=C['negro'], rot=(0, a * 22, 0))
    m.cyl((-1.95, 0, 1.12), .46, .10, cell=C['hule'], seg=20); m.box((-2.45, 0, 1.08), (.5, .7, .05), cell=C['hule'], rot=(0, -9, 0)); m.sock["quinta_rueda"] = [-1.95, 0, 0]
    for x in (-2.75, -1.42):
        dual(m, x)
    for s in (-1, 1):
        wheel(m, 3.05, s * 1.0, .5, .3)
    m.done()


def chasis(m, L, z=1.12, patas=True):
    """Pivote del remolque = perno rey; el remolque va hacia -X."""
    for s in (-1, 1):
        m.box((.9 - L / 2, s * .45, z - .16), (L - .2, .12, .28), cell=C['negro'])
        if patas:
            m.box((-2.6, s * .8, .66), (.14, .14, 1.1), cell=C['acero']); m.box((-2.6, s * .8, .08), (.3, .26, .05), cell=C['acero'])
        m.box((.93 - L + .02, s * 1.02, z - .16), (.06, .34, .14), "Luz_Roja"); m.sock[f"calavera_{'d' if s < 0 else 'i'}"] = [.9 - L - .12, s * 1.02, z - .16]
        for k in range(5):
            m.box((-1.2 - k * (L - 3) / 4, s * 1.302, z + .02), (.09, .02, .05), "Luz_Calida")
    for x in (-L + 2.1, -L + 3.42):
        dual(m, x)
    loderas(m, -L + 1.38); m.box((.92 - L, 0, .56), (.08, 2.3, .10), cell=C['negro'])
    for s in (-1, 1):
        m.box((.95 - L, s * .7, .82), (.05, .07, .5), cell=C['negro'])
    m.sign("reflejante", (.875 - L, 0, .56), 2.2, .09, '-x'); m.sign("placa", (.88 - L, 0, z - .16), .42, .16, '-x')


def caja_seca():
    m = M("SM_Remolque_Caja_Seca"); L = 14.6; z = 1.12
    m.box((.9 - L / 2, 0, z + 1.42), (L, 2.6, 2.8), cell=C['blanco'], bev=.03)
    for s, f in ((-1, '-y'), (1, '+y')):
        for k in range(24):
            x = .55 - k * (L - .7) / 23
            if not -11.2 < x < -2.6:
                m.box((x, s * 1.305, z + 1.45), (.05, .02, 2.6), cell=C['crema'])
        m.box((.9 - L / 2, s * 1.306, z + .1), (L - .04, .03, .16), cell=C['acero']); m.box((.9 - L / 2, s * 1.306, z + 2.76), (L - .04, .03, .10), cell=C['acero'])
        m.sign("fletes", (-6.9, s * 1.308, z + 1.6), 8.2, 1.07, f)
        for k in range(8):
            m.sign("reflejante", (-.4 - k * 1.75, s * 1.325, z + .1), .9, .09, f)
        m.box((-6.2, s * 1.2, .62), (4.2, .03, .5), cell=C['blanco']); [m.box((x, s * 1.2, .86), (.05, .05, .5), cell=C['acero']) for x in (-8, -6.2, -4.4)]
    x = .895 - L
    m.box((x, 0, z + 1.42), (.02, .03, 2.7), cell=C['negro'])
    for y in (-.95, -.35, .35, .95):
        m.cyl((x - .03, y, z + 1.42), .02, 2.66, cell=C['acero'], seg=6); m.box((x - .05, y + .1, z + .75), (.03, .28, .05), cell=C['acero'])
    m.sign("exceso", (x - .015, .64, z + 2.2), 1.1, .23, '-x')
    for y in (-1.1, -.12, .12, 1.1):
        m.box((x, y, z + 2.74), (.04, .10, .05), "Luz_Roja")
    chasis(m, L); m.done()


def plataforma():
    m = M("SM_Remolque_Plataforma_Carga"); L = 13.6; z = 1.12; rng = random.Random(2)
    m.box((.9 - L / 2, 0, z + .08), (L, 2.6, .14), "Madera"); m.box((.86, 0, z + .75), (.08, 2.5, 1.3), cell=C['acero'])
    for s in (-1, 1):
        m.box((.9 - L / 2, s * 1.3, z + .06), (L, .05, .16), cell=C['rojoP'])
    for i in range(6):                                                    # tarimas de ladrillo
        x = -.55 - i * 1.98
        for y in (-.62, .62):
            h = 1.05 if i % 3 else .8; m.box((x, y, z + .22), (1.15, 1.08, .12), "Madera"); m.box((x, y, z + .28 + h / 2), (1.08, 1.0, h), cell=C['barro'])
            for k in range(1, int(h / .15)):
                m.box((x, y, z + .28 + k * .15), (1.09, 1.01, .012), cell=C['cafe'])
            for u in (-.27, 0, .27):
                m.box((x + u, y, z + .28 + h / 2), (.012, 1.012, h + .006), cell=C['cafe'])
        P1 = [(x + .7, -1.33, z + .1), (x + .7, -1.15, z + 1.36), (x + .7, 1.15, z + 1.36), (x + .7, 1.33, z + .1)]
        for a, b in zip(P1, P1[1:]):
            m.beam(a, b, .03, cell=C['naranjaP'])
    chasis(m, L); m.done()


def pipa():
    m = M("SM_Remolque_Pipa"); L = 12.6; z = 1.12; cx = .9 - L / 2; R = 1.16
    n = 28; xs = [(-L / 2 + .02, .55), (-L / 2 + .12, .86), (-L / 2 + .4, 1), (L / 2 - .4, 1), (L / 2 - .12, .86), (L / 2 - .02, .55)]
    rg = [[m.bm.verts.new((cx + x, 1.08 * R * f * math.cos(a), z + 1.24 + .94 * R * f * math.sin(a))) for a in (2 * math.pi * i / n for i in range(n))] for x, f in xs]
    fs = [m.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for A, B in zip(rg, rg[1:]) for i in range(n)]
    m.tag(fs, "Paleta", C['acero'], True); m.tag([m.bm.faces.new(rg[0][::-1]), m.bm.faces.new(rg[-1])], "Paleta", C['acero'])
    P.bmesh.ops.recalc_face_normals(m.bm, faces=list(m.bm.faces))
    for k in range(6):
        x = -.5 - k * 2.05; a0 = None
        for i in range(n + 1):
            a = 2 * math.pi * i / n; p = (x, 1.09 * R * math.cos(a), z + 1.24 + .95 * R * math.sin(a))
            if a0:
                m.beam(a0, p, .05, cell=C['blanco'])
            a0 = p
    m.box((cx, 0, z + 2.36), (L - 2.4, .6, .05), cell=C['negro'])
    for x in (-2.4, -5.6, -8.8):
        m.cyl((x, 0, z + 2.46), .26, .16, cell=C['blanco'], seg=16)
    for s, f in ((-1, '-y'), (1, '+y')):
        m.box((-5.55, s * 1.27, z + 1.3), (4.0, .03, .72), cell=C['blanco']); m.sign("pipa", (-5.55, s * 1.29, z + 1.3), 3.7, .70, f)
        m.box((-5.4, s * 1.02, .80), (2.6, .34, .42), cell=C['acero'], bev=.04)
    for k in range(6):
        m.box((.86 - L, .62, z + .35 + k * .33), (.05, .42, .03), cell=C['acero'])
    m.sign("reflejante", (.86 - L - .1, 0, z + .1), 2.2, .10, '-x'); m.box((.86 - L - .04, 0, z + .1), (.09, 2.3, .16), cell=C['negro'])
    chasis(m, L); m.done()


# ================================================================ GASOLINERA
def gas():
    m = M("SM_Gas_Techo"); L, W, H = 17, 10, 5.0
    m.box((0, 0, H + .42), (L, W, .84), cell=C['blanco']); m.box((0, 0, H + .87), (L - .5, W - .5, .06), "Lamina")
    for s, f in ((-1, '-y'), (1, '+y')):
        m.box((0, s * (W / 2 + .03), H + .42), (L + .12, .06, .9), cell=C['azulOsc']); m.box((0, s * (W / 2 + .05), H + .03), (L + .16, .1, .12), cell=C['naranjaP'])
        m.sign("gas_fascia", (0, s * (W / 2 + .066), H + .46), 8.2, .80, f)
    for s in (-1, 1):
        m.box((s * (L / 2 + .03), 0, H + .42), (.06, W + .12, .9), cell=C['azulOsc']); m.box((s * (L / 2 + .05), 0, H + .03), (.1, W + .16, .12), cell=C['naranjaP'])
    for x in (-5, 5):
        for y in (-3, 3):
            m.box((x, y, H / 2), (.40, .40, H), cell=C['blanco'], bev=.03); m.box((x, y, .6), (.46, .46, 1.2), cell=C['azulOsc'], bev=.03)
    for x in (-6.8, -3.2, 0, 3.2, 6.8):
        for y in (-3.1, 0, 3.1):
            m.box((x, y, H - .02), (.9, .9, .06), cell=C['acero']); m.box((x, y, H - .055), (.8, .8, .02), "Luz_Fria"); m.sock[f"lampara_{x}_{y}"] = [x, y, H - .2]
    m.done()
    m = M("SM_Gas_Isla_Bomba")                                            # larga en Y, 6.6 m: dos bombas, coches a los lados (+-X)
    m.box((0, 0, .09), (1.2, 6.6, .18), "Concreto", bev=.05); m.box((0, 0, .05), (1.24, 6.64, .08), cell=C['amarilloP'], bev=.03)
    for y in (-1.45, 1.45):
        m.box((0, y, .98), (.56, 1.0, 1.6), cell=C['blanco'], bev=.05); m.box((0, y, .42), (.60, 1.04, .42), cell=C['azulOsc'], bev=.03); m.box((0, y, 1.98), (.62, 1.3, .36), cell=C['naranjaP'], bev=.05)
        for s, f in ((-1, '-x'), (1, '+x')):
            m.sign("bomba", (s * .285, y, 1.32), .56, .56, f)
            for k, c in ((-.40, 'verdeP'), (.40, 'rojoP')):
                m.box((s * .31, y + k, 1.05), (.10, .13, .30), cell=C['negro'], bev=.02); m.box((s * .37, y + k, 1.14), (.06, .06, .24), cell=C[c], rot=(0, s * 20, 0), bev=.01)
                q = [Vector((s * (.36 + .20 * math.sin(t * math.pi)), y + k * (1 + .28 * math.sin(t * math.pi)), 1.02 - .74 * math.sin(t * math.pi) + .78 * t)) for t in (i / 10 for i in range(11))]
                for a, b in zip(q, q[1:]):
                    m.beam(a, b, .018, cell=C['hule'], seg=6)
    for y in (-3.05, 3.05):
        for x in (-.38, .38):
            m.cyl((x, y, .62), .07, .95, cell=C['amarilloP'], seg=12); m.cyl((x, y, .8), .073, .14, cell=C['negro'], seg=12)
    m.cyl((0, 0, .52), .2, .68, cell=C['azulOsc'], seg=14); m.box((0, -.42, .62), (.3, .3, .5), cell=C['rojoP'], bev=.03); m.done()
    m = M("SM_Gas_Totem")
    m.box((0, 0, .15), (.9, 2.4, .3), "Concreto", bev=.04); m.box((0, 0, 3.5), (.36, 2.5, 6.6), cell=C['azulOsc'], bev=.05); m.box((0, 0, 6.86), (.42, 2.6, .2), cell=C['naranjaP'], bev=.04)
    for s, f in ((-1, '-x'), (1, '+x')):
        m.sign("gas_totem", (s * .185, 0, 4.7), 2.32, 4.08, f)
    m.done()
    m = M("SM_Gas_Tienda")                                                # 11 x 6 x 3.9, frente -Y con vidrio
    W, D, H = 11, 6, 3.5
    m.box((0, 0, .06), (W + 1.6, D + 1.6, .12), "Concreto"); m.box((0, D / 2 - .1, H / 2), (W, .2, H), "Concreto"); m.box((-W / 2 + .1, 0, H / 2), (.2, D, H), "Concreto"); m.box((W / 2 - .1, 0, H / 2), (.2, D, H), "Concreto")
    m.box((0, 0, H + .05), (W + .3, D + .3, .16), "Concreto"); m.box((0, -D / 2 - .02, H + .05), (W + .4, .34, .9), cell=C['blanco'], bev=.02); m.box((0, -D / 2 - .04, H - .42), (W + .44, .36, .1), cell=C['naranjaP'])
    m.sign("tienda", (-1.6, -D / 2 - .20, H + .06), 3.6, .80, '-y'); m.sign("banos", (4.2, -D / 2 - .20, H + .06), 1.7, .75, '-y')
    m.box((4.2, -D / 2 + .1, 1.5), (2.6, .2, 3.0), "Concreto")
    for x, c in ((3.65, 'azulOsc'), (4.75, 'azulOsc')):
        m.box((x, -D / 2 - .01, 1.1), (.85, .05, 2.1), cell=C[c]); m.cyl((x + .3, -D / 2 - .05, 1.1), .03, .05, cell=C['acero'], rot=(90, 0, 0), seg=8)
    m.box((-1.3, -D / 2 + .1, .32), (8.2, .2, .5), "Concreto")
    for i in range(7):
        m.box((-5.3 + i * 1.36, -D / 2 + .1, 1.8), (.07, .1, 2.6), cell=C['negro'])
    m.box((-1.3, -D / 2 + .1, 2.45), (8.2, .1, .06), cell=C['negro'])
    m.quad([(-5.3, -D / 2 + .1, .55), (2.86, -D / 2 + .1, .55), (2.86, -D / 2 + .1, 3.1), (-5.3, -D / 2 + .1, 3.1)], "Vidrio_Cabina")
    rng = random.Random(1); cs = ['rojo', 'amarillo', 'azul', 'verdeP', 'naranja', 'morado', 'crema', 'turq']
    for r_ in range(2):                                                   # anaqueles visibles desde afuera
        for lv in range(4):
            m.box((-1.4, -.9 + r_ * 1.9, .35 + lv * .42), (6.4, .5, .03), cell=C['acero'])
            for k in range(20):
                hh = rng.uniform(.18, .32); m.box((-4.45 + k * .32, -.98 + r_ * 1.9, .37 + lv * .42 + hh / 2), (.24, .3, hh), cell=C.get(rng.choice(cs), 22))
    for k in range(5):                                                    # refrigeradores del fondo
        m.box((-4.6 + k * 1.3, 2.55, 1.2), (1.2, .5, 2.2), cell=C['blanco']); m.box((-4.6 + k * 1.3, 2.285, 1.25), (1.05, .02, 1.9), "Luz_Fria")
    for x in (-3.6, -.6, 2.2):
        m.box((x, -.6, 3.38), (1.3, .3, .05), "Luz_Fria"); m.sock[f"luz_{x}"] = [x, -.6, 3.2]
    m.box((-6.0, -3.35, .95), (.8, .6, 1.7), cell=C['blanco'], bev=.03); m.sign("refrescos", (-6.0, -3.66, 1.2), .74, .48, '-y'); m.cyl((-4.2, 1.2, 4.35), .75, 1.4, cell=C['tinaco'] if 'tinaco' in C else 19, seg=18); m.box((3.6, 1.4, 3.95), (1.1, .9, .7), cell=C['crema'], bev=.03); m.done()
    m = M("SM_Gas_Aire_Agua")
    m.box((0, 0, .08), (.8, .6, .16), "Concreto", bev=.02); m.box((0, 0, .85), (.5, .36, 1.4), cell=C['azulOsc'], bev=.04); m.sign("aire", (0, -.19, 1.3), .46, .20, '-y'); m.cyl((0, -.2, .95), .1, .03, cell=C['blanco'], rot=(90, 0, 0), seg=16)
    for r in range(3):
        for i in range(16):
            a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; m.beam((.27 + r * .035, .19 * math.cos(a), .75 + .19 * math.sin(a)), (.27 + r * .035, .19 * math.cos(b), .75 + .19 * math.sin(b)), .014, cell=C['rojoP'], seg=5)
    m.done()


# ================================================================ LLANTERA
def tire(m, c, R=.33, w=.2, rot=(0, 0, 0), cell=None, seg=20):
    """Llanta suelta hueca (sin rin)."""
    E = P.Euler([rad(a) for a in rot]).to_matrix(); c = Vector(c); cell = C['hule'] if cell is None else cell
    pr = [(R * .60, -w * .36), (R * .72, -w * .5), (R * .93, -w * .46), (R, -w * .3), (R, w * .3), (R * .93, w * .46), (R * .72, w * .5), (R * .60, w * .36), (R * .64, 0)]
    vs = [[m.bm.verts.new(c + E @ Vector((r * math.cos(a), r * math.sin(a), z))) for r, z in pr] for a in (2 * math.pi * i / seg for i in range(seg))]; n = len(pr)
    m.tag([m.bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % n], vs[i][(j + 1) % n])) for i in range(seg) for j in range(n)], "Paleta", cell, True)


def llantera():
    m = M("SM_Llantera_Local"); W, D, H = 6.4, 4.6, 3.0; rng = random.Random(9)
    m.box((0, 0, .05), (W + .6, D + 1.4, .10), "Concreto"); m.box((0, D / 2 - .08, H / 2), (W, .16, H), "Concreto")
    for s in (-1, 1):
        m.box((s * (W / 2 - .08), 0, H / 2), (.16, D, H), "Concreto"); m.box((s * (W / 2 - .1), -D / 2 - 1.5, 1.4), (.1, .1, 2.8), "Madera")
    m.box((0, -.75, H + .18), (W + .5, D + 1.9, .05), "Lamina", rot=(4, 0, 0)); m.box((0, -D / 2 + .05, H - .1), (W, .12, .3), "Madera")
    m.box((0, -D / 2 - 1.72, 3.05), (6.3, .07, 1.05), "Madera"); m.sign("vulca", (0, -D / 2 - 1.76, 3.05), 6.1, 1.0, '-y')
    m.sign("talacha", (W / 2 - .085 + .09, -1.2, 1.7), 1.3, .65, '+x'); m.sign("talacha", (-W / 2 - .005, -1.2, 1.7), 1.3, .65, '-x')
    m.box((-1.7, 1.75, .85), (2.6, .65, .08), "Madera"); [m.box((x, y, .42), (.09, .09, .84), "Madera") for x in (-2.9, -.5) for y in (1.5, 2.0)]
    m.box((-2.3, 1.75, 1.03), (.5, .3, .26), cell=C['rojoP'], bev=.02); m.cyl((-1.4, 1.7, .97), .08, .16, cell=C['acero'], seg=10); m.box((-1.0, 1.7, .93), (.22, .16, .06), cell=C['negro'])
    m.box((-1.7, 2.17, 1.85), (2.4, .03, .9), cell=C['maderaP'])
    for k in range(9):
        m.box((-2.75 + k * .26, 2.14, 1.85 + rng.uniform(-.1, .1)), (.05, .03, rng.uniform(.25, .55)), cell=C[rng.choice(('acero', 'negro', 'rojoP'))])
    for lv in range(2):                                                   # rack con llantas
        m.box((1.5, 1.8, .55 + lv * .95), (2.8, .5, .05), cell=C['acero'])
        for k in range(9):
            tire(m, (.32 + k * .29, 1.8, .92 + lv * .95), .33, .2, (0, 90, 0), seg=14)
    for x, y in ((-1.6, -.6), (1.6, -.6), (0, -3.3)):
        m.beam((x, y, 2.62), (x, y, 3.05), .008, cell=C['negro']); m.sph((x, y, 2.58), .055, "Luz_Calida"); m.sock[f"foco_{x}"] = [x, y, 2.5]
    m.done()
    for nm, cell in (("SM_Llanta", None), ("SM_Llanta_Blanca", C['blanco'])):
        m = M(nm); tire(m, (0, 0, .1), .33, .2, cell=cell); m.done()
    m = M("SM_Llantas_Pila"); rng = random.Random(3)
    for x, y, n in ((0, 0, 6), (.72, .1, 4), (.3, .66, 5), (-.62, .5, 3)):
        for k in range(n):
            tire(m, (x + rng.uniform(-.04, .04), y + rng.uniform(-.04, .04), .1 + k * .2), .33, .2, seg=16)
    tire(m, (-.75, -.25, .32), .33, .2, (0, 72, 20), seg=16); m.done()
    m = M("SM_Llantas_Torre_Letrero")                                     # torre pintada + letrero hacia -X y +X
    for k in range(9):
        tire(m, (0, 0, .13 + k * .25), .48, .26, cell=C[('blanco', 'rojoP', 'amarilloP')[k % 3]], seg=18)
    m.beam((0, 0, 2.2), (0, 0, 3.5), .05, cell=C['acero'], seg=8); m.box((0, 0, 3.0), (.06, 2.6, .68), cell=C['negro'])
    for s, f in ((-1, '-x'), (1, '+x')):
        m.sign("llantera", (s * .034, 0, 3.0), 2.56, .64, f)
    m.done()
    m = M("SM_Compresor"); m.cyl((0, 0, .55), .28, 1.3, cell=C['rojoP'], rot=(0, 90, 0), seg=20); m.box((-.2, 0, .98), (.42, .32, .32), cell=C['negro'], bev=.04); m.cyl((.3, 0, 1.0), .14, .34, cell=C['acero'], rot=(0, 90, 0), seg=14); m.cyl((-.2, -.24, 1.0), .2, .05, cell=C['acero'], rot=(90, 0, 0), seg=16)
    for x in (-.45, .45):
        wheel(m, x, .24, .14, .06); wheel(m, x, -.24, .14, .06); m.box((x, 0, .24), (.06, .4, .1), cell=C['negro'])
    m.done()
    m = M("SM_Gato_Patin"); m.box((0, 0, .12), (.65, .24, .1), cell=C['rojoP'], bev=.02); m.cyl((.2, 0, .24), .07, .16, cell=C['acero'], seg=12); m.beam((-.3, 0, .16), (-1.05, 0, .85), .018, cell=C['negro'], seg=6)
    for x in (-.26, .26):
        for y in (-.13, .13):
            m.cyl((x, y, .05), .05, .04, cell=C['negro'], rot=(90, 0, 0), seg=10)
    m.done()
    m = M("SM_Tina_Agua_Llantas"); m.cyl((0, 0, .22), .50, .44, cell=C['acero'], r2=.56, seg=22); m.cyl((0, 0, .425), .52, .035, "Vidrio", seg=22); tire(m, (.1, 0, .47), .33, .2, (0, 62, 0), seg=16); m.done()


# ================================================================ TOPES
def topes():
    def perfil(nm, L, prof, key):
        m = M(nm); i = m.mi("M_MA_Rotulo_Paradero"); R = P.UVR[key]; n = max(1, round(L / 5)); s = [0]
        for a, b in zip(prof, prof[1:]):
            s.append(s[-1] + math.dist(a, b))
        for k in range(n):                                                # largo en Y (cruza una carretera que va en X)
            y0, y1 = -L / 2 + k * L / n, -L / 2 + (k + 1) * L / n
            for j in range(len(prof) - 1):
                (x0, z0), (x1, z1) = prof[j], prof[j + 1]
                f = m.bm.faces.new([m.bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0))]); f.material_index = i; f.smooth = True
                for l, (u, v) in zip(f.loops, ((0, s[j]), (0, s[j + 1]), (1, s[j + 1]), (1, s[j]))):
                    l[m.uv].uv = (R['u0'] + (R['u1'] - R['u0']) * u, R['v0'] + (R['v1'] - R['v0']) * v / s[-1])
        for y in (-L / 2, L / 2):
            f = m.bm.faces.new([m.bm.verts.new((x, y, z)) for x, z in (prof if y < 0 else prof[::-1])]); m.tag([f], "Concreto")
        P.bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts, dist=.0005); m.done()
    perfil("SM_Tope_Pintado_5m", 5.0, [(-.6 + 1.2 * i / 10, .12 * math.sin(math.pi * i / 10)) for i in range(11)], "tope_pintura")
    m = M("SM_Paso_Peatonal_Elevado_5m")                                  # rampas + meseta con cebra; largo en Y
    pts = [(-2.6, 0), (-1.6, .12), (1.6, .12), (2.6, 0)]
    for (x0, z0), (x1, z1), mt in ((pts[0], pts[1], 0), (pts[1], pts[2], 1), (pts[2], pts[3], 0)):
        m.quad([(x0, -2.5, z0), (x1, -2.5, z1), (x1, 2.5, z1), (x0, 2.5, z0)], "Concreto")
    for y in (-2, -1, 0, 1, 2):
        m.box((0, y, .122), (3.0, .5, .008), cell=C['blanco'])
        for s in (-1, 1):
            m.quad([(s * 2.45, y - .25, .024), (s * 1.75, y, .108), (s * 2.45, y + .25, .024)][::s], cell=C['amarilloP'], mat="Paleta")
    for y in (-2.5, 2.5):
        m.quad([(x, y, z) for x, z in pts][::(1 if y < 0 else -1)], "Concreto")
    m.done()
    for nm, k in (("SM_Senal_Tope", "tope_txt"), ("SM_Senal_Tope_100m", "tope_100")):
        m = M(nm); m.beam((0, 0, 0), (0, 0, 2.95), .03, cell=C['acero'], seg=8); q = .43                         # rombo girado, mira a -X
        R = P.UVR["rombo_tope"]; f = m.bm.faces.new([m.bm.verts.new((-.04, *p)) for p in ((0, 2.5 - 1.414 * q), (-1.414 * q, 2.5), (0, 2.5 + 1.414 * q), (1.414 * q, 2.5))]); f.material_index = m.mi("M_MA_Rotulo_Paradero")
        for l, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[m.uv].uv = (R['u0'] + (R['u1'] - R['u0']) * a, R['v0'] + (R['v1'] - R['v0']) * b)
        f.normal_update()
        if f.normal.x > 0:
            f.normal_flip()
        m.box((-.02, 0, 2.5), (.012, .86, .86), cell=C['acero'], rot=(45, 0, 0)); m.box((-.02, 0, 1.66), (.012, .76, .38), cell=C['acero']); m.sign(k, (-.04, 0, 1.66), .74, .36, '-x'); m.done()


if __name__ == "__main__":
    C.update(tinaco=19, turq=22); P.INFO.clear()
    for f in (tracto, caja_seca, plataforma, pipa, gas, llantera, topes):
        f()
    json.dump(P.INFO, open(f"{AR[0]}/_medidas_lote06.json", "w"), indent=1); print("PIEZAS LISTAS", len(P.INFO))

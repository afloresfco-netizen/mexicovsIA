"""Trailer con acabado realista (Claude B1, PC-2): tractocamion + 3 remolques.
blender -b --python trailer.py -- <mallas> <texturas> <PC2/heroe_caseta/scripts>
Reutiliza la geometria de piezas_lote06.py y le cambia llantas, cantos, materiales y polvo."""
import sys, os, math, json
AR = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piezas_lote06 as L
import piezas_caseta as P
from piezas_caseta import C, rad
from mathutils import Vector

# celda de paleta -> ranura propia (para que cada material brille como lo que es)
RANURA = {C['acero']: "Aluminio", C['hule']: "Hule", C['negro']: "Plastico_Negro", C['blanco']: "Pintura_Blanca",
          C['crema']: "Pintura_Blanca", C['rojoP']: "Pintura_Roja", C['barro']: "Ladrillo"}


def tag(s, faces, mat, cell=0, smooth=False, tile=1.0):
    if mat == "Paleta" and cell in RANURA:
        mat = RANURA[cell]; tile = 1.0
    P.M.tag(s, faces, mat, cell, smooth, tile)


def box(s, c, size, mat="Paleta", cell=0, rot=(0, 0, 0), bev=0):
    if s.name == "SM_Tractocamion" and tuple(size) == (1.75, .50, .62):
        return set()                                                    # salpicaderas de caja: las sustituye trompa()
    if mat == "Luz_Faro":                                               # faro: carcasa cromada, dos lentes redondos y aro
        x, y, z = c
        P.M.box(s, (x - .02, y, z), (.12, .42, .27), "Aluminio", 0, (0, 0, 0), .035)
        for dy in (-.10, .10):
            P.M.cyl(s, (x + .05, y + dy, z), .092, .03, "Aluminio", 0, (0, 90, 0), 20)
            P.M.cyl(s, (x + .062, y + dy, z), .072, .03, "Luz_Faro", 0, (0, 90, 0), 20)
        return set()
    if not bev and min(size) > .03:                                     # sin cantos a filo
        bev = min(.012, min(size) * .25)
    return P.M.box(s, c, size, mat, cell, rot, bev)


def torno(m, c, lado, perfil, mat, seg, smooth=True):
    """Revoluciona perfil [(radio, profundidad)] alrededor del eje Y; profundidad + = hacia afuera."""
    c = Vector(c)
    vs = [[m.bm.verts.new(c + Vector((r * math.cos(a), lado * d, r * math.sin(a)))) for r, d in perfil]
          for a in (2 * math.pi * i / seg for i in range(seg))]
    n = len(perfil); fs = []
    for i in range(seg):
        for j in range(n - 1):
            q = (vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][j + 1], vs[i][j + 1])
            fs.append(m.bm.faces.new(q if lado > 0 else q[::-1]))
    P.bmesh.ops.recalc_face_normals(m.bm, faces=fs)
    m.tag(fs, mat, 0, smooth)


def wheel(m, x, y, r, w=.2):
    """Llanta con surcos y costado abombado + rin de disco con birlos."""
    s = 1 if y > 0 else -1; h = w / 2; exterior = abs(y) > .9
    pr = [(r * .60, -h * .80), (r * .70, -h * .98), (r * .84, -h * 1.04), (r * .93, -h * .98), (r * .975, -h * .86), (r, -h * .72)]
    for k in (-.42, -.14, .14, .42):                                    # surcos del piso
        pr += [(r, h * (k - .07)), (r - .016, h * (k - .04)), (r - .016, h * (k + .04)), (r, h * (k + .07))]
    pr += [(r, h * .72), (r * .975, h * .86), (r * .93, h * .98), (r * .84, h * 1.04), (r * .70, h * .98), (r * .60, h * .80)]
    seg = 40 if exterior else 24
    torno(m, (x, y, r), s, pr, "Hule", seg)
    if not exterior:
        torno(m, (x, y, r), s, [(r * .60, h * .80), (r * .58, h * .5), (0.02, h * .5)], "Plastico_Negro", 16, False); return
    for d in (r * .87, r * .76):                                        # aros en relieve del costado
        torno(m, (x, y, r), s, [(d - .012, h * 1.02), (d, h * 1.09), (d + .012, h * 1.02)], "Hule", seg)
    torno(m, (x, y, r), s, [(r * .60, h * .80), (r * .625, h * .92), (r * .59, h * .96), (r * .555, h * .80), (r * .53, h * .30),
                            (r * .46, h * .22), (r * .33, h * .62), (r * .22, h * .66), (r * .20, h * 1.02), (r * .15, h * 1.14), (0.012, h * 1.16)], "Aluminio", 32)
    for k in range(8):                                                  # ventanas del rin
        a = k * math.pi / 4 + .39
        m.cyl((x + math.cos(a) * r * .41, y + s * h * .40, r + math.sin(a) * r * .41), r * .065, .012, cell=C['negro'], rot=(90, 0, 0), seg=10)
    for k in range(10):                                                 # birlos
        a = k * math.pi / 5
        m.cyl((x + math.cos(a) * r * .27, y + s * h * .72, r + math.sin(a) * r * .27), r * .032, .05, cell=C['acero'], rot=(90, 0, 0), seg=6)


def trompa(m, wheels, r):
    """Sustituye el corte booleano (borraba la trompa entera): cofre intacto + salpicaderas en arco."""
    P.bmesh.ops.recalc_face_normals(m.bm, faces=list(m.bm.faces))
    for x, y, z in wheels:
        s = 1 if y > 0 else -1
        sec = [(math.sin(rad(a)), math.cos(rad(a))) for a in range(-84, 85, 12)]
        anillo = lambda rr, yy: [m.bm.verts.new((x + rr * sx, s * yy, z + rr * cz)) for sx, cz in sec]
        perfil = [anillo(.585, .76), anillo(.66, .76), anillo(.70, .90), anillo(.69, 1.18), anillo(.63, 1.24), anillo(.585, 1.21)]
        fs = []
        for A, B in zip(perfil, perfil[1:] + perfil[:1]):
            fs += [m.bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])) for i in range(len(sec) - 1)]
        fs += [m.bm.faces.new([p[0] for p in perfil]), m.bm.faces.new([p[-1] for p in perfil][::-1])]
        P.bmesh.ops.recalc_face_normals(m.bm, faces=fs)
        m.tag(fs, "Pintura", 0, True)


class M(L.M):
    tag = tag
    box = box

    def sign(s, key, c, w, h, face, rep=1):
        P.M.sign(s, key, c, w, h, face)
        k, n = s.mi("M_MA_Rotulo"), s.mi("M_MA_Rotulo_Paradero")        # por material, no por indice de cara
        for f in s.bm.faces:
            if f.material_index == k:
                f.material_index = n

    def done(s, mods=None):
        lay = s.bm.loops.layers.color.new("Suciedad")                   # polvo: mas abajo y detras de las ruedas
        for f in s.bm.faces:
            for l in f.loops:
                z = l.vert.co.z; k = max(0., min(1., (1.9 - z) / 1.7)); k = .08 + .92 * k * k
                l[lay] = (k, k, k, 1)
        super().done(mods)


L.M = M
L.wheel = wheel
L.arches = trompa
C.update(tinaco=19, turq=22); P.INFO.clear()
for f in (L.tracto, L.caja_seca, L.plataforma, L.pipa):
    f()
json.dump(P.INFO, open(f"{AR[0]}/_medidas_trailer.json", "w"), indent=1); print("TRAILER LISTO", len(P.INFO))

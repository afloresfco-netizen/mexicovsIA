"""Gasolinera, llantera y topes con acabado realista (Claude B1, PC-2).
blender -b --python paradero.py -- <mallas> <texturas> <PC2/heroe_caseta/scripts>"""
import sys, os, math, json
AR = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piezas_lote06 as L
import piezas_caseta as P
from piezas_caseta import C, rad
from mathutils import Vector

C.update(tinaco=19, turq=22)
RANURA = {C['acero']: "Aluminio", C['hule']: "Hule", C['negro']: "Plastico_Negro", C['blanco']: "Pintura_Blanca", C['rojoP']: "Pintura_Roja",
          C['azulOsc']: "Pintura_Azul", C['naranjaP']: "Pintura_Naranja", C['amarilloP']: "Pintura_Amarilla"}
MUROS = ("SM_Llantera_Local", "SM_Gas_Tienda")


def tag(s, faces, mat, cell=0, smooth=False, tile=1.0):
    if mat == "Paleta" and cell in RANURA:
        mat = RANURA[cell]
    P.M.tag(s, faces, mat, cell, smooth, tile)


def box(s, c, size, mat="Paleta", cell=0, rot=(0, 0, 0), bev=0):
    if mat == "Concreto" and s.name in MUROS and size[2] > .45:         # muros aplanados, no concreto liso
        mat = "Muro_Aplanado"
    if not bev and min(size) > .03:
        bev = min(.012, min(size) * .25)
    return P.M.box(s, c, size, mat, cell, rot, bev)


def tire(m, c, R=.33, w=.2, rot=(0, 0, 0), cell=None, seg=20):
    """Llanta suelta hueca con surcos y costado abombado; cell = llanta pintada."""
    E = P.Euler([rad(a) for a in rot]).to_matrix(); c = Vector(c); cell = C['hule'] if cell is None else cell; h = w / 2; seg = max(seg, 28)
    pr = [(R * .60, -h * .72), (R * .70, -h * .98), (R * .84, -h * 1.04), (R * .93, -h * .98), (R * .975, -h * .86), (R, -h * .72)]
    for k in (-.42, -.14, .14, .42):
        pr += [(R, w * (k - .035)), (R - .015, w * (k - .02)), (R - .015, w * (k + .02)), (R, w * (k + .035))]
    pr += [(R, h * .72), (R * .975, h * .86), (R * .93, h * .98), (R * .84, h * 1.04), (R * .70, h * .98), (R * .60, h * .72), (R * .64, 0)]
    vs = [[m.bm.verts.new(c + E @ Vector((r * math.cos(a), r * math.sin(a), z))) for r, z in pr] for a in (2 * math.pi * i / seg for i in range(seg))]; n = len(pr)
    fs = [m.bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % n], vs[i][(j + 1) % n])) for i in range(seg) for j in range(n)]
    P.bmesh.ops.recalc_face_normals(m.bm, faces=fs)
    pintada = {C['blanco']: "Hule_Blanco", C['rojoP']: "Hule_Rojo", C['amarilloP']: "Hule_Amarillo"}
    m.tag(fs, pintada.get(cell, "Hule"), 0, True)


class M(L.M):
    tag = tag
    box = box

    def sign(s, key, c, w, h, face, rep=1):
        P.M.sign(s, key, c, w, h, face)
        k = s.mi("M_MA_Rotulo"); n = s.mi("M_MA_Rotulo_Luminoso" if key in ("gas_totem", "gas_fascia", "tienda", "refrescos") else "M_MA_Rotulo_Paradero")
        for f in s.bm.faces:
            if f.material_index == k:
                f.material_index = n

    def done(s, mods=None):
        lay = s.bm.loops.layers.color.new("Suciedad")
        for f in s.bm.faces:
            for l in f.loops:
                z = l.vert.co.z; k = max(0., min(1., (1.6 - z) / 1.5)); k = .1 + .8 * k * k
                l[lay] = (k, k, k, 1)
        super().done(mods)


L.M = M
L.tire = tire
P.INFO.clear()
for f in (L.gas, L.llantera, L.topes):
    f()
json.dump(P.INFO, open(f"{AR[0]}/_medidas_paradero.json", "w"), indent=1); print("PARADERO LISTO", len(P.INFO))

"""Compresor, gato de patin y banco de herramientas detallados (Claude B1, PC-2).
Modelados a mano en Blender; referencia visual: imagen generada en Gemini (no se usa como textura).
blender -b --python props_taller.py -- <mallas> <texturas> <PC2/heroe_caseta/scripts>"""
import sys, math, json, random
AR = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, AR[2])
import piezas_caseta as P
from piezas_caseta import rad
from mathutils import Vector

ROJO, OXI, ALU, HULE, NEG, MAD, LATON, BLA = "Pintura_Roja_Vieja", "Acero_Oxidado", "Aluminio", "Hule", "Plastico_Negro", "Madera_Vieja", "Laton", "Pintura_Blanca"
P.INFO.clear()


class M(P.M):
    def done(s, mods=None):
        lay = s.bm.loops.layers.color.new("Suciedad")
        for f in s.bm.faces:
            for l in f.loops:
                k = max(0., min(1., (.9 - l.vert.co.z) / .9)); k = .15 + .7 * k * k
                l[lay] = (k, k, k, 1)
        super().done()


def caja(m, c, size, mat, rot=(0, 0, 0), bev=None):
    m.box(c, size, mat, 0, rot, min(.008, min(size) * .22) if bev is None else bev)


def cil(m, c, r, h, mat, eje='z', seg=20, r2=None):
    rot = dict(x=(0, 90, 0), y=(90, 0, 0), z=(0, 0, 0))[eje]
    m.cyl(c, r, h, mat, 0, rot, seg, r2)


def barra(m, a, b, r, mat, seg=10):
    m.beam(a, b, r, mat, 0, seg)


def torno(m, c, eje, perfil, mat, seg=28):
    """perfil [(radio, posicion sobre el eje)] revolucionado sobre 'x' o 'y'."""
    c = Vector(c)
    def pt(r, d, a):
        u, v = r * math.cos(a), r * math.sin(a)
        return c + (Vector((d, u, v)) if eje == 'x' else Vector((u, d, v)))
    vs = [[m.bm.verts.new(pt(r, d, 2 * math.pi * i / seg)) for r, d in perfil] for i in range(seg)]
    fs = [m.bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][j + 1], vs[i][j + 1])) for i in range(seg) for j in range(len(perfil) - 1)]
    P.bmesh.ops.recalc_face_normals(m.bm, faces=fs); m.tag(fs, mat, 0, True)


def tubo(m, pts, r, mat, seg=8):
    """Manguera / tubo doblado que pasa por los puntos (Catmull-Rom)."""
    p = [Vector(q) for q in pts]; p = [p[0]] + p + [p[-1]]; linea = []
    for i in range(1, len(p) - 2):
        for k in range(8):
            t = k / 8; a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            linea.append(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t))
    linea.append(p[-2]); ref = Vector((0, 0, 1)); anillos = []
    for i, q in enumerate(linea):
        tg = (linea[min(i + 1, len(linea) - 1)] - linea[max(i - 1, 0)]).normalized()
        u = tg.cross(ref if abs(tg.dot(ref)) < .95 else Vector((1, 0, 0))).normalized(); v = tg.cross(u)
        anillos.append([m.bm.verts.new(q + (u * math.cos(a) + v * math.sin(a)) * r) for a in (2 * math.pi * j / seg for j in range(seg))])
    fs = [m.bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j])) for A, B in zip(anillos, anillos[1:]) for j in range(seg)]
    P.bmesh.ops.recalc_face_normals(m.bm, faces=fs); m.tag(fs, mat, 0, True)


def prisma(m, pts_xz, y0, y1, mat):
    a = [m.bm.verts.new((x, y0, z)) for x, z in pts_xz]; b = [m.bm.verts.new((x, y1, z)) for x, z in pts_xz]; n = len(a)
    fs = [m.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)] + [m.bm.faces.new(a[::-1]), m.bm.faces.new(b)]
    P.bmesh.ops.recalc_face_normals(m.bm, faces=fs); m.tag(fs, mat, 0)


def rueda(m, c, r, w, rin=True):
    torno(m, c, 'y', [(r * .55, -w / 2), (r * .86, -w / 2), (r, -w * .28), (r, w * .28), (r * .86, w / 2), (r * .55, w / 2)], HULE, 24)
    torno(m, c, 'y', [(.002, -w * .62), (r * .2, -w * .6), (r * .28, -w * .2), (r * .52, -w * .46), (r * .58, -w * .46), (r * .58, w * .46), (r * .52, w * .46), (r * .28, w * .2), (r * .2, w * .6), (.002, w * .62)], ALU, 20)


def manometro(m, x, y, z):
    cil(m, (x, y, z), .045, .035, OXI, 'y'); cil(m, (x, y - .019, z), .037, .004, BLA, 'y'); barra(m, (x, y - .023, z), (x + .02, y - .023, z + .02), .0022, NEG, 5)
    barra(m, (x, y, z - .08), (x, y, z - .03), .008, LATON)


def compresor():
    m = M("SM_Compresor"); R = .23; zc = .40
    torno(m, (0, 0, zc), 'x', [(.002, -.66), (R * .55, -.645), (R * .85, -.61), (R, -.54), (R, -.50), (R * 1.015, -.495), (R, -.49), (R, .49), (R * 1.015, .495), (R, .50), (R, .54), (R * .85, .61), (R * .55, .645), (.002, .66)], ROJO, 40)
    cil(m, (-.665, 0, zc), .025, .03, OXI, 'x')
    for y in (-.2, .2):                                                   # patas de un lado, ruedas del otro
        prisma(m, [(.36, .22), (.50, .22), (.47, .03), (.55, .03), (.55, .0), (.39, .0)], y - .022, y + .022, ROJO)
        caja(m, (-.42, y * .9, .2), (.07, .03, .16), ROJO); rueda(m, (-.42, y * 1.3, .11), .11, .065)
    barra(m, (-.42, -.27, .11), (-.42, .27, .11), .012, OXI)
    caja(m, (-.02, 0, zc + R + .025), (.86, .26, .025), ROJO)
    for x in (-.36, .32):
        caja(m, (x, 0, zc + R), (.05, .24, .07), ROJO)
    z0 = zc + R + .04
    caja(m, (-.2, 0, z0 + .075), (.2, .17, .15), OXI, bev=.025); cil(m, (-.2, -.09, z0 + .075), .055, .02, ALU, 'y')   # carter y cilindro con aletas
    cil(m, (-.2, 0, z0 + .21), .05, .13, OXI)
    for k in range(7):
        caja(m, (-.2, 0, z0 + .162 + k * .019), (.17, .15, .006), OXI)
    caja(m, (-.2, 0, z0 + .31), (.19, .16, .045), OXI, bev=.012); cil(m, (-.27, 0, z0 + .35), .025, .06, ALU); cil(m, (-.13, 0, z0 + .345), .018, .05, NEG)
    cil(m, (.18, 0, z0 + .11), .1, .2, OXI, 'x', 24)                      # motor electrico
    for k in range(11):
        cil(m, (.1 + k * .016, 0, z0 + .11), .112, .005, OXI, 'x', 24)
    cil(m, (.30, 0, z0 + .11), .105, .05, NEG, 'x', 24); cil(m, (.327, 0, z0 + .11), .06, .006, ALU, 'x', 20)
    for k in range(5):
        caja(m, (.331, 0, z0 + .06 + k * .025), (.004, .11, .006), NEG)
    caja(m, (.18, -.02, z0 + .245), (.1, .09, .06), NEG); caja(m, (.18, 0, z0 + .02), (.18, .16, .04), OXI)
    for (cx, rr) in ((-.2, .15), (.18, .05)):                             # volante y polea
        cz = z0 + (.11 if rr > .1 else .11)
        torno(m, (cx, .13, cz), 'y', [(rr * .84, -.018), (rr, -.018), (rr, .018), (rr * .84, .018), (rr * .84, -.018)], OXI, 32)
        for k in range(5):
            a = k * 2 * math.pi / 5; barra(m, (cx, .13, cz), (cx + math.cos(a) * rr * .88, .13, cz + math.sin(a) * rr * .88), rr * .07, OXI, 8)
        cil(m, (cx, .13, cz), rr * .18, .06, ALU, 'y')
    cz = z0 + .11
    for s in (-1, 1):                                                     # banda
        tubo(m, [(-.2, .13, cz + s * .153), (-.01, .13, cz + s * .102), (.18, .13, cz + s * .052)], .008, HULE, 6)
    x0, x1, za, zb, yg = -.40, .27, z0, z0 + .36, .19                     # guarda de malla
    for a, b in (((x0, za), (x1, za)), ((x1, za), (x1, zb)), ((x1, zb), (x0, zb)), ((x0, zb), (x0, za))):
        barra(m, (a[0], yg, a[1]), (b[0], yg, b[1]), .009, OXI, 8)
    for k in range(1, 26):
        x = x0 + (x1 - x0) * k / 26; barra(m, (x, yg, za), (x, yg, zb), .0022, OXI, 4)
    for k in range(1, 13):
        z = za + (zb - za) * k / 13; barra(m, (x0, yg, z), (x1, yg, z), .0022, OXI, 4)
    tubo(m, [(-.27, -.04, z0 + .32), (-.36, -.09, z0 + .2), (-.40, -.11, zc + .2), (-.30, -.19, zc + .13)], .012, LATON)
    manometro(m, -.42, -.15, z0 + .09); cil(m, (-.45, -.13, z0 + .005), .022, .09, LATON, 'x'); barra(m, (-.5, -.13, z0 + .005), (-.5, -.19, z0 + .02), .007, ROJO)
    caja(m, (.40, -.04, z0 + .07), (.085, .085, .1), NEG, bev=.015); cil(m, (.40, -.04, z0 + .135), .018, .03, ROJO); manometro(m, .42, -.1, z0 + .03)
    for k in range(3):                                                    # manguera enrollada en el asa
        d = k * .018
        tubo(m, [(.50 + d, -.13, z0 + .14), (.57 + d, -.2 - d, zc + .2), (.56 + d, -.24 - d, zc - .02), (.47 + d, -.25, zc + .02), (.44 + d, -.2, zc + .24), (.50 + d, -.13, z0 + .14)], .011, HULE)
    tubo(m, [(.47, -.25, zc + .02), (.36, -.28, zc - .1), (.37, -.28, zc - .2)], .011, HULE); cil(m, (.37, -.28, zc - .24), .015, .08, LATON)
    for y in (-.1, .1):                                                   # asa
        tubo(m, [(.42, y, z0 - .03), (.52, y, z0 + .06), (.55, y, z0 + .17), (.62, y * .6, z0 + .19)], .017, ROJO)
    tubo(m, [(.62, -.06, z0 + .19), (.63, 0, z0 + .192), (.62, .06, z0 + .19)], .017, ROJO)
    m.done()


def gato():
    m = M("SM_Gato_Patin")                                                # plato hacia +X, maneral hacia -X
    lado = [(-.40, .07), (-.40, .19), (-.33, .23), (-.17, .23), (-.08, .17), (.20, .13), (.40, .09), (.42, .045), (.34, .03), (.20, .065), (-.14, .06), (-.3, .04)]
    for y in (-.13, .13):
        prisma(m, lado, y - .011, y + .011, ROJO)
        rueda(m, (.37, y * 1.32, .06), .06, .045); caja(m, (-.35, y * 1.05, .075), (.05, .05, .03), OXI); rueda(m, (-.36, y * 1.18, .036), .036, .034)
        for x, z in ((-.31, .16), (-.2, .11), (-.05, .12), (.18, .1), (.37, .06)):
            cil(m, (x, y + math.copysign(.015, y), z), .017, .012, OXI, 'y', 12)
        barra(m, (-.14, y * .72, .17), (.19, y * .72, .235), .017, ROJO, 8); barra(m, (-.14, y * .55, .1), (.12, y * .55, .19), .011, OXI)
    for x, z, r in ((-.33, .16, .016), (-.14, .17, .022), (.19, .235, .02), (.37, .06, .012)):
        barra(m, (x, -.17, z), (x, .17, z), r, OXI)
    cil(m, (-.22, 0, .12), .048, .2, ROJO, 'x'); cil(m, (-.08, 0, .12), .025, .12, ALU, 'x'); caja(m, (-.32, 0, .13), (.09, .11, .1), ROJO, bev=.02)
    caja(m, (.19, 0, .25), (.09, .17, .045), ROJO); cil(m, (.2, 0, .29), .02, .05, OXI)
    cil(m, (.2, 0, .325), .075, .028, OXI, 'z', 28); cil(m, (.2, 0, .342), .068, .012, HULE, 'z', 28)
    for a in range(8):
        caja(m, (.2 + math.cos(a * math.pi / 4) * .05, math.sin(a * math.pi / 4) * .05, .352), (.024, .012, .012), HULE, rot=(0, 0, a * 45))
    A, B = Vector((-.34, 0, .18)), Vector((-.66, 0, .98)); d = (B - A).normalized()
    barra(m, A - d * .03, A + d * .16, .031, ROJO, 14); barra(m, A + d * .1, B, .017, OXI, 12); barra(m, B - d * .18, B + d * .015, .024, NEG, 14)
    m.done()


def banco():
    m = M("SM_Banco_Herramientas"); rng = random.Random(5); L, F, H = 1.5, .72, .86
    for i in range(5):
        caja(m, (rng.uniform(-.006, .006), -F / 2 + .072 + i * .144, H - .03 + rng.uniform(-.003, .003)), (L, .139, .06), MAD)
    for x in (-L / 2 + .1, L / 2 - .1):
        for y in (-F / 2 + .08, F / 2 - .08):
            caja(m, (x, y, (H - .06) / 2), (.09, .09, H - .06), MAD)
        caja(m, (x, 0, H - .11), (.045, F - .2, .1), MAD); caja(m, (x, 0, .24), (.045, F - .2, .07), MAD)
    for y in (-F / 2 + .08, F / 2 - .08):
        caja(m, (0, y, H - .11), (L - .2, .045, .1), MAD)
    for i in range(4):
        caja(m, (0, -F / 2 + .14 + i * .148, .29), (L - .16, .14, .028), MAD)
    vx, vy = -L / 2 + .14, -F / 2 + .1                                    # tornillo de banco
    cil(m, (vx, vy + .05, H + .018), .085, .036, OXI); caja(m, (vx, vy + .06, H + .085), (.11, .15, .09), OXI, bev=.025)
    for y in (vy - .02, vy - .1):
        caja(m, (vx, y, H + .15), (.14, .045, .075), OXI, bev=.012); caja(m, (vx, y + (-.024 if y > vy - .05 else .024), H + .182), (.14, .006, .02), ALU)
    cil(m, (vx, vy - .09, H + .085), .032, .1, OXI, 'y'); cil(m, (vx, vy - .18, H + .085), .017, .1, ALU, 'y'); cil(m, (vx, vy - .232, H + .085), .028, .025, OXI, 'y')
    barra(m, (vx - .05, vy - .232, H + .02), (vx + .03, vy - .232, H + .16), .009, ALU); [m.sph((vx + dx, vy - .232, H + .085 + dz), .015, ALU) for dx, dz in ((-.05, -.065), (.03, .075))]
    z = H + .022
    for ang, x, y in ((20, -.27, .08), (110, -.27, .08)):                  # llave de cruz
        a = rad(ang); u = Vector((math.cos(a), math.sin(a), 0)); c = Vector((x, y, z))
        barra(m, c - u * .2, c + u * .2, .012, OXI); [barra(m, c + u * s * .17, c + u * s * .23, .021, OXI) for s in (-1, 1)]
    for k, (x, y, g) in enumerate(((-.06, -.14, 70), (.03, -.13, 82), (.11, -.15, 96))):      # llaves espanolas
        a = rad(g); u = Vector((math.cos(a), math.sin(a), 0)); c = Vector((x, y, H + .008)); lg = .09 + k * .015
        barra(m, c - u * lg, c + u * lg, .008, ALU, 8)
        for s in (-1, 1):
            torno_c = c + u * s * (lg + .018); cil(m, torno_c, .024, .012, ALU, 'z', 12); cil(m, torno_c + Vector((0, 0, .007)), .011, .002, NEG, 'z', 6)
    barra(m, (.08, .12, z + .008), (.36, .04, z + .008), .016, MAD); cil(m, (.375, .036, H + .042), .042, .12, HULE, 'y')   # mazo
    for x, y, c in ((.22, -.13, ROJO), (.3, -.11, NEG), (.19, .2, LATON)):   # desarmadores
        barra(m, (x, y, H + .016), (x + .1, y + .025, H + .016), .016, c, 10); barra(m, (x + .1, y + .025, H + .016), (x + .24, y + .06, H + .016), .0055, ALU, 8)
    tubo(m, [(.42, -.2, H + .012), (.54, -.14, H + .012), (.66, -.13, H + .012), (.70, -.09, H + .02)], .011, OXI)          # desmontador
    cil(m, (.52, .17, H + .075), .065, .15, OXI, 'z', 24); [cil(m, (.52, .17, H + .02 + k * .055), .069, .008, ALU, 'z', 24) for k in range(3)]
    caja(m, (.62, .02, H + .022), (.11, .075, .045), BLA, rot=(0, 0, 15)); caja(m, (.63, .1, H + .022), (.09, .07, .045), ROJO, rot=(0, 0, -20))
    caja(m, (-.25, -.02, .34), (.46, .24, .09), ROJO, bev=.015); barra(m, (-.4, -.02, .40), (-.1, -.02, .40), .011, NEG)     # caja de herramienta
    for x, rr in ((.28, .11), (.52, .08)):
        cil(m, (x, .05, .304 + .09), rr, .18, OXI, 'z', 20)
    m.done()


for f in (compresor, gato, banco):
    f()
json.dump(P.INFO, open(f"{AR[0]}/_medidas_taller.json", "w"), indent=1); print("TALLER LISTO", len(P.INFO))

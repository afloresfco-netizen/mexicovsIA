"""Silla y mesa de plastico sueltas + servicio de mesa (Claude B1, PC-2).
blender -b --python muebles.py -- <mallas>"""
import sys, math, random, json
import bpy, bmesh
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); INFO = {}


class Malla:
    def __init__(s, n):
        s.n = n; s.bm = bmesh.new(); s.mats = []

    def mat(s, faces, m, suave=True):
        m = "M_MA_" + m
        if m not in s.mats:
            s.mats.append(m)
        bmesh.ops.recalc_face_normals(s.bm, faces=faces)
        for f in faces:
            f.material_index = s.mats.index(m); f.smooth = suave

    def puente(s, anillos, m, tapas=True):
        vs = [[s.bm.verts.new(p) for p in a] for a in anillos]; n = len(vs[0])
        fs = [s.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for A, B in zip(vs, vs[1:]) for i in range(n)]
        if tapas:
            fs += [s.bm.faces.new(vs[0][::-1]), s.bm.faces.new(vs[-1])]
        s.mat(fs, m)

    def tira(s, pts, ancho, grueso, m, eje=(0, 0, 1)):
        """barrido de seccion ovalada (ancho x grueso) por los puntos"""
        p = [Vector(q) for q in pts]; p = [p[0]] + p + [p[-1]]; lin = []
        for i in range(1, len(p) - 2):
            for k in range(6):
                t = k / 6; a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
                lin.append(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t))
        lin.append(p[-2]); an = []
        for i, q in enumerate(lin):
            tg = (lin[min(i + 1, len(lin) - 1)] - lin[max(i - 1, 0)]).normalized(); ref = Vector(eje)
            u = tg.cross(ref if abs(tg.dot(ref)) < .95 else Vector((1, 0, 0))).normalized(); v = tg.cross(u)
            an.append([q + u * (ancho / 2) * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)) + v * (grueso / 2) * math.copysign(abs(math.sin(a)) ** .6, math.sin(a)) for a in (2 * math.pi * j / 10 for j in range(10))])
        s.puente(an, m)

    def torno(s, c, perfil, m, seg=20):
        c = Vector(c)
        s.puente([[c + Vector((r * math.cos(a), r * math.sin(a), z)) for a in (2 * math.pi * i / seg for i in range(seg))] for r, z in perfil], m)

    def fin(s):
        me = bpy.data.meshes.new(s.n); s.bm.to_mesh(me); s.bm.free(); ob = bpy.data.objects.new(s.n, me); bpy.context.scene.collection.objects.link(ob)
        for m in s.mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/{s.n}.fbx", use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP')
        me.calc_loop_triangles(); INFO[s.n] = dict(tris=len(me.loop_triangles), ranuras=s.mats); print("[OK]", s.n, len(me.loop_triangles), "tris")


def cuad(x, y, z, rx, ry, seg=24, p=.35):
    """anillo de cuadrado redondeado"""
    return [Vector((x + rx * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), y + ry * math.copysign(abs(math.sin(a)) ** p, math.sin(a)), z)) for a in (2 * math.pi * i / seg for i in range(seg))]


def silla():                                                            # frente hacia -Y
    m = Malla("SM_Silla_Monobloc"); P = "Plastico_Mueble"
    m.puente([cuad(0, -.01, .418, .215, .205), cuad(0, -.01, .428, .23, .22), cuad(0, -.01, .452, .23, .22), cuad(0, -.01, .456, .215, .205), cuad(0, -.01, .444, .17, .165)], P)
    for sx in (-1, 1):
        m.tira([(sx * .255, -.25, 0), (sx * .225, -.215, .25), (sx * .212, -.195, .45), (sx * .225, -.19, .62)], .048, .034, P, (0, 1, 0))     # pata delantera y apoyo del brazo
        m.tira([(sx * .245, .27, 0), (sx * .212, .21, .28), (sx * .202, .19, .45), (sx * .195, .235, .68), (sx * .17, .275, .84)], .05, .036, P, (0, 1, 0))
        m.tira([(sx * .2, .235, .665), (sx * .245, .13, .655), (sx * .255, -.02, .645), (sx * .245, -.15, .635), (sx * .222, -.215, .61)], .056, .022, P)   # brazo
        m.tira([(sx * .226, -.2, .36), (sx * .226, .02, .385), (sx * .215, .19, .36)], .016, .05, P)
    for z, y, w in ((.83, .278, .178), (.80, .272, .185), (.56, .214, .19)):
        m.tira([(-w, y - .008, z), (-w * .5, y + .022, z + .004), (0, y + .032, z + .006), (w * .5, y + .022, z + .004), (w, y - .008, z)], .022, .042 if z > .7 else .03, P)
    for x in (-.11, -.055, 0, .055, .11):
        c = .030 - x * x * 1.3
        m.tira([(x * .95, .214 + c * .9, .56), (x, .245 + c, .69), (x * 1.05, .275 + c, .80)], .027, .012, P, (0, 1, 0))
    m.fin()


def mesa():
    m = Malla("SM_Mesa_Monobloc"); P = "Plastico_Mueble"
    m.puente([cuad(0, 0, .705, .355, .355), cuad(0, 0, .712, .39, .39), cuad(0, 0, .742, .39, .39), cuad(0, 0, .746, .378, .378), cuad(0, 0, .737, .36, .36)], P)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.tira([(sx * .37, sy * .37, 0), (sx * .33, sy * .33, .36), (sx * .31, sy * .31, .715)], .058, .045, P, (sx, -sy, 0))
    m.fin()


def servicio():
    m = Malla("SM_Servicio_Mesa"); rng = random.Random(2)
    for x, y, salsa in ((-.13, .08, "Salsa_Roja"), (-.02, .13, "Salsa_Verde"), (-.16, -.06, "Limon")):   # molcajetitos
        m.torno((x, y, 0), [(.028, 0), (.052, .012), (.058, .045), (.05, .045), (.044, .025)], "Barro")
        if salsa == "Limon":
            for k in range(5):
                a = k * 1.26; m.torno((x + .022 * math.cos(a), y + .022 * math.sin(a), .03), [(.004, 0), (.018, .008), (.02, .018), (.016, .028), (.004, .034)], salsa, 10)
        else:
            m.torno((x, y, 0), [(.01, .02), (.047, .03), (.046, .037), (.006, .04)], salsa)
    m.torno((.14, .1, 0), [(.026, 0), (.03, .02), (.026, .09), (.03, .13), (.012, .17), (.012, .205), (.006, .21)], "Refresco")          # botellas
    m.torno((.14, .1, .207), [(.014, 0), (.014, .012), (.004, .014)], "Tapa", 12)
    m.torno((.21, -.02, 0), [(.022, 0), (.025, .02), (.025, .1), (.012, .13), (.012, .15), (.004, .152)], "Salsa_Botella")
    m.puente([cuad(.04, -.02, z, .05, .035) for z in (0, .09)], "Acero")                                  # servilletero
    m.puente([cuad(.04, -.02, z, .044, .008) for z in (.088, .135)], "Papel")
    for x, y in ((-.02, -.17), (.19, -.16)):                                                             # plato con tacos
        m.torno((x, y, 0), [(.05, 0), (.085, .006), (.098, .018), (.09, .018), (.06, .01)], "Plato", 24)
        for k in (-1, 0, 1):
            cx = x + k * .045; arco = [(math.cos(a), math.sin(a)) for a in (math.radians(d) for d in range(20, 161, 20))]
            m.tira([(cx + .026 * c, y, .012 + .045 * sn) for c, sn in arco], .085, .006, "Tortilla", (0, 1, 0))
            for _ in range(7):
                m.torno((cx + rng.uniform(-.012, .012), y + rng.uniform(-.028, .028), .034 + rng.uniform(0, .012)), [(.003, 0), (.009, .006), (.003, .012)], rng.choice(("Carne", "Carne", "Carne", "Salsa_Verde", "Papel")), 7)
    m.fin()


def silla_chispa():                                                     # como la de Meshy (respaldo en arco), pero suelta; frente -Y
    m = Malla("SM_Silla_Chispa"); P = "Plastico_Mueble"
    m.puente([cuad(0, -.015, .418, .2, .195), cuad(0, -.015, .428, .222, .215), cuad(0, -.015, .452, .222, .215), cuad(0, -.015, .456, .205, .198), cuad(0, -.015, .443, .16, .155)], P)
    for sx in (-1, 1):
        m.tira([(sx * .235, -.255, 0), (sx * .205, -.215, .24), (sx * .188, -.185, .43)], .058, .04, P, (0, 1, 0))
        m.tira([(sx * .23, .265, 0), (sx * .2, .21, .26), (sx * .19, .18, .45)], .058, .04, P, (0, 1, 0))
    arco = [(-.19, .185, .45), (-.198, .215, .62), (-.19, .248, .77), (-.14, .268, .865), (0, .28, .905), (.14, .268, .865), (.19, .248, .77), (.198, .215, .62), (.19, .185, .45)]
    m.tira(arco, .055, .03, P, (0, 1, 0))
    yb = lambda z: .185 + (z - .45) * .21                                # el respaldo se inclina hacia atras
    for x in (-.085, 0, .085):
        m.tira([(x * .9, yb(.46), .46), (x, yb(.6) + .006, .6), (x * 1.05, yb(.74), .74)], .05, .012, P, (0, 1, 0))
    m.puente([[Vector((x, yb(z) + d, z)) for x, z in ((-.168, .73), (.168, .73), (.168, .8), (.12, .852), (0, .882), (-.12, .852), (-.168, .8))] for d in (-.008, .008)], P)
    for txt, tam, z in (("REFRESCOS", .03, .822), ("LA CHISPA", .052, .766)):       # marca ficticia, fuente libre de Blender
        cu = bpy.data.curves.new("t", 'FONT'); cu.body = txt; cu.size = tam; cu.align_x = cu.align_y = 'CENTER'; cu.resolution_u = 3
        o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); tmp = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        vs = [m.bm.verts.new((v.co.x, yb(z + v.co.y) - .0095, z + v.co.y)) for v in tmp.vertices]
        m.mat([m.bm.faces.new([vs[i] for i in pg.vertices]) for pg in tmp.polygons], "Letra_Silla", False)
    m.fin()


for f in (silla, silla_chispa, mesa, servicio):
    f()
json.dump(INFO, open(f"{OUT}/_medidas_muebles.json", "w"), indent=1); print("MUEBLES LISTOS")

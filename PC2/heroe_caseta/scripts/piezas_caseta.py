"""Piezas de la escena heroe "La caseta al atardecer" (Claude B, PC-2).
blender -b --python piezas_caseta.py -- <mallas_salida> <texturas>
Metros, +Z arriba, pivote en el suelo. El transito avanza hacia +X; los coches miran a +X.
"""
import sys, math, json, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
OUT, TEX = sys.argv[sys.argv.index("--") + 1:][:2]
UVR = json.load(open(f"{TEX}/rotulos_uv.json"))
C = dict(naranja=0, rojo=1, limon=2, amarillo=3, hoja=4, morado=5, cafe=6, crema=7, azul=8, rojoP=9, acero=10, negro=11, pastor=14,
         concreto=15, barro=16, verdeP=17, blanco=18, amarilloP=20, maderaP=21, naranjaP=24, azulOsc=29, laton=30, hule=31)
INFO = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
rad = math.radians


class M:
    def __init__(s, name):
        s.name = name; s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new("UVMap"); s.mats = []; s.sock = {}

    def mi(s, mat):
        if mat not in s.mats:
            s.mats.append(mat)
        return s.mats.index(mat)

    def tag(s, faces, mat, cell=0, smooth=False, tile=1.0):
        i = s.mi("M_MA_" + mat)
        for f in faces:
            f.material_index = i; f.smooth = smooth; f.normal_update(); n = f.normal
            for l in f.loops:
                p = l.vert.co
                if mat == "Paleta":
                    r, k = divmod(cell, 8); l[s.uv].uv = ((k + .5) / 8, 1 - (r + .5) / 4)
                elif mat == "Lona":
                    l[s.uv].uv = (p.x, 1 - .25 * cell - .03 - .19 * min(1, max(0, (p.y + 3) / 6)))
                else:
                    a = max(range(3), key=lambda q: abs(n[q])); o = [q for q in range(3) if q != a]
                    l[s.uv].uv = (p[o[0]] / tile, p[o[1]] / tile)

    def _prim(s, r, mat, cell, smooth):
        fs = {f for v in r['verts'] for f in v.link_faces}; s.tag(fs, mat, cell, smooth); return fs

    def box(s, c, size, mat="Paleta", cell=0, rot=(0, 0, 0), bev=0):
        T = Matrix.Translation(c) @ Euler([rad(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        r = bmesh.ops.create_cube(s.bm, size=1, matrix=T); fs = {f for v in r['verts'] for f in v.link_faces}
        if bev:
            e = {e for f in fs for e in f.edges}
            q = bmesh.ops.bevel(s.bm, geom=list(e), offset=bev, segments=2, profile=.6, affect='EDGES')
            fs = {f for v in q['verts'] for f in v.link_faces} | {f for f in fs if f.is_valid}
        s.tag(fs, mat, cell); return fs

    def cyl(s, c, r, h, mat="Paleta", cell=0, rot=(0, 0, 0), seg=16, r2=None):
        T = Matrix.Translation(c) @ Euler([rad(a) for a in rot]).to_matrix().to_4x4()
        q = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=T)
        fs = s._prim(q, mat, cell, False)
        for f in fs:
            f.smooth = len(f.verts) == 4
        return fs

    def sph(s, c, r, mat="Paleta", cell=0, sc=(1, 1, 1), u=10, v=6):
        T = Matrix.Translation(c) @ Matrix.Diagonal((*sc, 1))
        return s._prim(bmesh.ops.create_uvsphere(s.bm, u_segments=u, v_segments=v, radius=r, matrix=T), mat, cell, True)

    def beam(s, a, b, w, mat="Paleta", cell=0, seg=0):
        a, b = Vector(a), Vector(b); d = b - a
        T = Matrix.Translation((a + b) / 2) @ Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        if seg:
            q = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=w, radius2=w, depth=d.length, matrix=T)
        else:
            q = bmesh.ops.create_cube(s.bm, size=1, matrix=T @ Matrix.Diagonal((w, w, d.length, 1)))
        return s._prim(q, mat, cell, bool(seg))

    def quad(s, pts, mat, cell=0, smooth=False, both=False):
        f = s.bm.faces.new([s.bm.verts.new(p) for p in pts]); s.tag([f], mat, cell, smooth)
        if both:
            n = f.normal * .004; g = s.bm.faces.new([s.bm.verts.new(Vector(p) - n) for p in reversed(pts)]); s.tag([g], mat, cell, smooth)
        return f

    def sign(s, key, c, w, h, face, rep=1):
        """Panel con rotulo; face = direccion a la que mira: '-x','+x','-y','+y'."""
        n = {'-x': (-1, 0, 0), '+x': (1, 0, 0), '-y': (0, -1, 0), '+y': (0, 1, 0)}[face]
        n = Vector(n); r = Vector((0, 0, 1)).cross(n); c = Vector(c); up = Vector((0, 0, 1))
        R = UVR[key]
        f = s.bm.faces.new([s.bm.verts.new(c + r * w / 2 * a + up * h / 2 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        f.material_index = s.mi("M_MA_Rotulo")
        for l, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[s.uv].uv = (R['u0'] + (R['u1'] - R['u0']) * a, R['v0'] + (R['v1'] - R['v0']) * b)

    def done(s, mods=None):
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        ob = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(ob)
        for m in s.mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/{s.name}.fbx", use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                                 apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', use_mesh_modifiers=True,
                                 mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        me.calc_loop_triangles(); co = [v.co for v in me.vertices]
        INFO[s.name] = dict(min=[round(min(v[i] for v in co), 3) for i in range(3)], max=[round(max(v[i] for v in co), 3) for i in range(3)],
                            tris=len(me.loop_triangles), ranuras=s.mats, sockets=s.sock)
        print("[OK]", s.name, INFO[s.name]['tris'], "tris")


# ================================================================ arquitectura de la caseta (paso de carril 5.2 m)
def techo():
    """Un modulo cubre un carril: 5.2 m en Y, 11 m en X; se repite en Y."""
    m = M("SM_Caseta_Techo_Modulo")
    m.box((0, 0, 5.95), (11, 5.2, .5), "Paleta", C['blanco'])
    m.box((0, 0, 6.24), (10.6, 5.2, .08), "Lamina")
    for sx in (-1, 1):
        m.box((sx * 5.56, 0, 6.0), (.12, 5.2, 1.15), "Paleta", C['blanco'])
        m.box((sx * 5.57, 0, 5.36), (.16, 5.2, .14), "Paleta", C['rojoP'])
    for x in (-3.4, 0, 3.4):                                           # lamparas del plafon
        m.box((x, 0, 5.68), (.34, 2.6, .06), "Paleta", C['acero']); m.box((x, 0, 5.645), (.24, 2.45, .02), "Luz_Fria")
        m.sock[f"lampara_{x}"] = [x, 0, 5.55]
    for y in (-2.2, -.75, .75, 2.2):
        m.box((0, y, 5.67), (10.9, .08, .08), "Paleta", C['acero'])
    m.done()


def techo_remate():
    m = M("SM_Caseta_Techo_Remate")                                     # tapa lateral, +Y es afuera
    m.box((0, .06, 6.0), (11.24, .12, 1.15), "Paleta", C['blanco']); m.box((0, .07, 5.36), (11.3, .16, .14), "Paleta", C['rojoP'])
    m.done()


def rotulo():
    m = M("SM_Caseta_Rotulo_Principal")                                 # 12.8 x 1.6, mira a -X
    m.box((0, 0, .85), (.24, 13.0, 1.8), "Paleta", C['acero'], bev=.03); m.sign("fascia", (-.125, 0, .85), 12.8, 1.6, '-x')
    m.sign("buenviaje", (.125, 0, .85), 7.6, 1.55, '+x')
    for y in (-5, 0, 5):
        m.beam((0, y, -.4), (0, y, .2), .12, cell=C['acero']); m.beam((-.1, y, 1.72), (-.95, y, 1.95), .04, cell=C['negro'])
        m.box((-1.0, y, 1.93), (.2, .5, .09), cell=C['negro']); m.box((-.98, y, 1.88), (.14, .42, .02), "Luz_Fria")
        m.sock[f"reflector_{y}"] = [-1.0, y, 1.85]
    m.done()


def isla():
    m = M("SM_Caseta_Isla")
    h = .22
    pts = [(-9, -.35), (-8.6, -.75), (-8, -.9), (8, -.9), (8.6, -.75), (9, -.35), (9, .35), (8.6, .75), (8, .9), (-8, .9), (-8.6, .75), (-9, .35)]
    top = [m.bm.verts.new((x * .997, y * .97, h)) for x, y in pts]; bot = [m.bm.verts.new((x, y, 0)) for x, y in pts]
    m.tag([m.bm.faces.new(top)], "Concreto")
    side = [m.bm.faces.new((bot[i], bot[(i + 1) % 12], top[(i + 1) % 12], top[i])) for i in range(12)]
    m.tag(side, "Paleta", C['amarilloP'])
    # nariz de proteccion con franjas, bolardos y columnas del techo
    m.box((-7.6, 0, .72), (.9, 1.1, 1.0), "Concreto", bev=.08); m.sign("franjas", (-8.055, 0, .72), 1.0, .5, '-x')
    for sy, f in ((-.555, '-y'), (.555, '+y')):
        m.sign("franjas", (-7.6, sy, .72), .72, .5, f)
    for x, y in ((-6.6, -.6), (-6.6, .6), (3.4, -.6), (3.4, .6)):
        m.cyl((x, y, .72), .09, 1.0, cell=C['amarilloP']); m.cyl((x, y, .9), .094, .16, cell=C['negro']); m.sph((x, y, 1.22), .09, cell=C['amarilloP'], sc=(1, 1, .5))
    for x in (-4.4, 4.4):
        m.box((x, 0, 2.96), (.42, .42, 5.5), "Paleta", C['blanco'], bev=.03); m.box((x, 0, .75), (.5, .5, 1.1), "Concreto", bev=.03)
        for k in range(4):
            m.box((x, 0, .45 + k * .27), (.51, .51, .12), cell=C['amarilloP'])
    m.box((-5.6, .0, 1.2), (.1, .1, 2.0), cell=C['acero']); m.box((-5.6, 0, 2.1), (.07, .84, 1.12), cell=C['acero'])
    m.sign("tarifas", (-5.64, 0, 2.1), .78, 1.06, '-x')
    m.done()


def cabina():
    m = M("SM_Caseta_Cabina")                                           # ventanilla del cobrador hacia -Y
    L, W = 2.6, 1.35
    m.box((0, 0, .55), (L, W, 1.1), cell=C['blanco'], bev=.03); m.box((0, 0, .78), (L + .02, W + .02, .14), cell=C['rojoP'])
    m.box((0, 0, 2.52), (L + .3, W + .3, .16), cell=C['blanco'], bev=.03); m.box((0, 0, 2.425), (1.6, .5, .03), "Luz_Calida")
    m.sock["luz_cabina"] = [0, 0, 2.2]
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * (L / 2 - .05), sy * (W / 2 - .05), 1.77), (.09, .09, 1.36), cell=C['acero'])
    for sy in (-1, 1):
        for x in (-.42, .42):
            m.box((x, sy * (W / 2 - .05), 1.77), (.05, .05, 1.36), cell=C['acero'])
    y = W / 2 - .05; x = L / 2 - .05
    for a, b in ((-x, -.42), (.42, x)):                                # el pano central -Y queda abierto (ventanilla)
        m.quad([(a, -y, 1.1), (b, -y, 1.1), (b, -y, 2.44), (a, -y, 2.44)], "Vidrio_Cabina")
    m.quad([(x, y, 1.1), (-x, y, 1.1), (-x, y, 2.44), (x, y, 2.44)], "Vidrio_Cabina")
    for sx in (-1, 1):
        m.quad([(sx * x, -y, 1.1), (sx * x, y, 1.1), (sx * x, y, 2.44), (sx * x, -y, 2.44)], "Vidrio_Cabina")
    m.box((0, -.72, 1.12), (.95, .34, .05), cell=C['acero'], bev=.01)  # charola
    m.box((.1, .1, 1.24), (.5, .34, .26), cell=C['negro'], bev=.02); m.box((.1, .02, 1.6), (.46, .04, .32), cell=C['negro']); m.box((.1, -.002, 1.6), (.4, .004, .26), "Luz_Fria")
    m.cyl((-.55, .15, 1.0), .2, .5, cell=C['azulOsc']); m.box((-.55, .36, 1.5), (.42, .06, .55), cell=C['azulOsc'], bev=.02)
    m.box((.75, .2, 2.72), (.8, .7, .34), cell=C['crema'], bev=.03); m.cyl((.75, -.155, 2.72), .13, .02, rot=(90, 0, 0), cell=C['negro'])
    m.done()


def pluma():
    m = M("SM_Caseta_Pluma_Base")
    m.box((0, 0, .55), (.36, .34, 1.1), cell=C['amarilloP'], bev=.03); m.box((0, 0, 1.12), (.4, .38, .06), cell=C['negro'], bev=.01)
    m.sock["giro_brazo"] = [0, -.24, .95]; m.done()
    m = M("SM_Caseta_Pluma_Brazo")                                      # pivote en el eje de giro; brazo hacia -Y, 3.3 m
    m.cyl((0, 0, 0), .1, .12, rot=(90, 0, 0), cell=C['acero'])
    for k in range(11):
        m.box((0, -.15 - .3 * k, 0), (.05, .3, .1), cell=C['rojoP'] if k % 2 else C['blanco'])
    m.box((0, .25, 0), (.09, .3, .2), cell=C['negro']); m.sph((-.05, -3.3, 0), .04, "Luz_Roja"); m.done()


def semaforo():
    for nm, key, luz in (("Efectivo", "efectivo", "Luz_Verde"), ("Telepeaje", "telepeaje", "Luz_Verde"), ("TodoPago", "todopago", "Luz_Verde"), ("Cerrado", "cerrado", "Luz_Roja")):
        m = M(f"SM_Caseta_Panel_{nm}")                                  # cuelga del techo; pivote arriba; mira a -X
        for y in (-.9, .9):
            m.beam((0, y, 0), (0, y, -.25), .04, cell=C['acero'])
        m.box((0, 0, -.65), (.16, 2.7, .82), cell=C['negro'], bev=.02); m.sign(key, (-.085, -.32, -.65), 1.84, .72, '-x')
        m.cyl((-.09, .98, -.65), .27, .05, rot=(0, 90, 0), cell=C['negro'], seg=20)
        if luz == "Luz_Verde":
            for a, b in (((.98, -.47), (.98, -.83)), ((.83, -.67), (.98, -.84)), ((1.13, -.67), (.98, -.84))):
                m.beam((-.125, *a), (-.125, *b), .05, luz)
        else:
            for a, b in (((.84, -.51), (1.12, -.79)), ((1.12, -.51), (.84, -.79))):
                m.beam((-.125, *a), (-.125, *b), .05, luz)
        m.sock["luz"] = [-.3, .98, -.65]; m.done()


def cono():
    m = M("SM_Cono"); m.box((0, 0, .02), (.38, .38, .04), cell=C['negro'], bev=.01); m.cyl((0, 0, .38), .14, .7, cell=C['naranjaP'], r2=.03)
    m.cyl((0, 0, .42), .106, .12, cell=C['blanco'], r2=.088); m.done()


def poste():
    m = M("SM_Poste_Madera"); m.cyl((0, 0, 1.8), .06, 3.6, cell=C['cafe'], seg=10, r2=.045); m.cyl((0, 0, .06), .2, .14, "Concreto", seg=10, r2=.15); m.done()
    m = M("SM_Foco_Colgante"); m.beam((0, 0, .1), (0, 0, .45), .008, cell=C['negro']); m.cyl((0, 0, .08), .025, .08, cell=C['negro'], seg=8); m.sph((0, 0, 0), .05, "Luz_Calida"); m.done()


def alto():
    m = M("SM_Senal_Vel30"); m.beam((0, 0, 0), (0, 0, 2.5), .03, cell=C['acero'], seg=8)
    m.sign("vel30", (-.035, 0, 2.15), .6, .6, '-x'); m.box((0, 0, 2.15), (.03, .62, .62), cell=C['acero']); m.done()


# ================================================================ ambiente de los puestos
def foquitos():
    m = M("SM_Foquitos_6m"); n = 24; L = 6.0; sag = .45                  # de (0,0,0) a (6,0,0), pivote en el amarre
    P = [(L * i / n, 0, -sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    for a, b in zip(P, P[1:]):
        m.beam(a, b, .008, cell=C['negro'])
    for i in range(1, n, 2):
        x, y, z = P[i]; m.cyl((x, y, z - .035), .016, .06, cell=C['negro'], seg=8); m.sph((x, y, z - .1), .036, "Luz_Calida", sc=(1, 1, 1.25), u=8, v=6)
        m.sock[f"foco_{i // 2}"] = [round(x, 3), 0, round(z - .1, 3)]
    m.done()


def lona():
    m = M("SM_Lona_Tendida"); n = 12; W, D = 4.6, 3.8; g = {}
    rng = random.Random(3)
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n, j / n
            z = 2.35 + .5 * v - .30 * (4 * u * (1 - u)) * (.35 + 4 * v * (1 - v) * .65) + .025 * math.sin(9 * u + 5 * v) + rng.uniform(-.008, .008)
            g[i, j] = ((u - .5) * W * (1 - .05 * 4 * v * (1 - v)), (v - .5) * D * (1 - .05 * 4 * u * (1 - u)), z)
    vs = {k: m.bm.verts.new(p) for k, p in g.items()}
    m.tag([m.bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1])) for i in range(n) for j in range(n)], "Lona", 1, True)
    for i, j in ((0, 0), (n, 0), (0, n), (n, n)):
        x, y, z = g[i, j]; sx = 1 if x > 0 else -1; sy = 1 if y > 0 else -1
        m.beam((x, y, 0), (x, y, z + .1), .028, cell=C['cafe'], seg=8); m.beam((x, y, z), (x + sx * .7, y + sy * .7, .02), .008, cell=C['crema'])
        m.sock[f"poste_{i}_{j}"] = [round(x, 2), round(y, 2), round(z, 2)]
    m.done()


def comal():
    m = M("SM_Puesto_Comal"); rng = random.Random(4)                    # cliente en -Y
    m.cyl((0, 0, .42), .36, .6, cell=C['acero'], seg=20); m.cyl((0, 0, .735), .37, .04, cell=C['negro'], seg=20)
    m.box((0, -.355, .3), (.26, .03, .18), "Brasa"); m.box((0, -.35, .42), (.32, .05, .04), cell=C['negro'])
    for a in range(3):
        m.beam((.3 * math.cos(a * 2.1), .3 * math.sin(a * 2.1), .15), (.36 * math.cos(a * 2.1), .36 * math.sin(a * 2.1), 0), .04, cell=C['negro'])
    m.cyl((0, 0, .80), .50, .03, cell=C['barro'], seg=28, r2=.56); m.cyl((0, 0, .817), .47, .008, cell=C['negro'], seg=28)
    for x, y, r in ((-.26, -.1, .1), (0, -.26, .1), (.25, -.12, .1), (.16, .17, .1), (-.13, .15, .11), (0, -.02, .085)):
        m.cyl((x, y, .828), r, .014, cell=C['crema'], seg=14)
        if rng.random() < .6:
            m.cyl((x, y, .84), r * .66, .012, cell=rng.choice((C['rojo'], C['hoja'], C['pastor'])), seg=10)
    m.sock.update(humo=[0, 0, .9], brasa=[0, -.5, .35])
    m.box((1.35, 0, .76), (1.5, .75, .05), "Madera")
    for sx in (.7, 2.0):
        for sy in (-.3, .3):
            m.box((sx, sy, .37), (.06, .06, .74), "Madera")
    m.box((1.35, -.39, .56), (1.5, .02, .36), "Madera"); m.sign("memelas", (1.35, -.402, .56), 1.44, .30, '-y')
    for x, y, r, h, c1, c2 in ((.85, .1, .16, .14, 'barro', 'crema'), (1.2, .15, .09, .1, 'verdeP', 'hoja'), (1.2, -.12, .09, .1, 'barro', 'rojo'), (1.5, .12, .12, .1, 'azul', 'blanco')):
        m.cyl((x, y, .785 + h / 2), r * .75, h, cell=C[c1], r2=r, seg=14); m.cyl((x, y, .785 + h), r * .93, .01, cell=C[c2], seg=14)
    m.cyl((1.85, .05, .92), .17, .27, cell=C['laton'], seg=16); m.sph((1.85, .05, 1.06), .165, cell=C['blanco'], sc=(1, 1, .3))
    m.box((-.95, .1, .22), (.34, .34, .44), "Madera"); m.done()


# ================================================================ vehiculos genericos (sin marca)
def loft(m, st, crease=.0):
    """st: lista (x, semiancho, z_abajo, z_arriba) de atras hacia adelante -> carroceria redondeada."""
    pr = [(.0, 0, 0), (.80, 0, 0), (.965, .10, 0), (1.0, .42, 0), (.985, .70, 0), (.93, .90, 0), (.80, .985, 0), (.42, 1.0, .012), (0, 1.0, .02)]
    ring = pr + [(-a, b, c) for a, b, c in reversed(pr[1:-1])]
    vs = [[m.bm.verts.new((x, a * hw, zb + (zt - zb) * b + c)) for a, b, c in ring] for x, hw, zb, zt in st]
    n = len(ring); fs = []
    for A, B in zip(vs, vs[1:]):
        fs += [m.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
    fs += [m.bm.faces.new(list(reversed(vs[0]))), m.bm.faces.new(vs[-1])]
    for f in fs:
        f.normal_update()
    return fs


def arches(m, wheels, r):
    """Corta los pasos de rueda (booleano) en lo que ya tiene la malla."""
    me = bpy.data.meshes.new("t"); m.bm.to_mesh(me); ob = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(ob)
    for n in m.mats:
        me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    neg = bpy.data.materials.get("M_MA_Paleta") or bpy.data.materials.new("M_MA_Paleta")
    cb = bmesh.new()
    for x, y, z in wheels:
        s = 1 if y > 0 else -1
        bmesh.ops.create_cone(cb, cap_ends=True, segments=24, radius1=r, radius2=r, depth=.62,
                              matrix=Matrix.Translation((x, y + s * .06, z)) @ Euler((rad(90), 0, 0)).to_matrix().to_4x4())
    cm = bpy.data.meshes.new("c"); cb.to_mesh(cm); cb.free(); co = bpy.data.objects.new("c", cm); bpy.context.scene.collection.objects.link(co)
    cm.materials.append(neg)
    md = ob.modifiers.new("b", 'BOOLEAN'); md.object = co; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg).to_mesh()
    names = [x.name if x else "" for x in ob.evaluated_get(dg).data.materials]
    m.bm.free(); m.bm = bmesh.new(); m.bm.from_mesh(ev); m.uv = m.bm.loops.layers.uv.verify()
    ip = m.mi("M_MA_Paleta"); cut = []
    for f in m.bm.faces:
        nm = names[f.material_index] if f.material_index < len(names) else "M_MA_Paleta"
        if nm == "M_MA_Paleta":
            cut.append(f)
        else:
            f.material_index = m.mi(nm)
    m.tag(cut, "Paleta", C['negro'])
    bpy.data.objects.remove(ob); bpy.data.objects.remove(co)


def wheel(m, x, y, r, w=.2):
    s = 1 if y > 0 else -1; rot = (90, 0, 0)
    m.cyl((x, y, r), r, w * .72, cell=C['hule'], rot=rot, seg=26)
    for q in (-1, 1):
        a, b = (r * .93, r) if q > 0 else (r, r * .93)
        m.cyl((x, y - q * w * .43, r), a if q < 0 else r, w * .14, cell=C['hule'], rot=rot, seg=26, r2=r * .93 if q > 0 else r)
    yo = y + s * w * .505
    m.cyl((x, yo, r), r * .66, .012, cell=C['acero'], rot=rot, seg=22); m.cyl((x, yo + s * .008, r), r * .2, .03, cell=C['blanco'], rot=rot, seg=12)
    for k in range(6):
        a = k * math.pi / 3; m.box((x + math.cos(a) * r * .43, yo + s * .007, r + math.sin(a) * r * .43), (r * .16, .008, r * .16), cell=C['negro'])


def cabin(m, base, top, zb, zt, hb, ht, splits, glass_front=True, solid=()):
    """Cabina: base=(x0,x1) a z=zb, techo=(x0,x1) a z=zt. splits = pilares entre ventanas laterales (0..1)."""
    B = [(base[0], -hb), (base[1], -hb), (base[1], hb), (base[0], hb)]; T = [(top[0], -ht), (top[1], -ht), (top[1], ht), (top[0], ht)]
    lo = [Vector((*p, zb)) for p in B]; hi = [Vector((*p, zt)) for p in T]
    bv = [m.bm.verts.new(p) for p in lo]; tv = [m.bm.verts.new(p) for p in hi]
    fs = [m.bm.faces.new((bv[i], bv[(i + 1) % 4], tv[(i + 1) % 4], tv[i])) for i in range(4)] + [m.bm.faces.new(tv)]
    ed = {e for f in fs for e in f.edges if any(v in tv for v in e.verts)}
    q = bmesh.ops.bevel(m.bm, geom=list(ed), offset=.07, segments=3, profile=.5, affect='EDGES')
    fs = {f for v in q['verts'] for f in v.link_faces} | {f for f in fs if f.is_valid}
    m.tag(fs, "Pintura", smooth=True)

    def pane(i, u0, u1, v0=.10, v1=.86):
        a, b, c, d = lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]
        P = lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v)
        pts = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]; n = (pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized()
        m.quad([p + n * .006 for p in pts], "Vidrio")
        fr = [p + n * .003 + (p - sum(pts, Vector()) / 4).normalized() * .028 for p in pts]; m.quad(fr, "Paleta", C['negro'])
    for i in (0, 2):
        cut = [.045] + list(splits) + [.955]
        if i == 2:
            cut = [1 - c for c in reversed(cut)]
        for a, b in zip(cut, cut[1:]):
            mid = (a + b) / 2 if i == 0 else 1 - (a + b) / 2
            if not any(p <= mid <= q for p, q in solid):
                pane(i, a + .018, b - .018)
    pane(1, .07, .93); pane(3, .09, .91)


def seams(m, xs, hw, z0, z1, handles=()):
    for s in (-1, 1):
        for x in xs:
            m.box((x, s * (hw + .001), (z0 + z1) / 2), (.010, .012, z1 - z0), cell=C['negro'])
        for x in handles:
            m.box((x, s * (hw + .012), z1 - .09), (.17, .03, .03), cell=C['negro'], bev=.008)


def lights(m, xf, xr, hw, zf, zr, plate="placa_a", fz=.12, rz=.14, zbp=.42):
    for s in (-1, 1):
        m.box((xf, s * (hw - .20), zf), (.09, .34, fz), "Luz_Faro", bev=.03); m.box((xr, s * (hw - .15), zr), (.08, .22, rz), "Luz_Roja", bev=.02)
        m.sock[f"faro_{'d' if s < 0 else 'i'}"] = [xf + .12, s * (hw - .2), zf]; m.sock[f"calavera_{'d' if s < 0 else 'i'}"] = [xr - .12, s * (hw - .15), zr]
    m.sign(plate, (xr - .075, 0, zbp + .14), .34, .17, '-x')


def bumpers(m, xf, xr, hw, z, cell):
    m.box((xf, 0, z), (.16, hw * 1.86, .2), cell=cell, bev=.05); m.box((xr, 0, z), (.16, hw * 1.86, .2), cell=cell, bev=.05)


def mirrors(m, x, hw, z):
    for s in (-1, 1):
        m.box((x, s * (hw + .07), z), (.10, .17, .12), "Pintura", bev=.03)


def smooth_body(m, fs):
    m.tag(fs, "Pintura", smooth=True)
    for f in fs:
        if len(f.verts) > 4:
            f.smooth = False


def sedan():
    m = M("SM_Auto_Sedan"); hw = .86
    smooth_body(m, loft(m, [(-2.2, .70, .42, .84), (-2.13, .79, .32, .95), (-1.9, .85, .26, .99), (-1.3, hw, .23, 1.0), (-.6, hw, .22, .99), (.3, hw, .22, .97), (.95, hw, .22, .95),
                            (1.5, .85, .24, .89), (1.9, .81, .28, .80), (2.1, .74, .34, .70), (2.17, .62, .42, .60)]))
    W = [(x, s * .74, .31) for x in (-1.32, 1.34) for s in (-1, 1)]; arches(m, W, .365)
    cabin(m, (-1.62, 1.02), (-.98, .22), .96, 1.44, .80, .60, (.30, .62))
    seams(m, (-.92, .02, .92), hw - .004, .36, .93, (-.62, .32)); lights(m, 2.05, -2.12, .84, .64, .80); bumpers(m, 2.10, -2.13, .84, .42, C['negro']); mirrors(m, .78, hw, 1.02)
    m.box((2.13, 0, .60), (.05, .8, .09), cell=C['negro'])
    for x, y, z in W:
        wheel(m, x, y, z)
    m.done()


def hatch():
    m = M("SM_Auto_Compacto"); hw = .80
    smooth_body(m, loft(m, [(-1.75, .66, .42, .90), (-1.70, .74, .32, .98), (-1.4, .79, .26, 1.0), (-.8, hw, .23, 1.0), (0, hw, .22, .99), (.8, hw, .22, .97), (1.25, .79, .25, .91),
                            (1.6, .74, .30, .80), (1.76, .66, .36, .70), (1.82, .56, .44, .60)]))
    W = [(x, s * .69, .29) for x in (-1.12, 1.14) for s in (-1, 1)]; arches(m, W, .34)
    cabin(m, (-1.66, .92), (-1.32, .22), .97, 1.50, .745, .59, (.30, .64))
    seams(m, (-.78, .12, .88), hw - .003, .36, .94, (-.5, .4)); lights(m, 1.70, -1.70, .77, .65, .84, "placa_b", rz=.2); bumpers(m, 1.76, -1.71, .77, .42, C['negro']); mirrors(m, .70, hw, 1.03)
    for x, y, z in W:
        wheel(m, x, y, z, .18)
    m.done()


def pickup():
    m = M("SM_Camioneta_Redilas"); hw = .90; rng = random.Random(8)
    smooth_body(m, loft(m, [(-2.6, .84, .46, .98), (-2.55, .88, .40, 1.02), (-1.6, hw, .38, 1.04), (-.4, hw, .36, 1.05), (.6, hw, .36, 1.06), (1.35, .89, .36, 1.05), (2.0, .86, .38, 1.0), (2.35, .82, .42, .92), (2.45, .74, .48, .80)]))
    W = [(x, s * .78, .37) for x in (-1.6, 1.62) for s in (-1, 1)]; arches(m, W, .44)
    cabin(m, (-.45, 1.32), (-.32, .68), 1.03, 1.68, .84, .68, (.42,))
    seams(m, (-.42, .42, 1.25), hw - .003, .50, 1.0, (-.2, .62)); lights(m, 2.36, -2.56, .86, .80, .84, "placa_b", rz=.22, zbp=.5); bumpers(m, 2.46, -2.62, .88, .52, C['acero']); mirrors(m, 1.02, hw + .03, 1.14)
    m.box((2.42, 0, .80), (.08, .9, .2), cell=C['negro'])
    m.box((-1.55, 0, 1.055), (1.95, 1.62, .02), "Madera")               # caja con redilas de madera
    for s in (-1, 1):
        for k in range(4):
            m.box((-1.55, s * .84, 1.20 + k * .19), (2.05, .03, .12), "Madera")
        for x in (-2.52, -1.87, -1.22, -.58):
            m.box((x, s * .81, 1.44), (.06, .04, .8), "Madera")
    for x in (-2.55, -.55):
        for k in range(4):
            m.box((x, 0, 1.20 + k * .19), (.03, 1.66, .12), "Madera")
    for x in (-2.15, -1.55, -.95):                                       # costales y naranjas
        for y in (-.42, .42):
            m.sph((x, y, 1.3), .36, cell=rng.choice((C['crema'], C['maderaP'], C['naranja'])), sc=(.85, 1.1, .72))
    for x, y, z in W:
        wheel(m, x, y, z, .24)
    m.done()


def combi():
    m = M("SM_Combi_Pasaje"); hw = .92
    smooth_body(m, loft(m, [(-2.35, .82, .46, 1.10), (-2.30, .88, .36, 1.16), (-1.5, hw, .32, 1.17), (0, hw, .32, 1.17), (1.3, hw, .32, 1.16), (2.0, .90, .34, 1.12), (2.28, .85, .40, 1.02), (2.36, .76, .48, .88)]))
    W = [(x, s * .80, .34) for x in (-1.42, 1.46) for s in (-1, 1)]; arches(m, W, .40)
    cabin(m, (-2.27, 2.02), (-2.12, 1.42), 1.13, 2.05, .89, .76, (.24, .47, .70))
    seams(m, (-.5, .75, 1.55), hw - .003, .46, 1.1, (.55, .95)); lights(m, 2.26, -2.31, .88, .80, .92, "placa_a", rz=.26, zbp=.5); bumpers(m, 2.36, -2.35, .88, .46, C['blanco']); mirrors(m, 1.72, hw, 1.26)
    m.box((0, 0, .80), (4.2, hw * 2 + .012, .10), cell=C['blanco'])
    for y in (-.6, .6):
        m.beam((-1.8, y, 2.17), (.9, y, 2.17), .035, cell=C['acero'])
    for x in (-1.6, -.8, 0, .8):
        m.beam((x, -.6, 2.17), (x, .6, 2.17), .03, cell=C['acero'])
    m.box((-.9, .1, 2.32), (.9, .7, .28), cell=C['azulOsc'], bev=.06); m.box((.1, -.15, 2.29), (.7, .5, .22), cell=C['cafe'], bev=.05)
    for x, y, z in W:
        wheel(m, x, y, z, .21)
    m.done()


def camion():
    m = M("SM_Camion_Caja"); hw = 1.10
    smooth_body(m, loft(m, [(1.35, 1.02, .62, 1.50), (1.4, hw, .55, 1.55), (2.3, hw, .5, 1.55), (3.05, 1.08, .5, 1.50), (3.25, 1.02, .55, 1.40), (3.32, .92, .62, 1.28)]))
    W = [(2.35, s * .95, .48) for s in (-1, 1)]; arches(m, W, .58)
    cabin(m, (1.38, 3.18), (1.45, 2.75), 1.52, 2.45, 1.05, .92, (.30,), solid=((0, .30),))
    m.box((-1.35, 0, .72), (5.4, .9, .22), cell=C['negro']); m.box((-1.4, 0, 2.12), (5.3, 2.36, 2.5), cell=C['blanco'], bev=.03)
    for s in (-1, 1):
        for k in range(9):
            m.box((-3.75 + k * .59, s * 1.185, 2.12), (.05, .02, 2.36), cell=C['crema'])
        m.box((-1.4, s * 1.19, .93), (5.3, .03, .12), cell=C['acero'])
        for x in (-3.9, -1.4, 1.1):
            m.box((x, s * 1.2, 3.28), (.1, .03, .05), "Luz_Calida")
    m.box((-4.06, 0, 2.12), (.02, .04, 2.4), cell=C['negro'])
    for y in (-.35, .35):
        m.beam((-4.09, y, 1.0), (-4.09, y, 3.25), .018, cell=C['acero'], seg=6)
    m.sign("franjas", (-4.075, 0, 1.0), 2.2, .16, '-x')
    lights(m, 3.24, -4.05, 1.05, .95, .74, "placa_b", rz=.14, zbp=.5); m.box((3.3, 0, .62), (.2, 2.1, .26), cell=C['acero'], bev=.04)
    m.box((3.27, 0, 1.12), (.1, 1.2, .3), cell=C['negro']); m.box((-4.05, 0, .55), (.1, 2.2, .1), cell=C['negro']); mirrors(m, 2.95, hw + .1, 1.85)
    for x in (-2.75,):
        for s in (-1, 1):
            wheel(m, x, s * .98, .48, .3); wheel(m, x, s * .66, .48, .3)
    for x, y, z in W:
        wheel(m, x, y, z, .28)
    m.done()


if __name__ == "__main__":                                              # asi el lote 06 puede reutilizar el generador
    for f in (techo, techo_remate, rotulo, isla, cabina, pluma, semaforo, cono, poste, alto, foquitos, lona, comal, sedan, hatch, pickup, combi, camion):
        f()
    json.dump(INFO, open(f"{OUT}/_medidas_caseta.json", "w"), indent=1)
    print("PIEZAS LISTAS", len(INFO))

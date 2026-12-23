"""Acotamiento y camellon - lote 05 (Claude B, PC-2).
blender -b --python carretera_lote05.py -- <mallas> <texturas> <previews> <dir_concreto> <dir_pasto> <dir_paleta> [filtro]
Metros, +Z arriba, modulos de 4.0 m a lo largo de +Y. Acotamientos: x=0 es el borde del carril y x crece hacia AFUERA.
Camellon: eje en x=0, simetrico. Solo nombres de ranura, sin shader.
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import mats_lote05 as ML

A = sys.argv[sys.argv.index("--") + 1:]
OUT, TEX, PRE, CONC, PASTO, PAL = A[:6]
ONLY = A[6] if len(A) > 6 else None
ML.set_paths(TEX, CONC, PASTO, PAL)
L = 4.0
INFO = {}
# modos de UV: id -> (tipo, parametros)
MODES = {0: ('box', 2.0), 1: ('xy', 4.0), 2: ('xy', 2.0), 3: ('line', -0.075, 0.075), 4: ('box', 1.0), 5: ('box', 3.0)}
PALCELL = 100   # 100+celda = paleta


class G:
    def __init__(s, name):
        s.name = name
        s.bm = bmesh.new()
        s.mode = s.bm.faces.layers.int.new("mode")
        s.slots = []
        s.smooth = False

    def sidx(s, name):
        if name not in s.slots:
            s.slots.append(name)
        return s.slots.index(name)

    def face(s, pts, slot, mode=0, hint=None, smooth=False):
        vs = [s.bm.verts.new(p) for p in pts]
        try:
            f = s.bm.faces.new(vs)
        except ValueError:
            return None
        f.normal_update()
        if hint is not None and f.normal.dot(Vector(hint)) < 0:
            f.normal_flip(); f.normal_update()
        f.material_index = s.sidx(slot); f[s.mode] = mode; f.smooth = smooth
        return f

    def prim(s, res, slot, mode, smooth=False):
        fs = set()
        for v in res['verts']:
            fs.update(v.link_faces)
        for f in fs:
            f.material_index = s.sidx(slot); f[s.mode] = mode; f.smooth = smooth
        return fs

    def box(s, c, size, rot=(0, 0, 0), slot="M_MA_Pantalla", mode=4):
        M = Matrix.Translation(c) @ Euler([math.radians(a) for a in rot], 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        s.prim(bmesh.ops.create_cube(s.bm, size=1.0, matrix=M), slot, mode)

    def cyl(s, c, r, h, seg=8, slot="M_MA_Paleta", cell=18, r2=None):
        M = Matrix.Translation(c)
        res = bmesh.ops.create_cone(s.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h, matrix=M)
        fs = s.prim(res, slot, PALCELL + cell)
        for f in fs:
            if len(f.verts) == 4:
                f.smooth = True

    def sweep(s, prof, slot, y0, y1, mode, hint, closed=False):
        """prof: [(x,z)] extruido de y0 a y1. hint: vector o funcion (xm,zm)->vector para orientar normales."""
        n = len(prof)
        segs = n if closed else n - 1
        for j in range(segs):
            (xa, za), (xb, zb) = prof[j], prof[(j + 1) % n]
            h = hint((xa + xb) / 2, (za + zb) / 2) if callable(hint) else hint
            s.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], slot, mode, h)

    def cap(s, prof, y, slot, mode, hint):
        s.face([(x, y, z) for x, z in prof], slot, mode, hint)

    # ---- UV y cierre
    def build(s):
        uvl = s.bm.loops.layers.uv.new("UVMap")
        for f in s.bm.faces:
            f.normal_update()
            n = f.normal; m = f[s.mode]
            for l in f.loops:
                p = l.vert.co
                if m >= PALCELL:
                    c = m - PALCELL; r_, k = divmod(c, 8)
                    l[uvl].uv = ((k + 0.5) / 8, 1 - (r_ + 0.5) / 4)
                    continue
                t = MODES[m]
                if t[0] == 'xy':
                    l[uvl].uv = (p.x / t[1], p.y / t[1])
                elif t[0] == 'line':
                    l[uvl].uv = (p.y / 4.0, (p.x - t[1]) / (t[2] - t[1]))
                else:
                    ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                    uv = (p.x, p.y) if (az >= ax and az >= ay) else (p.x, p.z) if ay >= ax else (p.y, p.z)
                    l[uvl].uv = (uv[0] / t[1], uv[1] / t[1])
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=1e-5)
        me = bpy.data.meshes.new(s.name)
        s.bm.to_mesh(me); s.bm.free()
        ob = bpy.data.objects.new(s.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for sl in s.slots:
            me.materials.append(ML.get_mat(sl))
        return ob


# ------------------------------------------------------------------ piezas
def acot_ext_old():
    g = G("SM_Acotamiento_Ext_4m"); sl = 0.03
    z = lambda x: -sl * x
    A_, LB, GR = "M_MA_Acotamiento", "M_MA_Linea_Blanca", "M_MA_Grava"
    up = (0, 0, 1)
    # linea de orilla (0.15 m, 2 mm arriba) y asfalto
    g.face([(0, 0, z(0) + .002), (0.15, 0, z(.15) + .002), (0.15, L, z(.15) + .002), (0, L, z(0) + .002)], LB, 3, up)
    g.face([(0, 0, z(0)), (0.30, 0, z(.3)), (0.30, L, z(.3)), (0, L, z(0))], A_, 1, up)
    g.face([(0.90, 0, z(.9)), (2.5, 0, z(2.5)), (2.5, L, z(2.5)), (0.90, L, z(.9))], A_, 1, up)
    # bandas sonoras: surcos transversales cada 0.25 m (0.13 de ancho, 12 mm de profundidad)
    x0, x1, dep = 0.30, 0.90, 0.012
    edges = [0.0]
    for i in range(16):
        edges += [i * 0.25 + 0.06, i * 0.25 + 0.19]
    edges.append(L)
    for k in range(0, len(edges) - 1, 2):                      # crestas
        a, b = edges[k], edges[k + 1]
        if b - a > 1e-6:
            g.face([(x0, a, z(x0)), (x1, a, z(x1)), (x1, b, z(x1)), (x0, b, z(x0))], A_, 1, up)
    for i in range(16):
        a, b = i * 0.25 + 0.06, i * 0.25 + 0.19
        g.face([(x0, a, z(x0) - dep), (x1, a, z(x1) - dep), (x1, b, z(x1) - dep), (x0, b, z(x0) - dep)], A_, 1, up)
        g.face([(x0, a, z(x0)), (x1, a, z(x1)), (x1, a, z(x1) - dep), (x0, a, z(x0) - dep)], A_, 1, (0, 1, 0))
        g.face([(x0, b, z(x0)), (x1, b, z(x1)), (x1, b, z(x1) - dep), (x0, b, z(x0) - dep)], A_, 1, (0, -1, 0))
        g.face([(x0, a, z(x0)), (x0, b, z(x0)), (x0, b, z(x0) - dep), (x0, a, z(x0) - dep)], A_, 1, (-1, 0, 0))
        g.face([(x1, a, z(x1)), (x1, b, z(x1)), (x1, b, z(x1) - dep), (x1, a, z(x1) - dep)], A_, 1, (1, 0, 0))
    # canto del pavimento y bordo de grava/tierra
    g.face([(2.5, 0, z(2.5)), (2.5, L, z(2.5)), (2.5, L, -0.125), (2.5, 0, -0.125)], A_, 1, (1, 0, 0))
    berm = [(2.5, -0.125), (2.62, -0.10), (3.0, -0.085), (3.5, -0.13), (4.0, -0.30), (4.6, -0.75)]
    g.sweep(berm, GR, 0, L, 2, up)
    return g


def acot_int_old():
    g = G("SM_Acotamiento_Int_4m"); sl = 0.02
    z = lambda x: -sl * x
    up = (0, 0, 1)
    g.face([(0, 0, z(0) + .002), (0.15, 0, z(.15) + .002), (0.15, L, z(.15) + .002), (0, L, z(0) + .002)], "M_MA_Linea_Amarilla", 3, up)
    g.face([(0, 0, z(0)), (1.0, 0, z(1.0)), (1.0, L, z(1.0)), (0, L, z(0))], "M_MA_Acotamiento", 1, up)
    g.face([(1.0, 0, z(1.0)), (1.0, L, z(1.0)), (1.0, L, -0.06), (1.0, 0, -0.06)], "M_MA_Acotamiento", 1, (1, 0, 0))
    return g


_K = 0.90 / 0.84                                  # altura real de la barrera: 0.90 m (BITACORA_A, anchos reales)
NJ = [(x, z * _K) for x, z in [(-0.30, 0), (0.30, 0), (0.30, 0.08), (0.215, 0.33), (0.095, 0.80), (0.05, 0.84), (-0.05, 0.84), (-0.095, 0.80), (-0.215, 0.33), (-0.30, 0.08)]]


def barrera(name, pantalla=False):
    g = G(name)
    cz = 0.45
    hint = lambda xm, zm: (xm, 0, zm - cz)
    inset = lambda k: [(x * k, cz + (z - cz) * k) for x, z in NJ]
    rings = [(0.0, inset(0.975)), (0.012, NJ), (L - 0.012, NJ), (L, inset(0.975))]
    for (ya, pa), (yb, pb) in zip(rings, rings[1:]):
        n = len(pa)
        for j in range(n):
            (xa, za), (xb, zb) = pa[j], pa[(j + 1) % n]
            (xc, zc), (xd, zd) = pb[(j + 1) % n], pb[j]
            g.face([(xa, ya, za), (xb, ya, zb), (xc, yb, zc), (xd, yb, zd)], "M_MA_Concreto", 0, hint((xa + xb) / 2, (za + zb) / 2))
    g.cap(rings[0][1], 0.0, "M_MA_Concreto", 0, (0, -1, 0)); g.cap(rings[-1][1], L, "M_MA_Concreto", 0, (0, 1, 0))
    if pantalla:
        for i in range(12):
            y = (i + 0.5) * L / 12
            g.box((0, y, 1.28), (0.30, 0.012, 0.66), rot=(0, 0, 42))
        for zz in (0.96, 1.62):
            g.box((0, L / 2, zz), (0.035, L, 0.03))
        for y in (0.5, 2.0, 3.5):
            g.box((0, y, 1.26), (0.05, 0.05, 0.72))
    return g


def curb_loop(cx_out, w=0.18, h=0.20):
    xo, xi = cx_out, cx_out - w
    return [(xo, 0), (xo, h), (xo - 0.02, h + 0.02), (xi + 0.02, h + 0.02), (xi, h), (xi, 0)]


def jardinera(name, W, crown):
    g = G(name)
    for sgn in (1, -1):
        prof = [(sgn * x, z) for x, z in curb_loop(W / 2)]
        c = (sgn * (W / 2 - 0.09), 0.11)
        g.sweep(prof, "M_MA_Concreto", 0, L, 0, lambda xm, zm, c=c: (xm - c[0], 0, zm - c[1]), closed=True)
    iw = W / 2 - 0.18
    soil = [(-iw, 0.19), (-iw * 0.65, 0.19 + (crown - 0.19) * 0.45), (-iw * 0.3, 0.19 + (crown - 0.19) * 0.85), (0, crown), (iw * 0.3, 0.19 + (crown - 0.19) * 0.85), (iw * 0.65, 0.19 + (crown - 0.19) * 0.45), (iw, 0.19)]
    g.sweep(soil, "M_MA_Pasto", 0, L, 2, (0, 0, 1))
    return g


def jardinera_remate():
    g = G("SM_Camellon_Jardinera_Remate")
    W, N = 2.0, 16
    Rc = W / 2 - 0.09
    off = [(0.09, 0), (0.09, 0.20), (0.07, 0.22), (-0.07, 0.22), (-0.09, 0.20), (-0.09, 0)]
    pt = lambda th, o, z: (math.cos(th) * (Rc + o), math.sin(th) * (Rc + o), z)
    for i in range(N):
        ta, tb = math.pi * i / N, math.pi * (i + 1) / N
        for j in range(len(off)):
            (oa, za), (ob_, zb) = off[j], off[(j + 1) % len(off)]
            hz = ((oa + ob_) / 2, (za + zb) / 2 - 0.11)
            mid = (ta + tb) / 2
            hint = (math.cos(mid) * hz[0], math.sin(mid) * hz[0], hz[1])
            g.face([pt(ta, oa, za), pt(tb, oa, za), pt(tb, ob_, zb), pt(ta, ob_, zb)], "M_MA_Concreto", 0, hint, smooth=False)
    rings = [(0.82, 0.17), (0.41, 0.2325), (0.0, 0.27)]
    for i in range(N):
        ta, tb = math.pi * i / N, math.pi * (i + 1) / N
        P = lambda th, r, z: (math.cos(th) * r, math.sin(th) * r, z)
        g.face([P(ta, 0.82, 0.17), P(tb, 0.82, 0.17), P(tb, 0.41, 0.2325), P(ta, 0.41, 0.2325)], "M_MA_Pasto", 2, (0, 0, 1))
        g.face([P(ta, 0.41, 0.2325), P(tb, 0.41, 0.2325), (0, 0, 0.27)], "M_MA_Pasto", 2, (0, 0, 1))
    return g


def guarnicion():
    g = G("SM_Guarnicion_4m")
    prof = [(0, 0), (0, 0.15), (0.02, 0.17), (0.17, 0.17), (0.20, 0.15), (0.20, 0)]
    c = (0.10, 0.08)
    g.sweep(prof, "M_MA_Concreto", 0, L, 0, lambda xm, zm: (xm - c[0], 0, zm - c[1]), closed=True)
    return g


def delineador(name, refl):
    g = G(name)
    g.cyl((0, 0, 0.55), 0.045, 1.10, seg=8, cell=18)
    g.cyl((0, 0, 0.075), 0.048, 0.15, seg=8, cell=11)
    g.cyl((0, 0, 0.86), 0.0475, 0.12, seg=8, cell=11)
    g.box((0, -0.049, 0.95), (0.065, 0.012, 0.15), slot="M_MA_Paleta", mode=PALCELL + refl)
    return g


def wob(y, k, ph):
    """Ruido periodico en y (periodo 4.0 m): los modulos empatan sin costura."""
    return (math.sin(2 * math.pi * (2 * y / L) + ph) * 0.5 + math.sin(2 * math.pi * (3 * y / L) + ph * 2.3) * 0.3
            + math.sin(2 * math.pi * (5 * y / L) + ph * 0.7) * 0.2) * k


def acot_ext():
    """x=0: CENTRO de la linea blanca de orilla (A: a +-8.2). Pavimento hasta x=3.1 (acotamiento 3.1 m), talud 1.6 m con 0.9 m de caida."""
    g = G("SM_Acotamiento_Ext_4m")
    z = lambda x: -0.004 - 0.03 * x
    A_, LB, GR, TL = "M_MA_Acotamiento", "M_MA_Linea_Blanca", "M_MA_Grava", "M_MA_Talud"
    up = (0, 0, 1)
    g.face([(-0.075, 0, z(0) + .002), (0.075, 0, z(0) + .002), (0.075, L, z(0) + .002), (-0.075, L, z(0) + .002)], LB, 3, up)
    xs = [(-0.075, 0.30)]
    g.face([(-0.075, 0, z(-.075)), (0.30, 0, z(.3)), (0.30, L, z(.3)), (-0.075, L, z(-.075))], A_, 1, up)
    g.face([(0.90, 0, z(.9)), (3.10, 0, z(3.1)), (3.10, L, z(3.1)), (0.90, L, z(.9))], A_, 1, up)
    x0, x1, dep = 0.30, 0.90, 0.012                                   # banda sonora
    edges = [0.0]
    for i in range(16):
        edges += [i * 0.25 + 0.06, i * 0.25 + 0.19]
    edges.append(L)
    for k in range(0, len(edges) - 1, 2):
        a, b = edges[k], edges[k + 1]
        if b - a > 1e-6:
            g.face([(x0, a, z(x0)), (x1, a, z(x1)), (x1, b, z(x1)), (x0, b, z(x0))], A_, 1, up)
    for i in range(16):
        a, b = i * 0.25 + 0.06, i * 0.25 + 0.19
        g.face([(x0, a, z(x0) - dep), (x1, a, z(x1) - dep), (x1, b, z(x1) - dep), (x0, b, z(x0) - dep)], A_, 1, up)
        g.face([(x0, a, z(x0)), (x1, a, z(x1)), (x1, a, z(x1) - dep), (x0, a, z(x0) - dep)], A_, 1, (0, 1, 0))
        g.face([(x0, b, z(x0)), (x1, b, z(x1)), (x1, b, z(x1) - dep), (x0, b, z(x0) - dep)], A_, 1, (0, -1, 0))
        g.face([(x0, a, z(x0)), (x0, b, z(x0)), (x0, b, z(x0) - dep), (x0, a, z(x0) - dep)], A_, 1, (-1, 0, 0))
        g.face([(x1, a, z(x1)), (x1, b, z(x1)), (x1, b, z(x1) - dep), (x1, a, z(x1) - dep)], A_, 1, (1, 0, 0))
    # talud: perfil con hombro redondeado y borde de pie irregular (ruido periodico), grava arriba y pasto seco abajo
    prof = [(3.10, z(3.1), 0.0), (3.17, -0.145, 0.0), (3.55, -0.21, 0.010), (3.95, -0.44, 0.030), (4.35, -0.70, 0.060), (4.70, -0.90, 0.090), (5.25, -0.955, 0.12)]
    NY = 32
    rows = []
    for j in range(NY + 1):
        y = L * j / NY
        r = []
        for k, (x, zz, amp) in enumerate(prof):
            if j == NY:
                y_ = 0.0
            else:
                y_ = y
            r.append((x + wob(y_, amp, 0.9 * k) * 1.8, zz + wob(y_, amp * 0.5, 1.7 * k + 0.4) * 0.6 if k > 1 else zz))
        rows.append(r)
    for j in range(NY):
        ya, yb = L * j / NY, L * (j + 1) / NY
        for k in range(len(prof) - 1):
            (xa, za), (xb, zb) = rows[j][k], rows[j][k + 1]
            (xc, zc), (xd, zd) = rows[j + 1][k + 1], rows[j + 1][k]
            slot, mode = (GR, 0) if k < 2 else (TL, 5)
            g.face([(xa, ya, za), (xb, ya, zb), (xc, yb, zc), (xd, yb, zd)], slot, mode, up)
    return g


def acot_int():
    """x=0: centro de la linea amarilla (A: a +-0.85 del eje). x crece HACIA la barrera. La barrera (0.6 m) queda con su cara en x=0.55."""
    g = G("SM_Acotamiento_Int_4m")
    up = (0, 0, 1)
    g.face([(-0.075, 0, -0.002 + .003), (0.075, 0, -0.002 + .003), (0.075, L, -0.002 + .003), (-0.075, L, -0.002 + .003)], "M_MA_Linea_Amarilla", 3, up)
    g.face([(-0.075, 0, -0.004), (0.60, 0, -0.004), (0.60, L, -0.004), (-0.075, L, -0.004)], "M_MA_Acotamiento", 1, up)
    return g


JOBS = [
    (acot_ext, 3, 'y'), (acot_int, 3, 'y'),
    (lambda: barrera("SM_Camellon_Barrera_Concreto_4m"), 3, 'y'),
    (lambda: barrera("SM_Camellon_Barrera_Antideslumbrante_4m", True), 3, 'y'),
    (lambda: jardinera("SM_Camellon_Jardinera_4m", 2.0, 0.24), 3, 'y'),
    (lambda: jardinera("SM_Camellon_Jardinera_Ancho_4m", 4.0, 0.26), 3, 'y'),
    (lambda: jardinera("SM_Camellon_Jardinera_Masaryk_4m", 2.61, 0.25), 3, 'y'),
    (jardinera_remate, 1, 'y'),
    (guarnicion, 3, 'y'),
    (lambda: delineador("SM_Poste_Delineador_Blanco", 10), 1, 'y'),
    (lambda: delineador("SM_Poste_Delineador_Ambar", 20), 1, 'y'),
]


def export(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{ob.name}.fbx", use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    vs = [v.co for v in ob.data.vertices]
    mn = Vector((min(v[i] for v in vs) for i in range(3))); mx = Vector((max(v[i] for v in vs) for i in range(3)))
    bm = bmesh.new(); bm.from_mesh(ob.data)
    tris = len(bmesh.ops.triangulate(bm, faces=bm.faces[:])['faces']); bm.free()
    d = mx - mn
    INFO[ob.name] = dict(x_min=round(mn.x, 3), x_max=round(mx.x, 3), y_min=round(mn.y, 3), y_max=round(mx.y, 3), z_min=round(mn.z, 3), z_max=round(mx.z, 3),
                         tris=tris, slots=[m.name for m in ob.data.materials])
    print(f"[OK] {ob.name}: x {mn.x:.2f}..{mx.x:.2f}  y {mn.y:.2f}..{mx.y:.2f}  z {mn.z:.2f}..{mx.z:.2f}  {tris} tris  {INFO[ob.name]['slots']}")
    return mn, mx


def preview(ob, mn, mx, tiles):
    sc = bpy.context.scene
    for k in range(1, tiles):                       # copias para ver el empalme de modulos
        c = ob.copy(); sc.collection.objects.link(c); c.location = (0, L * k, 0)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.9 if ob.name.startswith("SM_Acot") else -0.01))
    gnd = bpy.context.active_object
    gm = bpy.data.materials.new("suelo"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.16, 0.12, 0.09, 1)
    gnd.data.materials.append(gm)
    ML.sun_world(sc, elev=36, azim=-60, energy=4.0, strength=0.5)
    ML.render_setup(sc, 1000, 640, 48, exposure=-1.1)
    ext = Vector(((mx - mn).x, (mx - mn).y * tiles, (mx - mn).z))
    ctr = Vector(((mx.x + mn.x) / 2, (mn.y + L * (tiles - 1) + mx.y) / 2 if tiles > 1 else (mn.y + mx.y) / 2, (mx.z + mn.z) / 2))
    cam = bpy.data.cameras.new("c"); cam.lens = 35
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    size = max(ext.x * 1.3, ext.y * 0.9, ext.z * 1.5, 1.2)
    az, el = math.radians(-35), math.radians(24)
    co.location = ctr + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * size * 1.9
    ML.look_at(co, ctr)
    sc.camera = co
    sc.render.filepath = f"{PRE}/{ob.name}.png"
    bpy.ops.render.render(write_still=True)


for job, tiles, _ in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    g = job()
    if ONLY and ONLY not in g.name:
        g.bm.free(); continue
    ob = g.build()
    mn, mx = export(ob)
    preview(ob, mn, mx, tiles)
json.dump(INFO, open(f"{OUT}/_medidas_carretera{'_' + ONLY if ONLY else ''}.json", "w"), indent=1, ensure_ascii=False)
print("LISTO")

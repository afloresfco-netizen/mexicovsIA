"""Mallas del lote 01 (Claude B, PC-2). Uso:
blender -b --python mallas_lote01.py -- <carpeta_salida>
Metros, +Z arriba, pivote en la base (z=0, centrado en X/Y salvo que se indique), sin materiales.
"""
import sys, math, json
import bpy, bmesh
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
INFO = {}


# ---------------------------------------------------------------- utilidades
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0


def new_bm():
    return bmesh.new()


def box(bm, cx, cy, z0, sx, sy, sz):
    """Caja con centro XY (cx,cy), base en z0, tamano sx,sy,sz."""
    m = Matrix.Translation((cx, cy, z0 + sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def cyl(bm, cx, cy, z0, r, h, seg=12, r2=None):
    m = Matrix.Translation((cx, cy, z0 + h / 2))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r, radius2=(r if r2 is None else r2), depth=h, matrix=m)


def tube(bm, pts, r, seg=6):
    """Tubo a lo largo de una polilinea (cables)."""
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        if i == 0:
            t = Vector(pts[1]) - p
        elif i == len(pts) - 1:
            t = p - Vector(pts[i - 1])
        else:
            t = Vector(pts[i + 1]) - Vector(pts[i - 1])
        t.normalize()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        a = t.cross(up).normalized()
        b = t.cross(a).normalized()
        ring = [bm.verts.new(p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r)
                for k in range(seg)]
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def finish(bm, name, uv_planar=None):
    """Convierte bmesh a objeto, normales afuera, triangula para contar."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tri_count(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n = len(bmesh.ops.triangulate(bm, faces=bm.faces[:])['faces'])
    bm.free()
    return n


def uv_box_project(ob, scale=1.0):
    """UV por proyeccion de caja (cm de mundo), util para texturas tileables en UE."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
            l[uv].uv = (u * scale, v * scale)
    bm.to_mesh(ob.data)
    bm.free()


def export(name, objs, notas, uv_box=False):
    for o in objs:
        if uv_box:
            uv_box_project(o)
        o.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    tris = 0
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in objs:
        o.select_set(True)
        tris += tri_count(o)
        for v in o.data.vertices:
            mn = Vector((min(mn[i], v.co[i]) for i in range(3)))
            mx = Vector((max(mx[i], v.co[i]) for i in range(3)))
    path = f"{OUT}/{name}.fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'},
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Y', axis_up='Z', use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False,
                             path_mode='STRIP', use_custom_props=False)
    d = mx - mn
    INFO[name] = dict(ancho_x=round(d.x, 2), fondo_y=round(d.y, 2), alto_z=round(d.z, 2),
                      tris=tris, objetos=[o.name for o in objs], notas=notas,
                      z_min=round(mn.z, 3))
    print(f"[OK] {name}: {d.x:.2f} x {d.y:.2f} x {d.z:.2f} m, {tris} tris")


def catenaria(p0, p1, sag, n=10):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
        pts.append((x, y, z))
    return pts


# ---------------------------------------------------------------- senales verdes
def senal_poste_simple():
    reset()
    bm = new_bm()
    # dos postes tubulares (0.114 m diam), panel 2.4 x 1.2 m, borde con relieve
    for x in (-0.8, 0.8):
        cyl(bm, x, 0, 0, 0.057, 3.6, seg=10)
    box(bm, 0, 0.0, 2.2, 2.4, 0.03, 1.2)            # panel
    box(bm, 0, 0.02, 2.2, 2.4, 0.015, 0.04)         # borde inf
    box(bm, 0, 0.02, 3.36, 2.4, 0.015, 0.04)        # borde sup
    box(bm, -1.18, 0.02, 2.2, 0.04, 0.015, 1.2)     # borde izq
    box(bm, 1.18, 0.02, 2.2, 0.04, 0.015, 1.2)      # borde der
    for x in (-0.8, 0.8):                           # abrazaderas
        for z in (2.45, 3.1):
            box(bm, x, -0.045, z, 0.12, 0.03, 0.06)
    ob = finish(bm, "SM_senal_verde_poste")
    export("SM_senal_verde_poste", [ob],
           "Senal informativa verde en 2 postes. Cara del letrero hacia +Y. Panel 2.40x1.20 m, base del panel a 2.20 m (norma SCT/SICT: >=2.0 m).")


def senal_portico():
    reset()
    bm = new_bm()
    span = 13.0
    h = 6.2
    for x in (-span / 2, span / 2):
        cyl(bm, x, 0, 0, 0.22, h, seg=12, r2=0.18)
        box(bm, x, 0, 0, 0.9, 0.9, 0.25)            # zapata visible
    # viga celosia simplificada: dos cuerdas + diagonales
    for z in (h - 0.7, h - 0.05):
        box(bm, 0, 0, z, span + 0.4, 0.14, 0.14)
    n = 26
    for i in range(n):
        x0 = -span / 2 + span * i / n
        x1 = -span / 2 + span * (i + 1) / n
        a = (x0, 0, h - 0.7 if i % 2 == 0 else h - 0.05)
        b = (x1, 0, h - 0.05 if i % 2 == 0 else h - 0.7)
        tube(bm, [a, b], 0.04, seg=4)
    # panel principal 5.0 x 2.4 m colgado debajo de la viga, bordes en relieve
    box(bm, -1.9, 0.12, h - 3.2, 5.0, 0.04, 2.4)
    box(bm, -1.9, 0.145, h - 3.2, 5.0, 0.012, 0.05)
    box(bm, -1.9, 0.145, h - 0.85, 5.0, 0.012, 0.05)
    for x in (-4.4, -1.9, 0.6):
        box(bm, x, 0.0, h - 1.05, 0.08, 0.1, 0.35)  # tirantes
    # panel secundario 3.0 x 1.8
    box(bm, 3.0, 0.12, h - 2.55, 3.0, 0.04, 1.8)
    for x in (2.1, 3.9):
        box(bm, x, 0.0, h - 0.8, 0.08, 0.1, 0.3)
    ob = finish(bm, "SM_senal_verde_portico")
    export("SM_senal_verde_portico", [ob],
           "Portico de autopista, claro 13 m entre ejes de columnas, gabarito libre ~5.5 m. Cara de los letreros hacia +Y. Dos paneles (5.0x2.4 y 3.0x1.8 m).")


def senal_brazo_largo():
    reset()
    bm = new_bm()
    cyl(bm, 0, 0, 0, 0.2, 7.5, seg=12, r2=0.14)
    box(bm, 0, 0, 0, 0.8, 0.8, 0.22)
    # brazo en voladizo hacia +X
    tube(bm, [(0.1, 0, 7.0), (5.5, 0, 7.0)], 0.1, seg=8)
    tube(bm, [(0.1, 0, 6.4), (4.0, 0, 7.0)], 0.05, seg=6)
    box(bm, 3.0, 0.1, 4.4, 4.0, 0.04, 2.2)          # panel
    for x in (1.5, 4.5):
        box(bm, x, 0, 6.55, 0.08, 0.1, 0.45)
    ob = finish(bm, "SM_senal_verde_brazo")
    export("SM_senal_verde_brazo", [ob],
           "Senal verde de brazo en voladizo hacia +X (sobre el carril). Panel 4.0x2.2 m cara hacia +Y, poste 7.5 m.")


# ---------------------------------------------------------------- postes con cables
def poste_cables():
    reset()
    bm = new_bm()
    VANO = 25.0
    H = 10.0
    cyl(bm, 0, 0, 0, 0.18, H, seg=10, r2=0.11)       # poste de concreto troncococnico
    box(bm, 0, 0, 0, 0.5, 0.5, 0.12)                 # basamento
    # cruceta de acero con 3 fases + neutro
    box(bm, 0, 0, H - 0.5, 2.2, 0.1, 0.1)
    box(bm, 0, 0, H - 0.78, 0.1, 0.1, 0.35)
    fases = [(-1.0, 0, H - 0.2), (0.0, 0, H + 0.05), (1.0, 0, H - 0.2)]
    for (x, y, z) in fases:
        cyl(bm, x, y, H - 0.42 if abs(x) > 0.5 else H - 0.12, 0.04, 0.22, seg=6)   # aislador pin
    # transformador pequeno
    cyl(bm, 0.45, 0.28, H - 2.6, 0.2, 0.55, seg=10)
    box(bm, 0.0, 0.14, H - 2.6, 0.12, 0.12, 0.55)
    # cables a poste siguiente (VANO m hacia +X) con flecha
    for (x, y, z) in fases:
        tube(bm, catenaria((x, y, z + 0.0), (x + VANO, y, z), 0.45, n=12), 0.012, seg=5)
    # neutro/retenida inferior
    tube(bm, catenaria((0.0, 0.1, H - 1.6), (VANO, 0.1, H - 1.6), 0.4, n=12), 0.012, seg=5)
    # acometida a casa (cable de baja) hacia -Y
    tube(bm, catenaria((0.0, 0.1, H - 1.9), (0.0, -9.0, H - 5.0), 0.3, n=8), 0.008, seg=4)
    ob = finish(bm, "SM_poste_cables")
    export("SM_poste_cables", [ob],
           f"Poste de concreto 10 m con cruceta, aisladores, transformador y cables hacia el SIGUIENTE poste a +{VANO:.0f} m en X (repetir cada 25 m rotando la copia). Acometida a -Y 9 m. El pivote es la base del poste.")


def poste_telefono_madera():
    reset()
    bm = new_bm()
    H = 8.0
    cyl(bm, 0, 0, 0, 0.14, H, seg=8, r2=0.1)
    box(bm, 0, 0, H - 0.45, 1.5, 0.08, 0.08)
    box(bm, 0, 0, H - 1.0, 1.1, 0.08, 0.08)
    for x in (-0.65, -0.2, 0.2, 0.65):
        cyl(bm, x, 0, H - 0.37, 0.025, 0.12, seg=5)
    for x in (-0.5, 0.5):
        cyl(bm, x, 0, H - 0.92, 0.025, 0.12, seg=5)
    for x in (-0.65, -0.2, 0.2, 0.65):
        tube(bm, catenaria((x, 0, H - 0.3), (x + 20.0, 0, H - 0.3), 0.35, n=10), 0.008, seg=4)
    for x in (-0.5, 0.5):
        tube(bm, catenaria((x, 0, H - 0.85), (x + 20.0, 0, H - 0.85), 0.5, n=10), 0.01, seg=4)
    # madeja de cables colgados (tipico de ciudad)
    tube(bm, catenaria((0.1, 0.1, H - 1.9), (0.1, 0.1 + 0.0, H - 2.6), 0.0, n=2), 0.03, seg=5)
    ob = finish(bm, "SM_poste_cables_vano20")
    export("SM_poste_cables_vano20", [ob],
           "Poste de madera 8 m (calle de barrio), 4+2 cables hacia el siguiente poste a +20 m en X.")


# ---------------------------------------------------------------- bardas
def barda_block():
    reset()
    bm = new_bm()
    L = 3.0
    # modulo de 3 m: pilastra en x=0, muro entre pilastras, cerquita de remate
    box(bm, 0.0, 0, 0, 0.3, 0.3, 2.5)                  # pilastra
    box(bm, 0.0, 0, 2.5, 0.38, 0.38, 0.08)             # capitel
    box(bm, L / 2, 0, 0, L - 0.3, 0.2, 2.3)            # muro
    box(bm, L / 2, 0, 2.3, L - 0.2, 0.26, 0.08)        # cornisa de remate
    box(bm, L / 2, 0, 0, L - 0.3, 0.24, 0.15)          # zoclo
    # hiladas de tabique en relieve minimo (juntas)
    for i in range(1, 8):
        box(bm, L / 2, 0.101, 0.15 + i * 0.28, L - 0.3, 0.012, 0.012)
    ob = finish(bm, "SM_barda_block")
    export("SM_barda_block", [ob],
           "Barda de tabique/block 3.0 m de modulo, 2.58 m de alto con pilastra en x=0 (pivote en el eje de la pilastra). Repetir cada 3.0 m en X. UV de caja en metros (tileable).",
           uv_box=True)


def barda_reja():
    reset()
    bm = new_bm()
    L = 3.0
    box(bm, 0, 0, 0, 0.28, 0.28, 2.4)
    box(bm, 0, 0, 2.4, 0.34, 0.34, 0.07)
    box(bm, L / 2, 0, 0, L - 0.28, 0.22, 0.7)          # base de muro
    box(bm, L / 2, 0, 0.7, L - 0.2, 0.26, 0.06)
    # reja vertical
    n = 14
    for i in range(n):
        x = 0.14 + (L - 0.28) * (i + 0.5) / n
        box(bm, x, 0, 0.76, 0.025, 0.025, 1.6)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=4, radius1=0.022, radius2=0.0,
                              depth=0.09, matrix=Matrix.Translation((x, 0, 2.4 + 0.045 - 0.04)))
    for z in (0.8, 2.2):
        box(bm, L / 2, 0, z, L - 0.28, 0.03, 0.04)
    ob = finish(bm, "SM_barda_reja")
    export("SM_barda_reja", [ob],
           "Barda con base de mamposteria 0.76 m y reja de herreria hasta 2.4 m. Modulo de 3.0 m, pilastra en x=0.",
           uv_box=True)


def barda_baja_jardin():
    reset()
    bm = new_bm()
    L = 3.0
    box(bm, 0, 0, 0, 0.25, 0.25, 1.15)
    box(bm, 0, 0, 1.15, 0.31, 0.31, 0.06)
    box(bm, L / 2, 0, 0, L - 0.25, 0.18, 1.0)
    box(bm, L / 2, 0, 1.0, L - 0.2, 0.24, 0.07)
    ob = finish(bm, "SM_barda_baja")
    export("SM_barda_baja", [ob], "Barda baja de 1.2 m (casas/jardines), modulo 3.0 m, pilastra en x=0.", uv_box=True)


def barda_esquina():
    reset()
    bm = new_bm()
    box(bm, 0, 0, 0, 0.34, 0.34, 2.55)
    box(bm, 0, 0, 2.55, 0.42, 0.42, 0.1)
    ob = finish(bm, "SM_barda_pilar_esquina")
    export("SM_barda_pilar_esquina", [ob], "Pilar de esquina/remate de bardas, 2.65 m de alto, 0.34 m de lado.", uv_box=True)


# ---------------------------------------------------------------- espectaculares
def espectacular_monopolo():
    reset()
    bm = new_bm()
    H = 15.0
    cyl(bm, 0, 0, 0, 0.45, H, seg=14, r2=0.3)
    cyl(bm, 0, 0, 0, 0.7, 0.35, seg=14)               # base
    # marco 12.9 x 7.3 m, cara 12.0 x 6.0 (relacion 2:1) al frente (+Y)
    W, Hc = 12.0, 6.0
    z0 = 11.0
    marco = new_bm()
    box(marco, 0, 0.0, z0, W + 0.5, 0.45, 0.3)            # viga inferior
    box(marco, 0, 0.0, z0 + Hc + 0.3, W + 0.5, 0.45, 0.3)  # viga superior
    box(marco, -(W / 2 + 0.1), 0, z0, 0.3, 0.45, Hc + 0.6)
    box(marco, (W / 2 + 0.1), 0, z0, 0.3, 0.45, Hc + 0.6)
    for x in (-3.0, 0.0, 3.0):
        box(marco, x, -0.15, z0, 0.18, 0.2, Hc + 0.6)     # refuerzos traseros
    # pasarela y barandal
    box(marco, 0, -0.55, z0 - 0.05, W, 0.7, 0.06)
    for i in range(13):
        box(marco, -W / 2 + i * W / 12, -0.88, z0 - 0.05, 0.04, 0.04, 1.0)
    box(marco, 0, -0.88, z0 + 0.95, W, 0.04, 0.04)
    # luminarias
    for x in (-4.5, -1.5, 1.5, 4.5):
        tube(marco, [(x, 0.3, z0 + Hc + 0.6), (x, 0.9, z0 + Hc + 0.8)], 0.03, seg=5)
        box(marco, x, 1.0, z0 + Hc + 0.7, 0.35, 0.18, 0.12)
    # brazo hacia el monopolo
    box(marco, 0, -0.35, z0 + Hc / 2 - 0.2, 0.5, 0.7, 0.4)
    # escalera marina
    for i in range(24):
        box(marco, 0.0, 0.0, 0.4 + i * 0.4, 0.4, 0.05, 0.03)
    bm.from_mesh  # noqa
    # unir marco a bm
    me_tmp = bpy.data.meshes.new("tmp")
    marco.to_mesh(me_tmp)
    marco.free()
    bm.from_mesh(me_tmp)
    bpy.data.meshes.remove(me_tmp)
    estructura = finish(bm, "SM_espectacular_estructura")

    # cara publicitaria: un cuadrilatero con UV 0..1 (sin material)
    cara = new_bm()
    uv = cara.loops.layers.uv.new("UVMap")
    y = 0.24
    pts = [(-W / 2, y, z0 + 0.3), (W / 2, y, z0 + 0.3), (W / 2, y, z0 + 0.3 + Hc), (-W / 2, y, z0 + 0.3 + Hc)]
    vs = [cara.verts.new(p) for p in pts]
    f = cara.faces.new(vs[::-1] if False else vs)
    f.normal_flip() if False else None
    for l, (u, v) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uv].uv = (u, v)
    # normal debe apuntar a +Y
    cara.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    me = bpy.data.meshes.new("Cara_publicidad")
    cara.to_mesh(me)
    cara.free()
    cara_ob = bpy.data.objects.new("Cara_publicidad", me)
    bpy.context.scene.collection.objects.link(cara_ob)
    export("SM_espectacular_monopolo", [estructura, cara_ob],
           "Espectacular de monopolo con poste de 15 m (cara a 11.3-17.3 m de altura), cara 12.0x6.0 m (2:1) hacia +Y. Dos mallas: 'SM_espectacular_estructura' y 'Cara_publicidad' (un plano con UV 0-1, para asignar la textura de la marca ficticia).")


def espectacular_azotea():
    reset()
    bm = new_bm()
    W, Hc = 9.6, 4.2                # cara 9.6x4.2 m
    for x in (-3.5, 0, 3.5):
        box(bm, x, 0, 0, 0.3, 0.3, 4.5 + 0.9)
        box(bm, x, -1.0, 0, 0.12, 0.12, 0.0001) if False else None
        tube(bm, [(x, -0.1, 0.4), (x, -2.0, 0.0 + 0.0)], 0.06, seg=6)   # contrafuerte trasero
    z0 = 1.6
    box(bm, 0, 0, z0, W + 0.4, 0.3, 0.2)
    box(bm, 0, 0, z0 + Hc + 0.2, W + 0.4, 0.3, 0.2)
    box(bm, -(W / 2 + 0.1), 0, z0, 0.2, 0.3, Hc + 0.4)
    box(bm, (W / 2 + 0.1), 0, z0, 0.2, 0.3, Hc + 0.4)
    for x in (-3.0, 3.0):
        tube(bm, [(x, 0.2, z0 + Hc + 0.5), (x, 0.9, z0 + Hc + 0.7)], 0.025, seg=5)
        box(bm, x, 0.95, z0 + Hc + 0.6, 0.3, 0.15, 0.1)
    box(bm, 0, 0, 0, 8.0, 0.12, 0.12)    # base/solera
    estructura = finish(bm, "SM_espectacular_estructura")
    cara = bmesh.new()
    uv = cara.loops.layers.uv.new("UVMap")
    y = 0.16
    vs = [cara.verts.new(p) for p in [(-W / 2, y, z0 + 0.2), (W / 2, y, z0 + 0.2),
                                      (W / 2, y, z0 + 0.2 + Hc), (-W / 2, y, z0 + 0.2 + Hc)]]
    f = cara.faces.new(vs)
    for l, (u, v) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uv].uv = (u, v)
    cara.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    me = bpy.data.meshes.new("Cara_publicidad")
    cara.to_mesh(me)
    cara.free()
    cara_ob = bpy.data.objects.new("Cara_publicidad", me)
    bpy.context.scene.collection.objects.link(cara_ob)
    export("SM_espectacular_azotea", [estructura, cara_ob],
           "Espectacular de azotea/bardas, cara 9.6x4.2 m hacia +Y, con contrafuertes a -Y. Mallas: estructura + 'Cara_publicidad' (UV 0-1).")


def espectacular_pantalla_vertical():
    """Pantalla/cartelera urbana vertical tipo parabus (1.2 x 1.8 m)."""
    reset()
    bm = new_bm()
    box(bm, 0, 0, 0, 1.5, 0.45, 0.12)
    box(bm, 0, 0, 0.12, 1.4, 0.2, 2.2)
    box(bm, 0, 0, 2.32, 1.5, 0.3, 0.1)
    ob = finish(bm, "SM_cartelera_urbana")
    cara = bmesh.new()
    uv = cara.loops.layers.uv.new("UVMap")
    y = 0.101
    vs = [cara.verts.new(p) for p in [(-0.6, y, 0.3), (0.6, y, 0.3), (0.6, y, 2.1), (-0.6, y, 2.1)]]
    f = cara.faces.new(vs)
    for l, (u, v) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uv].uv = (u, v)
    cara.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    me = bpy.data.meshes.new("Cara_publicidad")
    cara.to_mesh(me)
    cara.free()
    cara_ob = bpy.data.objects.new("Cara_publicidad", me)
    bpy.context.scene.collection.objects.link(cara_ob)
    export("SM_cartelera_urbana", [ob, cara_ob],
           "Cartelera urbana de banqueta 1.2x1.8 m, cara hacia +Y (+ 'Cara_publicidad' con UV 0-1).")


# ---------------------------------------------------------------- topes
def tope(nombre, largo, alto, ancho_base, segs, notas):
    reset()
    bm = new_bm()
    # perfil de arco circular extruido a lo largo de X
    perfil = []
    for i in range(segs + 1):
        t = i / segs
        y = -ancho_base / 2 + ancho_base * t
        z = alto * math.sin(math.pi * t) ** 0.85
        perfil.append((y, z))
    nx = max(2, int(largo / 0.5))
    anillos = []
    for k in range(nx + 1):
        x = -largo / 2 + largo * k / nx
        anillos.append([bm.verts.new((x, y, z)) for (y, z) in perfil])
    for k in range(nx):
        for i in range(segs):
            bm.faces.new((anillos[k][i], anillos[k + 1][i], anillos[k + 1][i + 1], anillos[k][i + 1]))
    # tapas y fondo
    bm.faces.new(anillos[0][::-1])
    bm.faces.new(anillos[-1])
    # triangulacion de las tapas (poligonos convexos) y fondo plano
    bm.faces.new([anillos[k][0] for k in range(nx + 1)] + [anillos[k][-1] for k in range(nx, -1, -1)][::-1][::-1][:0]) if False else None
    ob = finish(bm, nombre)
    # UV: u = largo (m), v = ancho (m) -> para franjas amarillas/negras en UE
    me = ob.data
    bm2 = bmesh.new()
    bm2.from_mesh(me)
    uv = bm2.loops.layers.uv.new("UVMap")
    for f in bm2.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / largo + 0.5, (l.vert.co.y + ancho_base / 2) / ancho_base)
    bm2.to_mesh(me)
    bm2.free()
    export(nombre, [ob], notas)


def topes():
    tope("SM_tope_vial", 3.5, 0.10, 0.70, 10,
         "Tope de concreto 3.5 m de largo (un carril), 0.10 m alto, 0.70 m de base (perfil circular). Largo en X, para franjas amarillas via UV (u=largo 0-1, v=ancho 0-1).")
    tope("SM_tope_carretera_largo", 7.0, 0.12, 1.2, 12,
         "Tope largo de carretera, 7.0 m (dos carriles), 0.12 m alto, 1.2 m de base. Largo en X.")
    reset()
    bm = new_bm()
    for i in range(14):
        cyl(bm, -2.6 + i * 0.4, 0, 0, 0.09, 0.025, seg=8)   # boton metalico
    ob = finish(bm, "SM_vibradores_boton")
    export("SM_vibradores_boton", [ob], "Hilera de 14 botones de vialeta/vibrador (diam 0.18 m, alto 0.025 m) a lo largo de 5.2 m en X.")


senal_poste_simple()
senal_portico()
senal_brazo_largo()
poste_cables()
poste_telefono_madera()
barda_block()
barda_reja()
barda_baja_jardin()
barda_esquina()
espectacular_monopolo()
espectacular_azotea()
espectacular_pantalla_vertical()
topes()

with open(f"{OUT}/_mallas_info.json", "w", encoding="utf-8") as fh:
    json.dump(INFO, fh, ensure_ascii=False, indent=1)
print("LISTO", len(INFO))

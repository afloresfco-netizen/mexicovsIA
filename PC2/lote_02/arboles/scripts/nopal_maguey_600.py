"""Arboles y plantas del lote 02 (Claude B, PC-2).
blender -b --python arboles_lote02.py -- <carpeta_mallas> <carpeta_texturas> <carpeta_previews> [solo_nombre]
Metros, +Z arriba, pivote en la base (el tronco entra 0.12 m bajo el suelo para no flotar en pendientes).
Material slots: MI_corteza (0) y MI_hojas (1); nopal: MI_nopal; maguey: MI_maguey (solo nombres, sin shader).
"""
import sys, math, random, json
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

args = sys.argv[sys.argv.index("--") + 1:]
OUT, TEX, PRE = args[0], args[1], args[2]
SOLO = args[3] if len(args) > 3 else None
INFO = {}
BUDGET = 2900


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'


# ------------------------------------------------------------------ piezas
def add_tube(bm, uvl, pts, radii, seg, nu, vscale, mat):
    pts = [Vector(p) for p in pts]
    tm = (pts[-1] - pts[0]).normalized()
    ref = Vector((1, 0, 0)) if abs(tm.z) > 0.8 else Vector((0, 0, 1))
    rings, vs, d = [], [], 0.0
    for i, p in enumerate(pts):
        if i > 0:
            d += (p - pts[i - 1]).length
        if i == 0:
            t = pts[1] - p
        elif i == len(pts) - 1:
            t = p - pts[i - 1]
        else:
            t = pts[i + 1] - pts[i - 1]
        t.normalize()
        a = t.cross(ref).normalized()
        b = t.cross(a).normalized()
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * radii[i]) for k in range(seg)])
        vs.append(d / vscale)
    for i in range(len(pts) - 1):
        for k in range(seg):
            k1 = (k + 1) % seg
            f = bm.faces.new((rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]))
            f.material_index = mat
            uk, uk1 = k / seg * nu, (k + 1) / seg * nu
            for l, uv in zip(f.loops, [(uk, vs[i]), (uk1, vs[i]), (uk1, vs[i + 1]), (uk, vs[i + 1])]):
                l[uvl].uv = uv
    return 2 * seg * (len(pts) - 1)


def add_card(bm, uvl, c, a, b, s, cell, mat):
    h = s / 2
    v = [c - a * h - b * h, c + a * h - b * h, c + a * h + b * h, c - a * h + b * h]
    f = bm.faces.new([bm.verts.new(p) for p in v])
    f.material_index = mat
    cx, cy = cell % 2, cell // 2
    u0, u1 = cx * 0.5 + 0.004, cx * 0.5 + 0.496
    v1 = 1 - cy * 0.5 - 0.004
    v0 = 1 - cy * 0.5 - 0.5 + 0.004
    for l, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        l[uvl].uv = uv


def lerp(a, b, t):
    return a + (b - a) * t


def crown_r(P, f):
    R = P['R']; k = P['crown']
    if k == 'cono':
        return R * (max(0.0, 1 - f) ** 0.7 * 0.92 + 0.12)
    if k == 'paraguas':
        return R * (0.55 + 0.45 * f ** 0.5) * (1.0 if f < 0.88 else 0.55)
    return R * max(0.25, math.sin(math.pi * (0.06 + 0.88 * f))) ** 0.8


# ------------------------------------------------------------------ arbol
def build_tree(name, P, seed, flor_prob=0.0, notas=""):
    reset()
    rng = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    wood = 0
    # --- tronco
    Ht, n = P['trunk_h'], 7
    tp, tr = [], []
    for i in range(n + 1):
        t = i / n
        z = -0.12 + (Ht + 0.12) * t
        x = P.get('lean', 0) * t ** 1.4 + math.sin(t * 5 + seed) * P.get('wander', 0.0) * t
        y = math.cos(t * 4 + seed) * P.get('wander', 0.0) * 0.7 * t
        r = lerp(P['r_top'], P['r_base'], (1 - t) ** 1.4) + P.get('flare', 0) * math.exp(-max(z, 0) / 1.1)
        tp.append((x, y, z)); tr.append(max(r, 0.04))
    wood += add_tube(bm, uvl, tp, tr, P['seg_trunk'], max(1, round(2 * math.pi * tr[0] / 2.0)), 2.0, 0)

    def trunk_at(z):
        for i in range(n):
            if tp[i][2] <= z <= tp[i + 1][2]:
                u = (z - tp[i][2]) / (tp[i + 1][2] - tp[i][2] + 1e-9)
                return Vector(tp[i]).lerp(Vector(tp[i + 1]), u), lerp(tr[i], tr[i + 1], u)
        return Vector(tp[-1]), tr[-1]

    # --- ramas
    anchors = []              # (punto, direccion_de_la_rama)
    N1 = P['N1']
    zmin, zmax = P['z_br0'], P['z_br1']
    for i in range(N1):
        f = (i + 0.5) / N1
        z = lerp(zmin, zmax, f)
        base, rt = trunk_at(z)
        az = i * 2.39996 + rng.uniform(-0.35, 0.35)
        el = math.radians(lerp(P['el0'], P['el1'], f) + rng.uniform(-6, 6))
        reach = crown_r(P, f) * rng.uniform(0.85, 1.08)
        L = max(1.4, reach / max(math.cos(el), 0.35))
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        pts, rad = [], []
        for k in range(4):
            t = k / 3
            p = base + d * L * t + Vector((0, 0, -P['droop'] * L * t * t))
            p += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))) * 0.06 * L * t
            pts.append(p); rad.append(max(rt * P['br_ratio'] * (1 - t) ** 0.9, 0.0) + 0.02)
        wood += add_tube(bm, uvl, pts, rad, P['seg_br'], 1, 2.0, 0)
        anchors.append((pts[-1], d))
        anchors.append((pts[-2], d))
        for j in range(P['k2']):
            t0 = rng.uniform(0.35, 0.85)
            b0 = Vector(pts[1]).lerp(Vector(pts[3]), (t0 - 0.33) / 0.67) if t0 > 0.33 else Vector(pts[1])
            side = 1 if j % 2 == 0 else -1
            ang = math.radians(rng.uniform(25, 70)) * side
            d2 = Vector((d.x * math.cos(ang) - d.y * math.sin(ang), d.x * math.sin(ang) + d.y * math.cos(ang), d.z + rng.uniform(-0.1, 0.35))).normalized()
            L2 = L * rng.uniform(0.28, 0.46)
            p2 = [b0 + d2 * L2 * (m / 2) + Vector((0, 0, -P['droop'] * 0.6 * L2 * (m / 2) ** 2)) for m in range(3)]
            r2 = [max(rad[1] * 0.5 * (1 - m / 2), 0) + 0.012 for m in range(3)]
            wood += add_tube(bm, uvl, p2, r2, 4, 1, 2.0, 0)
            anchors.append((p2[2], d2)); anchors.append((p2[1], d2))
    # --- hojas
    ncards = max(0, (BUDGET - wood) // 2)
    cc = Vector((0, 0, P['crown_cz']))
    for i in range(ncards):
        p, d = anchors[i % len(anchors)]
        p = Vector(p) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.6))) * P['spread']
        if P['cuelga']:
            b = Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 1.0)).normalized()
            c = p - b * (P['s'] / 2) * 0.95
        else:
            out = (p - cc)
            out.z *= 0.4
            out = out.normalized() if out.length > 1e-3 else Vector((0, 0, 1))
            b = (out * 0.6 + d.normalized() * 0.3 + Vector((0, 0, 0.35)) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.55).normalized()
            c = p + b * (P['s'] / 2) * 0.7
        rv = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        a = b.cross(rv)
        if a.length < 1e-3:
            a = b.cross(Vector((1, 0, 0)))
        a.normalize()
        cell = rng.choice([2, 3]) if rng.random() < flor_prob else rng.choice([0, 1])
        add_card(bm, uvl, c, a, b, P['s'] * rng.uniform(0.85, 1.15), cell, 1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for mn in ("MI_corteza", "MI_hojas"):
        m = bpy.data.materials.new(mn); ob.data.materials.append(m)
    finish_export(name, ob, notas, dict(corteza=P['bark'], hojas=P['hojas']))
    return ob


# ------------------------------------------------------------------ exportar + vista previa
def tri_count(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    n = len(bmesh.ops.triangulate(bm, faces=bm.faces[:])['faces']); bm.free(); return n


def finish_export(name, ob, notas, tex):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    path = f"{OUT}/{name}.fbx"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z',
                             use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False,
                             bake_anim=False, path_mode='STRIP')
    vs = [v.co for v in ob.data.vertices]
    mn = Vector((min(v[i] for v in vs) for i in range(3))); mx = Vector((max(v[i] for v in vs) for i in range(3)))
    d = mx - mn
    tris = tri_count(ob)
    INFO[name] = dict(ancho_x=round(d.x, 2), fondo_y=round(d.y, 2), alto_z=round(d.z, 2), tris=tris,
                      z_min=round(mn.z, 2), slots=[m.name for m in ob.data.materials], texturas=tex, notas=notas)
    print(f"[OK] {name}: {d.x:.1f} x {d.y:.1f} x {d.z:.1f} m, {tris} tris")
    try:
        preview(name, ob, tex, mn, mx)
    except Exception as e:
        print("[preview fallo]", name, e)


def mat_nodes(mat, color_path, alpha=False, rough=0.85):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs['Roughness'].default_value = rough
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    im = bpy.data.images.load(color_path)
    im.alpha_mode = 'STRAIGHT'
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    if alpha:
        nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])


def preview(name, ob, tex, mn, mx):
    sc = bpy.context.scene
    mats = ob.data.materials
    if 'corteza' in tex:
        mat_nodes(mats[0], f"{TEX}/{tex['corteza']}", False, 0.9)
        mat_nodes(mats[1], f"{TEX}/{tex['hojas']}", True, 0.6)
    else:
        mat_nodes(mats[0], f"{TEX}/{tex['unico']}", False, 0.7)
    # suelo
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.01))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("suelo"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.32, 0.36, 0.2, 1)
    g.data.materials.append(gm)
    # luz y cielo
    sun = bpy.data.lights.new("sol", 'SUN'); sun.energy = 4.0; sun.angle = math.radians(8)
    so = bpy.data.objects.new("sol", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(30))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.68, 0.9, 1); bg.inputs[1].default_value = 1.0
    ctr = (mn + mx) / 2
    size = max((mx - mn).x, (mx - mn).y, (mx - mn).z)
    cam = bpy.data.cameras.new("c"); cam.lens = 45
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    az, el, dist = math.radians(-40), math.radians(9), size * 1.9
    co.location = ctr + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    dirv = ctr - co.location
    co.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
    sc.cycles.transparent_max_bounces = 128; sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = 640, 800
    sc.render.filepath = f"{PRE}/{name}.png"
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ nopal
def build_nopal():
    reset()
    rng = random.Random(7)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    HW, HT, HH = 0.15, 0.022, 0.23

    def pad(M):
        r = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=1.0)
        for v in r['verts']:
            x, y, z = v.co.x * HW, v.co.y * HT, v.co.z * HH + HH
            v.co = M @ Vector((x, y, z))
            v.tag = True
        faces = set()
        for v in r['verts']:
            for f in v.link_faces:
                faces.add(f)
        inv = M.inverted()
        for f in faces:
            f.material_index = 0
            for l in f.loops:
                p = inv @ l.vert.co
                l[uvl].uv = (p.x / HW * 0.5 + 0.5, (p.z - HH) / HH * 0.5 + 0.5)
        return M

    parents = [(Matrix.Translation((0, 0, -0.03)) @ Euler((math.radians(rng.uniform(-6, 6)), math.radians(rng.uniform(-6, 6)), math.radians(rng.uniform(0, 180)))).to_matrix().to_4x4(), 1.0)]
    pad(parents[0][0])
    count = 1
    frontier = [(parents[0][0], 1.0, 0)]
    while count < 12 and frontier:
        M, s, depth = frontier.pop(0)
        for _ in range(2 if depth < 2 else 1):
            if count >= 12:
                break
            top = M @ Vector((rng.uniform(-0.06, 0.06) * s, 0, 2 * HH * s * 0.9))
            tilt = Euler((math.radians(rng.uniform(-12, 12)), math.radians(rng.uniform(-38, 38)), math.radians(rng.uniform(-50, 50))), 'XYZ').to_matrix().to_4x4()
            sc = s * 0.86
            M2 = Matrix.Translation(top) @ M.to_3x3().to_4x4() @ tilt @ Matrix.Diagonal((sc, sc, sc, 1))
            pad(M2)
            frontier.append((M2, sc, depth + 1))
            count += 1
    me = bpy.data.meshes.new("SM_nopal"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("SM_nopal", me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(bpy.data.materials.new("MI_nopal"))
    finish_export("SM_nopal", ob, "Nopal de 12 pencas elipsoidales (cada una UV planar 0-1, la textura cubre la penca completa). Doble cara no necesaria.", dict(unico="T_nopal_BC.png"))


# ------------------------------------------------------------------ maguey
def build_maguey():
    reset()
    rng = random.Random(9)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    NB, SEG = 32, 5
    for i in range(NB):
        t = i / (NB - 1)                       # 0 = hoja exterior, 1 = cogollo
        th0 = math.radians(lerp(52, 3, t ** 0.75) + rng.uniform(-4, 4))
        bend = math.radians(lerp(34, 8, t) + rng.uniform(-5, 5))
        L = lerp(1.45, 0.75, t ** 0.9) * rng.uniform(0.93, 1.05)
        W = lerp(0.2, 0.11, t)
        az = i * 2.39996
        ca, sa = math.cos(az), math.sin(az)
        r = z = 0.04 * (1 - t)
        rows = []
        for k in range(SEG + 1):
            s = k / SEG
            th = th0 + bend * s ** 1.4
            if k > 0:
                ds = L / SEG
                r += math.sin(th) * ds; z += math.cos(th) * ds
            w = W * min(1.0, 0.45 + 4 * s) * (1 - s) ** 0.65
            fold = 0.32 * w
            nr, nz = -math.cos(th), math.sin(th)       # cara interior
            row = []
            if k == SEG:                      # punta: un solo vertice (triangulos, sin cuadros degenerados)
                row.append(bm.verts.new((ca * r, sa * r, z)))
                rows.append(row)
                continue
            for u in (-1, 0, 1):
                rr = r + nr * fold * abs(u); zz = z + nz * fold * abs(u)
                x = ca * rr - sa * (u * w); y = sa * rr + ca * (u * w)
                row.append(bm.verts.new((x, y, zz)))
            rows.append(row)
        for k in range(SEG):
            for c in range(2):
                if k == SEG - 1:
                    v = [rows[k][c], rows[k][c + 1], rows[k + 1][0]]
                    us = [c / 2, (c + 1) / 2, 0.5]
                    vs = [k / SEG, k / SEG, 1.0]
                else:
                    v = [rows[k][c], rows[k][c + 1], rows[k + 1][c + 1], rows[k + 1][c]]
                    us = [c / 2, (c + 1) / 2, (c + 1) / 2, c / 2]
                    vs = [k / SEG, k / SEG, (k + 1) / SEG, (k + 1) / SEG]
                f = bm.faces.new(v)
                f.material_index = 0
                for l, uv in zip(f.loops, zip(us, vs)):
                    l[uvl].uv = uv
    me = bpy.data.meshes.new("SM_maguey"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("SM_maguey", me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(bpy.data.materials.new("MI_maguey"))
    finish_export("SM_maguey", ob, "Maguey (agave) de 32 pencas en roseta, v=largo (base 0, punta 1), u=ancho. Hojas de una sola superficie: usar material two-sided.", dict(unico="T_maguey_BC.png"))


# ------------------------------------------------------------------ especies
AHUEHUETE = dict(trunk_h=21, r_base=1.1, r_top=0.35, flare=1.0, lean=0.0, wander=0.5, seg_trunk=10, seg_br=5, N1=20, k2=3,
                 z_br0=4.5, z_br1=18, el0=8, el1=52, droop=0.12, br_ratio=0.38, R=8.5, crown='cono', crown_cz=11.0, s=3.2,
                 spread=1.6, cuelga=False, bark="T_corteza_surcada_parda_BC.png", hojas="T_hojas_ahuehuete_BC.png")
JACARANDA = dict(trunk_h=6.0, r_base=0.27, r_top=0.1, flare=0.1, lean=0.6, wander=0.35, seg_trunk=8, seg_br=5, N1=14, k2=3,
                 z_br0=2.3, z_br1=5.6, el0=20, el1=40, droop=0.14, br_ratio=0.45, R=4.8, crown='paraguas', crown_cz=5.6, s=2.0,
                 spread=0.9, cuelga=False, bark="T_corteza_surcada_parda_BC.png", hojas="T_hojas_jacaranda_BC.png")
FICUS = dict(trunk_h=7.2, r_base=0.42, r_top=0.14, flare=0.35, lean=0.0, wander=0.3, seg_trunk=10, seg_br=5, N1=16, k2=3,
             z_br0=2.2, z_br1=7.4, el0=22, el1=58, droop=0.1, br_ratio=0.42, R=5.2, crown='redonda', crown_cz=6.0, s=1.9,
             spread=0.9, cuelga=False, bark="T_corteza_lisa_gris_BC.png", hojas="T_hojas_ficus_BC.png")
PIRUL = dict(trunk_h=6.8, r_base=0.3, r_top=0.1, flare=0.15, lean=1.1, wander=0.6, seg_trunk=8, seg_br=5, N1=12, k2=3,
             z_br0=1.9, z_br1=6.6, el0=18, el1=48, droop=0.42, br_ratio=0.45, R=4.3, crown='redonda', crown_cz=5.6, s=1.9,
             spread=0.6, cuelga=True, bark="T_corteza_surcada_parda_BC.png", hojas="T_hojas_pirul_BC.png")

jobs = [
    ("SM_arbol_ahuehuete", lambda: build_tree("SM_arbol_ahuehuete", AHUEHUETE, 3, 0.0, "Ahuehuete (Taxodium mucronatum), ~22 m, tronco ancho con contrafuertes. Hojas en cartas con alfa: usar Masked + Two Sided Foliage.")),
    ("SM_arbol_jacaranda", lambda: build_tree("SM_arbol_jacaranda", JACARANDA, 5, 0.0, "Jacaranda sin flor (follaje verde), ~9 m, copa en sombrilla.")),
    ("SM_arbol_jacaranda_flor", lambda: build_tree("SM_arbol_jacaranda_flor", JACARANDA, 5, 0.65, "Jacaranda en flor (cartas con panículas moradas, 65 % de las cartas). Misma estructura que SM_arbol_jacaranda.")),
    ("SM_arbol_ficus", lambda: build_tree("SM_arbol_ficus", FICUS, 8, 0.0, "Ficus/laurel de la India, ~11 m, copa redonda densa de hoja oscura.")),
    ("SM_arbol_pirul", lambda: build_tree("SM_arbol_pirul", PIRUL, 12, 0.0, "Pirul (Schinus molle), ~8 m, tronco inclinado, follaje colgante.")),
    ("SM_nopal", build_nopal),
    ("SM_maguey", build_maguey),
]
for nombre, fn in jobs:
    if SOLO and SOLO != nombre:
        continue
    fn()
with open(f"{OUT}/_arboles_info.json", "w", encoding="utf-8") as fh:
    json.dump(INFO, fh, ensure_ascii=False, indent=1)
print("LISTO", len(INFO))

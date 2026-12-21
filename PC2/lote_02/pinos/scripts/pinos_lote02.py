"""Coniferas del lote 02 (Claude B, PC-2): SM_PinoHartweg (<=300 tris), SM_Oyamel (<=300), SM_PinoJoven (<=200).
blender -b --python pinos_lote02.py -- <carpeta_mallas> <carpeta_texturas> <carpeta_previews> <texturas_corteza>
Metros, +Z arriba, pivote en la base (el tronco entra 0.10 m bajo el suelo). Ranuras: M_MA_Tronco (0) y M_MA_Pino (1).
Follaje = 'faldas' conicas escalonadas (un anillo irregular por piso) con textura de agujas y alfa en el borde.
"""
import sys, math, random, zlib, struct, json
import numpy as np
import bpy, bmesh
from mathutils import Vector

OUT, TEX, PRE, BARK = sys.argv[sys.argv.index("--") + 1:][:4]
INFO = {}


# ------------------------------------------------------------------ texturas (agujas con alfa)
def write_png(path, a):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w, c = a.shape; ct, bpp = (2, 3) if c == 3 else (6, 4); raw = a.reshape(h, w * c)
    left = np.zeros_like(raw); left[:, bpp:] = raw[:, :-bpp]
    filt = (raw.astype(np.int16) - left.astype(np.int16)).astype(np.uint8)
    rows = np.concatenate([np.ones((h, 1), np.uint8), filt], axis=1)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
                           + ch(b"IDAT", zlib.compress(rows.tobytes(), 9)) + ch(b"IEND", b""))


def blur(a, sx, sy):
    fx = np.fft.fftfreq(a.shape[1])[None, :]; fy = np.fft.fftfreq(a.shape[0])[:, None]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))))


def norm01(a):
    lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def needles(path, dark, light, seed, teeth=26):
    """1024 (u, tilea en horizontal) x 512 (v: 0 = pegado al tronco, 1 = punta de la falda)."""
    rng = np.random.default_rng(seed)
    H, W = 512, 1024
    st = norm01(blur(rng.standard_normal((H, W)), 0.9, 9.0))          # agujas colgando (alargadas en v)
    st2 = norm01(blur(rng.standard_normal((H, W)), 2.2, 22.0))
    t = np.clip(0.55 * st + 0.45 * st2, 0, 1)
    col = np.array(dark)[None, None, :] / 255 * (1 - t[..., None]) + np.array(light)[None, None, :] / 255 * t[..., None]
    v = (np.arange(H)[:, None] + 0.5) / H
    col = col * (0.62 + 0.38 * smooth01(v * 2.2))[..., None]                 # mas oscuro cerca del tronco
    # borde irregular con puntas (periodico en u)
    u = np.arange(W) / W
    prof = np.zeros(W)
    for k in range(teeth):
        a = rng.uniform(0.35, 1.0)
        c0 = (k + rng.uniform(-0.2, 0.2)) / teeth
        d = np.abs(((u - c0 + 0.5) % 1.0) - 0.5) * teeth
        prof = np.maximum(prof, a * np.clip(1 - d * 1.15, 0, 1))
    hair = norm01(blur(rng.standard_normal((H, W)), 0.7, 5.0))
    L = 0.38 + 0.62 * prof[None, :] ** 0.8 - 0.16 * hair
    alpha = smooth01((L - v) / 0.05 + 0.5)
    alpha = alpha * (0.92 + 0.08 * st)
    write_png(path, np.dstack([col, alpha]))


def smooth01(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


needles(f"{TEX}/T_pino_agujas_BC.png", (18, 40, 22), (96, 128, 58), 11)
needles(f"{TEX}/T_oyamel_agujas_BC.png", (14, 36, 34), (62, 104, 86), 12, teeth=30)
needles(f"{TEX}/T_pino_joven_agujas_BC.png", (28, 62, 28), (128, 164, 66), 13, teeth=22)
print("[OK] texturas de agujas")


# ------------------------------------------------------------------ geometria
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'


def add_tube(bm, uvl, pts, radii, seg, nu, vscale, mat):
    pts = [Vector(p) for p in pts]
    ref = Vector((1, 0, 0))
    rings, vs, d = [], [], 0.0
    for i, p in enumerate(pts):
        if i > 0:
            d += (p - pts[i - 1]).length
        t = (pts[1] - p) if i == 0 else (p - pts[i - 1] if i == len(pts) - 1 else pts[i + 1] - pts[i - 1])
        t.normalize()
        a = t.cross(ref).normalized(); b = t.cross(a).normalized()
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


def add_skirt(bm, uvl, zt, R, drop, n, rot, rng, rough, nu, lean):
    """Falda conica: apice en el eje (z = zt) y anillo irregular de n vertices mas abajo. n triangulos."""
    apex = bm.verts.new((lean[0], lean[1], zt))
    ring = []
    for k in range(n):
        ang = rot + 2 * math.pi * (k + rng.uniform(-0.18, 0.18)) / n
        r = R * (1 + rough * (1 if k % 2 == 0 else -1) * rng.uniform(0.4, 1.0) + rng.uniform(-0.08, 0.08))
        z = max(zt - drop * rng.uniform(0.85, 1.2) - (0.15 * drop if k % 2 else 0), 0.35 + 0.25 * rng.random())
        ring.append(bm.verts.new((lean[0] + r * math.cos(ang), lean[1] + r * math.sin(ang), z)))
    for k in range(n):
        f = bm.faces.new((apex, ring[k], ring[(k + 1) % n]))
        f.material_index = 1
        u0, u1 = k / n * nu, (k + 1) / n * nu
        for l, uv in zip(f.loops, [((u0 + u1) / 2, 0.02), (u0, 0.98), (u1, 0.98)]):
            l[uvl].uv = uv
    return n


def conifera(name, P, seed):
    reset()
    rng = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    H = P['H']
    # tronco: 3 tramos, ligeramente inclinado
    zs = [-0.10, P['z0'] * 0.55, P['z0'] + (H - P['z0']) * 0.45, H * 0.995]
    pts = [(P['lean'] * (max(z, 0) / H) ** 1.5, 0.0, z) for z in zs]
    rad = [P['r0'], P['r0'] * 0.72, P['r0'] * 0.40, 0.04]
    tris = add_tube(bm, uvl, pts, rad, P['seg_trunk'], 1, 2.5, 0)
    n_t, sides = P['tiers'], P['sides']
    for i in range(n_t):
        f = i / (n_t - 1)
        zt = P['z0'] + (H * 0.985 - P['z0']) * f + rng.uniform(-0.12, 0.12) * P['jit']
        R = P['Rmax'] * (1 - f) ** P['prof'] * rng.uniform(0.88, 1.10) + 0.30 * (1 - f) + 0.25
        drop = R * P['slope'] + 0.25
        t = max(0.0, (zt - zs[0]) / (zs[-1] - zs[0]))
        lean = (P['lean'] * (max(zt, 0) / H) ** 1.5, 0.0)
        tris += add_skirt(bm, uvl, zt, R, drop, sides, rng.uniform(0, 6.28), rng, P['rough'], P['nu'], lean)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for mn in ("M_MA_Tronco", "M_MA_Pino"):
        ob.data.materials.append(bpy.data.materials.new(mn))
    assert tris <= P['max_tris'], (name, tris)
    for p in me.polygons:
        p.use_smooth = False
    finish(name, ob, P)


def finish(name, ob, P):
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
                      slots=[m.name for m in ob.data.materials], textura_follaje=P['tex'], max_tris=P['max_tris'])
    print(f"[OK] {name}: {d.x:.1f} x {d.y:.1f} x {d.z:.1f} m, {tris} tris (max {P['max_tris']})")
    preview(name, ob, P, mn, mx)


def mat_nodes(mat, path, alpha, rough):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs['Roughness'].default_value = rough
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    im = bpy.data.images.load(path); im.alpha_mode = 'STRAIGHT'
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    if alpha:
        nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])


def preview(name, ob, P, mn, mx):
    sc = bpy.context.scene
    mats = ob.data.materials
    mat_nodes(mats[0], f"{BARK}/T_corteza_surcada_parda_BC.png", False, 0.9)
    mat_nodes(mats[1], f"{TEX}/{P['tex']}", True, 0.7)
    mats[1].blend_method = 'HASHED' if hasattr(mats[1], 'blend_method') else None
    mats[1].use_backface_culling = False
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.1))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("suelo"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.30, 0.30, 0.20, 1)
    g.data.materials.append(gm)
    sun = bpy.data.lights.new("sol", 'SUN'); sun.energy = 4.0; sun.angle = math.radians(8)
    so = bpy.data.objects.new("sol", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(30))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.68, 0.9, 1); bg.inputs[1].default_value = 1.0
    ctr = (mn + mx) / 2
    size = max((mx - mn).z, (mx - mn).x * 1.6)
    cam = bpy.data.cameras.new("c"); cam.lens = 45
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    az, el, dist = math.radians(-35), math.radians(6), size * 1.75
    co.location = ctr + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
    sc.cycles.transparent_max_bounces = 128; sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = 560, 800
    sc.render.filepath = f"{PRE}/{name}.png"
    bpy.ops.render.render(write_still=True)


COM = dict(seg_trunk=5, jit=1.0, nu=3)
conifera("SM_PinoHartweg", dict(COM, H=14.0, z0=4.2, r0=0.34, tiers=16, sides=14, Rmax=3.1, prof=0.85, slope=0.50, rough=0.22,
                                lean=0.35, max_tris=300, tex="T_pino_agujas_BC.png"), 101)
conifera("SM_Oyamel", dict(COM, H=20.0, z0=3.0, r0=0.42, tiers=18, sides=12, Rmax=2.7, prof=0.95, slope=0.95, rough=0.16,
                           lean=0.2, max_tris=300, tex="T_oyamel_agujas_BC.png"), 202)
conifera("SM_PinoJoven", dict(COM, H=6.0, z0=0.9, r0=0.16, tiers=9, sides=12, Rmax=1.8, prof=0.9, slope=0.55, rough=0.2, seg_trunk=4,
                              lean=0.1, max_tris=200, tex="T_pino_joven_agujas_BC.png"), 303)
json.dump(INFO, open(f"{OUT}/_medidas_pinos.json", "w"), indent=1, ensure_ascii=False)
print("LISTO")

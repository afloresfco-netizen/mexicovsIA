"""Escenas de prueba del lote 04 (Claude B, PC-2): re-importa los FBX entregados y arma una orilla de carretera.
blender -b --python escenas_lote04.py -- <mallas> <texturas> <pinos_mallas> <pinos_texturas> <corteza_dir> <pasto_dir> <salida> [escena|todas] [samples]
Escenas: tarde, fonda, noche.  Solo para evaluar el look; nada de esto se entrega a Unreal.
"""
import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import mats_lote04 as ML

A = sys.argv[sys.argv.index("--") + 1:]
MALLAS, TEX, PINOS, PTEX, BARK, GRASS, OUT = A[:7]
WHICH = A[7] if len(A) > 7 else "todas"
SAMPLES = int(A[8]) if len(A) > 8 else 64
MED = json.load(open(f"{MALLAS}/_medidas_puestos.json"))
LIB = {}


# ------------------------------------------------------------------ utilidades
def rad(a):
    return math.radians(a)


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    LIB.clear()
    for n in ML.SPEC:                       # nuestros materiales primero: el FBX trae materiales vacios con el mismo nombre
        ML.get_mat(n, TEX)


def load(name, folder=MALLAS, fixmats=True):
    before = set(bpy.data.objects)
    if hasattr(bpy.ops.import_scene, "fbx"):
        bpy.ops.import_scene.fbx(filepath=f"{folder}/{name}.fbx", axis_forward='-Y', axis_up='Z')
    else:
        bpy.ops.wm.fbx_import(filepath=f"{folder}/{name}.fbx")
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == 'MESH'][0]
    ob.parent = None
    ob.matrix_world = Matrix.Identity(4)
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    if fixmats:
        for s in ob.material_slots:
            s.material = ML.get_mat(s.material.name.split('.')[0], TEX)
    ob.hide_render = True; ob.hide_viewport = True
    LIB[name] = ob
    return ob


def inst(name, loc=(0, 0, 0), yaw=0, scale=(1, 1, 1)):
    if name not in LIB:
        load(name)
    o = LIB[name].copy()
    o.hide_render = False; o.hide_viewport = False
    bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rad(yaw)); o.scale = scale
    return o


def mk_mat(name, color=(0.5, 0.5, 0.5), rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    return m


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def terrain_h(x, y):
    n = (0.5 * np.sin(0.021 * x + 1.3) * np.cos(0.017 * y + 0.4) + 0.3 * np.sin(0.057 * x + 2.1 + 0.04 * y)
         + 0.2 * np.sin(0.13 * x - 0.09 * y + 0.7) + 0.1 * np.sin(0.31 * x + 0.27 * y))
    ridge = 1 - np.abs(np.sin(0.012 * x + 0.9 + 0.5 * np.sin(0.02 * y)))
    mount = smooth(30, 260, y) * (35 + 55 * ridge + 18 * n)
    foot = smooth(24, 90, y) * 4.0 * (0.5 + n)
    south = smooth(-30, -240, y) * (8 + 10 * n)
    return mount + foot + south


def make_terrain():
    xs = np.arange(-420, 421, 4.0); ys = np.arange(-260, 701, 4.0)
    X, Y = np.meshgrid(xs, ys)
    Z = terrain_h(X, Y) - 0.05
    verts = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
    nx, ny = len(xs), len(ys)
    idx = np.arange(nx * ny).reshape(ny, nx)
    faces = np.column_stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()])
    me = bpy.data.meshes.new("terreno")
    me.from_pydata(verts.tolist(), [], faces.tolist())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("terreno", me)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("terreno"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs['Scale'].default_value = (0.22, 0.22, 0.22)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    gi = nt.nodes.new("ShaderNodeTexImage"); gi.image = bpy.data.images.load(f"{GRASS}/T_pasto_cc0_BC.png")
    nt.links.new(mp.outputs['Vector'], gi.inputs['Vector'])
    gtint = nt.nodes.new("ShaderNodeMix"); gtint.data_type = 'RGBA'; gtint.blend_type = 'MULTIPLY'
    gtint.inputs[0].default_value = 1.0; gtint.inputs[7].default_value = (0.85, 0.95, 0.55, 1)
    nt.links.new(gi.outputs['Color'], gtint.inputs[6])
    # roca / suelo seco segun altura
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = 0.05; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    rock = nt.nodes.new("ShaderNodeValToRGB")
    rock.color_ramp.elements[0].color = (0.16, 0.13, 0.10, 1); rock.color_ramp.elements[1].color = (0.42, 0.36, 0.30, 1)
    nt.links.new(nz.outputs['Fac'], rock.inputs['Fac'])
    hz = nt.nodes.new("ShaderNodeMapRange"); hz.inputs['From Min'].default_value = 22; hz.inputs['From Max'].default_value = 62
    nt.links.new(sep.outputs['Z'], hz.inputs['Value'])
    # pendiente (normal.z) tambien manda a roca
    sl = nt.nodes.new("ShaderNodeMapRange"); sl.inputs['From Min'].default_value = 0.92; sl.inputs['From Max'].default_value = 0.62
    sepn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs['Normal'], sepn.inputs['Vector'])
    nt.links.new(sepn.outputs['Z'], sl.inputs['Value'])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
    nt.links.new(hz.outputs['Result'], mx.inputs[0]); nt.links.new(sl.outputs['Result'], mx.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    nt.links.new(mx.outputs['Value'], mix.inputs[0])
    nt.links.new(gtint.outputs[2], mix.inputs[6]); nt.links.new(rock.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.95
    ob.data.materials.append(m)
    return ob


def make_asphalt():
    m = bpy.data.materials.new("asfalto"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs['Scale'].default_value = 1.4; n1.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs['Scale'].default_value = 420
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.035, 0.035, 0.037, 1); ramp.color_ramp.elements[1].color = (0.095, 0.092, 0.09, 1)
    nt.links.new(n1.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs['Strength'].default_value = 0.5; bump.inputs['Distance'].default_value = 0.02
    nt.links.new(vo.outputs['Distance'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs['To Min'].default_value = 0.55; rr.inputs['To Max'].default_value = 0.85
    nt.links.new(n1.outputs['Fac'], rr.inputs['Value'])
    nt.links.new(rr.outputs['Result'], bs.inputs['Roughness'])
    return m


def make_dirt():
    m = bpy.data.materials.new("tierra"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs['Scale'].default_value = 0.8; n1.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs['Scale'].default_value = 40
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.17, 0.085, 0.04, 1); ramp.color_ramp.elements[1].color = (0.40, 0.22, 0.11, 1)
    nt.links.new(n1.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.05
    nt.links.new(vo.outputs['Distance'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = 0.95
    return m


def plane(name, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def road(x0=-300, x1=300):
    asf = make_asphalt()
    plane("carretera", x0, x1, -3.7, 3.7, 0.0, asf)
    plane("acotamiento_s", x0, x1, -6.2, -3.7, 0.0, asf)
    plane("acotamiento_n", x0, x1, 3.7, 6.2, 0.0, asf)
    yel = mk_mat("linea_amarilla", (0.80, 0.55, 0.03), 0.6); wht = mk_mat("linea_blanca", (0.75, 0.75, 0.72), 0.6)
    for yy in (-0.14, 0.14):
        plane("centro", x0, x1, yy - 0.06, yy + 0.06, 0.004, yel)
    for yy in (-3.45, 3.45):
        plane("borde", x0, x1, yy - 0.06, yy + 0.06, 0.004, wht)
    dirt = make_dirt()
    plane("explanada", -24, 26, 6.1, 21, 0.01, dirt)


def foliage_mats():
    out = {}
    bark = ML._img(f"{BARK}/T_corteza_surcada_parda_BC.png", False)
    for nm, tex in (("M_MA_Pino", "T_pino_agujas_BC.png"), ("M_MA_Pino_Oy", "T_oyamel_agujas_BC.png")):
        m = bpy.data.materials.new(nm); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(b.outputs['BSDF'], o.inputs['Surface'])
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{PTEX}/{tex}"); t.image.alpha_mode = 'STRAIGHT'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        b.inputs['Roughness'].default_value = 0.8
        out[nm] = m
    mt = bpy.data.materials.new("M_MA_Tronco"); mt.use_nodes = True
    nt = mt.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bark
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9
    out["M_MA_Tronco"] = mt
    return out


def load_pines():
    fm = foliage_mats()
    for nm, foliage in (("SM_PinoHartweg", "M_MA_Pino"), ("SM_Oyamel", "M_MA_Pino_Oy"), ("SM_PinoJoven", "M_MA_Pino")):
        ob = load(nm, PINOS, fixmats=False)
        for s in ob.material_slots:
            base = s.material.name.split('.')[0]
            s.material = fm["M_MA_Tronco"] if base == "M_MA_Tronco" else fm[foliage]


def scatter_pines(rng, n, ymin=26, ymax=170, xr=(-260, 260), clear=((-30, 34, -2, 30),)):
    k = 0
    while k < n:
        x = rng.uniform(*xr); y = rng.uniform(ymin, ymax)
        if any(a <= x <= b and c <= y <= d for a, b, c, d in clear):
            continue
        z = float(terrain_h(np.array(x), np.array(y)))
        nm = rng.choices(["SM_PinoHartweg", "SM_Oyamel", "SM_PinoJoven"], [5, 3, 2])[0]
        s = rng.uniform(0.8, 1.25)
        inst(nm, (x, y, z - 0.05), rng.uniform(0, 360), (s, s, s * rng.uniform(0.9, 1.15)))
        k += 1


def scatter_fruit_crates(rng):
    pass


def camera(loc, target, lens=28, fstop=None):
    cam = bpy.data.cameras.new("cam"); cam.lens = lens
    co = bpy.data.objects.new("cam", cam); bpy.context.scene.collection.objects.link(co)
    co.location = loc
    ML.look_at(co, target)
    if fstop:
        cam.dof.use_dof = True
        cam.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam.dof.aperture_fstop = fstop
    bpy.context.scene.camera = co
    return co


def sun_dir(sc, elev, azim_deg, energy, color=(1, 0.8, 0.6), sky_rot=None):
    """azim_deg: direccion HACIA el sol medida desde +X hacia +Y."""
    s = Vector((math.cos(rad(elev)) * math.cos(rad(azim_deg)), math.cos(rad(elev)) * math.sin(rad(azim_deg)), math.sin(rad(elev))))
    L = bpy.data.lights.new("sol", 'SUN'); L.energy = energy; L.color = color; L.angle = rad(1.2)
    o = bpy.data.objects.new("sol", L); sc.collection.objects.link(o)
    o.rotation_euler = (-s).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = 'MULTIPLE_SCATTERING'
    sk.sun_elevation = rad(max(elev, -8)); sk.sun_rotation = rad(sky_rot if sky_rot is not None else azim_deg)
    for att, val in (("sun_disc", False), ("air_density", 1.4), ("dust_density", 2.2)):
        try:
            setattr(sk, att, val)
        except Exception as e:
            print("sky attr", att, e)
    nt.links.new(sk.outputs['Color'], bg.inputs['Color'])
    return o, bg


def render(name, w, h, samples, exposure=-0.4):
    sc = bpy.context.scene
    ML.render_setup(sc, w, h, samples)
    sc.view_settings.exposure = exposure
    sc.cycles.max_bounces = 5
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    print("[OK] escena", name)


# ------------------------------------------------------------------ la orilla de carretera
def build_roadside(rng, night=False):
    sc = bpy.context.scene
    make_terrain(); road()
    load_pines()
    scatter_pines(rng, 140 if not night else 80)
    # puestos de la explanada (el frente mira a -Y, hacia la carretera)
    inst("SM_Fonda_Carretera", (-1.0, 13.2, 0.0), 0)
    inst("SM_Puesto_Fruta", (8.2, 12.2, 0.0), 0)
    inst("SM_Puesto_Elotes", (-11.0, 10.0, 0.0), -8)
    inst("SM_Puesto_Aguas", (-15.0, 12.0, 0.0), 6)
    inst("SM_Puesto_Tacos", (14.8, 12.6, 0.0), 4)
    # mesas y sillas frente a la fonda
    for i, (tx, ty, col) in enumerate(((-5.0, 8.6, "Blanca"), (-0.8, 8.0, "Roja"), (2.6, 8.7, "Blanca"))):
        inst(f"SM_Mesa_Plastico_{col}", (tx, ty, 0), rng.uniform(0, 90))
        for k, (dx, dy, yw) in enumerate(((0.65, 0, 90), (-0.65, 0, -90), (0, 0.65, 180), (0, -0.65, 0))):
            if rng.random() < 0.85:
                inst(f"SM_Silla_Plastico_{['Roja', 'Azul', 'Blanca'][(i + k) % 3]}", (tx + dx + rng.uniform(-.05, .05), ty + dy, 0), yw + rng.uniform(-15, 15))
    inst("SM_Sombrilla_Roja", (-5.0, 8.6, 0), 0)
    inst("SM_Sombrilla_Azul", (-12.5, 7.4, 0), 30)
    inst("SM_Mesa_Plastico_Blanca", (-12.5, 7.4, 0), 10)
    for k, yw in enumerate((20, 160, 290)):
        inst("SM_Silla_Plastico_Azul", (-12.5 + math.cos(rad(yw + 90)) * 0.65, 7.4 + math.sin(rad(yw + 90)) * 0.65, 0), yw)
    # banderines y accesorios
    inst("SM_Papel_Picado", (-1.0, 13.2 - 1.86, 0.0), 0, (1.45, 1, 1))
    inst("SM_Papel_Picado", (8.2, 12.2 - 1.3, -0.35), 0, (1.0, 1, 1))
    inst("SM_Cartel_Pie", (5.0, 8.4, 0), 12)
    for (x, y, nm, yw) in ((4.6, 10.1, "SM_Cajon_Naranjas", 5), (5.3, 10.15, "SM_Cajon_Limones", -4), (-5.4, 10.8, "SM_Cajon_Jitomates", 20),
                           (-5.2, 11.4, "SM_Cajon_Madera", 40), (11.6, 9.5, "SM_Cajon_Naranjas", 70)):
        inst(nm, (x, y, 0), yw)
    inst("SM_Tanque_Gas", (11.0, 9.0, 0), 0)
    return sc


def scene_tarde(rng):
    new_scene(); sc = bpy.context.scene
    build_roadside(rng)
    o, bg = sun_dir(sc, 12, -26, 10.0, (1.0, 0.62, 0.32), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.38
    camera((10.5, -1.6, 1.4), (-1.0, 12.5, 2.0), 24, fstop=6.3)
    render("escena_01_carretera_tarde", 1600, 900, SAMPLES, exposure=-0.7)


def scene_fonda(rng):
    new_scene(); sc = bpy.context.scene
    build_roadside(rng)
    o, bg = sun_dir(sc, 18, -45, 9.0, (1.0, 0.68, 0.38), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.4
    camera((5.2, 1.6, 1.3), (-1.2, 12.0, 1.35), 30, fstop=3.2)
    render("escena_02_fonda_cerca", 1600, 900, SAMPLES, exposure=-0.7)


def scene_noche(rng):
    new_scene(); sc = bpy.context.scene
    build_roadside(rng, night=True)
    o, bg = sun_dir(sc, -3.5, -35, 0.0, (0.5, 0.6, 1.0), sky_rot=215)
    o.data.energy = 0.04
    bg.inputs['Strength'].default_value = 0.55
    # focos de la fonda y del puesto de tacos -> luces puntuales
    def lights(name, base, yaw=0):
        for k, p in MED[name].get('sockets', {}).items():
            L = bpy.data.lights.new(k, 'POINT'); L.energy = 260; L.color = (1.0, 0.62, 0.30); L.shadow_soft_size = 0.06
            lo = bpy.data.objects.new(k, L); sc.collection.objects.link(lo)
            lo.location = (base[0] + p[0], base[1] + p[1], base[2] + p[2])
            em = bpy.data.materials.new("foco"); em.use_nodes = True
            nt = em.node_tree; b = nt.nodes["Principled BSDF"]
            b.inputs['Emission Color'].default_value = (1, 0.7, 0.35, 1); b.inputs['Emission Strength'].default_value = 25
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.052, segments=12, ring_count=8, location=lo.location)
            bpy.context.active_object.data.materials.append(em)
    lights("SM_Fonda_Carretera", (-1.0, 13.2, 0)); lights("SM_Puesto_Tacos", (14.8, 12.6, 0))
    # luz de las demas estaciones (cada puesto tiene un foco de servicio)
    for (x, y, z, e) in ((8.2, 11.6, 2.0, 160), (-11.0, 9.6, 2.0, 120), (-15.0, 11.6, 2.0, 120), (-0.8, 8.2, 2.1, 90)):
        L = bpy.data.lights.new("serv", 'POINT'); L.energy = e; L.color = (1.0, 0.66, 0.34); L.shadow_soft_size = 0.08
        lo = bpy.data.objects.new("serv", L); sc.collection.objects.link(lo); lo.location = (x, y, z)
    camera((24, -4.2, 1.5), (-1.0, 13.0, 2.0), 26)
    render("escena_03_noche_puestos", 1600, 900, max(SAMPLES, 96), exposure=0.9)


SC = dict(tarde=scene_tarde, fonda=scene_fonda, noche=scene_noche)
for k, f in SC.items():
    if WHICH in ("todas", k):
        f(random.Random(7))
print("LISTO")

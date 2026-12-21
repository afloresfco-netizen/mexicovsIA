"""Escenas de prueba del lote 05 (Claude B, PC-2): re-importa los FBX entregados (lote 05 + puestos del lote 04).
blender -b --python escenas_lote05.py -- <mallas05> <tex05> <decals05> <scripts04> <mallas04> <tex04> <pinos_mallas> <pinos_tex> <corteza> <pasto> <conc> <paleta> <plantas_mallas> <plantas_tex> <salida> [escena|todas] [samples]
Escenas: autopista, acotamiento, urbano. Solo para evaluar el look; carretera/terreno/montana NO se entregan.
"""
import sys, os, math, random
A = sys.argv[sys.argv.index("--") + 1:]
M5, T5, D5, S4, M4, T4, PIN, PTEX, BARK, PASTO, CONC, PAL, PLM, PLT, OUT = A[:15]
WHICH = A[15] if len(A) > 15 else "todas"
SAMPLES = int(A[16]) if len(A) > 16 else 64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S4)
_argv = sys.argv
sys.argv = ["x", "--", M4, T4, PIN, PTEX, BARK, PASTO, OUT, "none"]      # el modulo de escenas del lote 04 lee estos argumentos
import escenas_lote04 as E
sys.argv = _argv
E.OUT = OUT
import bpy
from mathutils import Vector
import mats_lote05 as M5L
M5L.set_paths(T5, CONC, PASTO, PAL)
LIB = {}
K5 = {"M_MA_Acotamiento", "M_MA_Linea_Blanca", "M_MA_Linea_Amarilla", "M_MA_Grava", "M_MA_Concreto", "M_MA_Pasto", "M_MA_Pantalla"}


def plant_mat(name, png):
    m = bpy.data.materials.get(name + "_E")
    if m:
        return m
    m = bpy.data.materials.new(name + "_E"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{PLT}/{png}")
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.7
    m.use_backface_culling = False
    return m


def resolve(base):
    if base in K5:
        return M5L.get_mat(base)
    if base == "MI_nopal":
        return plant_mat(base, "T_nopal_BC.png")
    if base == "MI_maguey":
        return plant_mat(base, "T_maguey_BC.png")
    return E.ML.get_mat(base, T4)


def load5(name, folder):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f"{folder}/{name}.fbx", axis_forward='-Y', axis_up='Z')
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == 'MESH'][0]
    ob.parent = None; ob.matrix_world = ob.matrix_world.Identity(4)
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    for s in ob.material_slots:
        s.material = resolve(s.material.name.split('.')[0])
    ob.hide_render = True; ob.hide_viewport = True
    LIB[name] = ob


def inst(name, loc=(0, 0, 0), rot=0, scale=(1, 1, 1)):
    if name not in LIB:
        if name.startswith(("SM_Acot", "SM_Camellon", "SM_Guarn", "SM_Poste_Del")):
            load5(name, M5)
        elif name.startswith(("SM_nopal", "SM_maguey")):
            load5(name, PLM)
        else:
            load5(name, M4)
    o = LIB[name].copy()
    o.hide_render = False; o.hide_viewport = False
    bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rot)); o.scale = scale
    return o


def decal(png, loc, size, rot=0, z=0.004, intensity=1.0):
    name = png.replace(".png", "")
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{D5}/{png}"); t.image.alpha_mode = 'STRAIGHT'
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = intensity
        nt.links.new(t.outputs['Alpha'], mul.inputs[0]); nt.links.new(mul.outputs['Value'], b.inputs['Alpha'])
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85
    me = bpy.data.meshes.new(name)
    w, h = size[0] / 2, size[1] / 2
    me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    ob.location = (loc[0], loc[1], z); ob.rotation_euler = (0, 0, math.radians(rot))
    return ob


def new_scene():
    E.new_scene()
    LIB.clear()
    for n in sorted(K5):                    # materiales propios antes de importar (el FBX trae materiales vacios con el mismo nombre)
        M5L.get_mat(n)


# ------------------------------------------------------------------ autopista dividida con barrera central
def highway(rng, x0=-130, x1=150):
    t = E.make_terrain(); t.location.z = -0.62
    asf = E.make_asphalt()
    for y0, y1 in ((1.3, 8.3), (-8.3, -1.3)):
        E.plane("calzada", x0 - 20, x1 + 20, y0, y1, 0.0, asf)
    rayas = E.mk_mat("raya_carril", (0.78, 0.78, 0.75), 0.6)
    for yy in (4.8, -4.8):
        for x in range(int(x0), int(x1), 12):
            E.plane("raya", x, x + 4, yy - 0.06, yy + 0.06, 0.004, rayas)
    for k in range(int(x0 / 4), int(x1 / 4)):
        x = 4 * k
        inst("SM_Camellon_Barrera_Concreto_4m", (x, 0, 0), -90)
        inst("SM_Acotamiento_Int_4m", (x, 1.3, 0), -90)
        inst("SM_Acotamiento_Int_4m", (x + 4, -1.3, 0), 90)
        inst("SM_Acotamiento_Ext_4m", (x + 4, 8.3, 0), 90)
        inst("SM_Acotamiento_Ext_4m", (x, -8.3, 0), -90)
    for x in range(int(x0), int(x1), 25):
        inst("SM_Poste_Delineador_Blanco", (x, 10.8, 0), -90)
        inst("SM_Poste_Delineador_Blanco", (x + 4, -10.8, 0), 90)
    E.load_pines()
    E.scatter_pines(rng, 150, ymin=19, ymax=170, xr=(-150, 200), clear=())
    E.scatter_pines(rng, 40, ymin=19, ymax=60, xr=(-150, 200), clear=())
    return t


def desgaste(rng):
    for x, y, rot in ((24, 3.0, 90), (40, 6.4, 90), (-12, 6.0, 90)):
        decal("D_marcas_frenado_A.png", (x, y), (1.0, 4.0), rot, intensity=0.9)
    for x, y in ((10, 6.3), (33, 3.4), (-20, 2.9)):
        decal("D_mancha_aceite_A.png" if x % 2 else "D_mancha_aceite_B.png", (x, y), (1.3, 1.3), rng.uniform(0, 360))
    for x, y, p in ((18, 2.4, "A"), (-4, 6.8, "B"), (55, 5.6, "A"), (70, 3.2, "B")):
        decal(f"D_grietas_asfalto_{p}.png", (x, y), (2.4, 2.4), rng.uniform(0, 360))
    decal("D_parche_asfalto_A.png", (46, 3.9), (2.4, 1.2), 0)
    # maleza y grava a lo largo del borde exterior norte (base del decal pegada al borde del pavimento, creciendo hacia la carretera)
    for k, x in enumerate(range(-120, 150, 4)):
        r = rng.random()
        if r < 0.55:
            decal(f"D_pasto_borde_{'AB'[k % 2]}.png", (x + 2, 10.55), (4.0, 1.0), 180, z=-0.065)
        elif r < 0.85:
            decal(f"D_grava_borde_{'AB'[k % 2]}.png", (x + 2, 10.55), (4.0, 1.0), 180, z=-0.064)
    for k, x in enumerate(range(-120, 150, 4)):
        if rng.random() < 0.6:
            decal(f"D_pasto_borde_{'AB'[(k + 1) % 2]}.png", (x + 2, -10.55), (4.0, 1.0), 0, z=-0.065)


def scene_autopista(rng):
    new_scene(); sc = bpy.context.scene
    highway(rng); desgaste(rng)
    o, bg = E.sun_dir(sc, 14, -20, 9.0, (1.0, 0.64, 0.34), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.4
    E.camera((-42, 4.6, 1.3), (60, 22.0, 9.0), 26, fstop=None)
    E.render("escena_01_autopista_barrera", 1600, 900, SAMPLES, exposure=-0.6)


def scene_acotamiento(rng):
    new_scene(); sc = bpy.context.scene
    highway(rng); desgaste(rng)
    o, bg = E.sun_dir(sc, 16, 20, 9.0, (1.0, 0.7, 0.42), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.4
    E.camera((-3.0, 7.75, 0.62), (26, 9.6, -0.12), 30, fstop=4.5)
    E.render("escena_02_acotamiento_cerca", 1600, 900, SAMPLES, exposure=-0.6)


def scene_urbano(rng):
    new_scene(); sc = bpy.context.scene
    t = E.make_terrain(); t.location.z = -0.62
    asf = E.make_asphalt()
    acera = E.mk_mat("acera", (0.30, 0.28, 0.26), 0.9)
    E.plane("calle_n", -40, 140, 1.0, 8.0, 0.0, asf); E.plane("calle_s", -40, 140, -8.0, -1.0, 0.0, asf)
    E.plane("calle_centro", -40, -3.0, -1.0, 1.0, 0.0, asf)                  # la calle sigue donde termina el camellon
    E.plane("acera_ext_n", -40, -20, 8.2, 13.0, 0.0, acera); E.plane("acera_ext_s", -40, -20, -13.0, -8.2, 0.0, acera)
    E.plane("acera_n", -20, 140, 8.2, 13.0, 0.0, acera); E.plane("acera_s", -20, 140, -13.0, -8.2, 0.0, acera)
    rayas = E.mk_mat("raya_urb", (0.8, 0.8, 0.78), 0.6)
    for x in range(-20, 140, 10):
        E.plane("raya", x, x + 3, 4.44, 4.56, 0.004, rayas); E.plane("raya", x, x + 3, -4.56, -4.44, 0.004, rayas)
    for k in range(0, 36):
        x = -4 + 4 * k
        inst("SM_Camellon_Jardinera_4m", (x, 0, 0), -90)
        inst("SM_Guarnicion_4m", (x, 8.0, 0), -90)                 # guarnicion: x local = hacia +y (afuera) -> rot -90 manda x a -y; usar espejo
        inst("SM_Guarnicion_4m", (x + 4, -8.0, 0), 90)
    inst("SM_Camellon_Jardinera_Remate", (-4, 0, 0), 90)
    for k in range(0, 34):                                          # plantas del camellon
        x = -2.2 + k * 1.75
        if k % 3 == 0:
            s = rng.uniform(0.8, 1.25); inst("SM_maguey", (x, rng.uniform(-0.35, 0.35), 0.22), rng.uniform(0, 360), (s, s, s))
        else:
            s = rng.uniform(0.9, 1.4); inst("SM_nopal", (x, rng.uniform(-0.4, 0.4), 0.22), rng.uniform(0, 360), (s, s, s))
    inst("SM_Puesto_Fruta", (14, 11.5, 0), 0); inst("SM_Puesto_Elotes", (3, 10.6, 0), -6)
    inst("SM_Puesto_Tacos", (30, 11.6, 0), 3); inst("SM_Puesto_Aguas", (45, 11.0, 0), 0)
    E.load_pines()
    E.scatter_pines(rng, 70, ymin=30, ymax=140, xr=(-60, 160), clear=())
    o, bg = E.sun_dir(sc, 17, -35, 9.0, (1.0, 0.66, 0.38), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.4
    E.camera((-12.5, 3.6, 1.15), (22, 0.0, 0.5), 26, fstop=None)
    E.render("escena_03_camellon_urbano", 1600, 900, SAMPLES, exposure=-0.6)


SC = dict(autopista=scene_autopista, acotamiento=scene_acotamiento, urbano=scene_urbano)
for k, f in SC.items():
    if WHICH in ("todas", k):
        f(random.Random(11))
print("LISTO")

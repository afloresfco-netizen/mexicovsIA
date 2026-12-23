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
K5 = {"M_MA_Acotamiento", "M_MA_Linea_Blanca", "M_MA_Linea_Amarilla", "M_MA_Grava", "M_MA_Concreto", "M_MA_Pasto", "M_MA_Pantalla", "M_MA_Talud"}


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
    # anchos reales (BITACORA_A, seccion 5): amarillas a +-0.85, carriles hasta +-8.2, acotamiento 3.1 m (hasta +-11.3), defensa a +-11.0, talud 1.6 m / 0.9 m
    t = E.make_terrain(); t.location.z = -0.925
    asf = E.make_asphalt()
    for y0, y1 in ((0.775, 8.275), (-8.275, -0.775)):
        E.plane("calzada", x0 - 20, x1 + 20, y0, y1, 0.0, asf)
    E.plane("bajo_barrera", x0 - 20, x1 + 20, -0.6, 0.6, -0.004, asf)
    rayas = E.mk_mat("raya_carril", (0.78, 0.78, 0.75), 0.6)
    for yy in (4.6, -4.6):
        for x in range(int(x0), int(x1), 12):
            E.plane("raya", x, x + 4, yy - 0.06, yy + 0.06, 0.004, rayas)
    for k in range(int(x0 / 4), int(x1 / 4)):
        x = 4 * k
        inst("SM_Camellon_Barrera_Concreto_4m", (x, 0, 0), -90)
        inst("SM_Acotamiento_Int_4m", (x, 0.85, 0), -90)
        inst("SM_Acotamiento_Int_4m", (x + 4, -0.85, 0), 90)
        inst("SM_Acotamiento_Ext_4m", (x + 4, 8.2, 0), 90)
        inst("SM_Acotamiento_Ext_4m", (x, -8.2, 0), -90)
    # defensa metalica en W (de A: aqui un proxy simple de prueba, no se entrega)
    gr = E.mk_mat("defensa_proxy", (0.62, 0.64, 0.64), 0.35)
    for sy in (11.0, -11.0):
        E.plane("viga", x0 - 20, x1 + 20, sy - 0.15, sy + 0.15, 0.62, gr)
        for x in range(int(x0), int(x1), 4):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, sy, 0.38)); p = bpy.context.active_object
            p.scale = (0.1, 0.18, 0.78); p.data.materials.append(gr)
    for x in range(int(x0), int(x1), 25):
        inst("SM_Poste_Delineador_Blanco", (x, 10.45, 0), -90)
        inst("SM_Poste_Delineador_Blanco", (x + 4, -10.45, 0), 90)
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
    # pie del talud (x=4.7..5.25 del acotamiento): pasto y grava que mezclan el talud con el terreno
    for k, x in enumerate(range(-120, 150, 4)):
        r = rng.random()
        yy = 8.2 + 5.0
        if r < 0.6:
            decal(f"D_pasto_borde_{'AB'[k % 2]}.png", (x + 2, yy + 0.3), (4.0, 1.0), 180, z=-0.935)
        elif r < 0.85:
            decal(f"D_grava_borde_{'AB'[k % 2]}.png", (x + 2, yy + 0.3), (4.0, 1.0), 180, z=-0.935)
        if rng.random() < 0.6:
            decal(f"D_pasto_borde_{'AB'[(k + 1) % 2]}.png", (x + 2, -yy - 0.3), (4.0, 1.0), 0, z=-0.935)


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
    E.camera((-3.0, 7.2, 0.85), (28, 11.4, -0.45), 28, fstop=5.0)
    E.render("escena_02_acotamiento_cerca", 1600, 900, SAMPLES, exposure=-0.6)


def scene_urbano(rng):
    new_scene(); sc = bpy.context.scene
    # Masaryk REAL (layout.json del juego): camellon 2.61 m, cada cuerpo 7 m (1.305..8.305), banqueta 6 m. Guarnicion en las orillas.
    t = E.make_terrain(); t.location.z = -0.62
    asf = E.make_asphalt()
    acera = E.mk_mat("acera", (0.52, 0.50, 0.47), 0.9)
    E.plane("calle_n", -60, 140, 1.305, 8.305, 0.0, asf); E.plane("calle_s", -60, 140, -8.305, -1.305, 0.0, asf)
    E.plane("calle_centro", -60, -4.0, -1.305, 1.305, 0.0, asf)
    E.plane("acera_n", -60, 140, 8.475, 14.3, 0.17, acera); E.plane("acera_s", -60, 140, -14.3, -8.475, 0.17, acera)
    rayas = E.mk_mat("raya_urb", (0.8, 0.8, 0.78), 0.6)
    for x in range(-20, 140, 10):
        E.plane("raya", x, x + 3, 4.8, 4.92, 0.004, rayas); E.plane("raya", x, x + 3, -4.92, -4.8, 0.004, rayas)
    for k in range(0, 36):
        x = -4 + 4 * k
        inst("SM_Camellon_Jardinera_Masaryk_4m", (x, 0, 0), -90)
        inst("SM_Guarnicion_4m", (x, 8.505, 0), -90)               # guarnicion de banqueta: ocupa y 8.305..8.505
        inst("SM_Guarnicion_4m", (x + 4, -8.505, 0), 90)
    inst("SM_Camellon_Jardinera_Remate", (-4, 0, 0), 90, (1.305, 1.305, 1.0))
    for x, y, p in ((10, 5.0, "A"), (38, 9.0, "B"), (70, 6.0, "A")):
        decal(f"D_grietas_asfalto_{p}.png", (x, y), (2.4, 2.4), rng.uniform(0, 360))
    decal("D_mancha_aceite_A.png", (22, 8.4), (1.3, 1.3), 30); decal("D_mancha_aceite_B.png", (54, 4.6), (1.3, 1.3), 80)
    decal("D_marcas_frenado_A.png", (30, 5.5), (1.0, 4.0), 90, intensity=0.8)
    inst("SM_Puesto_Fruta", (16, 13.6, 0), 0); inst("SM_Puesto_Elotes", (4, 13.0, 0), -6)
    inst("SM_Puesto_Tacos", (36, 13.8, 0), 3)
    E.load_pines()
    E.scatter_pines(rng, 70, ymin=30, ymax=140, xr=(-60, 160), clear=())
    o, bg = E.sun_dir(sc, 14, -25, 9.0, (1.0, 0.66, 0.38), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.4
    E.camera((-10.0, 5.6, 1.2), (24, 0.6, 0.2), 26, fstop=None)
    E.render("escena_03_camellon_urbano", 1600, 900, SAMPLES, exposure=-0.6)


def scene_talud(rng):
    new_scene(); sc = bpy.context.scene
    highway(rng); desgaste(rng)
    o, bg = E.sun_dir(sc, 18, 30, 9.0, (1.0, 0.7, 0.42), sky_rot=215)
    bg.inputs['Strength'].default_value = 0.4
    E.camera((6.0, 19.0, 1.5), (10.0, 9.8, -0.35), 32, fstop=None)
    E.render("escena_04_talud_corte", 1600, 900, SAMPLES, exposure=-0.6)


SC = dict(autopista=scene_autopista, acotamiento=scene_acotamiento, urbano=scene_urbano, talud=scene_talud)
for k, f in SC.items():
    if WHICH in ("todas", k):
        f(random.Random(11))
print("LISTO")

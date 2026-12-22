"""Parada de tacos a pie de carretera (Claude B1, PC-2): arma la escena con props de Meshy ya existentes.
blender -b --python escena_tacos.py -- <PC2> <Import/PropsMX> <cazo.glb> <fila|dia|noche> <muestras> <escala%> <salida.png>"""
import sys, math, random, glob
import bpy
from mathutils import Vector, Matrix
from mathutils import noise as mn
PC2, PM, CAZO, MODO, SAM, PCT, OUT = sys.argv[sys.argv.index("--") + 1:][:7]
L5 = f"{PC2}/lote_05/carretera_borde/texturas"; CH = PM.replace("PropsMX", "Characters")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection; NOCHE = MODO == "noche"; LIB = {}; rng = random.Random(4)
ALTO = dict(PuestoTacos=2.4, PuestoQuesadillas=2.7, PuestoJugos=2.3, CarritoElotes=2.2, CilindroGas=1.2, Garrafon=.6, BoteBasuraCDMX=1.2, CarritoTamales=2.2, CarritoCamotes=2.0, SillaBolero=2.1, PuestoTianguis=2.6, Cazo=.74)


def cargar(n):
    if n not in LIB:
        ruta = CAZO if n == "Cazo" else f"{PM}/{n}/SM_{n}.glb"
        antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); nuevos = [o for o in bpy.data.objects if o not in antes]
        bpy.context.view_layer.update(); mallas = [o for o in nuevos if o.type == 'MESH']
        me = mallas[0].data.copy(); me.transform(mallas[0].matrix_world)
        for o in nuevos:
            bpy.data.objects.remove(o)
        xs, ys, zs = ([v.co[i] for v in me.vertices] for i in range(3))
        k = ALTO[n] / (max(zs) - min(zs))                               # altura real, pivote al centro de la base
        me.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
        LIB[n] = me
    return LIB[n]


def pon(n, x, y, giro=0):
    o = bpy.data.objects.new(n, cargar(n)); COL.objects.link(o); o.location = (x, y, 0); o.rotation_euler[2] = math.radians(giro); return o


def mat(name, color=(.5, .5, .5), rough=.8, tex=None, mundo=0, emi=0, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes.new, nt.links.new; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I['Base Color'].default_value = (*color, 1); I['Roughness'].default_value = rough
    g = N("ShaderNodeNewGeometry")
    if tex:
        t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True)
        mp = N("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (1 / mundo,) * 3; Lk(g.outputs['Position'], mp.inputs[0]); Lk(mp.outputs[0], t.inputs[0]); Lk(t.outputs[0], I['Base Color'])
    if emi:
        I['Emission Color'].default_value = (*color, 1); I['Emission Strength'].default_value = emi
    if bump:
        nz = N("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = 40; Lk(g.outputs['Position'], nz.inputs[0]); bp = N("ShaderNodeBump"); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; Lk(nz.outputs[0], bp.inputs['Height']); Lk(bp.outputs[0], I['Normal'])
    return m


def tx(p):
    f = sorted(glob.glob(f"{L5}/*{p}*_BC.png")); return f[0] if f else None


D = f"{PC2}/escena_tacos"; T4 = f"{PC2}/lote_04/puestos_carretera/texturas"; TA = f"{PC2}/lote_02/arboles/texturas"
SLOT = {}


def ranura(nombre):
    """material por nombre de ranura para los FBX ya existentes del proyecto"""
    if nombre in SLOT:
        return SLOT[nombre]
    m = bpy.data.materials.new("r_" + nombre); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes.new, nt.links.new; b = nt.nodes["Principled BSDF"]; I = b.inputs

    def img(p, alfa=False, cerrado=False):
        t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True)
        if cerrado:
            t.interpolation = 'Closest'
        Lk(t.outputs[0], I['Base Color'])
        if alfa:
            Lk(t.outputs[1], I['Alpha'])

    def liso(c, r=.5, metal=0, coat=0):
        I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = r; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat
    I['Roughness'].default_value = .65
    hoja = nombre.split("/")
    if nombre == "M_MA_Paleta":
        img(f"{T4}/T_paleta_puestos_BC.png", cerrado=True)
    elif nombre == "M_MA_Madera":
        img(f"{T4}/T_madera_vieja_BC.png")
    elif nombre == "M_MA_Letrero":
        img(f"{T4}/T_letreros_BC.png")
    elif nombre == "M_MA_Lona":
        img(f"{T4}/T_lona_puestos_BC.png")
    elif hoja[0] == "MI_hojas":
        img(f"{TA}/T_hojas_{hoja[1]}_BC.png", alfa=True)
    elif hoja[0] == "MI_corteza":
        img(f"{TA}/T_corteza_surcada_parda_BC.png"); I['Roughness'].default_value = .9
    elif nombre in ("MI_nopal", "MI_maguey"):                           # la textura es puntero LFS en esta PC: verde procedural
        g = N("ShaderNodeNewGeometry"); n = N("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 8; Lk(g.outputs['Position'], n.inputs[0])
        rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position, e[1].position = .35, .68
        e[0].color, e[1].color = ((.035, .085, .02, 1), (.11, .2, .05, 1)) if nombre == "MI_nopal" else ((.045, .1, .075, 1), (.17, .25, .17, 1))
        Lk(n.outputs[0], rp.inputs[0]); Lk(rp.outputs[0], I['Base Color']); I['Roughness'].default_value = .55
    elif nombre == "M_MA_Plastico_Mueble":                              # color por objeto, plastico usado
        o = N("ShaderNodeObjectInfo"); Lk(o.outputs['Color'], I['Base Color']); g = N("ShaderNodeNewGeometry"); n = N("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 8; Lk(g.outputs['Position'], n.inputs[0])
        r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; r.inputs[3].default_value = .22; r.inputs[4].default_value = .55; Lk(n.outputs[0], r.inputs[0]); Lk(r.outputs[0], I['Roughness'])
    else:
        c, r, me, co = dict(Barro=((.22, .065, .025), .45, 0, .3), Salsa_Roja=((.35, .012, .005), .18, 0, 0), Salsa_Verde=((.09, .2, .01), .2, 0, 0), Limon=((.2, .38, .02), .35, 0, 0),
                            Refresco=((.12, .035, .008), .07, 0, 1), Tapa=((.5, .02, .02), .3, 1, 0), Salsa_Botella=((.4, .05, .006), .12, 0, 1), Acero=((.6, .6, .62), .25, 1, 0),
                            Letra_Silla=((.8, .8, .76), .4, 0, 0), Papel=((.75, .73, .68), .8, 0, 0), Plato=((.62, .5, .35), .3, 0, .4), Tortilla=((.55, .36, .14), .75, 0, 0), Carne=((.17, .045, .012), .35, 0, 0))[nombre[5:]]
        liso(c, r, me, co)
    SLOT[nombre] = m; return m


def fbx(ruta, x, y, giro=0, color=(1, 1, 1), z=0, escala=1.0, especie=""):
    if ruta not in LIB:
        antes = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ruta, axis_forward='-Y', axis_up='Z'); nuevos = [o for o in bpy.data.objects if o not in antes]
        o0 = [o for o in nuevos if o.type == 'MESH'][0]; bpy.context.view_layer.update(); me = o0.data.copy(); me.transform(o0.matrix_world)
        for o in nuevos:
            bpy.data.objects.remove(o)
        for i, s in enumerate(me.materials):
            n = s.name.split('.')[0]; me.materials[i] = ranura(n + "/" + especie if n == "MI_hojas" else n)
        LIB[ruta] = me
    o = bpy.data.objects.new("f", LIB[ruta]); COL.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(giro); o.color = (*color, 1); o.scale = (escala,) * 3; return o


def persona(nombre, clip, cuadro, x, y, giro):
    """personaje del juego en una pose de su animacion, horneado a malla fija; mira hacia -Y con giro 0"""
    antes = set(bpy.data.objects); acc = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=f"{CH}/SK_{nombre}.fbx"); cuerpo = [o for o in bpy.data.objects if o not in antes]
    bpy.ops.import_scene.fbx(filepath=f"{CH}/A_{nombre}_{clip}.fbx"); extra = [o for o in bpy.data.objects if o not in antes and o not in cuerpo]
    arm = [o for o in cuerpo if o.type == 'ARMATURE'][0]; nueva = [a for a in bpy.data.actions if a not in acc][-1]
    arm.animation_data_create(); arm.animation_data.action = nueva
    if nueva.slots:
        arm.animation_data.action_slot = nueva.slots[0]
    sc.frame_set(cuadro); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hechas = []
    for o in [o for o in cuerpo if o.type == 'MESH']:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); hechas.append(me)
    for o in cuerpo + extra:
        bpy.data.objects.remove(o)
    zs = [v.co.z for me in hechas for v in me.vertices]; xs = [v.co.x for me in hechas for v in me.vertices]; ys = [v.co.y for me in hechas for v in me.vertices]
    k = dict(Man1=1.72, Man2=1.76, Man3=1.70, Woman1=1.64, Woman2=1.66, Karen=1.67, Gotica=1.64, Marimbero=1.68, Chacal=1.70)[nombre] / (max(zs) - min(zs))
    T = Matrix.Scale(k, 4) @ Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))
    m = bpy.data.materials.new("p_" + nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{CH}/T_{nombre}_BaseColor.png"); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    for me in hechas:
        me.transform(T); me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new(nombre, me); COL.objects.link(o); o.location = (x, y, 0); o.rotation_euler[2] = math.radians(giro)


def amueblar():
    M4 = f"{PC2}/lote_04/puestos_carretera/mallas"; A = f"{PC2}/lote_02/arboles/mallas"; MU_ = f"{D}/mallas"
    ROJO_, BLANCO_, AZUL_ = (.42, .012, .008), (.68, .68, .64), (.012, .07, .3)
    # mesas: sillas colocadas segun la vista (izquierda, derecha, fondo) para que ninguna tape a otra
    for x, y, c, lados in ((-2.7, -2.5, ROJO_, "IDF"), (3.7, -2.8, BLANCO_, "IDF"), (-.5, -3.9, AZUL_, "ID"), (-5.1, -2.9, ROJO_, "IF"), (6.9, -3.0, ROJO_, "DF")):
        fbx(f"{MU_}/SM_Mesa_Monobloc.fbx", x, y, rng.uniform(-8, 8), c); fbx(f"{MU_}/SM_Servicio_Mesa.fbx", x, y, rng.uniform(-40, 40), z=.738)
        vista = math.degrees(math.atan2(y + 8.6, x + 6.9))               # de la camara hacia la mesa
        modelo = "SM_Silla_Chispa" if c == ROJO_ else "SM_Silla_Monobloc"
        for l in lados:
            a = vista + dict(I=92, D=-92, F=0)[l]; d = .86 if l == "F" else .74
            fbx(f"{MU_}/{modelo}.fbx", x + d * math.cos(math.radians(a)), y + d * math.sin(math.radians(a)), a - 90 + dict(I=-28, D=28, F=0)[l] + rng.uniform(-7, 7), c)
    pon("PuestoTianguis", -10.6, 3.4, 30)
    for nombre, clip, cuadro, x, y, giro in (("Man1", "Idle", 10, -.35, -.62, 180), ("Man3", "Call", 25, -4.3, -.05, 172), ("Woman1", "Idle", 18, 4.15, -.2, 185),
                                              ("Woman2", "Phone", 30, -1.25, -1.2, 215), ("Karen", "Walk", 9, 1.55, -2.35, 70), ("Man2", "Walk", 16, 6.0, -1.35, -100),
                                              ("Gotica", "Phone", 20, 5.0, -3.7, 150), ("Marimbero", "Idle", 12, 8.1, -1.5, -55), ("Chacal", "Idle", 30, -7.5, -.7, 40)):
        persona(nombre, clip, cuadro, x, y, giro)
    for n, x, y, g, z in (("Cajon_Naranjas", 5.6, -.5, 12, 0), ("Cajon_Limones", 5.55, -.48, -6, .3), ("Cajon_Jitomates", 6.15, -.85, 30, 0), ("Cajon_Madera", -5.95, -.15, -20, 0), ("Cartel_Pie", 1.2, -1.9, -25, 0), ("Cartel_Pie", -6.7, -1.0, 30, 0)):
        fbx(f"{M4}/SM_{n}.fbx", x, y, g, z=z)
    fbx(f"{M4}/SM_Sombrilla_Azul.fbx", 3.7, -2.8, 0)
    for x in (-5.6, -2.4, .8, 4.0, 7.2):
        fbx(f"{M4}/SM_Papel_Picado.fbx", x, -1.22, 0, z=2.62)
    for k in range(26):                                                  # nopales y magueyes atras
        n = rng.choice(("SM_nopal", "SM_maguey", "SM_nopal")); x = -16 + k * 1.3 + rng.uniform(-.6, .6)
        fbx(f"{A}/{n}.fbx", x, rng.uniform(4.8, 9), rng.uniform(0, 360), escala=rng.uniform(.8, 1.35))
    for x, y, g, s in ((-15, 16, 20, 1.0), (-3, 24, 140, 1.15), (13, 17, 260, .9), (27, 30, 60, 1.1), (-30, 34, 0, 1.2)):
        sp = "jacaranda" if x in (-3, 27) else "ficus"
        fbx(f"{A}/SM_arbol_{'jacaranda_flor' if sp == 'jacaranda' else 'ficus'}.fbx", x, y, g, escala=s * .72, especie=sp)


def plano(x0, x1, y0, y1, z, m):
    me = bpy.data.meshes.new("p"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); COL.objects.link(bpy.data.objects.new("p", me))


def luz(p, e, color, r=.1):
    l = bpy.data.lights.new("l", 'POINT'); l.energy = e; l.color = color; l.shadow_soft_size = r; o = bpy.data.objects.new("l", l); COL.objects.link(o); o.location = p


AS = mat("asf", tex=tx("asfalto_acotamiento"), mundo=4, bump=.4); GR = mat("grava", (.2, .15, .1), tex=tx("grava"), mundo=2.5, rough=.95, bump=1)
PA = mat("pasto", (.09, .08, .025), tex=tx("pasto"), mundo=3); BL = mat("bl", (.6, .6, .56), .6)
plano(-200, 300, -16, -6, 0, AS); plano(-200, 300, -6.35, -6.2, .006, BL); plano(-200, 300, -6, 7, 0, GR); plano(-600, 600, 7, 600, -.01, PA); plano(-600, 600, -600, -16, -.01, PA)
piedra = bpy.data.meshes.new("piedra"); import bmesh
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(piedra); bm.free(); piedra.materials.append(mat("pd", (.13, .1, .075), .95))
for _ in range(2200):                                                   # grava suelta
    o = bpy.data.objects.new("pd", piedra); COL.objects.link(o); s = rng.uniform(.008, .035); o.scale = (s, s * rng.uniform(.6, 1.4), s * .55); o.location = (rng.uniform(-9, 9), rng.uniform(-6, 4), s * .3); o.rotation_euler[2] = rng.uniform(0, 6.3)

if MODO == "fila":                                                      # para ver hacia donde mira cada prop
    for i, n in enumerate(k for k in ALTO if k != "Cazo"):
        pon(n, -12 + i * 3.1, 0)
else:
    pon("PuestoTacos", 0, .3, 0); pon("PuestoQuesadillas", -4.6, 1.4, 12); pon("PuestoJugos", 4.4, .9, -14)
    pon("Cazo", 2.05, -.75, -20)
    pon("CilindroGas", -1.65, .55, 30); pon("Garrafon", 1.55, .35, 0); pon("BoteBasuraCDMX", -6.8, -.6, 20); pon("CarritoElotes", 7.6, -.2, -30)
    pon("CarritoTamales", -7.4, 2.6, 25); pon("CarritoCamotes", 9.3, 2.4, -55); pon("SillaBolero", 6.2, 3.4, -20)
    amueblar()
    foco = mat("foco", (1, .55, .2), emi=18 if NOCHE else 2); cable = mat("cable", (.01, .01, .01), .5)
    esf = bpy.data.meshes.new("f"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.045); bm.to_mesh(esf); bm.free(); esf.materials.append(foco)
    for x0, x1 in ((-7.2, -2.2), (-2.2, 2.6), (2.6, 8.4)):               # foquitos colgados entre postes
        pts = [Vector((x0 + (x1 - x0) * t, -1.25, 3.15 - .32 * 4 * t * (1 - t))) for t in (i / 14 for i in range(15))]
        cu = bpy.data.curves.new("c", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .007; sp = cu.splines.new('POLY'); sp.points.add(14)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
        cu.materials.append(cable); COL.objects.link(bpy.data.objects.new("c", cu))
        for i, p in enumerate(pts[1:-1]):
            o = bpy.data.objects.new("f", esf); COL.objects.link(o); o.location = p - Vector((0, 0, .06))
            if NOCHE and i % 2 == 1:
                luz(o.location, 38, (1, .62, .28), .05)
    for x in (-7.2, -2.2, 2.6, 8.4):
        bpy.ops.mesh.primitive_cylinder_add(radius=.04, depth=3.2, location=(x, -1.25, 1.6)); bpy.context.object.data.materials.append(mat("poste", (.1, .06, .03), .8))
    if NOCHE:
        luz((-.7, -.15, 1.55), 30, (1, .3, .08), .06)                   # fuego del trompo
        for lx, ly, lz, e in ((-4.6, .2, 2.05, 75), (.15, -.25, 1.95, 60), (4.4, .1, 1.85, 55), (7.6, -.6, 1.9, 25)):
            luz((lx, ly, lz), e, (1, .72, .42), .12)                    # foco bajo cada toldo

ang = [2 * math.pi * i / 240 for i in range(241)]
hh = [70 * max(.12, .55 + .9 * mn.noise(Vector((math.cos(a) * 3.1 + 5, math.sin(a) * 3.1, 0)))) for a in ang]; hh[-1] = hh[0]
ve = [(600 * math.cos(a), 600 * math.sin(a), -2) for a in ang] + [(600 * math.cos(a), 600 * math.sin(a), h) for a, h in zip(ang, hh)]
hm = bpy.data.meshes.new("h"); hm.from_pydata(ve, [], [(i, i + 1, i + 242, i + 241) for i in range(240)]); hm.materials.append(mat("sierra", (.035, .05, .06), 1)); COL.objects.link(bpy.data.objects.new("h", hm))
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); COL.objects.link(co); sc.camera = co
p, q, mm = ((0, -34, 6), (0, 0, 1), 35) if MODO == "fila" else ((-6.9, -8.6, 1.8), (-.1, .2, 1.3), 32)
co.location = p; co.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm
if MODO != "fila":
    cam.dof.use_dof = True; cam.dof.focus_distance = (Vector((0, -.3, 1.2)) - Vector(p)).length; cam.dof.aperture_fstop = 3.2
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky"); bg = nt.nodes["Background"]
if NOCHE:
    bg.inputs[0].default_value = (.03, .05, .11, 1); bg.inputs[1].default_value = 1.1
else:
    sky.sun_elevation = math.radians(9); sky.sun_rotation = math.radians(222); nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .3
sc.render.engine = 'CYCLES'; pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'OPTIX'; pref.get_devices()
for d in pref.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = int(SAM); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25 if NOCHE else -.65
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, int(PCT); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("RENDER", OUT)

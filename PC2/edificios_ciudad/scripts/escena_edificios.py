"""Escena de prueba: arma edificios apilando los FBX entregados y hace un render.
blender -b --python escena_edificios.py -- <PC2> <familias|calle_dia|calle_noche> <muestras> <escala%> <salida.png>"""
import sys, math, random
import bpy
from mathutils import Vector
PC2, MODO, SAM, PCT, OUT = sys.argv[sys.argv.index("--") + 1:][:5]
E = f"{PC2}/edificios_ciudad"; MU = f"{PC2}/lote_03/fachadas_superficies/muros"; L5 = f"{PC2}/lote_05/carretera_borde/texturas"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection; NOCHE = MODO.endswith("noche"); LIB = {}; rng = random.Random(12)
MUROS = dict(Aplanado="T_muro_aplanado_cal_sucio_cc0", Ladrillo="T_muro_ladrillo_rojo_sucio_cc0", Concreto="T_muro_concreto_aparente_cc0",
             Estuco_Descascarado="T_muro_estuco_descascarado_cc0", Estuco_Ladrillo="T_muro_estuco_ladrillo_expuesto_cc0", Cantera="T_muro_cantera_calida_cc0")


def mat(name, base=None, tint=False, normal=True, emi=None, mundo=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new

    def tex(p, nc=False):
        t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True)
        if nc:
            t.image.colorspace_settings.name = 'Non-Color'
        if mundo:
            g = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (1 / mundo,) * 3; L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], t.inputs[0])
        return t.outputs[0]

    def mul(a, c2, f=1.):
        x = N("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = f; L(a, x.inputs[6])
        if isinstance(c2, tuple):
            x.inputs[7].default_value = c2
        else:
            L(c2, x.inputs[7])
        return x.outputs[2]
    c = tex(base + "_BC.png")
    if tint:
        c = mul(c, N("ShaderNodeObjectInfo").outputs['Color'])
    if not mundo:                                                # suciedad por vertice + mancha grande
        v = N("ShaderNodeVertexColor"); v.layer_name = "Suciedad"; g = N("ShaderNodeNewGeometry"); n = N("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = .55; n.inputs['Detail'].default_value = 8
        L(g.outputs['Position'], n.inputs[0]); k = N("ShaderNodeMath"); k.operation = 'MULTIPLY'; L(v.outputs[0], k.inputs[0]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .65; L(n.outputs[0], r.inputs[0]); L(r.outputs[0], k.inputs[1])
        x = N("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; L(k.outputs[0], x.inputs[0]); L(c, x.inputs[6]); x.inputs[7].default_value = (.36, .31, .26, 1); c = x.outputs[2]
    L(c, b.inputs['Base Color'])
    import os
    if os.path.exists(base + "_R.png"):
        L(tex(base + "_R.png", True), b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = .6
    if normal and os.path.exists(base + "_N.png"):
        s, j, i = N("ShaderNodeSeparateColor"), N("ShaderNodeCombineColor"), N("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; q = N("ShaderNodeNormalMap")
        L(tex(base + "_N.png", True), s.inputs[0]); L(s.outputs[0], j.inputs[0]); L(s.outputs[1], i.inputs[1]); L(i.outputs[0], j.inputs[1]); L(s.outputs[2], j.inputs[2]); L(j.outputs[0], q.inputs['Color']); L(q.outputs[0], b.inputs['Normal'])
    if emi:
        L(tex(emi), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.2 if NOCHE else 0
    return m


T = E + "/texturas/"
MAT = {"M_MA_Muro_" + k: mat("M_MA_Muro_" + k, f"{MU}/{v}", tint=k == "Aplanado") for k, v in MUROS.items()}
MAT.update({"M_MA_Ventana": mat("M_MA_Ventana", T + "T_ventanas_ciudad", emi=T + "T_ventanas_ciudad_E.png"), "M_MA_Cortina": mat("M_MA_Cortina", T + "T_cortina_metalica"),
            "M_MA_Detalle": mat("M_MA_Detalle", T + "T_detalle_ciudad"), "M_MA_Rotulo_Ciudad": mat("M_MA_Rotulo_Ciudad", T + "T_rotulos_ciudad")})


def pieza(n):
    if n not in LIB:
        a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{E}/mallas/{n}.fbx", axis_forward='-Y', axis_up='Z'); new = [o for o in bpy.data.objects if o not in a]
        me = [o for o in new if o.type == 'MESH'][0].data
        for i, s in enumerate(me.materials):
            me.materials[i] = MAT[s.name.split('.')[0]]
        for o in new:
            bpy.data.objects.remove(o)
        LIB[n] = me
    return LIB[n]


TINTE = dict(Depa70=[(.95, .86, .70), (.80, .90, .92), (.96, .92, .86)], Autoconstruido=[(.93, .50, .34), (.50, .74, .80), (.95, .74, .34)], Comercio=[(.98, .95, .88), (.72, .84, .74), (.92, .70, .56)],
             Oficina=[(1, 1, 1)], Vecindad=[(.95, .62, .26), (.74, .27, .20), (.42, .60, .74), (.96, .88, .74)], Condominio=[(.95, .92, .86)])


def edificio(f, t, pisos, x, y, rot=0, k=0):
    col = (*TINTE[f][k % len(TINTE[f])], 1); z = 0
    for i in range(pisos + 1):
        n = "Azotea" if i == pisos else "PB" if i == 0 else "Piso" + "AB"[(i + k) % 2]
        o = bpy.data.objects.new(n, pieza(f"SM_Ed_{f}_{t}_{n}")); COL.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rot); o.color = col; z += 3.2


def plano(x0, x1, y0, y1, z, m):
    me = bpy.data.meshes.new("p"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new("p", me); COL.objects.link(o)


AS = mat("asf", L5 + "/T_asfalto_acotamiento", mundo=4); BA = mat("ban", MU + "/T_muro_concreto_aparente_cc0", mundo=5)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); COL.objects.link(co); sc.camera = co


def mira(p, q, mm):
    co.location = p; co.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm


FA = list(TINTE)
if MODO == "familias":
    plano(-90, 90, -60, 60, 0, BA); x = -50
    for i, (f, t, n) in enumerate(zip(FA, ("M", "S", "M", "L", "M", "M"), (4, 3, 3, 5, 3, 5))):
        w = dict(S=10, M=14, L=17)[t]; x += w / 2; edificio(f, t, n, x, 0, k=i); x += w / 2 + 2.6
    mira((-6, -66, 9), (-6, 0, 7.0), 25)
else:                                                            # calle: 16 m de asfalto, como la urbana de la laptop
    plano(-60, 260, -8, 8, 0, AS); plano(-60, 260, 8, 12, .15, BA); plano(-60, 260, -12, -8, .15, BA); plano(-60, 260, 12, 80, .14, BA); plano(-60, 260, -80, -12, .14, BA)
    for s in (1, -1):
        x = -30; ant = None
        while x < 210:
            f = rng.choice([q for q in FA if q != ant]); ant = f; t = rng.choice("SMML"); w, d = dict(S=(10, 10), M=(14, 12), L=(17, 15))[t]
            edificio(f, t, rng.choice((3, 3, 4, 4, 5, 6)), x + w / 2, s * (12 + d / 2 + .1), 0 if s > 0 else 180, rng.randrange(6)); x += w + rng.choice((.15, .15, 1.2))
    lin = bpy.data.materials.new("lin"); lin.use_nodes = True; lin.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.5, .33, .05, 1)
    for y in (-.2, .1):
        plano(-60, 260, y, y + .1, .012, lin)
    mira((-6, -3.2, 1.75), (40, 2.6, 5.6), 24) if MODO != "calle_cerca" else mira((22, 3.0, 1.7), (33, 12.2, 3.0), 28)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky"); bg = nt.nodes["Background"]
if NOCHE:
    bg.inputs[0].default_value = (.012, .02, .045, 1); bg.inputs[1].default_value = .7
    for i in range(9):
        for s in (1, -1):
            l = bpy.data.lights.new("f", 'POINT'); l.energy = 900; l.color = (1, .56, .24); l.shadow_soft_size = .15; o = bpy.data.objects.new("f", l); COL.objects.link(o); o.location = (i * 22 + (s > 0) * 11 - 8, s * 7.4, 6.8)
else:
    sky.sun_elevation = math.radians(8 if MODO != "familias" else 28); sky.sun_rotation = math.radians(-62 if MODO != "familias" else 215); nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .32 if MODO != "familias" else .2
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = int(SAM); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, int(PCT); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("RENDER", OUT)

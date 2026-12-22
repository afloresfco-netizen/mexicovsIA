"""Render de prueba de los trailers en autopista al atardecer.
blender -b --python escena_trailer.py -- <PC2> <salida_trailer> <cerca|flota> <muestras> <escala%> <salida.png>"""
import sys, math, os, glob
import bpy
from mathutils import Vector
PC2, D, MODO, SAM, PCT, OUT = sys.argv[sys.argv.index("--") + 1:][:6]
MU = f"{PC2}/lote_03/fachadas_superficies/muros"; L5 = f"{PC2}/lote_05/carretera_borde/texturas"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection


def base_mat(name, color=(.5, .5, .5), metal=0, rough=.5, coat=0, polvo=.9, obj=False, tex=None, rtex=None, mundo=0, emi=0, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes.new, nt.links.new; b = nt.nodes["Principled BSDF"]; I = b.inputs
    g = N("ShaderNodeNewGeometry")

    def img(p, nc=False):
        t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True)
        if nc:
            t.image.colorspace_settings.name = 'Non-Color'
        if mundo:
            mp = N("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (1 / mundo,) * 3; Lk(g.outputs['Position'], mp.inputs[0]); Lk(mp.outputs[0], t.inputs[0])
        return t.outputs[0]

    def noise(sc_):
        n = N("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = 9; Lk(g.outputs['Position'], n.inputs[0]); return n.outputs[0]

    def rng(src, a, b_, c, d):
        r = N("ShaderNodeMapRange"); r.inputs[1].default_value = a; r.inputs[2].default_value = b_; r.inputs[3].default_value = c; r.inputs[4].default_value = d; Lk(src, r.inputs[0]); return r.outputs[0]
    I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .06
    if emi:
        I['Base Color'].default_value = (*color, 1); I['Emission Color'].default_value = (*color, 1); I['Emission Strength'].default_value = emi; return m
    if obj:
        c = N("ShaderNodeObjectInfo").outputs['Color']
    elif tex:
        c = img(tex)
    else:
        rgb = N("ShaderNodeRGB"); rgb.outputs[0].default_value = (*color, 1); c = rgb.outputs[0]
    if polvo:
        v = N("ShaderNodeVertexColor"); v.layer_name = "Suciedad"; k = N("ShaderNodeMath"); k.operation = 'MULTIPLY'
        Lk(v.outputs[0], k.inputs[0]); Lk(rng(noise(2.6), .36, .68, .15, polvo), k.inputs[1])
        x = N("ShaderNodeMix"); x.data_type = 'RGBA'; Lk(k.outputs[0], x.inputs[0]); Lk(c, x.inputs[6]); x.inputs[7].default_value = (.20, .145, .09, 1); c = x.outputs[2]
        rr = N("ShaderNodeMix"); rr.data_type = 'FLOAT'; Lk(k.outputs[0], rr.inputs[0]); Lk(rng(noise(14), .3, .7, rough * .75, min(1, rough * 1.25)), rr.inputs[2]); rr.inputs[3].default_value = .85; Lk(rr.outputs[0], I['Roughness'])
    elif rtex:
        Lk(img(rtex, True), I['Roughness'])
    else:
        I['Roughness'].default_value = rough
    Lk(c, I['Base Color'])
    if bump:
        bp = N("ShaderNodeBump"); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01; Lk(noise(60), bp.inputs['Height']); Lk(bp.outputs[0], I['Normal'])
    return m


TX = f"{D}/texturas"
MAT = {
    "M_MA_Pintura": base_mat("p", metal=.35, rough=.28, coat=.7, obj=True, polvo=.8),
    "M_MA_Pintura_Blanca": base_mat("pb", (.62, .62, .60), rough=.34, coat=.3),
    "M_MA_Pintura_Roja": base_mat("pr", (.38, .02, .015), rough=.3, coat=.5),
    "M_MA_Aluminio": base_mat("al", (.62, .62, .63), metal=1, rough=.24, polvo=.75),
    "M_MA_Hule": base_mat("hu", (.012, .012, .012), rough=.82, polvo=.55, bump=.35),
    "M_MA_Plastico_Negro": base_mat("pn", (.022, .022, .024), rough=.45, polvo=.7),
    "M_MA_Vidrio": base_mat("vi", (.008, .012, .016), rough=.03, coat=1, polvo=0),
    "M_MA_Paleta": base_mat("pa", (.45, .2, .04), rough=.5),
    "M_MA_Madera": base_mat("ma", (.13, .075, .035), rough=.7, bump=.5),
    "M_MA_Ladrillo": base_mat("la", tex=f"{MU}/T_muro_ladrillo_rojo_sucio_cc0_BC.png", rough=.85, polvo=.25, bump=.5),
    "M_MA_Rotulo_Paradero": base_mat("ro", tex=f"{TX}/T_rotulos_paradero_BC.png", rough=.38, coat=.3, polvo=.55),
    "M_MA_Luz_Calida": base_mat("lc", (1, .45, .05), emi=1.4), "M_MA_Luz_Roja": base_mat("lr", (1, .02, .01), emi=1.6), "M_MA_Luz_Faro": base_mat("lf", (1, .9, .7), emi=.9)}
LIB = {}


def malla(n):
    if n not in LIB:
        a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{D}/mallas/{n}.fbx", axis_forward='-Y', axis_up='Z'); new = [o for o in bpy.data.objects if o not in a]
        me = [o for o in new if o.type == 'MESH'][0].data
        for i, s in enumerate(me.materials):
            me.materials[i] = MAT[s.name.split('.')[0]]
        for o in new:
            bpy.data.objects.remove(o)
        LIB[n] = me
    return LIB[n]


def pon(n, loc, rot=0, color=(1, 1, 1)):
    o = bpy.data.objects.new(n, malla(n)); COL.objects.link(o); o.location = loc; o.rotation_euler[2] = math.radians(rot); o.color = (*color, 1); return o


def trailer(x, y, rem, color, rot=0):
    a = math.radians(rot)
    pon("SM_Tractocamion", (x, y, 0), rot, color); pon(rem, (x - 1.95 * math.cos(a), y - 1.95 * math.sin(a), 0), rot)


def plano(x0, x1, y0, y1, z, m, z1=None):
    z1 = z if z1 is None else z1
    me = bpy.data.meshes.new("p"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z1), (x0, y1, z1)], [], [(0, 1, 2, 3)]); me.materials.append(m); COL.objects.link(bpy.data.objects.new("p", me))


def suelo(name, patron, mundo, color, rough=.9):
    f = sorted(glob.glob(f"{L5}/*{patron}*_BC.png"))
    return base_mat(name, color, tex=f[0] if f else None, rough=rough, mundo=mundo, polvo=0, bump=.4)


AS = suelo("asf", "asfalto", 4, (.03, .03, .03)); PA = suelo("pas", "pasto", 3, (.09, .08, .025)); TA = suelo("tal", "talud", 4, (.16, .1, .05))
CO = base_mat("con", tex=f"{MU}/T_muro_concreto_aparente_cc0_BC.png", rough=.8, mundo=3, polvo=0, bump=.3)
BL = base_mat("bl", (.62, .62, .58), rough=.6, polvo=0); AM = base_mat("am", (.55, .34, .02), rough=.6, polvo=0)
# autopista de la laptop: 22.6 m, barrera central, orilla blanca a +-8.2, acotamiento, defensa a +-11
plano(-200, 500, -11.3, 11.3, 0, AS)
for s in (1, -1):
    plano(-200, 500, s * 11.3, s * 12.9, 0, TA, -.9); plano(-950, 950, s * 12.9, s * 950, -.91, PA)
    plano(-200, 500, s * 8.2 - .08, s * 8.2 + .08, .006, BL); plano(-200, 500, s * .75 - .08, s * .75 + .08, .006, AM)
    for k in range(-20, 50):
        plano(k * 10, k * 10 + 4, s * 4.5 - .07, s * 4.5 + .07, .006, BL)
    for k in range(-20, 90):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(k * 3.0, s * 11.0, .4)); o = bpy.context.object; o.scale = (.1, .08, .8); o.data.materials.append(CO)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(100, s * 10.93, .68)); o = bpy.context.object; o.scale = (500, .06, .32); o.data.materials.append(MAT["M_MA_Aluminio"])
me = bpy.data.meshes.new("barrera"); pr = [(-.3, 0), (-.28, .1), (-.14, .3), (-.11, .9), (.11, .9), (.14, .3), (.28, .1), (.3, 0)]
me.from_pydata([(x, y, z) for x in (-200, 500) for y, z in pr], [], [(i, i + 1, i + 9, i + 8) for i in range(7)]); me.materials.append(CO); COL.objects.link(bpy.data.objects.new("barrera", me))

from mathutils import noise as mn
SI = base_mat("sierra", (.035, .05, .06), rough=1, polvo=0)
for d, alt, sem in ((620, 45, 1), (900, 100, 7)):                      # dos filas de cerros al fondo
    ang = [2 * math.pi * i / 240 for i in range(241)]
    hh = [alt * max(.12, .55 + .9 * mn.noise(Vector((math.cos(a) * 3.1 + sem, math.sin(a) * 3.1, 0))) + .25 * mn.noise(Vector((math.cos(a) * 11, math.sin(a) * 11 + sem, 0)))) for a in ang]
    hh[-1] = hh[0]
    ve = [(d * math.cos(a), d * math.sin(a), -2) for a in ang] + [(d * math.cos(a), d * math.sin(a), h) for a, h in zip(ang, hh)]
    hm = bpy.data.meshes.new("h"); hm.from_pydata(ve, [], [(i, i + 1, i + 242, i + 241) for i in range(240)]); hm.materials.append(SI); COL.objects.link(bpy.data.objects.new("h", hm))

cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); COL.objects.link(co); sc.camera = co


def mira(p, q, mm, f=None):
    co.location = p; co.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm
    if f:
        cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(f) - Vector(p)).length; cam.dof.aperture_fstop = 4


trailer(0, -6.3, "SM_Remolque_Caja_Seca", (.45, .02, .015))
if MODO == "cerca":
    mira((9.6, -1.4, 1.35), (1.2, -6.5, 1.75), 38, (2.5, -5.4, 1.5))
else:
    trailer(27, -2.9, "SM_Remolque_Pipa", (.02, .09, .28)); trailer(17, -6.3, "SM_Remolque_Plataforma_Carga", (.65, .65, .62))
    trailer(36, 6.3, "SM_Remolque_Caja_Seca", (.04, .18, .08), 180)
    mira((40, -10.2, 3.1), (10, -3.4, 1.7), 42, (27, -4, 2))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky"); bg = nt.nodes["Background"]
sc.view_settings.exposure = -.4 if MODO == "cerca" else -.1; sky.sun_elevation = math.radians(6.5); sky.sun_rotation = math.radians(38 if MODO == "cerca" else 62); sky.sun_disc = True
nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .3
sc.render.engine = 'CYCLES'; pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'OPTIX'; pref.get_devices()
for d in pref.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = int(SAM); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, int(PCT); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("RENDER", OUT)

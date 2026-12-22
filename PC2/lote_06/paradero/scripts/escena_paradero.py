"""Render de prueba de gasolinera, llantera y topes.
blender -b --python escena_paradero.py -- <PC2> <salida_paradero> <gas|llantera|noche> <muestras> <escala%> <salida.png>"""
import sys, os, glob, math
_h = os.path.dirname(os.path.abspath(__file__))
exec(open(f"{_h}/escena_trailer.py").read().split("# autopista de la laptop")[0])      # mismos materiales
NOCHE = MODO == "noche"
pal = sorted(glob.glob(f"{PC2}/**/T_paleta_puestos_BC.png", recursive=True))
mad = sorted(glob.glob(f"{PC2}/**/T_lamina_corrugada_BC.png", recursive=True))
MAT["M_MA_Paleta"] = base_mat("pa2", tex=pal[0], rough=.5, polvo=.5) if pal else MAT["M_MA_Paleta"]
MAT.update({"M_MA_Pintura_Azul": base_mat("paz", (.008, .045, .16), rough=.3, coat=.4), "M_MA_Pintura_Naranja": base_mat("pna", (.72, .17, .008), rough=.32, coat=.4),
            "M_MA_Pintura_Amarilla": base_mat("pam", (.78, .46, .006), rough=.4, coat=.2), "M_MA_Lamina": base_mat("lam", (.35, .36, .37), metal=.7, tex=mad[0] if mad else None, rough=.42, polvo=.5),
            "M_MA_Concreto": base_mat("cn", tex=f"{MU}/T_muro_concreto_aparente_cc0_BC.png", rough=.8, polvo=.6, bump=.3),
            "M_MA_Muro_Aplanado": base_mat("mu", tex=f"{MU}/T_muro_aplanado_cal_sucio_cc0_BC.png", rough=.85, polvo=.7, bump=.4),
            "M_MA_Luz_Fria": base_mat("lfr", (.85, .92, 1), emi=6 if NOCHE else 1.1), "M_MA_Luz_Calida": base_mat("lc2", (1, .56, .2), emi=14 if NOCHE else 1.6)})
for nom, col in (("Blanco", (.5, .49, .45)), ("Rojo", (.3, .018, .012)), ("Amarillo", (.55, .3, .005))):
    MAT["M_MA_Hule_" + nom] = base_mat("h" + nom, col, rough=.72, polvo=.85, bump=.35)
rl = base_mat("rlum", tex=f"{TX}/T_rotulos_paradero_BC.png", rough=.3, polvo=0)
if NOCHE:
    nt = rl.node_tree; b = nt.nodes["Principled BSDF"]; col = b.inputs['Base Color'].links[0].from_socket
    nt.links.new(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6
MAT["M_MA_Rotulo_Luminoso"] = rl
MAT["M_MA_Rotulo_Paradero"] = base_mat("ropa", tex=f"{TX}/T_rotulos_paradero_BC.png", rough=.75, polvo=.2)
def oxido(m, cantidad, escala):
    """Mezcla manchas de oxido sobre el color y quita brillo donde hay."""
    nt = m.node_tree; N, Lk = nt.nodes.new, nt.links.new; b = nt.nodes["Principled BSDF"]
    g = N("ShaderNodeNewGeometry"); n = N("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 12; n.inputs['Roughness'].default_value = .72; Lk(g.outputs['Position'], n.inputs[0])
    r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .62 - cantidad * .16; r.inputs[2].default_value = .66; Lk(n.outputs[0], r.inputs[0])
    for nombre, valor, tipo in (('Base Color', (.10, .038, .012, 1), 'RGBA'), ('Roughness', .8, 'FLOAT'), ('Metallic', .1, 'FLOAT')):
        e = b.inputs[nombre]; x = N("ShaderNodeMix"); x.data_type = tipo; i = 6 if tipo == 'RGBA' else 2
        Lk(r.outputs[0], x.inputs[0])
        if e.links:
            Lk(e.links[0].from_socket, x.inputs[i])
        else:
            x.inputs[i].default_value = e.default_value
        x.inputs[i + 1].default_value = valor; Lk(x.outputs[2 if tipo == 'RGBA' else 0], e)
    return m


mv = sorted(glob.glob(f"{PC2}/**/T_madera_vieja_BC.png", recursive=True))
MAT["M_MA_Pintura_Roja_Vieja"] = oxido(base_mat("rv", (.27, .016, .01), rough=.38, coat=.25, polvo=.6, bump=.15), .35, 9)
MAT["M_MA_Acero_Oxidado"] = oxido(base_mat("ao", (.12, .115, .11), metal=.85, rough=.42, polvo=.35, bump=.2), .45, 14)
MAT["M_MA_Madera_Vieja"] = base_mat("mv", (.11, .065, .03), tex=mv[0] if mv else None, rough=.68, polvo=.45, bump=.6)
MAT["M_MA_Laton"] = base_mat("lt", (.42, .27, .07), metal=1, rough=.33, polvo=.45)
vc = bpy.data.materials.new("vidrio_tienda"); vc.use_nodes = True; nt = vc.node_tree; N = nt.nodes.new
tr = N("ShaderNodeBsdfTransparent"); gl = N("ShaderNodeBsdfGlossy"); gl.inputs['Roughness'].default_value = .03; mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = .1
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); MAT["M_MA_Vidrio_Cabina"] = vc

# carretera a lo largo de X en y=-18..-9; patio de concreto hasta y=16
plano(-200, 300, -18, -9, 0, AS); plano(-40, 60, -9, 18, .004, CO); plano(-500, 500, -500, -18, -.02, TA); plano(-500, -40, -9, 500, -.02, PA); plano(60, 500, -9, 500, -.02, PA); plano(-40, 60, 18, 500, -.02, PA)
for y in (-17.4, -9.6):
    plano(-200, 300, y - .08, y + .08, .008, BL)
for y in (-13.6, -13.3):
    plano(-200, 300, y, y + .1, .008, AM)
pon("SM_Gas_Techo", (0, 0, 0))
for x in (-5, 5):
    pon("SM_Gas_Isla_Bomba", (x, 0, 0))
pon("SM_Gas_Tienda", (-2, 11, 0)); pon("SM_Gas_Totem", (-13, -7, 0)); pon("SM_Gas_Aire_Agua", (8.6, 6.5, 0))
pon("SM_Llantera_Local", (20, 5, 0)); pon("SM_Llantas_Torre_Letrero", (15.2, -5.5, 0)); pon("SM_Llantas_Pila", (23.8, .6, 0))
pon("SM_Compresor", (18.9, -.2, 0), 14); pon("SM_Gato_Patin", (20.35, -.45, 0), -28); pon("SM_Banco_Herramientas", (18.1, 1.7, 0), 10); pon("SM_Tina_Agua_Llantas", (22.2, -1.2, 0))
pon("SM_Llanta", (22.9, -2.3, 0), 0); pon("SM_Llanta_Blanca", (16.6, .4, 0))
pon("SM_Tope_Pintado_5m", (-22, -15.8, 0)); pon("SM_Tope_Pintado_5m", (-22, -11.2, 0)); pon("SM_Senal_Tope", (-23.5, -8.6, 0))
pon("SM_Paso_Peatonal_Elevado_5m", (38, -15.8, 0)); pon("SM_Paso_Peatonal_Elevado_5m", (38, -11.2, 0))

from mathutils import noise as mn
SI = base_mat("sierra", (.035, .05, .06), rough=1, polvo=0)
ang = [2 * math.pi * i / 240 for i in range(241)]
hh = [70 * max(.12, .55 + .9 * mn.noise(Vector((math.cos(a) * 3.1 + 3, math.sin(a) * 3.1, 0)))) for a in ang]; hh[-1] = hh[0]
ve = [(600 * math.cos(a), 600 * math.sin(a), -2) for a in ang] + [(600 * math.cos(a), 600 * math.sin(a), h) for a, h in zip(ang, hh)]
hm = bpy.data.meshes.new("h"); hm.from_pydata(ve, [], [(i, i + 1, i + 242, i + 241) for i in range(240)]); hm.materials.append(SI); COL.objects.link(bpy.data.objects.new("h", hm))


def luz(loc, e, color, r=.3):
    l = bpy.data.lights.new("l", 'POINT'); l.energy = e; l.color = color; l.shadow_soft_size = r; o = bpy.data.objects.new("l", l); COL.objects.link(o); o.location = loc


if NOCHE:
    for x in (-6.8, -3.2, 0, 3.2, 6.8):
        for y in (-3.1, 3.1):
            luz((x, y, 4.7), 110, (.86, .93, 1))
    for x in (-3.6, -.6, 2.2):
        luz((-2 + x, 10.4, 3.0), 60, (.86, .93, 1))
    for x in (-1.6, 1.6):
        luz((20 + x, 4.4, 2.45), 70, (1, .56, .22), .08)
    luz((20, 1.7, 2.45), 90, (1, .56, .22), .08)

cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); COL.objects.link(co); sc.camera = co
if MODO == "llantera":
    p, q, mm = (24.6, -8.4, 2.1), (19.4, 2.4, 1.3), 30
elif MODO == "detalle":
    p, q, mm = (19.7, -5.0, 2.0), (19.05, .4, .45), 44
else:
    p, q, mm = (-21, -15.5, 3.2), (1, 2, 2.4), 28
co.location = p; co.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky"); bg = nt.nodes["Background"]
if NOCHE:
    bg.inputs[0].default_value = (.03, .05, .11, 1); bg.inputs[1].default_value = 1.2
else:
    sky.sun_elevation = math.radians(9); sky.sun_rotation = math.radians(205); nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .3
sc.render.engine = 'CYCLES'; pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'OPTIX'; pref.get_devices()
for d in pref.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = int(SAM); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0 if NOCHE else -.3
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, int(PCT); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("RENDER", OUT)

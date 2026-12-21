"""Montaje de referencia en Blender (re-importa los FBX entregados).
blender -b --python escena_caseta.py -- <repo/PC2> <carpeta_recuperados> <camara> <samples> <escala%> <salida.png>
Terreno, asfalto, volcanes, cielo, pasto y arboles son SOLO fondo de referencia."""
import sys, os, math, json, random
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mats_caseta as MC
PC2, REC, CAM, SAM, PCT, OUT = sys.argv[sys.argv.index("--") + 1:][:6]
H = f"{PC2}/heroe_caseta"; L4 = f"{PC2}/lote_04/puestos_carretera"; L5 = f"{PC2}/lote_05/carretera_borde"; L2 = f"{PC2}/lote_02"
MC.R.update(tex=f"{H}/texturas", tex4=f"{L4}/texturas", conc=f"{PC2}/lote_03/fachadas_superficies/muros/T_muro_aplanado_cal_sucio_cc0")
D = json.load(open(f"{H}/layout_caseta.json")); rad = math.radians; rng = random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection; LIB = {}


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new


def imgmat(name, path, alpha=False, transl=0, tint=None, rough=.85):
    m, nt, b, N, L = nodes(name); t = N("ShaderNodeTexImage"); t.image = MC._img(path); c = t.outputs[0]
    if tint:
        x = N("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1); L(c, x.inputs[6]); c = x.outputs[2]
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if alpha:
        L(t.outputs[1], b.inputs['Alpha'])
    return m


def load(name):
    for d in (f"{H}/mallas", f"{L4}/mallas", f"{L5}/mallas", f"{L2}/arboles/mallas", f"{L2}/pinos/mallas", REC):
        if os.path.exists(f"{d}/{name}.fbx") and os.path.getsize(f"{d}/{name}.fbx") > 500:
            break
    else:
        raise FileNotFoundError(name)
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{d}/{name}.fbx", axis_forward='-Y', axis_up='Z')
    new = [o for o in bpy.data.objects if o not in a]; ob = [o for o in new if o.type == 'MESH'][0]; me = ob.data
    ms = []
    for s in ob.material_slots:
        n = s.material.name.split('.')[0]
        if n == "MI_corteza":
            m = bpy.data.materials.get("cort") or imgmat("cort", f"{L2}/arboles/texturas/T_corteza_surcada_parda_BC.png")
        elif n == "MI_hojas":
            k = "ahuehuete" if "ahue" in name else "ficus" if "ficus" in name else "pirul"; p = f"{REC}/T_hojas_pirul_BC.png" if k == "pirul" else f"{L2}/arboles/texturas/T_hojas_{k}_BC.png"
            m = bpy.data.materials.get("h_" + k) or imgmat("h_" + k, p, True)
        elif n in ("MI_maguey", "MI_nopal"):
            m = bpy.data.materials.get("p_" + n) or imgmat("p_" + n, f"{REC}/T_{n[3:]}_BC.png", True)
        elif n in ("M_MA_Tronco",):
            m = bpy.data.materials.get("cort") or imgmat("cort", f"{L2}/arboles/texturas/T_corteza_surcada_parda_BC.png")
        elif n == "M_MA_Pino":
            m = bpy.data.materials.get("pino") or imgmat("pino", f"{L2}/pinos/texturas/T_pino_agujas_BC.png", True)
        else:
            try:
                m = MC.get(n)
            except KeyError:
                m = MC.get("M_MA_Paleta")
        ms.append(m)
    for i, m in enumerate(ms):
        me.materials[i] = m
    for o in new:
        bpy.data.objects.remove(o)
    LIB[name] = me; return me


def inst(name, pos, rot=(0, 0, 0), esc=(1, 1, 1), color=None):
    o = bpy.data.objects.new(name, LIB.get(name) or load(name)); COL.objects.link(o)
    o.location = pos; o.rotation_euler = [rad(a) for a in rot]; o.scale = esc
    if color:
        o.color = color
    return o


def mesh(name, vs, fs, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(mat)
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me); COL.objects.link(o); return o


def plane(n, x0, x1, y0, y1, z, mat):
    return mesh(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat)


for p in D["piezas"]:
    inst(p["malla"], p["pos"], p["rot"], p["escala"], p.get("color"))
for l in D["luces"]:
    q = bpy.data.lights.new("l", 'POINT'); q.energy = l["watts"]; q.color = l["color"]; q.shadow_soft_size = l["radio"]
    o = bpy.data.objects.new("l", q); COL.objects.link(o); o.location = l["pos"]


# ------------------------------------------------ piso
def ground(name, base, scale, tint, noise, rough, wet=0, bump=.4):
    m, nt, b, N, L = nodes(name); g = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (scale,) * 3; L(g.outputs['Position'], mp.inputs[0])
    t = N("ShaderNodeTexImage"); t.image = MC._img(base + "_BC.png"); L(mp.outputs[0], t.inputs[0])
    n = N("ShaderNodeTexNoise"); n.inputs['Scale'].default_value = noise; n.inputs['Detail'].default_value = 8; L(g.outputs['Position'], n.inputs[0])
    r = N("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .70
    r.color_ramp.elements[0].color = (*[c * .5 for c in tint], 1); r.color_ramp.elements[1].color = (*[c * 1.25 for c in tint], 1); L(n.outputs[0], r.inputs[0])
    x = N("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(t.outputs[0], x.inputs[6]); L(r.outputs[0], x.inputs[7]); L(x.outputs[2], b.inputs['Base Color'])
    if wet:                                                            # parches lisos: el piso devuelve el sol
        k = N("ShaderNodeMapRange"); k.inputs['From Min'].default_value = .40; k.inputs['From Max'].default_value = .62; k.inputs['To Min'].default_value = wet; k.inputs['To Max'].default_value = rough
        L(n.outputs[0], k.inputs[0]); L(k.outputs[0], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = rough
    f = N("ShaderNodeTexNoise"); f.inputs['Scale'].default_value = 26; f.inputs['Detail'].default_value = 6; L(g.outputs['Position'], f.inputs[0])
    bp = N("ShaderNodeBump"); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; L(f.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m


asf = ground("asfalto", f"{L5}/texturas/T_asfalto_acotamiento", .3, (.62, .60, .60), .35, .75, wet=.34, bump=.25)
tie = ground("tierra", f"{L5}/texturas/T_grava_borde", .45, (1.7, 1.15, .72), .5, .95, bump=.9)
cam_ = ground("campo", f"{L2}/texturas_cc0/T_pasto_cc0", .2, (1.25, .95, .42), .04, 1, bump=1)
plane("calzada", -160, 220, -11.4, 11.4, 0, asf)
G = 90; vs = []
def hz(x, y):
    d = max(0, y - 27, -y - 14); return -.03 + min(1, d / 60) * (3.5 + 3 * math.sin(x * .021 + 1) + 2.2 * math.sin(y * .033 + x * .012)) + (max(0, abs(y) - 90) * .05)
xs = [-200 + 700 * i / 140 for i in range(141)]; ys = [-300 + 600 * j / 150 for j in range(151)]
mesh("campo", [(x, y, hz(x, y)) for y in ys for x in xs], [(j * 141 + i, j * 141 + i + 1, (j + 1) * 141 + i + 1, (j + 1) * 141 + i) for j in range(150) for i in range(140)], cam_, True)
n = 60; e0 = []; e1 = []                                              # explanada con orilla irregular
for i in range(n + 1):
    x = -34 + 46 * i / n; e0.append((x, 11.35, .005)); e1.append((x, (25.5 + 1.4 * math.sin(i * .9) + rng.uniform(-.4, .4)) * (1 if 3 < i < n - 3 else .55), .005))
mesh("explanada", e0 + e1, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], tie)
bl, *_ = nodes("raya"); bl.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (.55, .54, .5, 1); am, *_ = nodes("rayaA"); am.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (.6, .36, .03, 1)
for y in (-5.2, 0, 5.2):
    for x in range(-150, 2, 9):
        plane("r", x, x + 4.5, y - .07, y + .07, .004, bl)
for y in (-10.6, 10.6):
    plane("r", -160, 220, y - .07, y + .07, .004, am if y < 0 else bl)
for y in (-7.8, -2.6, 2.6, 7.8):
    plane("alto", 12.0, 12.45, y - 1.6, y + 1.6, .004, bl)


def decal(png, x, y, w, h, a=0, z=.007):
    m = bpy.data.materials.get(png) or imgmat(png, f"{L5}/decals/{png}.png", True)
    o = mesh(png, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(name="u")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    o.location = (x, y, z); o.rotation_euler[2] = rad(a)


for k in "AB":                                                          # aceite mas tenue
    m = imgmat(f"D_mancha_aceite_{k}", f"{L5}/decals/D_mancha_aceite_{k}.png", True); t = m.node_tree; b = t.nodes["Principled BSDF"]; a_ = b.inputs['Alpha'].links[0].from_socket
    q = t.nodes.new("ShaderNodeMath"); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .4; t.links.new(a_, q.inputs[0]); t.links.new(q.outputs[0], b.inputs['Alpha'])
for i, x in enumerate(range(-34, 14, 4)):
    decal(f"D_grava_borde_{'AB'[i % 2]}", x, 11.2, 4.2, 1.1, 180, .009)
for i in range(16):
    decal(rng.choice(("D_mancha_aceite_A", "D_mancha_aceite_B")), rng.uniform(-18, 14), rng.choice((-2.6, 2.6, 7.8)) + rng.uniform(-.3, .3), 1.3, 1.3, rng.uniform(0, 360), .006 + i * .0001)
for i in range(9):
    decal(rng.choice(("D_grietas_asfalto_A", "D_grietas_asfalto_B")), rng.uniform(-28, 10), rng.uniform(-9, 10), 2.6, 2.6, rng.uniform(0, 360), .0055)
# pasto seco
pm, nt, b, N, L = nodes("pasto_seco"); oi = N("ShaderNodeObjectInfo"); r = N("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.20, .13, .04, 1); r.color_ramp.elements[1].color = (.42, .30, .10, 1)
L(oi.outputs['Random'], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); tl = N("ShaderNodeBsdfTranslucent"); L(r.outputs[0], tl.inputs[0]); mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = .5
L(b.outputs[0], mx.inputs[1]); L(tl.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); T = []
for k in range(4):
    v = []; f = []
    for _ in range(34):
        a = rng.uniform(0, 6.283); q = rng.uniform(0, .16); x, y = q * math.cos(a), q * math.sin(a); h = rng.uniform(.18, .55); l = rng.uniform(.05, .28); w = .007; s, c = math.sin(a) * w, math.cos(a) * w; i = len(v)
        v += [(x - s, y + c, 0), (x + s, y - c, 0), (x + s * .7 + l * .4 * math.cos(a), y - c * .7 + l * .4 * math.sin(a), h * .6), (x - s * .7 + l * .4 * math.cos(a), y + c * .7 + l * .4 * math.sin(a), h * .6), (x + l * math.cos(a), y + l * math.sin(a), h)]; f += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    me = bpy.data.meshes.new("mata"); me.from_pydata(v, [], f); me.materials.append(pm); T.append(me)
for _ in range(9000):
    x = rng.uniform(-45, 90); y = rng.choice((1, 1, -1)) * (11.6 + 40 * rng.random() ** 2)
    if -34.5 < x < 12.5 and 11.5 < y < 25.3 and rng.random() < .985:
        continue
    o = bpy.data.objects.new("m", rng.choice(T)); COL.objects.link(o); s = rng.uniform(.6, 1.5); o.location = (x, y, hz(x, y)); o.scale = (s, s, s); o.rotation_euler[2] = rng.uniform(0, 6.28)
for x, y, t, s in ((-27, 27, "SM_arbol_pirul", .9), (-9.5, 29, "SM_arbol_pirul_b", .95), (9, 26.5, "SM_arbol_pirul", .8), (31, 24, "SM_arbol_ficus", .7), (45, 32, "SM_arbol_pirul_b", 1), (-44, 24, "SM_arbol_ficus_b", .8), (38, -22, "SM_arbol_pirul", 1), (62, 21, "SM_arbol_ficus", .8), (60, -27, "SM_arbol_pirul_b", .9)):
    inst(t, (x, y, hz(x, y) - .05), (0, 0, rng.uniform(0, 360)), (s,) * 3)
for _ in range(170):
    x, y = rng.uniform(40, 420), rng.choice((1, -1)) * rng.uniform(32, 220); s = rng.uniform(.6, 1.1); inst(rng.choice(("SM_PinoHartweg", "SM_arbol_pirul")), (x, y, hz(x, y) - .1), (0, 0, rng.uniform(0, 360)), (s,) * 3)
for _ in range(46):
    x, y = rng.uniform(-34, 40), rng.uniform(26.5, 38); s = rng.uniform(.8, 1.5); inst(rng.choice(("SM_maguey", "SM_nopal")), (x, y, hz(x, y)), (0, 0, rng.uniform(0, 360)), (s,) * 3)
for x in (-60, -40, -20, 0, 20, 40, 60, 80):
    inst("SM_poste_cables_vano20", (x, 24.6 if x > 10 else 27.5, 0), (0, 0, 0))

# ------------------------------------------------ cielo, volcanes, bruma
S = D["sol"]; a, e = rad(S["hacia_azimut"]), rad(S["elevacion"]); sd = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
q = bpy.data.lights.new("sol", 'SUN'); q.energy = 7.0; q.color = S["color"]; q.angle = rad(1.0); o = bpy.data.objects.new("sol", q); COL.objects.link(o); o.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]
tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs['Generated'], sp.inputs[0])


def ramp(src, els):
    r = N("ShaderNodeValToRGB"); c = r.color_ramp
    while len(c.elements) < len(els):
        c.elements.new(.5)
    for x, (p, col) in zip(c.elements, els):
        x.position = p; x.color = (*col, 1)
    L(src, r.inputs[0]); return r.outputs[0]


def math_(op, a, b):
    m = N("ShaderNodeMath"); m.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            L(v, m.inputs[i])
    return m.outputs[0]


def mix(f, a, b, mode='MIX'):
    m = N("ShaderNodeMix"); m.data_type = 'RGBA'; m.blend_type = mode
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        elif isinstance(v, tuple):
            m.inputs[i].default_value = (*v, 1)
        else:
            L(v, m.inputs[i])
    return m.outputs[2]


sky = ramp(sp.outputs[2], [(0, (.80, .33, .13)), (.06, (.78, .36, .20)), (.16, (.50, .30, .30)), (.32, (.20, .20, .33)), (.62, (.06, .09, .20)), (1, (.03, .05, .13))])
dt = N("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = sd; L(tc.outputs['Generated'], dt.inputs[0]); dp = math_('MAXIMUM', dt.outputs['Value'], 0)
glow = math_('ADD', math_('MULTIPLY', math_('POWER', dp, 7), .55), math_('MULTIPLY', math_('POWER', dp, 220), 2.4))
dv = N("ShaderNodeCombineXYZ"); zz = math_('ADD', math_('ABSOLUTE', sp.outputs[2], 0), .10); L(math_('DIVIDE', sp.outputs[0], zz), dv.inputs[0]); L(math_('MULTIPLY', math_('DIVIDE', sp.outputs[1], zz), 2.1), dv.inputs[1])
nz = N("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = .62; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .58; nz.inputs['Distortion'].default_value = .5; L(dv.outputs[0], nz.inputs[0])
cl = ramp(nz.outputs[0], [(.47, (0, 0, 0)), (.70, (1, 1, 1))])
cc = mix(math_('MINIMUM', math_('POWER', dp, 2.2), 1), (.26, .17, .22), (1.35, .50, .20))
cf = math_('MULTIPLY', cl, ramp(sp.outputs[2], [(.015, (0, 0, 0)), (.09, (.85, .85, .85))]))
col = mix(1, mix(cf, sky, cc), mix(math_('MINIMUM', glow, 1), (0, 0, 0), (1.5, .60, .18)), 'ADD'); L(col, bg.inputs[0]); bg.inputs[1].default_value = .62


def silhouette(name, dist, pts, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); E = t.nodes.new("ShaderNodeEmission"); E.inputs[0].default_value = (*col, 1); O = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(E.outputs[0], O.inputs[0])
    v = []
    for az, h in pts:
        x, y = dist * math.cos(rad(az)), dist * math.sin(rad(az)); v += [(x, y, -20), (x, y, dist * math.tan(rad(h)))]
    o = mesh(name, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)], m); o.visible_shadow = False; o.visible_diffuse = False


def prof(ctrl, rough, seed):
    g = random.Random(seed); out = []; ph = [g.uniform(0, 6) for _ in range(5)]
    for i in range(700):
        az = -70 + 160 * i / 699
        for (a0, h0), (a1, h1) in zip(ctrl, ctrl[1:]):
            if a0 <= az <= a1:
                t = (az - a0) / (a1 - a0); h = h0 + (h1 - h0) * t; break
        out.append((az, h + rough * sum(math.sin(az * f + p) / f ** .8 for f, p in zip((.7, 1.9, 4.3, 9.1, 17), ph))))
    return out


silhouette("volcanes", 2600, prof([(-70, 1.0), (-14, 1.3), (-6, 2.4), (0, 4.6), (3.2, 7.4), (4.0, 7.9), (4.9, 7.7), (5.8, 7.8), (9, 5.2), (14, 3.3), (19, 3.6), (22, 5.0), (24, 5.7), (26, 5.1), (29, 5.6), (31, 4.7), (36, 3.0), (50, 1.8), (90, 1.4)], .10, 2), (.20, .115, .135))
silhouette("lomas", 1300, prof([(-70, 1.6), (-30, .9), (-10, 1.2), (10, 1.7), (30, 2.3), (60, 2.6), (90, 2.2)], .22, 7), (.105, .062, .066))
bm_ = bpy.data.materials.new("bruma"); bm_.use_nodes = True; t = bm_.node_tree; t.nodes.clear(); V = t.nodes.new("ShaderNodeVolumeScatter"); V.inputs['Density'].default_value = .0016; V.inputs['Anisotropy'].default_value = .55; V.inputs[0].default_value = (1, .86, .74, 1); O = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(V.outputs[0], O.inputs['Volume'])
v = [(x, y, z) for x in (-90, 330) for y in (-140, 160) for z in (-3, 26)]; mesh("bruma", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], bm_)

# ------------------------------------------------ humo con el sprite entregado
C = D["camaras"][CAM]; cp = Vector(C["pos"])
hm, nt, b, N, L = nodes("humo"); t = N("ShaderNodeTexImage"); t.image = MC._img(f"{H}/texturas/T_humo_comal_2x2.png"); oi = N("ShaderNodeObjectInfo"); mu = N("ShaderNodeMath"); mu.operation = 'MULTIPLY'; sx = N("ShaderNodeSeparateColor"); L(oi.outputs['Color'], sx.inputs[0]); L(t.outputs[1], mu.inputs[0]); L(sx.outputs[0], mu.inputs[1])
tr = N("ShaderNodeBsdfTransparent"); df = N("ShaderNodeBsdfDiffuse"); tl = N("ShaderNodeBsdfTranslucent"); m1 = N("ShaderNodeMixShader"); m2 = N("ShaderNodeMixShader"); df.inputs[0].default_value = tl.inputs[0].default_value = (.9, .88, .86, 1)
L(df.outputs[0], m1.inputs[1]); L(tl.outputs[0], m1.inputs[2]); L(mu.outputs[0], m2.inputs[0]); L(tr.outputs[0], m2.inputs[1]); L(m1.outputs[0], m2.inputs[2]); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (1, .74, .5, 1); em.inputs[1].default_value = .10; ad = N('ShaderNodeAddShader'); L(m1.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], m2.inputs[2]); L(m2.outputs[0], nt.nodes["Material Output"].inputs[0])
for h in D["humo"]:
    p = Vector(h["pos"])
    for i in range(h["n"]):
        k = (i + rng.random() * .6) / h["n"]; s = h["ancho"] * (.35 + 2.0 * k); c = p + Vector((.55 * k * k * h["alto"] * .5 + rng.uniform(-.06, .06), .25 * k * h["alto"] * .3 + rng.uniform(-.1, .1), k * h["alto"])); g = rng.randrange(4)
        o = mesh("humo", [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 1, 2, 3)], hm); uv = o.data.uv_layers.new(name="u"); u0, v0 = (g % 2) * .5, (g // 2) * .5
        for j, (u, w) in enumerate(((0, 0), (.5, 0), (.5, .5), (0, .5))):
            uv.data[j].uv = (u0 + u, v0 + w)
        o.location = c; o.rotation_euler = (cp - c).to_track_quat('Z', 'Y').to_euler(); o.rotation_euler.rotate_axis('Z', rng.uniform(-.7, .7)); f = .62 * (1 - k) ** .7 * min(1, k * 8 + .3); o.color = (f, f, f, 1); o.visible_shadow = False

# ------------------------------------------------ camara y render
cm = bpy.data.cameras.new("c"); cm.lens = C["lente"]; cm.clip_end = 6000; co = bpy.data.objects.new("c", cm); COL.objects.link(co); co.location = cp; co.rotation_euler = (Vector(C["mira"]) - cp).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
if C["foco"]:
    cm.dof.use_dof = True; cm.dof.focus_distance = C["foco"]; cm.dof.aperture_fstop = 3.2 if CAM == "comal" else 5.6
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices:
    d.use = d.type != 'CPU'
r = sc.render; r.engine = 'CYCLES'; y = sc.cycles; y.device = 'GPU'; y.samples = int(SAM); y.use_adaptive_sampling = True; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 6; y.transparent_max_bounces = 40; y.volume_bounces = 0; y.sample_clamp_indirect = 4
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, int(PCT); v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = .8
r.filepath = OUT; bpy.ops.render.render(write_still=True); print("[OK] captura", CAM)

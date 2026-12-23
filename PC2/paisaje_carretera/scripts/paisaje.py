"""Paisaje de autopista del altiplano (diciembre): milpa seca, mogotes de rastrojo, magueyes, pirules, postes.
blender -b --python paisaje.py -- <repo/PC2> <carpeta_recuperados> <salida> [muestras] [escala%]
Genera: mallas y texturas nuevas, layout_tramo.json (un tramo de 240 m que se repite) y 2 vistas (antes / despues)."""
import sys, os, math, json, random
import bpy
import numpy as np
from mathutils import Vector

PC2, REC, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
sys.path.insert(0, f"{PC2}/heroe_caseta/scripts")
import mats_caseta as MC
extra = sys.argv[sys.argv.index("--") + 4:]
SAM, PCT = int(extra[0]) if extra else 64, int(extra[1]) if len(extra) > 1 else 100
L2 = f"{PC2}/lote_02"; L5 = f"{PC2}/lote_05/carretera_borde"
for d in ("mallas", "texturas", "capturas"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)
rad = math.radians
TRAMO = 240.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection; LIB = {}


# ------------------------------------------------ texturas nuevas (RGBA, color seco de diciembre)
def guardar(nombre, rgba):
    h, w = rgba.shape[:2]
    im = bpy.data.images.new(nombre, w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(rgba, np.float32).ravel())
    im.filepath_raw = f"{OUT}/texturas/{nombre}.png"; im.file_format = 'PNG'; im.save()
    return im.filepath_raw


def tex_hojas(nombre, base, punta, n, seed):
    """Hojas largas y angostas que salen de abajo; alfa = recorte."""
    W = 512; rng = random.Random(seed)
    img = np.zeros((W, W, 4), np.float32); img[..., :3] = base
    for _ in range(n):
        x0 = W * (.5 + rng.uniform(-.16, .16)); largo = W * rng.uniform(.45, .97); curva = rng.uniform(-.42, .42) * W
        ancho = rng.uniform(4, 11); tono = rng.uniform(.72, 1.15)
        for i in range(int(largo)):
            t = i / largo; y = int(i * (1 - .18 * t * abs(curva) / (.42 * W))); x = x0 + curva * t * t
            a = max(1.0, ancho * (1 - t) ** .6); xa, xb = max(0, int(x - a / 2)), max(0, min(W, int(x + a / 2) + 1))
            col = (np.array(base) * (1 - t) + np.array(punta) * t) * tono
            img[y, xa:xb, :3] = np.clip(col, 0, 1); img[y, xa:xb, 3] = 1
    return guardar(nombre, img)


T_MILPA = tex_hojas("T_milpa_seca_BC", (.46, .34, .15), (.80, .66, .38), 26, 3)
T_ZACATE = tex_hojas("T_zacate_seco_BC", (.36, .29, .13), (.74, .60, .30), 150, 8)


def mat_img(nombre, path, alpha=False, rough=.9, tint=None, trans=0.0):
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes["Principled BSDF"]; t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    c = t.outputs[0]
    if tint:
        x = N("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        x.inputs[7].default_value = (*tint, 1); L(c, x.inputs[6]); c = x.outputs[2]
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2
    if alpha:
        L(t.outputs[1], b.inputs['Alpha'])
    return m


def plano(nombre, color, rough=.85):
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    return m


def malla(nombre, vs, fs, mat, uvs=None, liga=True):
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs); me.materials.append(mat)
    if uvs:
        uv = me.uv_layers.new(name="UVMap"); k = 0
        for cara in uvs:
            for p in cara:
                uv.data[k].uv = p; k += 1
    if liga:
        o = bpy.data.objects.new(nombre, me); COL.objects.link(o)
    return me


# ------------------------------------------------ dos mallas nuevas: mata de milpa seca y mata de zacate
def cartas(nombre, mat, n, alto, ancho, radio, seed):
    rng = random.Random(seed); vs, fs, uvs = [], [], []
    for i in range(n):
        a = math.pi * i / n + rng.uniform(-.25, .25); d = Vector((math.cos(a), math.sin(a), 0)) * ancho / 2
        c = Vector((rng.uniform(-radio, radio), rng.uniform(-radio, radio), -.04)); h = alto * rng.uniform(.75, 1.05)
        vence = Vector((-d.y, d.x, 0)).normalized() * rng.uniform(-.25, .25) * h
        k = len(vs); vs += [c - d, c + d, c + d + vence + Vector((0, 0, h)), c - d + vence + Vector((0, 0, h))]
        fs.append((k, k + 1, k + 2, k + 3)); uvs.append(((0, 0), (1, 0), (1, 1), (0, 1)))
    return malla(nombre, vs, fs, mat, uvs, liga=False)


def mogote(nombre):
    """Monton conico de rastrojo amarrado, como se deja en la parcela despues de la cosecha."""
    m = mat_img("M_MA_Milpa", T_MILPA, True)
    rng = random.Random(4); vs, fs, uvs = [], [], []
    for i in range(22):
        a = 2 * math.pi * i / 22; r = .75 * rng.uniform(.85, 1.15); t = Vector((-math.sin(a), math.cos(a), 0)) * .32
        base = Vector((math.cos(a) * r, math.sin(a) * r, -.04)); tope = Vector((math.cos(a) * .06, math.sin(a) * .06, 2.3 * rng.uniform(.85, 1.1)))
        k = len(vs); vs += [base - t, base + t, tope + t * .5, tope - t * .5]; fs.append((k, k + 1, k + 2, k + 3)); uvs.append(((0, 0), (1, 0), (1, 1), (0, 1)))
    k = len(vs); n = 10
    vs += [Vector((math.cos(2 * math.pi * i / n) * .55, math.sin(2 * math.pi * i / n) * .55, 0)) for i in range(n)] + [Vector((0, 0, 1.75))]
    for i in range(n):
        fs.append((k + i, k + (i + 1) % n, k + n)); uvs.append(((.45, .1), (.55, .1), (.5, .2)))
    return malla(nombre, vs, fs, m, uvs, liga=False)


LIB["SM_Milpa_Seca"] = cartas("SM_Milpa_Seca", mat_img("M_MA_Milpa", T_MILPA, True), 5, 2.1, 1.0, .12, 1)
LIB["SM_Zacate_Seco"] = cartas("SM_Zacate_Seco", mat_img("M_MA_Zacate", T_ZACATE, True), 4, .55, .8, .08, 2)
LIB["SM_Mogote_Rastrojo"] = mogote("SM_Mogote_Rastrojo")
for n in ("SM_Milpa_Seca", "SM_Zacate_Seco", "SM_Mogote_Rastrojo"):
    o = bpy.data.objects.new(n + "_exp", LIB[n]); COL.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/mallas/{n}.fbx", use_selection=True, axis_forward='-Y', axis_up='Z', apply_scale_options='FBX_SCALE_ALL')
    bpy.data.objects.remove(o)


# ------------------------------------------------ piezas que ya existian (se reutilizan)
def ruta(nombre, carpetas):
    for d in carpetas + [REC]:
        p = f"{d}/{nombre}"
        if os.path.exists(p) and os.path.getsize(p) > 500:
            return p
    raise FileNotFoundError(nombre)


DIR_M = [f"{L2}/arboles/mallas", f"{L2}/pinos/mallas", f"{PC2}/lote_01/mallas", f"{PC2}/heroe_caseta/mallas",
         f"{PC2}/lote_04/puestos_carretera/mallas", f"{L5}/mallas"]
DIR_T = [f"{L2}/arboles/texturas", f"{L2}/pinos/texturas"]


def mat_ranura(ranura, pieza):
    if ranura == "MI_hojas":
        k = next(k for k in ("pirul", "ficus", "ahuehuete") if k in pieza)
        return mat_img("h_" + k, ruta(f"T_hojas_{k}_BC.png", DIR_T), True, tint=(1.0, .92, .7))
    if ranura in ("MI_corteza", "M_MA_Tronco"):
        return mat_img("corteza", ruta("T_corteza_surcada_parda_BC.png", DIR_T))
    if ranura in ("MI_maguey", "MI_nopal"):
        k = ranura[3:]; return mat_img("p_" + k, ruta(f"T_{k}_BC.png", DIR_T), True, rough=.7)
    if ranura == "M_MA_Pino":
        return mat_img("pino", ruta("T_pino_agujas_BC.png", DIR_T), True)
    r = ranura.lower()
    if pieza.startswith(("SM_Fonda", "SM_Puesto", "SM_Cajon", "SM_Sombrilla", "SM_Mesa", "SM_Silla")):
        L4 = f"{PC2}/lote_04/puestos_carretera/texturas"
        MC.R.update(tex=f"{PC2}/heroe_caseta/texturas", tex4=L4, conc=f"{PC2}/lote_03/fachadas_superficies/muros/T_muro_aplanado_cal_sucio_cc0")
        try:
            return MC.get(ranura)
        except (KeyError, RuntimeError):
            return MC.get("M_MA_Paleta")
    if "poste_cables" in pieza:
        return plano("madera", (.085, .052, .03))
    if "concreto" in r or ("poste" in pieza and "madera" not in r):
        return plano("concreto", (.28, .26, .23))
    if "madera" in r or "poste" in pieza:
        return plano("madera", (.11, .07, .04))
    return plano("varios", (.09, .08, .07))


def pieza(nombre):
    if nombre in LIB:
        return LIB[nombre]
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=ruta(nombre + ".fbx", DIR_M), axis_forward='-Y', axis_up='Z')
    nuevos = [o for o in bpy.data.objects if o not in antes]
    mallas = [o for o in nuevos if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in mallas:
        o.select_set(True)
    bpy.context.view_layer.objects.active = mallas[0]
    if len(mallas) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = ob.data
    for i, s in enumerate(ob.material_slots):
        me.materials[i] = mat_ranura(s.material.name.split('.')[0] if s.material else "", nombre)
    if not me.materials:
        me.materials.append(mat_ranura("", nombre))
    for o in [o for o in bpy.data.objects if o not in antes]:
        bpy.data.objects.remove(o)
    LIB[nombre] = me
    return me


# ------------------------------------------------ layout de un tramo: x = lateral desde el eje, y = a lo largo
def layout():
    g = random.Random(21); L = []

    def pon(m, x, y, yaw=None, s=1.0):
        L.append([m, round(x, 2), round(y % TRAMO, 2), round(g.uniform(0, 360) if yaw is None else yaw, 1), round(s, 2)])

    for lado in (-1, 1):
        for _ in range(2300):                                   # zacate: denso junto al talud, ralo lejos
            pon("SM_Zacate_Seco", lado * (13.3 + 45 * g.random() ** 2), g.uniform(0, TRAMO), s=g.uniform(.6, 1.35))
        for y in range(0, int(TRAMO), 20):                      # linea de postes de madera
            if lado > 0:
                pon("SM_poste_cables_vano20", 17.0, y, 90)
        for y0 in (15, 135):                                    # linderos de maguey, en hilera hacia el campo
            y = y0 + (0 if lado < 0 else 55)
            for i in range(17):
                pon("SM_maguey", lado * (19 + i * 2.9), y + g.uniform(-.5, .5), s=g.uniform(.9, 1.5))
    for x0, x1, y0, y1 in ((-58, -22, 56, 122), (-70, -24, 146, 228), (24, 62, 4, 62), (26, 75, 80, 184)):   # milpas
        x = x0
        while x < x1:
            y = y0
            while y < y1:
                if g.random() < .86:
                    pon("SM_Milpa_Seca", x + g.uniform(-.2, .2), y + g.uniform(-.25, .25), s=g.uniform(.75, 1.1))
                y += .95
            x += 2.4
    for x0, y0 in ((-20, 34), (-22, 140), (26, 96), (25, 205)):            # mogotes en la parte ya cosechada
        for i in range(9):
            pon("SM_Mogote_Rastrojo", x0 + math.copysign(7.5 * (i % 3), x0) + g.uniform(-1.5, 1.5), y0 + 5.5 * (i // 3) + g.uniform(-1.5, 1.5), s=g.uniform(.8, 1.15))
    for x, y in ((-21, 6), (-25, 130), (20, 68), (23, 196), (-38, 228), (48, 214), (-62, 70), (70, 30)):   # pirules en grupos
        for _ in range(g.randint(1, 3)):
            pon(g.choice(("SM_arbol_pirul", "SM_arbol_pirul_b")), x + g.uniform(-5, 5), y + g.uniform(-6, 6), s=g.uniform(.65, .95))
    for _ in range(46):                                         # nopaleras lejos de la orilla
        cx, cy = g.choice(((-19, 62), (-24, 196), (21, 112), (44, 196)))
        pon("SM_nopal", cx + g.uniform(-4, 4), cy + g.uniform(-7, 7), s=g.uniform(1.1, 2.1))
    for _ in range(150):                                        # monte lejano
        pon("SM_PinoHartweg", g.choice((-1, 1)) * g.uniform(85, 190), g.uniform(0, TRAMO), s=g.uniform(.6, 1.0))
    return L


LAYOUT = layout()
PARADA = [["SM_Fonda_Carretera", 19.5, 62, 90, 1], ["SM_Puesto_Fruta", 16.0, 48, 90, 1], ["SM_Sombrilla_Roja", 15.2, 55, 0, 1],
          ["SM_Mesa_Plastico_Roja", 15.3, 54, 10, 1], ["SM_Silla_Plastico_Roja", 14.6, 54.3, 80, 1], ["SM_Silla_Plastico_Azul", 16.0, 53.4, 250, 1]]
json.dump({"parada_una_sola_vez": PARADA, "tramo_m": TRAMO, "formato": ["malla", "x_lateral_m (+ derecha)", "y_a_lo_largo_m", "yaw_grados", "escala"],
           "piezas": LAYOUT}, open(f"{OUT}/layout_tramo.json", "w"), separators=(",", ":"))


# ------------------------------------------------ escena de referencia (solo para la vista previa)
def suelo(x, y):
    ax = abs(x); k = min(1, max(0, (ax - 45) / 260))
    h = k * (9 * math.sin(x * .016 + y * .006) + 6 * math.sin(y * .012 - x * .009) + 8 * k)
    talud = -0.9 * min(1, max(0, (ax - 11.3) / 1.6))
    return talud + h


def rect(x0, x1, y0, y1, z, mat, nombre, esc=4.0):
    malla(nombre, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat,
          [[(x0 / esc, y0 / esc), (x1 / esc, y0 / esc), (x1 / esc, y1 / esc), (x0 / esc, y1 / esc)]])


xs = sorted({s * v for s in (-1, 1) for v in (0, 11.3, 12.9, 18, 25, 35, 45, 60, 80, 105, 135, 170, 215, 270, 340, 430, 560, 720, 950)})
ys = [-60 + 8 * i for i in range(110)] + [850 + 60 * i for i in range(1, 22)]
vs = [(x, y, suelo(x, y) - .02) for y in ys for x in xs]; n = len(xs)
fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)]
tierra = bpy.data.materials.new("tierra"); tierra.use_nodes = True; nt = tierra.node_tree; N = nt.nodes.new; LK = nt.links.new
b = nt.nodes["Principled BSDF"]; geo = N("ShaderNodeNewGeometry"); nz = N("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = .045; nz.inputs['Detail'].default_value = 12; nz.inputs['Roughness'].default_value = .66
LK(geo.outputs['Position'], nz.inputs[0]); r = N("ShaderNodeValToRGB"); cr = r.color_ramp
for p, c in ((.38, (.072, .052, .028)), (.5, (.19, .125, .050)), (.62, (.30, .22, .09))):
    e = cr.elements.new(p); e.color = (*c, 1)
LK(nz.outputs[0], r.inputs[0]); LK(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .97; b.inputs['Specular IOR Level'].default_value = .1
malla("terreno", vs, fs, tierra, [[(vs[k][0] / 6, vs[k][1] / 6) for k in f] for f in fs])
asf = mat_img("asfalto", f"{L5}/texturas/T_asfalto_acotamiento_BC.png", rough=.8, tint=(.75, .75, .78))
rect(-11.3, 11.3, -60, 1500, 0, asf, "asfalto")
blanca, amarilla = plano("blanca", (.62, .6, .55), .6), plano("amarilla", (.65, .38, .02), .6)
for s in (-1, 1):
    rect(s * .85 - .07, s * .85 + .07, -60, 1500, .006, amarilla, "am"); rect(s * 8.2 - .08, s * 8.2 + .08, -60, 1500, .006, blanca, "bl")
    for i in range(130):
        rect(s * 4.6 - .07, s * 4.6 + .07, -60 + 12 * i, -55 + 12 * i, .006, blanca, "disc")
    rect(s * 11.0 - .04, s * 11.0 + .04, -60, 1500, .72, plano("metal", (.3, .31, .32), .45), "defensa_tapa")
    malla("defensa", [(s * 11, -60, .45), (s * 11, 1500, .45), (s * 11, 1500, .75), (s * 11, -60, .75)], [(0, 1, 2, 3)], plano("metal", (.3, .31, .32), .45))
conc = plano("barrera", (.33, .31, .27))
v = [(x, y, z) for y in (-60, 1500) for x, z in ((-.3, 0), (.3, 0), (.14, .9), (-.14, .9))]
malla("barrera", v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], conc)


def volcan(nombre, cx, cy, radio, alto, seed, crestas, nieve=True):
    g = random.Random(seed); n, m = 96, 24; vs, fs = [], []; ph = [g.uniform(0, 6) for _ in range(3)]
    for j in range(m + 1):
        t = j / m
        for i in range(n):
            a = 2 * math.pi * i / n; arr = 1 + .10 * math.sin(a * 7 + ph[0]) + .06 * math.sin(a * 17 + ph[1] + 5 * t)
            rr = radio * (1 - t) * arr + radio * .035; h = alto * t ** 1.55 * (1 + crestas * math.sin(a * 3 + ph[2]) * t)
            vs.append((cx + rr * math.cos(a) * (1.0 + crestas * 4), cy + rr * math.sin(a), h - 4 + g.uniform(-3, 3)))
    for j in range(m):
        for i in range(n):
            fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    fs.append(tuple(m * n + i for i in range(n)))
    mt = bpy.data.materials.new(nombre); mt.use_nodes = True; nt = mt.node_tree; N = nt.nodes.new; L = nt.links.new; nt.nodes.clear()
    geo = N("ShaderNodeNewGeometry"); sep = N("ShaderNodeSeparateXYZ"); L(geo.outputs['Position'], sep.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = .018; nz.inputs['Detail'].default_value = 8; L(geo.outputs['Position'], nz.inputs[0])
    ad = N("ShaderNodeMath"); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = alto * .9; L(nz.outputs[0], ad.inputs[0]); L(sep.outputs[2], ad.inputs[2])
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = alto * (1.08 if nieve else 9); mr.inputs[2].default_value = alto * (1.2 if nieve else 10); L(ad.outputs[0], mr.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = 'RGBA'; L(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.055, .065, .11, 1); mx.inputs[7].default_value = (.72, .55, .48, 1)
    di = N("ShaderNodeBsdfDiffuse"); L(mx.outputs[2], di.inputs[0]); em = N("ShaderNodeEmission"); em.inputs[0].default_value = (.20, .25, .40, 1); em.inputs[1].default_value = .42
    ads = N("ShaderNodeAddShader"); L(di.outputs[0], ads.inputs[0]); L(em.outputs[0], ads.inputs[1]); o = N("ShaderNodeOutputMaterial"); L(ads.outputs[0], o.inputs[0])
    malla(nombre, vs, fs, mt)


volcan("popocatepetl", -330, 2600, 820, 430, 5, .02)
for i, (dx, al, ra) in enumerate(((0, 215, 520), (170, 285, 560), (340, 250, 540), (520, 268, 520), (700, 205, 500), (880, 150, 520))):
    volcan(f"iztaccihuatl_{i}", 420 + dx, 2900 + 25 * (i % 2), ra, al, 9 + i, .12)
volcan("sierra_izq", -1350, 2500, 800, 170, 11, .22, False)

sol = Vector((math.cos(rad(9)) * math.sin(rad(-68)), math.cos(rad(9)) * math.cos(rad(-68)), math.sin(rad(9))))
q = bpy.data.lights.new("sol", 'SUN'); q.energy = 5.5; q.color = (1, .66, .38); q.angle = rad(.8)
o = bpy.data.objects.new("sol", q); COL.objects.link(o); o.rotation_euler = (-sol).to_track_quat('-Z', 'Y').to_euler()
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]
tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs['Generated'], sp.inputs[0])
r = N("ShaderNodeValToRGB"); cr = r.color_ramp
cr.elements[0].position = 0; cr.elements[0].color = (.78, .52, .33, 1); cr.elements[1].position = 1; cr.elements[1].color = (.05, .10, .25, 1)
for p, c in ((.08, (.55, .50, .48)), (.22, (.22, .34, .55)), (.5, (.09, .18, .40))):
    e = cr.elements.new(p); e.color = (*c, 1)
L(sp.outputs[2], r.inputs[0])
mp = N("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (1.3, 1.3, 7); L(tc.outputs['Generated'], mp.inputs[0])
nz = N("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 13; nz.inputs['Roughness'].default_value = .66; nz.inputs['Distortion'].default_value = .4; L(mp.outputs[0], nz.inputs[0])
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .74; L(nz.outputs[0], mr.inputs[0])
mx = N("ShaderNodeMix"); mx.data_type = 'RGBA'; L(mr.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.98, .66, .42, 1)
L(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .75

cam = bpy.data.cameras.new("c"); cam.lens = 30; cam.clip_end = 9000; co = bpy.data.objects.new("c", cam); COL.objects.link(co); sc.camera = co
co.location = (7.5, -6, 6.2); co.rotation_euler = (Vector((-12, 220, 3)) - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = SAM; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 48
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25


def render(nombre):
    sc.render.filepath = f"{OUT}/capturas/{nombre}.png"; bpy.ops.render.render(write_still=True)


render("antes_sin_sembrar")
for m, x, y, yaw, s in LAYOUT:
    pieza(m)
usados = 0
for rep in range(4):                                            # 4 tramos = 960 m
    for m, x, y, yaw, s in LAYOUT:
        yy = y + rep * TRAMO - 20
        if 11 < x < 27 and 40 < yy < 72 and m != "SM_poste_cables_vano20":
            continue
        o = bpy.data.objects.new(m, LIB[m]); COL.objects.link(o); o.location = (x, yy, suelo(x, yy) - .03)
        o.rotation_euler[2] = rad(yaw); o.scale = (s, s, s); usados += 1
for m, x, y, yaw, sc_ in PARADA:
    o = bpy.data.objects.new(m, pieza(m)); COL.objects.link(o); o.location = (x, y, suelo(x, y) - .03)
    o.rotation_euler[2] = rad(yaw); o.scale = (sc_,) * 3
print("instancias", usados, "por tramo", len(LAYOUT))
render("despues_sembrado")

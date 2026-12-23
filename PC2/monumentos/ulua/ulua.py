"""San Juan de Ulua (version compacta para Mexico Magico). Blender 5.2:  blender -b --factory-startup -P ulua.py
Genera SM_San_Juan_de_Ulua.fbx, ficha.json y captura.png junto a este script. Metros, base en z=0, frente -Y."""
import bpy, bmesh, json, math, os, random
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
PC2 = os.path.dirname(os.path.dirname(AQUI))
T2, T3 = PC2 + "/lote_02/texturas_cc0", PC2 + "/lote_03/fachadas_superficies/muros"
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = {"M_Sillar": (T2 + "/T_arenisca_sillares_cc0", 3.0, (0.78, 0.72, 0.62)),
        "M_Aplanado": (T3 + "/T_muro_aplanado_cal_sucio_cc0", 3.0, (0.92, 0.80, 0.62)),
        "M_Piso": (T3 + "/T_muro_concreto_aparente_cc0", 4.0, (0.62, 0.55, 0.45)),
        "M_Hueco": (None, 1.0, (0.035, 0.028, 0.022))}
partes = {k: bmesh.new() for k in MATS}


def poli(mat, abajo, arriba, z0, z1, tapa=None):
    """prisma entre dos contornos (lista de (x,y), antihorario)"""
    bm = partes[mat]
    a = [bm.verts.new((x, y, z0)) for x, y in abajo]
    b = [bm.verts.new((x, y, z1)) for x, y in arriba]
    n = len(a)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if tapa:
        tm = partes[tapa]
        tm.faces.new([tm.verts.new((x, y, z1)) for x, y in arriba])
    else:
        bm.faces.new(b)


def escala(c, k):
    cx, cy = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in c]


def meter(c, d):
    """mete el contorno d metros (vertice a vertice, hacia el centro)"""
    cx, cy = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
    out = []
    for x, y in c:
        L = math.hypot(x - cx, y - cy)
        out.append((cx + (x - cx) * (L - d) / L, cy + (y - cy) * (L - d) / L))
    return out


def caja(mat, x, y, z, w, l, h, giro=0.0):
    c, s = math.cos(giro), math.sin(giro)
    q = [(x + c * i - s * j, y + s * i + c * j) for i, j in ((-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2))]
    poli(mat, q, q, z, z + h)


def circ(x, y, r, n=10, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * math.pi * i / n), y + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def cupula(mat, x, y, z, r, n=10, alto=1.0):
    ant, za = circ(x, y, r, n), z
    for k in (1, 2, 3):
        t = k / 3.0 * math.pi / 2
        sig, zs = circ(x, y, max(r * math.cos(t), 0.06), n), z + r * alto * math.sin(t)
        poli(mat, ant, sig, za, zs)
        ant, za = sig, zs


def garita(x, y, z):
    poli("M_Sillar", circ(x, y, 0.5, 8), circ(x, y, 1.6, 8), z - 2.2, z)     # repisa
    poli("M_Aplanado", circ(x, y, 1.45, 8), circ(x, y, 1.45, 8), z, z + 2.7)
    for a in (0, 2, 4, 6):
        t = a * math.pi / 4
        caja("M_Hueco", x + 1.34 * math.cos(t), y + 1.34 * math.sin(t), z + 1.0, 0.18, 0.55, 1.1, t)
    poli("M_Sillar", circ(x, y, 1.7, 8), circ(x, y, 1.7, 8), z + 2.7, z + 3.0)
    cupula("M_Sillar", x, y, z + 3.0, 1.45, 8, 1.1)
    poli("M_Sillar", circ(x, y, 0.22, 6), circ(x, y, 0.05, 6), z + 4.5, z + 5.5)


def almenas(a, b, z, paso=4.2):
    """parapeto con troneras sobre el borde a->b"""
    d = Vector((b[0] - a[0], b[1] - a[1]))
    L, ang = d.length, math.atan2(d.y, d.x)
    n = int(L // paso)
    for i in range(n):
        k = (i + 0.5) / n
        caja("M_Sillar", a[0] + d.x * k, a[1] + d.y * k, z, L / n - 1.2, 1.3, 1.25, ang)


# ---------------- islote de piedra
W, D = 46.0, 32.0                                            # medio ancho y medio fondo del recinto
isla = [(-70, -44), (-44, -56), (6, -52), (52, -55), (72, -34), (66, 8), (71, 42), (40, 55), (-10, 51), (-52, 56), (-72, 30), (-65, -6)]
poli("M_Sillar", isla, escala(isla, 0.95), -3.0, 0.9, tapa="M_Piso")
for _ in range(520):                                         # piedras sueltas en la orilla
    i = random.randrange(len(isla))
    a, b, k = isla[i], isla[(i + 1) % len(isla)], random.random()
    x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
    r = random.uniform(0.6, 2.0)
    poli("M_Sillar", circ(x, y, r, 5, random.random()), circ(x + 0.3, y, r * 0.45, 5, random.random()), -2.0, random.uniform(0.2, 1.5))

# ---------------- cortinas (muros) con talud, cordon y parapeto
H, G = 9.0, 7.0
esq = [(-W, -D), (W, -D), (W, D), (-W, D)]
for i in range(4):
    a, b = esq[i], esq[(i + 1) % 4]
    d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
    n = Vector((d.y, -d.x))                                   # hacia afuera

    def cinta(e, i_, a=a, b=b, n=n):
        return [(a[0] + n.x * e, a[1] + n.y * e), (b[0] + n.x * e, b[1] + n.y * e), (b[0] - n.x * i_, b[1] - n.y * i_), (a[0] - n.x * i_, a[1] - n.y * i_)]
    poli("M_Sillar", cinta(1.6, G), cinta(0.0, G), 0.9, H, tapa="M_Piso")
    poli("M_Sillar", cinta(0.45, 0.1), cinta(0.45, 0.1), H - 0.5, H)          # cordon
    almenas((a[0] - n.x * 0.65, a[1] - n.y * 0.65), (b[0] - n.x * 0.65, b[1] - n.y * 0.65), H)
    # arcos de las bovedas, por el patio
    L = (Vector(b) - Vector(a)).length
    m = int((L - 2 * G - 6) // 6.4)
    for k in range(m):
        s = L / 2 + (k - (m - 1) / 2) * 6.4
        px, py = a[0] + d.x * s - n.x * (G + 0.04), a[1] + d.y * s - n.y * (G + 0.04)
        ang = math.atan2(d.y, d.x)
        caja("M_Hueco", px, py, 0.9, 3.4, 0.12, 3.6, ang)
        bm = partes["M_Hueco"]                                # medio punto
        arco = [bm.verts.new((px + d.x * 1.7 * math.cos(t) - n.x * 0.07, py + d.y * 1.7 * math.cos(t) - n.y * 0.07, 4.5 + 1.7 * math.sin(t)))
                for t in [math.pi * j / 10 for j in range(11)]]
        bm.faces.new(arco)
        for lado in (-1, 1):                                   # pilastras
            caja("M_Sillar", px + d.x * lado * 2.45 - n.x * 0.25, py + d.y * lado * 2.45 - n.y * 0.25, 0.9, 1.1, 0.7, 6.0, ang)

# ---------------- cuatro baluartes en punta de flecha
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    cx, cy = sx * W, sy * D
    pts = [(cx - sx * 13, cy + sy * 1), (cx - sx * 11, cy + sy * 9), (cx + sx * 13, cy + sy * 13), (cx + sx * 9, cy - sy * 11), (cx + sx * 1, cy - sy * 13), (cx - sx * 2, cy - sy * 2)]
    area = sum(pts[i][0] * pts[(i + 1) % 6][1] - pts[(i + 1) % 6][0] * pts[i][1] for i in range(6))
    if area < 0:
        pts.reverse()
    poli("M_Sillar", meter(pts, -1.8), pts, 0.9, H + 0.6, tapa="M_Piso")
    poli("M_Sillar", meter(pts, -0.55), meter(pts, -0.55), H - 0.1, H + 0.35)
    for i in range(6):
        a, b = meter(pts, 0.8)[i], meter(pts, 0.8)[(i + 1) % 6]
        if math.hypot(a[0] - cx + sx * 2, a[1] - cy + sy * 2) > 7 and math.hypot(b[0] - cx + sx * 2, b[1] - cy + sy * 2) > 7:
            almenas(a, b, H + 0.6)
    garita(cx + sx * 12.6, cy + sy * 12.6, H + 0.9)

# ---------------- puerta principal (frente -Y) con puente
caja("M_Aplanado", 0, -D - 0.6, 0.9, 13, 3.4, 11.2)
caja("M_Hueco", 0, -D - 2.34, 0.9, 4.2, 0.12, 4.6)
bm = partes["M_Hueco"]
bm.faces.new([bm.verts.new((2.1 * math.cos(t), -D - 2.41, 5.5 + 2.1 * math.sin(t))) for t in [math.pi * j / 12 for j in range(13)]])
for x in (-4.4, 4.4):
    caja("M_Sillar", x, -D - 2.5, 0.9, 1.3, 0.8, 9.6)
caja("M_Sillar", 0, -D - 0.6, 12.1, 14.2, 4.2, 0.7)
poli("M_Sillar", [(-5, -D - 2.3), (5, -D - 2.3), (5, -D + 1), (-5, -D + 1)], [(-0.4, -D - 1), (0.4, -D - 1), (0.4, -D), (-0.4, -D)], 12.8, 15.6)
caja("M_Piso", 0, -46, 0.95, 6.0, 24, 0.35)
for x in (-3.2, 3.2):
    for k in range(7):
        caja("M_Sillar", x, -56 + k * 3.6, 0.9, 0.55, 0.55, 1.5)

# ---------------- Caballero Alto: torre alta con linterna, para la silueta
tx, ty = -22.0, D - 3.5
caja("M_Aplanado", tx, ty, 0.9, 13, 11, 17.6)
caja("M_Sillar", tx, ty, 18.5, 14.2, 12.2, 0.7)
for i, (a, b) in enumerate((((-6.4, -5.3), (6.4, -5.3)), ((6.4, -5.3), (6.4, 5.3)), ((6.4, 5.3), (-6.4, 5.3)), ((-6.4, 5.3), (-6.4, -5.3)))):
    almenas((tx + a[0], ty + a[1]), (tx + b[0], ty + b[1]), 19.2, 3.0)
for z in (6.0, 12.5):
    for x in (-3.4, 3.4):
        caja("M_Hueco", tx + x, ty - 5.55, z, 1.6, 0.12, 2.6)
poli("M_Aplanado", circ(tx, ty, 3.3, 12), circ(tx, ty, 2.9, 12), 19.2, 25.2)
for k in range(6):
    t = k * math.pi / 3
    caja("M_Hueco", tx + 2.98 * math.cos(t), ty + 2.98 * math.sin(t), 21.2, 0.22, 1.0, 2.2, t)
poli("M_Sillar", circ(tx, ty, 3.6, 12), circ(tx, ty, 3.6, 12), 25.2, 25.8)
cupula("M_Sillar", tx, ty, 25.8, 2.8, 12, 1.15)
poli("M_Sillar", circ(tx, ty, 0.45, 8), circ(tx, ty, 0.1, 8), 28.9, 31.5)

# ---------------- cuarteles del patio
for x, y, w, l in ((19, 17, 26, 8), (30, -4, 8, 20)):
    caja("M_Aplanado", x, y, 0.9, w, l, 6.2)
    caja("M_Sillar", x, y, 7.1, w + 0.8, l + 0.8, 0.45)
    for k in range(int((w if w > l else l) // 4)):
        s = (k + 0.5) * 4 - (w if w > l else l) / 2
        caja("M_Hueco", x + s if w > l else x - w / 2 - 0.05, y - l / 2 - 0.05 if w > l else y + s, 1.6, 1.5 if w > l else 0.12, 0.12 if w > l else 1.5, 2.6)

# ---------------- objetos, UV en metros y materiales
def material(nombre):
    base, metros, tinte = MATS[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.92
    if not base:
        bsdf.inputs["Base Color"].default_value = (*tinte, 1)
        return m
    tx_ = nt.nodes.new("ShaderNodeTexImage")
    tx_.image = bpy.data.images.load(base + "_BC.png")
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(tx_.outputs["Color"], mul.inputs["A"])
    mul.inputs["B"].default_value = (*tinte, 1)
    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
    return m


objs = []
for nombre, bm in partes.items():
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new("UVMap")
    esc = MATS[nombre][1]
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            p = l.vert.co
            if abs(n.z) > 0.7:
                l[uv].uv = (p.x / esc, p.y / esc)
            else:
                t = Vector((-n.y, n.x, 0)).normalized()
                l[uv].uv = (p.dot(t) / esc, p.z / esc)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    me.materials.append(material(nombre))
    o = bpy.data.objects.new(nombre, me)
    bpy.context.collection.objects.link(o)
    objs.append(o)
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = ob.data.name = "SM_San_Juan_de_Ulua"
ob.data.calc_loop_triangles()
tris = len(ob.data.loop_triangles)
dim = ob.dimensions
alto = max(v.co.z for v in ob.data.vertices)
bpy.ops.export_scene.fbx(filepath=AQUI + "/SM_San_Juan_de_Ulua.fbx", use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                         axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE", path_mode="STRIP")
json.dump({"nombre": "San Juan de Ulua", "estado": "Veracruz", "piezas": [{"archivo": "SM_San_Juan_de_Ulua.fbx", "pos_m": [0, 0, 0]}],
           "huella_m": [round(dim.x, 1), round(dim.y, 1)], "altura_m": round(alto, 1), "bajo_base_m": 3.0, "triangulos": tris,
           "colocacion": "en el mar frente al malecon; z=0 = nivel del agua"}, open(AQUI + "/ficha.json", "w"), indent=1)
print("TRIS", tris, "huella", dim.x, dim.y, "alto", alto)

# ---------------- captura con sol bajo calido, mar y vista desde el malecon
sc = bpy.context.scene
mar = bpy.data.meshes.new("mar")
mar.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
mm = bpy.data.materials.new("agua")
mm.use_nodes = True
b = mm.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.012, 0.075, 0.085, 1)
b.inputs["Roughness"].default_value = 0.08
mar.materials.append(mm)
sc.collection.objects.link(bpy.data.objects.new("mar", mar))
sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
sol.data.energy, sol.data.color, sol.data.angle = 4.5, (1.0, 0.58, 0.28), 0.02
sol.rotation_euler = (math.radians(76), 0, math.radians(-52))
sc.collection.objects.link(sol)
w = sc.world = bpy.data.worlds.new("w")
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.36, 0.34, 0.45, 1)
bg.inputs["Strength"].default_value = 0.9
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.location = (-105, -150, 38)
cam.rotation_euler = (Vector((0, 0, 7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.filepath = AQUI + "/captura.png"
bpy.ops.render.render(write_still=True)

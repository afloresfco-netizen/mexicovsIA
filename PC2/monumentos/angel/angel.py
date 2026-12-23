"""Angel de la Independencia, procedural y original. Medidas aproximadas (altura total ~45 m).
blender -b --factory-startup -P angel.py -- <repo/PC2> <salida> [sin_render]"""
import bpy, bmesh, math, sys, json, os, random
from mathutils import Vector, Matrix

PC2, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
RENDER = "sin_render" not in sys.argv
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
TAU = math.tau
MUROS = PC2 + "/lote_03/fachadas_superficies/muros/T_muro_%s_cc0_%s.png"


def mat(name, color, rough, metal=0.0, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(MUROS % (tex, "BC"))
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    return m


CAN = mat("M_MON_Cantera", (.42, .36, .29), .8, tex="cantera_calida")
MAR = mat("M_MON_Marmol", (.55, .52, .46), .55)
ORO = mat("M_MON_Oro", (.83, .56, .16), .28, 1.0)
BRO = mat("M_MON_Bronce", (.09, .11, .07), .45, .8)
MATS = [CAN, MAR, ORO, BRO]
bm = bmesh.new()


def face(vs, m):
    try:
        f = bm.faces.new(vs); f.material_index = MATS.index(m); return f
    except ValueError:
        return None


def loft(rings, m, cap0=True, cap1=True):
    """une anillos (listas de puntos del mismo largo)"""
    V = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(V[0])
    for a, b in zip(V, V[1:]):
        for i in range(n):
            face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), m)
    if cap0:
        face(list(reversed(V[0])), m)
    if cap1:
        face(V[-1], m)


def ring(cx, cy, z, r, n, rot=0.0, sy=1.0, mod=None):
    out = []
    for i in range(n):
        a = rot + TAU * i / n
        k = r * (mod(a) if mod else 1.0)
        out.append((cx + k * math.cos(a), cy + k * math.sin(a) * sy, z))
    return out


def prism(cx, cy, z0, z1, r0, r1, m, n=16, rot=0.0):
    loft([ring(cx, cy, z0, r0, n, rot), ring(cx, cy, z1, r1, n, rot)], m)


def box(cx, cy, z0, z1, w, m, d=None, yaw=0.0):
    d = w if d is None else d
    c, s = math.cos(yaw), math.sin(yaw)
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    loft([[(x, y, z0) for x, y in pts], [(x, y, z1) for x, y in pts]], m)


def tube(p0, p1, r0, r1, m, n=14):
    p0, p1 = Vector(p0), Vector(p1)
    q = (p1 - p0).to_track_quat("Z", "Y")
    loft([[tuple(p + q @ Vector((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0))) for i in range(n)]
          for p, r in ((p0, r0), (p1, r1))], m)


def ball(c, r, m, n=18, sz=1.0):
    rings = []
    for j in range(1, 8):
        a = -math.pi / 2 + math.pi * j / 8
        rings.append(ring(c[0], c[1], c[2] + r * sz * math.sin(a), r * math.cos(a), n))
    loft(rings, m)


def torus(c, R, r, m, axis="Z", n=28, k=8):
    q = {"Z": Matrix.Identity(3), "Y": Matrix.Rotation(math.pi / 2, 3, "X"), "X": Matrix.Rotation(math.pi / 2, 3, "Y")}[axis]
    V = [[bm.verts.new(Vector(c) + q @ Vector(((R + r * math.cos(TAU * j / k)) * math.cos(TAU * i / n),
                                             (R + r * math.cos(TAU * j / k)) * math.sin(TAU * i / n),
                                             r * math.sin(TAU * j / k)))) for j in range(k)] for i in range(n)]
    for i in range(n):
        for j in range(k):
            face((V[i][j], V[(i + 1) % n][j], V[(i + 1) % n][(j + 1) % k], V[i][(j + 1) % k]), m)


def figura(x, y, z, yaw, h, m, sentada=False):
    """figura con manto, cabeza y brazos; yaw=0 mira hacia -Y"""
    k = h / 2.0
    f = Vector((math.sin(yaw), -math.cos(yaw), 0)); s = Vector((math.cos(yaw), math.sin(yaw), 0)); o = Vector((x, y, z))
    P = lambda side, fw, up: tuple(o + s * (side * k) + f * (fw * k) + Vector((0, 0, up * k)))
    folds = lambda a: 1 + .09 * math.sin(9 * a)
    if sentada:
        box(x, y, z, z + .45 * k, .8 * k, m, .8 * k, yaw)
        for side in (-.18, .18):
            tube(P(side, 0, .55), P(side, .55, .58), .17 * k, .14 * k, m)
            tube(P(side, .55, .6), P(side, .6, .02), .15 * k, .1 * k, m)
        base = .45
    else:
        loft([ring(x, y, z + u * k, r * k, 20, yaw, .8, folds) for u, r in ((0, .42), (.45, .30), (.95, .22))], m)
        base = .95
    loft([ring(x, y, z + u * k, r * k, 16, yaw, .75) for u, r in ((base, .24), (base + .3, .22), (base + .55, .30), (base + .66, .12))], m)
    ball(P(0, .02, base + .86), .17 * k, m)
    for side in (-1, 1):
        tube(P(side * .28, 0, base + .55), P(side * .36, .14, base + .2), .085 * k, .065 * k, m, 8)
        tube(P(side * .36, .14, base + .2), P(side * .18, .38, base + .14), .065 * k, .05 * k, m, 8)


# ---------------- escalinata octagonal
for i, r in enumerate((13.0, 12.2, 11.4, 10.6, 9.8)):
    prism(0, 0, i * .35, (i + 1) * .35, r, r, CAN, 8, TAU / 16)
Z = 1.75
# ---------------- primer cuerpo
box(0, 0, Z, Z + .9, 9.0, CAN)
box(0, 0, Z + .9, Z + 5.6, 7.8, MAR)
for h, w in ((5.6, 8.4), (5.95, 9.0), (6.3, 8.2)):
    box(0, 0, Z + h, Z + h + .35, w, CAN)
for a in range(4):                                    # placas y guirnaldas en las cuatro caras
    q = a * math.pi / 2; dx, dy = math.sin(q), -math.cos(q)
    box(dx * 3.92, dy * 3.92, Z + 2.0, Z + 4.4, 3.6, CAN, .12, q)
    torus((dx * 4.05, dy * 4.05, Z + 4.9), .55, .14, BRO, "Y" if a % 2 == 0 else "X")
# grupo frontal y cuatro figuras sedentes en las esquinas
box(0, -5.0, Z, Z + 2.2, 2.6, CAN, 2.0)
figura(0, -5.1, Z + 2.2, 0, 3.0, MAR)
for sx in (-2.0, 2.0):
    box(sx, -4.9, Z, Z + 1.0, 1.5, CAN)
    figura(sx, -5.0, Z + 1.0, sx * .15, 2.2, MAR, True)
for ex, ey in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    cx, cy = ex * 6.0, ey * 6.0
    box(cx, cy, Z, Z + 2.0, 2.4, CAN, yaw=math.pi / 4)
    box(cx, cy, Z + 2.0, Z + 2.3, 2.8, CAN, yaw=math.pi / 4)
    figura(cx, cy, Z + 2.3, math.atan2(ex, -ey), 3.2, BRO, True)
# ---------------- segundo cuerpo y basa
Z = 8.4
box(0, 0, Z, Z + .5, 6.0, CAN)
box(0, 0, Z + .5, Z + 2.9, 4.8, MAR)
box(0, 0, Z + 2.9, Z + 3.4, 5.6, CAN)
torus((0, 0, 12.15), 1.85, .38, MAR)
torus((0, 0, 12.75), 1.68, .24, MAR)
# ---------------- fuste estriado con anillos y guirnaldas
flut = lambda a: 1 - .07 * abs(math.sin(12 * a))
loft([ring(0, 0, 12.9 + 21.0 * t, 1.62 - .24 * t * t, 120, 0, 1.0, flut) for t in [i / 10 for i in range(11)]], MAR)
for zr in (17.6, 23.2, 28.8):
    r = 1.62 - .24 * ((zr - 12.9) / 21) ** 2
    for dz in (-.45, .45):
        torus((0, 0, zr + dz), r + .04, .11, ORO, n=40)
    for i in range(12):
        a = TAU * i / 12
        for j in range(7):                            # guirnalda colgante
            u = j / 6; b = a + u * TAU / 12
            ball(((r + .1) * math.cos(b), (r + .1) * math.sin(b), zr + .2 - .5 * math.sin(math.pi * u)), .12, ORO, 8)
# ---------------- capitel corintio
loft([ring(0, 0, z, r, 32) for z, r in ((33.9, 1.40), (34.3, 1.48), (35.6, 1.75), (36.2, 2.25))], ORO)
for fila, (z0, alto, rad, n) in enumerate(((34.0, 1.0, 1.55, 16), (34.7, 1.2, 1.72, 12))):
    for i in range(n):
        a = TAU * (i + .5 * fila) / n; c, s = math.cos(a), math.sin(a)
        tube((c * (rad - .15), s * (rad - .15), z0), (c * (rad + .1), s * (rad + .1), z0 + alto * .7), .2, .14, ORO, 8)
        tube((c * (rad + .1), s * (rad + .1), z0 + alto * .7), (c * (rad + .48), s * (rad + .48), z0 + alto), .14, .03, ORO, 8)
box(0, 0, 36.2, 36.7, 4.4, ORO)
for ex in (-1, 1):                                    # aguilas en las esquinas
    for ey in (-1, 1):
        ball((ex * 1.95, ey * 1.95, 36.0), .36, ORO, 10, 1.3)
        ball((ex * 2.15, ey * 2.15, 36.45), .18, ORO, 8)
        for w in (-1, 1):
            tube((ex * 1.95, ey * 1.95, 36.15), (ex * (2.0 + .55 * (w * ey > 0)), ey * (2.0 + .55 * (w * ex < 0)), 36.5), .17, .03, ORO, 6)
prism(0, 0, 36.7, 37.7, 1.35, 1.2, MAR, 24)
ball((0, 0, 38.15), .75, ORO, 20)
# ---------------- Victoria alada (~6.5 m)
B = 38.8
def suave(ctrl, pasos=6):
    """interpola (x, y, z, r) con Catmull-Rom"""
    P = [Vector(c) for c in ctrl]; P = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        for j in range(pasos):
            u = j / pasos
            out.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    return out + [P[-2]]


falda = suave([(0, .42, 0, .50), (0, .34, .4, .74), (0, .16, 1.1, .56), (.02, .02, 1.9, .47), (0, 0, 2.5, .44), (0, -.02, 2.9, .34)], 7)
loft([[(x + r * (1 + amp * math.sin(13 * t + z * 2.2) + .05 * math.sin(5 * t - z * 3)) * math.cos(t),
        y + .8 * r * (1 + amp * math.sin(13 * t + z * 2.2)) * math.sin(t), B + z) for t in [TAU * i / 72 for i in range(72)]]
      for x, y, z, r in falda for amp in [.16 * max(0, 1 - z / 3.0) + .025]], ORO)
tube((.18, .2, B + .9), (.22, .75, B - .1), .2, .1, ORO)        # pierna trasera en vuelo
loft([ring(0, -.04, B + u, r, 18, 0, .72) for u, r in ((2.85, .39), (3.4, .36), (3.95, .52), (4.25, .42), (4.4, .16))], ORO)
tube((0, -.05, B + 4.35), (0, -.08, B + 4.7), .14, .13, ORO)
ball((0, -.1, B + 4.95), .34, ORO, 16, 1.15)
ball((0, .12, B + 5.06), .30, ORO, 20)                          # cabello
ball((0, .36, B + 4.92), .17, ORO, 16)
# brazo derecho en alto con corona de laurel
tube((.45, -.05, B + 4.1), (.95, -.55, B + 4.35), .14, .11, ORO)
tube((.95, -.55, B + 4.35), (1.15, -.95, B + 5.15), .11, .08, ORO)
torus((1.2, -1.0, B + 5.62), .46, .05, ORO, "Y", 32)
for i in range(40):                                             # hojas de laurel
    t = TAU * i / 40; c, sn = math.cos(t), math.sin(t)
    base = Vector((1.2 + .46 * c, -1.0, B + 5.62 + .46 * sn))
    for k in (-1, 1):
        tube(tuple(base), tuple(base + Vector((-sn * .17 + c * .09 * k, .03 * k, c * .17 + sn * .09 * k))), .045, .006, ORO, 5)
torus((0, -.12, B + 5.22), .27, .035, ORO, "Z", 24, 6)           # diadema
# brazo izquierdo con cadena rota
tube((-.45, -.05, B + 4.1), (-.85, -.35, B + 3.35), .14, .11, ORO)
tube((-.85, -.35, B + 3.35), (-1.0, -.85, B + 3.2), .11, .08, ORO)
for i in range(6):
    torus((-1.02 - .03 * i, -.9, B + 3.05 - .22 * i), .13, .035, BRO, "Y" if i % 2 else "X", 12, 6)


def pluma(raiz, punta, ancho, grueso):
    raiz, punta = Vector(raiz), Vector(punta); eje = punta - raiz
    lat = eje.cross(Vector((0, 1, 0))).normalized()
    sec = []
    for u, w in ((0, .35), (.2, .85), (.5, 1.0), (.78, .8), (.93, .5), (1.0, .08)):
        c = raiz + eje * u + Vector((0, .10 * u * u, 0))
        sec.append([tuple(c + lat * (ancho * w)), tuple(c + Vector((0, -grueso * w, 0))), tuple(c - lat * (ancho * w)), tuple(c + Vector((0, grueso * .5 * w, 0)))])
    loft(sec, ORO)


def ala(lado):
    hueso = suave([(.22, .30, 3.95, .16), (.95, .50, 4.85, .14), (1.85, .72, 5.75, .10), (2.6, .92, 6.35, .05)], 8)
    for (x0, y0, z0, r0), (x1, y1, z1, r1) in zip(hueso, hueso[1:]):
        tube((lado * x0, y0, B + z0), (lado * x1, y1, B + z1), r0, r1, ORO, 10)
    n = len(hueso) - 1
    for capa, (num, largo, ancho, dy) in enumerate(((17, 1.0, .13, .06), (19, .55, .11, -.03), (21, .30, .09, -.10))):
        for i in range(num):
            u = i / (num - 1)
            x, y, z, r = hueso[round(u * n)]
            ang = math.radians(-88 + 112 * u ** 1.6)                  # de colgar (junto al cuerpo) a abrirse en la punta
            L = largo * (.85 + 1.15 * math.sin(math.pi * (.15 + .7 * u)))
            raiz = (lado * x, y + dy + .004 * i, B + z)
            punta = (lado * (x + L * math.cos(ang)), y + dy + .12 + .004 * i, B + z + L * math.sin(ang))
            pluma(raiz, punta, ancho, .035)


ala(1); ala(-1)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    f.smooth = True
uv = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:                                    # proyeccion de caja, 3 m por textura
    n = f.normal
    for l in f.loops:
        p = l.vert.co
        u = (p.x, p.y) if abs(n.z) > max(abs(n.x), abs(n.y)) else ((p.y, p.z) if abs(n.x) > abs(n.y) else (p.x, p.z))
        l[uv].uv = (u[0] / 3, u[1] / 3)
tris = sum(len(f.verts) - 2 for f in bm.faces)
me = bpy.data.meshes.new("SM_Angel_Independencia"); bm.to_mesh(me); bm.free()
for m in MATS:
    me.materials.append(m)
ob = bpy.data.objects.new("SM_Angel_Independencia", me); sc.collection.objects.link(ob)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
me.set_sharp_from_angle(angle=math.radians(38))
alto = max(v.co.z for v in me.vertices)
bpy.ops.export_scene.fbx(filepath=OUT + "/SM_Angel_Independencia.fbx", use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                         mesh_smooth_type="FACE", add_leaf_bones=False, path_mode="STRIP", embed_textures=False)
json.dump({"nombre": "Angel de la Independencia", "estado": "cdmx",
           "piezas": [{"archivo": "SM_Angel_Independencia.fbx", "pos": [0, 0, 0]}],
           "huella_m": [26, 26], "altura_m": round(alto, 1), "triangulos": tris},
          open(OUT + "/ficha.json", "w"), indent=1)
print("TRIS", tris, "ALTO", round(alto, 2))

if RENDER:
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], rp.inputs[0])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (.95, .42, .18, 1)
    el[1].position, el[1].color = .7, (.06, .08, .22, 1)
    e = el.new(.2); e.color = (.42, .22, .36, 1)
    nt.links.new(rp.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 4.0; sun.color = (1, .6, .32); sun.angle = .02
    so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(74), 0, math.radians(-42))
    piso = mat("piso_mojado", (.05, .045, .045), .12)
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -.01)); bpy.context.object.data.materials.append(piso)
    cam = bpy.data.cameras.new("c"); cam.lens = 32
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 1280, 720
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    for nombre, pos, mira, lente in (("captura", (30, -62, 3.0), (-9, 0, 23), 32), ("detalle", (9, -20, 42), (0, 0, 42.5), 55)):
        co.location = pos; cam.lens = lente
        co.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        r.filepath = OUT + "/" + nombre + ".png"; bpy.ops.render.render(write_still=True)

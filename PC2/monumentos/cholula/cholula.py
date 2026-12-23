"""Cholula: cerro-piramide con el santuario de los Remedios. Metros, frente hacia -Y.
blender -b --factory-startup -P cholula.py -- <lote_02/texturas_cc0> <salida> <iglesia.glb> [yaw_iglesia]"""
import bpy, bmesh, math, sys, json, os, random
from mathutils import Vector, Matrix, noise

a = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT, GLB = a[:3]
YAW = float(a[3]) if len(a) > 3 else 0.0
os.makedirs(OUT + "/texturas", exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(7)
BASE, TOP, H = 112.0, 46.0, 44.0


def mat(name, color, tex=None, rough=.85):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load("%s/T_%s_cc0_BC.png" % (TEX, tex))
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    return m


PASTO = mat("M_CHO_Pasto", (.12, .19, .05), "pasto")
PIEDRA = mat("M_CHO_Piedra", (.45, .38, .28), "arenisca_sillares")
ARBOL = mat("M_CHO_Arbol", (.035, .095, .025))
MATS = [PASTO, PIEDRA, ARBOL]
bm = bmesh.new()


def face(vs, m):
    f = bm.faces.new(vs); f.material_index = MATS.index(m); return f


def box(x0, x1, y0, y1, z0, z1, m):
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        face([v[i] for i in q], m)


# ---------------- cerro: anillos de cuadrado redondeado, con terrazas suaves y relieve
N, M = 160, 26


def half(t):
    return BASE + (TOP - BASE) * t


def punto(i, t):
    ang = math.tau * i / N
    c, s = math.cos(ang), math.sin(ang)
    k = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
    x, y = half(t) * k * c, half(t) * k * s
    z = H * t
    if 0 < t < 1:
        ruido = noise.noise(Vector((x * .035, y * .035, z * .1)))
        d = 1 + .07 * ruido
        frente = y < 0 and abs(x) < 14          # la escalinata queda limpia
        if not frente:
            x, y = x * d, y * d
            z += 1.2 * noise.noise(Vector((x * .08, y * .08, 3.0)))
    return (x, y, z)


R = [[bm.verts.new(punto(i, j / M)) for i in range(N)] for j in range(M + 1)]
for r0, r1 in zip(R, R[1:]):
    for i in range(N):
        face((r0[i], r0[(i + 1) % N], r1[(i + 1) % N], r1[i]), PASTO)
face(R[-1], PIEDRA)                              # atrio de la cima

# ---------------- escalinata al frente (-Y), de la base al atrio
PASOS = 80
for p in range(PASOS):
    t0, t1 = p / PASOS, (p + 1) / PASOS
    y0 = -half(t0) - 1.0
    z1 = H * t1 + .35
    box(-5, 5, y0, -half(t1) + .5, max(0, H * t0 - 3), z1, PIEDRA)
    for lado in (-6.2, 5.0):                     # alfardas
        box(lado, lado + 1.2, y0, -half(t1) + .5, max(0, H * t0 - 3), z1 + .9, PIEDRA)

# ---------------- cuerpos excavados de la piramide, al pie del lado izquierdo
for n in range(4):
    z0, z1 = n * 3.2, (n + 1) * 3.2
    y = -half(z0 / H) - 3.5
    box(-78 + n * 4, -12, y, y + 9, z0 - .4 if n else 0, z1, PIEDRA)
    box(-79 + n * 4, -11.5, y - .5, y + 9.2, z1 - .45, z1 + .08, PIEDRA)      # cornisa

# ---------------- arboles en las laderas


def bola(c, r):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(c))
    for v in ret["verts"]:
        v.co += Vector((random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(-.2, .4))) * r * .5
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = MATS.index(ARBOL)


puestos = 0
while puestos < 2000:
    i, t = random.uniform(0, N), random.uniform(.02, .95)
    x, y, z = punto(i, t)
    if (y < 0 and abs(x) < 10) or (y < -half(t) * .8 and -82 < x < -10 and z < 16):
        continue
    r = random.uniform(1.1, 2.6)
    bola((x, y, z + r * .7), r)
    puestos += 1

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
uv = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:                               # proyeccion de caja
    n = f.normal
    esc = 6.0 if f.material_index == 0 else 3.0
    for l in f.loops:
        p = l.vert.co
        u = (p.x, p.y) if abs(n.z) > .5 else ((p.y, p.z) if abs(n.x) > abs(n.y) else (p.x, p.z))
        l[uv].uv = (u[0] / esc, u[1] / esc)
me = bpy.data.meshes.new("SM_Cholula"); bm.to_mesh(me); bm.free()
for m in MATS:
    me.materials.append(m)
cerro = bpy.data.objects.new("SM_Cholula", me); sc.collection.objects.link(cerro)

# ---------------- santuario de Meshy (cuenta de Alfredo, licencia privada)
antes = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
nuevos = [o for o in bpy.data.objects if o not in antes and o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in nuevos:
    o.select_set(True)
bpy.context.view_layer.objects.active = nuevos[0]
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
if len(nuevos) > 1:
    bpy.ops.object.join()
ig = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
dm = ig.modifiers.new("d", "DECIMATE"); dm.ratio = min(1.0, 80000 / max(1, len(ig.data.polygons)))
bpy.ops.object.modifier_apply(modifier="d")
# texturas de Meshy a archivos
m0 = ig.data.materials[0]
m0.name = "M_CHO_Iglesia"
b = next(n for n in m0.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def imagen(socket):
    pila = [l.from_node for l in b.inputs[socket].links]
    while pila:
        n = pila.pop()
        if n.type == "TEX_IMAGE":
            return n.image
        pila += [l.from_node for i in n.inputs for l in i.links]


for socket, suf in (("Base Color", "BC"), ("Normal", "N"), ("Roughness", "ORM")):
    im = imagen(socket)
    if im:
        im.filepath_raw = "%s/texturas/T_cho_iglesia_%s.png" % (OUT, suf); im.file_format = "PNG"; im.save()
        print("MESHY textura", suf, tuple(im.size))
ig.data.transform(Matrix.Rotation(math.radians(YAW), 4, "Z"))
co = [v.co for v in ig.data.vertices]
lo = Vector([min(c[i] for c in co) for i in range(3)]); hi = Vector([max(c[i] for c in co) for i in range(3)])
k = 72.0 / max(hi.x - lo.x, hi.y - lo.y)
ig.data.transform(Matrix.Translation((0, 2, H - .3)) @ Matrix.Scale(k, 4) @
                  Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
print("MESHY iglesia", [round((hi[i] - lo[i]) * k, 1) for i in range(3)])
if ig.data.uv_layers:
    ig.data.uv_layers[0].name = "UVMap"
ig.select_set(True); cerro.select_set(True); bpy.context.view_layer.objects.active = cerro
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = ob.data.name = "SM_Cholula"
me = ob.data
tris = sum(len(f.vertices) - 2 for f in me.polygons)
alto = max(v.co.z for v in me.vertices)
bpy.ops.export_scene.fbx(filepath=OUT + "/SM_Cholula.fbx", use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=False,
                         mesh_smooth_type="FACE", add_leaf_bones=False, path_mode="STRIP", embed_textures=False)
ancho = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
fondo = max(v.co.y for v in me.vertices) - min(v.co.y for v in me.vertices)
json.dump({"nombre": "Cholula: piramide y santuario de los Remedios", "estado": "Puebla",
           "piezas": [{"archivo": "SM_Cholula.fbx", "pos": [0, 0, 0]}],
           "huella_m": [round(ancho), round(fondo)], "altura_m": round(alto, 1), "triangulos": tris},
          open(OUT + "/ficha.json", "w"), indent=1)
print("MESHY TRIS", tris, "ALTO", round(alto, 1), "HUELLA", round(ancho), round(fondo))

# ---------------- render de control
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.35, .5, .8, 1); bg.inputs["Strength"].default_value = .8
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 4.0; sun.color = (1, .72, .45)
so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(62), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=2000); bpy.context.object.data.materials.append(mat("suelo", (.2, .17, .09)))
cam = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cam); sc.collection.objects.link(c); sc.camera = c
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 1280, 720
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
for nombre, pos, mira, lente in (("captura", (120, -290, 45), (0, 0, 36), 45), ("detalle", (55, -130, 85), (0, 0, 58), 50)):
    c.location = pos; cam.lens = lente
    c.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    r.filepath = OUT + "/" + nombre + ".png"; bpy.ops.render.render(write_still=True)

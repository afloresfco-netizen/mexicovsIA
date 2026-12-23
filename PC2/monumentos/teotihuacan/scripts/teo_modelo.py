"""Piramides del Sol y de la Luna (Teotihuacan) - B3 (PC-2). Modelo procedural original, sin descargas.
blender -b --python teo_modelo.py -- <carpeta_monumento> [render]
Medidas de referencia (aprox., fuentes publicas de arqueologia): Sol ~225 x 222 m, ~64 m de alto (5 cuerpos, escalinata al poniente en la realidad);
Luna ~140 x 150 m, ~43 m (5 cuerpos talud-tablero, Plataforma Adosada al frente, Plaza de la Luna con altar central).
Convenciones: metros, +Z arriba, pivote al centro de la base, frente (escalinata) hacia -Y.
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]; DO_RENDER = len(ARGS) > 1 and ARGS[1] == "render"
TILE = 6.0
MATS = ["M_TEO_Piedra", "M_TEO_Estuco", "M_TEO_Escalon", "M_TEO_Plaza"]

bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {n: bpy.data.materials.new(n) for n in MATS}


class Mesh:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.vs = {}

    def v(self, p):
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        if k not in self.vs:
            self.vs[k] = self.bm.verts.new(k)
        return self.vs[k]

    def face(self, pts, normal, mat):
        vs = [self.v(p) for p in pts]
        if len(set(vs)) < 3:
            return
        n = Vector((0, 0, 0))
        for i in range(len(pts)):
            a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)])
            n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.length < 1e-9:
            return
        if n.dot(Vector(normal)) < 0:
            vs.reverse(); pts = list(reversed(pts))
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return
        f.material_index = MATS.index(mat)
        f.smooth = False
        f.normal_update()
        nn = f.normal.copy()
        # proyeccion por cara segun su normal: planos horizontales en XY; muros y taludes con u horizontal
        # y v a lo largo de la pendiente real (longitud de superficie), 6 m por repeticion
        if abs(nn.z) > 0.95:
            tu, tv = Vector((1, 0, 0)), Vector((0, 1, 0))
        else:
            tu = Vector((-nn.y, nn.x, 0)).normalized()
            tv = nn.cross(tu).normalized()
            if tv.z < 0: tv = -tv
        for lp in f.loops:
            c = lp.vert.co
            lp[self.uv].uv = (c.dot(tu) / TILE, c.dot(tv) / TILE)

    def build(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me); self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(ob)
        for n in MATS:
            me.materials.append(mats[n])
        return ob


def pyramid(name, hx0, hy0, bodies, dxy, ov, ledge, tab_h, tal_h, panel=False, panel_mat="M_TEO_Estuco", z0=0.0):
    """Cuerpos talud-tablero. dxy=(dx,dy) retroceso del talud. Devuelve (Mesh, info de la cara frontal)"""
    m = Mesh(name)
    rings = []  # (hx, hy, z, material del segmento que llega a este anillo)
    hx, hy, z = hx0, hy0, z0
    rings.append((hx, hy, z, None))
    for b in range(bodies):
        hx -= dxy[0]; hy -= dxy[1]; z += tal_h
        rings.append((hx, hy, z, "M_TEO_Piedra"))             # talud
        hx += ov; hy += ov
        rings.append((hx, hy, z, "M_TEO_Piedra"))             # voladizo (cara inferior)
        if panel:
            fr = 0.45
            z += fr; rings.append((hx, hy, z, "M_TEO_Piedra"))
            hx -= fr; hy -= fr; rings.append((hx, hy, z, "M_TEO_Piedra"))
            z += tab_h - 2 * fr; rings.append((hx, hy, z, panel_mat))
            hx += fr; hy += fr; rings.append((hx, hy, z, "M_TEO_Piedra"))
            z += fr; rings.append((hx, hy, z, "M_TEO_Piedra"))
        else:
            z += tab_h; rings.append((hx, hy, z, "M_TEO_Estuco"))
        if b < bodies - 1:
            hx -= ledge; hy -= ledge
            rings.append((hx, hy, z, "M_TEO_Piedra"))         # cornisa superior
    rings.append((hx - 0.0, hy - 0.0, z, None))
    # cierre superior
    for k in range(1, len(rings) - 1):
        hx1, hy1, z1, _ = rings[k - 1]; hx2, hy2, z2, mt = rings[k]
        dz = z2 - z1; dhx = hx2 - hx1; dhy = hy2 - hy1
        if abs(dz) < 1e-6 and abs(dhx) < 1e-6 and abs(dhy) < 1e-6:
            continue
        for sx in (1, -1):
            pts = [(sx * hx1, hy1, z1), (sx * hx1, -hy1, z1), (sx * hx2, -hy2, z2), (sx * hx2, hy2, z2)]
            m.face(pts, (sx * dz, 0, -dhx), mt)
        for sy in (1, -1):
            pts = [(hx1, sy * hy1, z1), (-hx1, sy * hy1, z1), (-hx2, sy * hy2, z2), (hx2, sy * hy2, z2)]
            m.face(pts, (0, sy * dz, -dhy), mt)
    ft = rings[-2]
    m.face([(ft[0], ft[1], ft[2]), (-ft[0], ft[1], ft[2]), (-ft[0], -ft[1], ft[2]), (ft[0], -ft[1], ft[2])], (0, 0, 1), "M_TEO_Piedra")
    return m, dict(top_hx=ft[0], top_hy=ft[1], top_z=ft[2])


def prism(m, poly_yz, x0, x1, mat_top, mat_side):
    """prisma extruido en X desde un perfil (y,z) cerrado"""
    area = sum(poly_yz[i][0] * poly_yz[(i + 1) % len(poly_yz)][1] - poly_yz[(i + 1) % len(poly_yz)][0] * poly_yz[i][1] for i in range(len(poly_yz)))
    pl = poly_yz if area > 0 else list(reversed(poly_yz))              # antihorario
    n = len(pl)
    for i in range(n):
        (ya, za), (yb, zb) = pl[i], pl[(i + 1) % n]
        if abs(ya - yb) < 1e-9 and abs(za - zb) < 1e-9:
            continue
        nrm = (0, zb - za, -(yb - ya))
        mt = mat_top if (abs(za - zb) < 1e-6 or abs(yb - ya) > 1e-6 or abs(zb - za) < 3.0) else mat_top
        m.face([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], nrm, mt)
    m.face([(x0, y, z) for y, z in pl], (-1, 0, 0), mat_side)
    m.face([(x1, y, z) for y, z in pl], (1, 0, 0), mat_side)


def escalinata(m, half_w, y_start, z_start, y_end, z_end, y_inner, rise=0.45, alf_w=3.0, alf_h=1.25):
    n = max(2, int(round((z_end - z_start) / rise)))
    run = (y_end - y_start) / n; r = (z_end - z_start) / n
    pts = [(y_start, 0.0)]
    for j in range(n):
        y = y_start + run * j
        pts.append((y, z_start + r * (j + 1) if j == 0 else z_start + r * (j + 1)))
        pts.append((y + run, z_start + r * (j + 1)))
    # perfil: pie, contrahuella y huella por escalon
    prof = [(y_start, 0.0), (y_start, z_start + r)]
    for j in range(n):
        y_next = y_start + run * (j + 1)
        prof.append((y_next, z_start + r * (j + 1)))
        if j < n - 1:
            prof.append((y_next, z_start + r * (j + 2)))
    prof += [(y_inner, z_end), (y_inner, 0.0)]
    prism(m, prof, -half_w, half_w, "M_TEO_Escalon", "M_TEO_Piedra")
    # alfardas inclinadas a los lados
    for sx in (1, -1):
        xa, xb = (half_w, half_w + alf_w) if sx > 0 else (-half_w - alf_w, -half_w)
        poly = [(y_start - 1.5, 0.0), (y_start - 1.5, z_start + alf_h), (y_end, z_end + alf_h), (y_inner, z_end + alf_h), (y_inner, 0.0)]
        prism(m, poly, xa, xb, "M_TEO_Piedra", "M_TEO_Piedra")


def box(m, x0, x1, y0, y1, z0, z1, mat_top, mat_side, bottom=False):
    m.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), mat_top)
    for pts, nr in (([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
                    ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
                    ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
                    ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0))):
        m.face(pts, nr, mat_side)
    if bottom:
        m.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1), mat_side)


# ---------------------------------------------------------------- Sol
sol, si = pyramid("SM_Piramide_Sol", 112.5, 111.0, 5, (14.0, 14.0), 0.6, 2.4, 2.4, 10.4)
escalinata(sol, 21.0, -(111.0 + 14.0), 0.0, -si["top_hy"], si["top_z"], -(si["top_hy"] - 6.0), rise=0.5, alf_w=3.2, alf_h=1.3)
# ---------------------------------------------------------------- Luna
luna, li = pyramid("SM_Piramide_Luna", 70.0, 75.0, 5, (7.6, 8.2), 0.7, 2.1, 2.8, 5.8, panel=True)
escalinata(luna, 11.0, -(75.0 + 6.0), 6.5, -li["top_hy"], li["top_z"], -(li["top_hy"] - 6.0), rise=0.45, alf_w=2.6, alf_h=1.2)
# plataforma adosada (2 niveles) y plaza
plat = Mesh("SM_Plataforma_Adosada_Luna")
box(plat, -30.0, 30.0, -100.0, -66.0, 0.0, 3.4, "M_TEO_Piedra", "M_TEO_Piedra")
box(plat, -25.0, 25.0, -92.0, -66.0, 3.4, 6.5, "M_TEO_Plaza", "M_TEO_Estuco")
escalinata(plat, 9.0, -100.0 - 9.0, 0.0, -92.0, 6.5, -80.0, rise=0.4, alf_w=2.2, alf_h=1.0)
plaza = Mesh("SM_Plaza_Luna")
box(plaza, -80.0, 80.0, -248.0, -70.0, 0.0, 0.35, "M_TEO_Plaza", "M_TEO_Piedra")
box(plaza, -3.0, 3.0, -163.0, -157.0, 0.35, 2.2, "M_TEO_Piedra", "M_TEO_Estuco")      # altar central

objs = {}
for mesh in (sol, luna, plat, plaza):
    objs[mesh.name] = mesh.build()

FICHA = {}
os.makedirs(OUT, exist_ok=True)
for name, ob in objs.items():
    me = ob.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [b.x for b in bb]; ys = [b.y for b in bb]; zs = [b.z for b in bb]
    FICHA[name] = dict(tris=tris, ancho=round(max(xs) - min(xs), 1), fondo=round(max(ys) - min(ys), 1), alto=round(max(zs), 1),
                       x=[round(min(xs), 1), round(max(xs), 1)], y=[round(min(ys), 1), round(max(ys), 1)])
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, axis_forward='-Y', axis_up='Z',
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='FACE', add_leaf_bones=False)
    print("[OK]", name, FICHA[name])
json.dump(FICHA, open(os.path.join(OUT, "_medidas.json"), "w"), indent=1)

if not DO_RENDER:
    print("LISTO"); sys.exit(0)

# ---------------------------------------------------------------- materiales y render
TEX = os.path.join(OUT, "texturas")


def img(nm, cs):
    im = bpy.data.images.load(os.path.join(TEX, nm)); im.colorspace_settings.name = cs
    return im


def shader(mat, nm, tint=(1, 1, 1)):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bc = nt.nodes.new('ShaderNodeTexImage'); bc.image = img(f"T_teo_{nm}_BC.png", 'sRGB')
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs[0].default_value = 1.0; mul.inputs[7].default_value = (*tint, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 16, 1 / 16, 1)
    mt = nt.nodes.new('ShaderNodeTexImage'); mt.image = img("T_teo_macro_BC.png", 'sRGB')
    nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], mt.inputs[0])
    mul2 = nt.nodes.new('ShaderNodeMix'); mul2.data_type = 'RGBA'; mul2.blend_type = 'MULTIPLY'; mul2.inputs[0].default_value = 1.0
    nt.links.new(bc.outputs[0], mul.inputs[6]); nt.links.new(mul.outputs[2], mul2.inputs[6])
    nt.links.new(mt.outputs[0], mul2.inputs[7]); nt.links.new(mul2.outputs[2], bsdf.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeTexImage'); rr.image = img(f"T_teo_{nm}_R.png", 'Non-Color')
    nt.links.new(rr.outputs[0], bsdf.inputs['Roughness'])
    nn = nt.nodes.new('ShaderNodeTexImage'); nn.image = img(f"T_teo_{nm}_N.png", 'Non-Color')
    sep = nt.nodes.new('ShaderNodeSeparateColor'); inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    com = nt.nodes.new('ShaderNodeCombineColor'); nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs[0].default_value = 0.8
    nt.links.new(nn.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[1], inv.inputs[1])
    nt.links.new(sep.outputs[0], com.inputs[0]); nt.links.new(inv.outputs[0], com.inputs[1]); nt.links.new(sep.outputs[2], com.inputs[2])
    nt.links.new(com.outputs[0], nmap.inputs[1]); nt.links.new(nmap.outputs[0], bsdf.inputs['Normal'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.1


shader(mats["M_TEO_Piedra"], "piedra"); shader(mats["M_TEO_Estuco"], "estuco")
shader(mats["M_TEO_Escalon"], "piedra", (1.12, 1.08, 1.0)); shader(mats["M_TEO_Plaza"], "plaza")

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x = 1280; sc.render.resolution_y = 360
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -1.3
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation = math.radians(13); sky.sun_rotation = math.radians(250)
w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sun = bpy.data.objects.new("sol", bpy.data.lights.new("sol", 'SUN')); bpy.context.collection.objects.link(sun)
sun.data.energy = 3.6; sun.data.color = (1.0, 0.68, 0.42); sun.data.angle = math.radians(1.2)
sun.rotation_euler = (math.radians(77), 0, math.radians(-20))


def ground(size, z=-0.02):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    g = bpy.context.active_object; gm = bpy.data.materials.new("suelo"); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.25, 0.16, 1)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.95
    gm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.05
    g.data.materials.append(gm)


def cam(loc, tgt, lens):
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(c)
    c.data.lens = lens; c.data.clip_end = 3000
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c


def person(x, y):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.75, location=(x, y, 0.875))
    p = bpy.context.active_object; pm = bpy.data.materials.new("p"); pm.use_nodes = True
    pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.5, 0.15, 0.1, 1); p.data.materials.append(pm)


ground(9000)
# vista Luna: desde el sur por la plaza
cam((70, -330, 9.0), (0, -30, 20.0), 30)
for i in range(6):
    person(-6 + i * 2.2, -190 - i * 3)
sc.render.filepath = os.path.join(OUT, "_luna.png"); bpy.ops.render.render(write_still=True)
# vista Sol: se mueve la camara; la Luna queda lejos (se oculta)
for n in (luna, plat, plaza):
    objs[n.name].hide_render = True
objs["SM_Piramide_Sol"].hide_render = False
objs["SM_Piramide_Sol"].location.x = 3000
cam((3000 - 150, -330, 9.0), (3000, -10, 30.0), 28)
sc.render.filepath = os.path.join(OUT, "_sol.png"); bpy.ops.render.render(write_still=True)
print("LISTO")

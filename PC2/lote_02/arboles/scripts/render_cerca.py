"""Capturas de cerca con sol bajo (5 grados). Importa el FBX ya exportado.
blender -b --python render_cerca.py -- <mallas> <texturas> <salida> <sufijo> nombre [nombre...]
"""
import sys, math
import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
MALLAS, TEX, OUT, SUF, NOMBRES = a[0], a[1], a[2], a[3], a[4:]
HOJA = {"ficus": "T_hojas_ficus_BC.png", "jacaranda": "T_hojas_jacaranda_BC.png"}


def material(mat, color, normal=None, alpha=False):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs['Roughness'].default_value = 0.62 if alpha else 0.9
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(f"{TEX}/{color}")
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    fin = bs.outputs['BSDF']
    if alpha:                                   # parecido a Two Sided Foliage + Masked
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(tx.outputs['Color'], tr.inputs['Color'])
        mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.35
        nt.links.new(fin, mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
        clear = nt.nodes.new("ShaderNodeBsdfTransparent")
        corte = nt.nodes.new("ShaderNodeMath"); corte.operation = 'GREATER_THAN'; corte.inputs[1].default_value = 0.4
        nt.links.new(tx.outputs['Alpha'], corte.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(corte.outputs[0], m2.inputs[0])
        nt.links.new(clear.outputs[0], m2.inputs[1]); nt.links.new(mix.outputs[0], m2.inputs[2])
        fin = m2.outputs[0]
    elif normal:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(f"{TEX}/{normal}")
        tn.image.colorspace_settings.name = 'Non-Color'
        inv = nt.nodes.new("ShaderNodeRGBCurve")
        c = inv.mapping.curves[1]; c.points[0].location = (0, 1); c.points[1].location = (1, 0)   # DirectX -> OpenGL
        inv.mapping.update()
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tn.outputs['Color'], inv.inputs['Color'])
        nt.links.new(inv.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    nt.links.new(fin, out.inputs['Surface'])


for nombre in NOMBRES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.fbx(filepath=f"{MALLAS}/{nombre}.fbx")
    ob = [o for o in sc.collection.all_objects if o.type == 'MESH'][0]
    esp = "jacaranda" if "jacaranda" in nombre else "ficus"
    if esp == "ficus":
        corteza = "lisa_gris"
    else:
        corteza = "jacaranda" if SUF == "despues" else "surcada_parda"
    for m in ob.data.materials:
        if m.name.startswith("MI_corteza"):
            material(m, f"T_corteza_{corteza}_BC.png", f"T_corteza_{corteza}_N.png")
        else:
            material(m, HOJA[esp], alpha=True)
    bpy.ops.mesh.primitive_plane_add(size=160)
    g = bpy.context.active_object
    gm = bpy.data.materials.new("piso"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.16, 0.145, 0.13, 1)
    g.data.materials.append(gm)
    sun = bpy.data.lights.new("sol", 'SUN'); sun.energy = 6.5; sun.angle = math.radians(1.5)
    sun.color = (1.0, 0.66, 0.38)
    so = bpy.data.objects.new("sol", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(85), 0, math.radians(38))       # 5 grados sobre el horizonte
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.62, 0.66, 0.8, 1); bg.inputs[1].default_value = 0.85
    cam = bpy.data.cameras.new("c")
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
    sc.cycles.transparent_max_bounces = 96; sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = 720, 900
    for dist, mira, lente in ((3.0, 3.3, 22), (8.0, 4.2, 30)):
        co.location = (-dist * 0.34, -dist * 0.94, 1.65)
        co.rotation_euler = (Vector((0, 0, mira)) - co.location).to_track_quat('-Z', 'Y').to_euler()
        cam.lens = lente
        sc.render.filepath = f"{OUT}/{nombre}_{int(dist)}m_{SUF}.png"
        bpy.ops.render.render(write_still=True)
    print("[OK] render", nombre)

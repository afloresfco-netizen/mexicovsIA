"""Cuatro vistas de un GLB lado a lado. blender -b --python giro.py -- <glb> <salida.png>"""
import sys, math
import bpy
from mathutils import Vector
GLB, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB); bpy.context.view_layer.update()
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
me = o.data.copy(); me.transform(o.matrix_world)
for x in list(bpy.data.objects):
    bpy.data.objects.remove(x)
c = [[v.co[i] for v in me.vertices] for i in range(3)]
me.calc_loop_triangles(); print("TRIS", len(me.loop_triangles), "TAM", [round(max(a) - min(a), 3) for a in c])
tam = max(max(a) - min(a) for a in c); cen = Vector([(max(a) + min(a)) / 2 for a in c])
for i in range(4):
    p = bpy.data.objects.new("v", me); sc.collection.objects.link(p)
    p.matrix_world = __import__('mathutils').Matrix.Translation(((i - 1.5) * tam * 1.15, 0, 0)) @ __import__('mathutils').Matrix.Rotation(math.radians(i * 90), 4, 'Z') @ __import__('mathutils').Matrix.Translation(-cen)
cam = bpy.data.cameras.new("c"); cam.type = 'ORTHO'; cam.ortho_scale = tam * 4.7; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -10, 5.5); co.rotation_euler = (-Vector(co.location)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .52, 1)
sun = bpy.data.lights.new("s", 'SUN'); sun.energy = 2.5; s = bpy.data.objects.new("s", sun); sc.collection.objects.link(s); s.rotation_euler = (math.radians(45), 0, math.radians(25))
sc.render.engine = 'CYCLES'; pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'OPTIX'; pref.get_devices()
for d in pref.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1920, 640; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("RENDER", OUT)

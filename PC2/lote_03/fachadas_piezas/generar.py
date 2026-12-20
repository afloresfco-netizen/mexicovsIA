import bpy, math, os, json
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(ROOT, exist_ok=True)

def box(name, center, dims):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def make(tipo):
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    if tipo == 'Balcon':
        box('losa', (0,-.29,.11), (1.8,.58,.22))
        box('pasamanos', (0,-.55,1.04), (1.8,.06,.06))
        box('travesano', (0,-.55,.34), (1.8,.04,.04))
        for x in [i*.15 for i in range(-5,6)]: box('barrote', (x,-.55,.69), (.025,.025,.7))
        for x in [-.87,.87]:
            box('poste', (x,-.55,.65), (.06,.06,.78))
            box('lateral', (x,-.28,1.04), (.06,.54,.06))
            for y in [-.43,-.3,-.17]: box('barrote_lateral', (x,y,.69), (.025,.025,.7))
            box('mensula', (x*.72,-.12,.055), (.12,.24,.11))
    elif tipo == 'Puerta':
        box('hojas', (0,-.06,1.24), (1.05,.12,2.48))
        for x in [-.56,.56]: box('jamba', (x,-.075,1.3), (.08,.15,2.6))
        box('dintel', (0,-.075,2.56), (1.2,.15,.08))
        box('division', (0,-.137,1.24), (.025,.034,2.43))
        for x in [-.27,.27]:
            for z in [.48,1.17,1.95]:
                for dx in [-.19,.19]: box('moldura', (x+dx,-.135,z), (.025,.03,.49))
                for dz in [-.245,.245]: box('moldura', (x,-.135,z+dz), (.4,.03,.025))
    else:
        box('fondo', (0,-.035,.85), (1.0,.07,1.7))
        for x in [-.54,.54]: box('marco', (x,-.065,.88), (.08,.13,1.76))
        for z in [.04,1.72]: box('marco', (0,-.065,z), (1.16,.13,.08))
        box('repisa', (0,-.095,.035), (1.22,.19,.07))
        box('travesano', (0,-.115,1.12), (1.0,.03,.04))
        for x in [-.4,-.2,0,.2,.4]: box('reja', (x,-.14,.85), (.025,.025,1.6))
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join(); obj = bpy.context.object; obj.name = 'SM_'+tipo+'_Centro_01'
    bpy.context.scene.cursor.location = (0,0,0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT')
    tris = sum(len(p.vertices)-2 for p in obj.data.polygons)
    dims = list(obj.dimensions)
    bpy.ops.export_scene.fbx(filepath=os.path.join(ROOT,obj.name+'.fbx'), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', path_mode='STRIP', add_leaf_bones=False, bake_anim=False)
    return dims, tris

results = {}
for tipo in ['Balcon','Puerta','Ventana']:
    dims, tris = make(tipo)
    filename = 'SM_'+tipo+'_Centro_01.fbx'
    # Verify the FBX can be read in a clean scene and retains size and origin.
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT,filename))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    assert len(meshes)==1, (filename, len(meshes))
    imported = meshes[0]
    assert all(abs(a-b)<0.005 for a,b in zip(dims, imported.dimensions)), (filename,dims,list(imported.dimensions))
    assert imported.location.length < 0.0001
    results[filename] = {'medidas_m':dims,'triangulos':tris,'importado':True,'vertices':len(imported.data.vertices)}

    # Orthographic preview, no materials are included in the FBX.
    mat=bpy.data.materials.new('preview'); mat.diffuse_color=(.52,.57,.61,1); imported.data.materials.append(mat)
    bpy.ops.object.camera_add(location=(4,-6,3.2)); camera=bpy.context.object
    target=Vector((0,-.2,dims[2]/2)); camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.type='ORTHO'; camera.data.ortho_scale=max(dims)*1.5
    scene=bpy.context.scene; scene.camera=camera; scene.render.engine='CYCLES'; scene.cycles.samples=16
    bpy.ops.object.light_add(type='AREA', location=(1,-4,5)); bpy.context.object.data.energy=800; bpy.context.object.data.shape='DISK'; bpy.context.object.data.size=5
    scene.world.color=(.3,.3,.3); scene.render.resolution_x=640; scene.render.resolution_y=640; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.render.filepath=os.path.join(ROOT,'vista_'+tipo.lower()+'.png'); bpy.ops.render.render(write_still=True)

with open(os.path.join(ROOT,'validacion.json'),'w') as f: json.dump(results,f,indent=2)

"""Materiales de preview del lote 05 (solo para renders en Blender; los FBX salen sin shader)."""
import math
import bpy
from mathutils import Vector

P = {}   # rutas: tex (este lote), conc, pasto, pal  -> las llena cada script


def set_paths(tex, conc, pasto, pal):
    P.update(tex=tex, conc=conc, pasto=pasto, pal=pal)


def _img(path, nc=False):
    im = bpy.data.images.load(path)
    if nc:
        im.colorspace_settings.name = 'Non-Color'
    return im


def _mat(name, bc, n=None, r=None, rough=0.8, alpha=False, color=None, metal=0.0, matte=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    bs.inputs['Metallic'].default_value = metal
    if bc:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(bc)
        if alpha:
            t.image.alpha_mode = 'STRAIGHT'
            nt.links.new(t.outputs['Alpha'], bs.inputs['Alpha'])
        nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    elif color:
        bs.inputs['Base Color'].default_value = (*color, 1)
    if r:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = _img(r, True)
        nt.links.new(tr.outputs['Color'], bs.inputs['Roughness'])
    else:
        bs.inputs['Roughness'].default_value = rough
    if n:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = _img(n, True)
        sep = nt.nodes.new("ShaderNodeSeparateColor"); comb = nt.nodes.new("ShaderNodeCombineColor")
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tn.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Red'], comb.inputs['Red']); nt.links.new(sep.outputs['Green'], inv.inputs[1])
        nt.links.new(inv.outputs['Value'], comb.inputs['Green']); nt.links.new(sep.outputs['Blue'], comb.inputs['Blue'])
        nt.links.new(comb.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    m.use_backface_culling = False
    if matte:
        try:
            bs.inputs['Specular IOR Level'].default_value = 0.05
        except Exception:
            pass
    return m


def get_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    t, c, g, p = P['tex'], P['conc'], P['pasto'], P['pal']
    if name == "M_MA_Acotamiento":
        return _mat(name, f"{t}/T_asfalto_acotamiento_BC.png", f"{t}/T_asfalto_acotamiento_N.png", f"{t}/T_asfalto_acotamiento_R.png")
    if name == "M_MA_Linea_Blanca":
        return _mat(name, f"{t}/T_linea_blanca_A_BC.png", rough=0.6, alpha=True)
    if name == "M_MA_Linea_Amarilla":
        return _mat(name, f"{t}/T_linea_amarilla_A_BC.png", rough=0.6, alpha=True)
    if name == "M_MA_Grava":
        return _mat(name, f"{t}/T_grava_borde_BC.png", f"{t}/T_grava_borde_N.png", f"{t}/T_grava_borde_R.png")
    if name == "M_MA_Concreto":
        b = f"{c}/T_muro_aplanado_cal_sucio_cc0"
        return _mat(name, f"{b}_BC.png", f"{b}_N.png", f"{b}_R.png")
    if name == "M_MA_Pasto":
        return _mat(name, f"{t}/T_pasto_camellon_BC.png", f"{g}/T_pasto_cc0_N.png", None, rough=0.95, matte=True)
    if name == "M_MA_Talud":
        return _mat(name, f"{t}/T_talud_BC.png", f"{t}/T_talud_N.png", f"{t}/T_talud_R.png", matte=True)
    if name == "M_MA_Pantalla":
        return _mat(name, None, color=(0.03, 0.22, 0.10), rough=0.45)
    if name == "M_MA_Paleta":
        return _mat(name, f"{p}/T_paleta_puestos_BC.png", rough=0.5)
    raise KeyError(name)


def sun_world(sc, elev=40, azim=30, energy=4.0, strength=0.5, color=(1, 0.85, 0.7)):
    s = Vector((math.cos(math.radians(elev)) * math.cos(math.radians(azim)), math.cos(math.radians(elev)) * math.sin(math.radians(azim)),
                math.sin(math.radians(elev))))
    L = bpy.data.lights.new("sol", 'SUN'); L.energy = energy; L.color = color; L.angle = math.radians(2)
    o = bpy.data.objects.new("sol", L); sc.collection.objects.link(o)
    o.rotation_euler = (-s).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = 'MULTIPLE_SCATTERING'
    sk.sun_elevation = math.radians(max(elev, -8)); sk.sun_rotation = math.radians(215)
    try:
        sk.sun_disc = False
    except Exception:
        pass
    nt.links.new(sk.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return o, bg


def render_setup(sc, w, h, samples, exposure=-0.6):
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 5
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = w, h
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
        sc.view_settings.exposure = exposure
    except Exception:
        pass


def look_at(co, target):
    co.rotation_euler = (Vector(target) - co.location).to_track_quat('-Z', 'Y').to_euler()

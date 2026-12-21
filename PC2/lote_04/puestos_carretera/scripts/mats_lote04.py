"""Materiales de preview/escena del lote 04 (solo para renders en Blender; las mallas se exportan sin shader)."""
import math
import bpy
from mathutils import Vector

SPEC = {  # nombre de ranura: (base, normal, rugosidad_mapa, rugosidad_cte, metalico)
    "M_MA_Madera": ("T_madera_vieja", True, True, 0.8, 0.0),
    "M_MA_Lamina": ("T_lamina_corrugada", True, True, 0.5, 0.35),
    "M_MA_Lona": ("T_lona_puestos", False, True, 0.85, 0.0),
    "M_MA_Paleta": ("T_paleta_puestos", False, False, 0.55, 0.0),
    "M_MA_Letrero": ("T_letreros", False, False, 0.6, 0.0),
}


def _img(path, nc):
    im = bpy.data.images.load(path)
    if nc:
        im.colorspace_settings.name = 'Non-Color'
    return im


def get_mat(name, TEX):
    m = bpy.data.materials.get(name)
    if m:
        return m
    base, hasn, hasr, rc, met = SPEC[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(f"{TEX}/{base}_BC.png", False)
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value = met
    if hasr:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = _img(f"{TEX}/{base}_R.png", True)
        nt.links.new(tr.outputs['Color'], bs.inputs['Roughness'])
    else:
        bs.inputs['Roughness'].default_value = rc
    if hasn:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = _img(f"{TEX}/{base}_N.png", True)
        sep = nt.nodes.new("ShaderNodeSeparateColor"); comb = nt.nodes.new("ShaderNodeCombineColor")
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tn.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Red'], comb.inputs['Red'])
        nt.links.new(sep.outputs['Green'], inv.inputs[1])
        nt.links.new(inv.outputs['Value'], comb.inputs['Green'])
        nt.links.new(sep.outputs['Blue'], comb.inputs['Blue'])
        nt.links.new(comb.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    m.use_backface_culling = False
    return m


def sun_world(sc, elev=40, azim=30, energy=4.0, sky=True, strength=1.0):
    sun = bpy.data.lights.new("sol", 'SUN'); sun.energy = energy; sun.angle = math.radians(2.5)
    so = bpy.data.objects.new("sol", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    if sky:
        sk = nt.nodes.new("ShaderNodeTexSky")
        try:
            sk.sky_type = 'NISHITA'
            sk.sun_elevation = math.radians(elev); sk.sun_rotation = math.radians(azim)
            sk.sun_disc = False
        except Exception:
            pass
        nt.links.new(sk.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return so


def render_setup(sc, w, h, samples):
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 6
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        sc.view_settings.exposure = -1.5
    except Exception:
        pass


def look_at(co, target):
    co.rotation_euler = (Vector(target) - co.location).to_track_quat('-Z', 'Y').to_euler()

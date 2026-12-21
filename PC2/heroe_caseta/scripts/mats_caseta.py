"""Materiales de preview de la caseta (los FBX salen sin shader, solo nombres de ranura)."""
import bpy
R = {}   # rutas: tex, tex4, conc


def _img(p, nc=False):
    im = bpy.data.images.load(p, check_existing=True)
    if nc:
        im.colorspace_settings.name = 'Non-Color'
    return im


EMI = {"M_MA_Luz_Calida": ((1, .56, .22), 26), "M_MA_Luz_Fria": ((.86, .93, 1), 9), "M_MA_Luz_Roja": ((1, .03, .015), 7),
       "M_MA_Luz_Verde": ((.05, 1, .25), 12), "M_MA_Luz_Faro": ((1, .86, .62), 10), "M_MA_Brasa": ((1, .16, .02), 9)}


def get(name):
    m = bpy.data.materials.get(name)
    if m and m.get("ok"):
        return m
    m = m or bpy.data.materials.new(name)
    m["ok"] = 1; m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled"); L(b.outputs[0], out.inputs[0])
    I = b.inputs

    def tex(p, nc=False):
        t = N("ShaderNodeTexImage"); t.image = _img(p, nc); return t

    def pbr(base, n=True, r=True):
        L(tex(base + "_BC.png").outputs[0], I['Base Color'])
        if r:
            L(tex(base + "_R.png", True).outputs[0], I['Roughness'])
        if n:                                                   # normal DirectX -> invertir verde
            s = N("ShaderNodeSeparateColor"); c = N("ShaderNodeCombineColor"); v = N("ShaderNodeMath"); v.operation = 'SUBTRACT'
            v.inputs[0].default_value = 1; nm = N("ShaderNodeNormalMap")
            L(tex(base + "_N.png", True).outputs[0], s.inputs[0]); L(s.outputs[0], c.inputs[0]); L(s.outputs[1], v.inputs[1])
            L(v.outputs[0], c.inputs[1]); L(s.outputs[2], c.inputs[2]); L(c.outputs[0], nm.inputs['Color']); L(nm.outputs[0], I['Normal'])
    if name == "M_MA_Pintura":
        o = N("ShaderNodeObjectInfo"); L(o.outputs['Color'], I['Base Color'])
        g = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 6
        mr = N("ShaderNodeMapRange"); mr.inputs['To Min'].default_value = .22; mr.inputs['To Max'].default_value = .5
        L(g.outputs['Object'], nz.inputs[0]); L(nz.outputs[0], mr.inputs[0]); L(mr.outputs[0], I['Roughness'])
        I['Metallic'].default_value = .25; I['Coat Weight'].default_value = .6; I['Coat Roughness'].default_value = .08
    elif name == "M_MA_Vidrio":
        I['Base Color'].default_value = (.012, .016, .02, 1); I['Roughness'].default_value = .06; I['Specular IOR Level'].default_value = .8
    elif name == "M_MA_Vidrio_Cabina":
        tr = N("ShaderNodeBsdfTransparent"); gl = N("ShaderNodeBsdfGlossy"); gl.inputs['Roughness'].default_value = .05
        mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = .12
        L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    elif name == "M_MA_Concreto":
        pbr(R['conc'])
    elif name == "M_MA_Rotulo":
        L(tex(R['tex'] + "/T_rotulos_caseta_BC.png").outputs[0], I['Base Color']); I['Roughness'].default_value = .45
    elif name == "M_MA_Paleta":
        t = tex(R['tex4'] + "/T_paleta_puestos_BC.png"); t.interpolation = 'Closest'; L(t.outputs[0], I['Base Color']); I['Roughness'].default_value = .5
    elif name == "M_MA_Lona":
        t = tex(R['tex4'] + "/T_lona_puestos_BC.png"); tl = N("ShaderNodeBsdfTranslucent"); mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = .35
        L(t.outputs[0], I['Base Color']); L(t.outputs[0], tl.inputs[0]); I['Roughness'].default_value = .8
        L(b.outputs[0], mx.inputs[1]); L(tl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    elif name in ("M_MA_Madera", "M_MA_Lamina"):
        pbr(R['tex4'] + ("/T_madera_vieja" if name.endswith("ra") else "/T_lamina_corrugada"))
        I['Metallic'].default_value = .35 if name == "M_MA_Lamina" else 0
    elif name == "M_MA_Letrero":
        L(tex(R['tex4'] + "/T_letreros_BC.png").outputs[0], I['Base Color']); I['Roughness'].default_value = .6
    elif name in EMI:
        c, e = EMI[name]; I['Base Color'].default_value = (*c, 1); I['Emission Color'].default_value = (*c, 1); I['Emission Strength'].default_value = e
    else:
        raise KeyError(name)
    return m

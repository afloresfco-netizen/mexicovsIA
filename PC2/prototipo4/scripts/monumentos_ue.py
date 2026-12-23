"""Coloca los monumentos de fuentes/monumentos/<nombre>/ (ficha.json + FBX) junto a la ruta y despeja su plaza.
Se salta los que aun no esten. Etiqueta MMMON; se puede repetir. Correr despues de 03_ue.py y 06_ue.py:
  UnrealEditor-Cmd <uproject> -run=pythonscript -script=<ruta>/monumentos_ue.py -AllowCommandletRendering
Mapa: variable MMMON_MAPA (la laptop usa /Game/World/Maps/L_MundoAbierto)."""
import json, math, os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
src = open(HERE + "/03_ue.py", encoding="utf-8").read()
exec(src[:src.rindex("\ntry:\n    main4()")], globals())
TAG = TAG4 = "MMMON"
MON = FUE + "/monumentos"
MAPA = os.environ.get("MMMON_MAPA", "/Game/World/Maps/L_MundoAbierto_P4")
RUTA = META_R = None


def keep(a):
    a.set_editor_property("tags", ["MMMundo", TAG4])


def liso(name, rgb, rough=0.6, metal=0.0):
    def build(m):
        c = node(m, unreal.MaterialExpressionConstant3Vector, -500, 0, constant=unreal.LinearColor(*rgb, 1.0))
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        const(m, rough, 200, unreal.MaterialProperty.MP_ROUGHNESS)
        const(m, metal, 300, unreal.MaterialProperty.MP_METALLIC)
    return material(name, build)


def materiales():
    def foto(name, stem, tint):
        return pbr(name, texture(stem + "_BC.png"), texture(stem + "_N.png", normal=True),
                   texture(stem + "_R.png", linear=True), tint=tint)
    muro = FUE + "/lote_03/fachadas_superficies/muros/T_muro_%s_cc0"
    arenisca = FUE + "/lote_02/texturas_cc0/T_arenisca_sillares_cc0"
    return {
        "M_MON_Cantera": foto("M_MON_Cantera", muro % "cantera_calida", (1, 1, 1)),
        "M_MON_Marmol": liso("M_MON_Marmol", (.55, .52, .46), .55),
        "M_MON_Oro": liso("M_MON_Oro", (.83, .56, .16), .28, 1.0),
        "M_MON_Bronce": liso("M_MON_Bronce", (.09, .11, .07), .45, .8),
        "M_Sillar": foto("M_MON_Sillar", arenisca, (.78, .72, .62)),
        "M_Aplanado": foto("M_MON_Aplanado", muro % "aplanado_cal_sucio", (.92, .80, .62)),
        "M_Piso": foto("M_MON_Piso", muro % "concreto_aparente", (.62, .55, .45)),
        "M_Hueco": liso("M_MON_Hueco", (.035, .028, .022), .9),
        **teo(),
        **cho(),
    }


def orm(name, stem):
    bc, n = texture(stem + "_BC.png"), texture(stem + "_N.png", normal=True)
    o = texture(stem + "_ORM.png", linear=True)
    def build(m):
        for tex, y, kind, pin, prop in ((bc, 0, None, "RGB", unreal.MaterialProperty.MP_BASE_COLOR),
                                        (n, 250, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, "RGB", unreal.MaterialProperty.MP_NORMAL),
                                        (o, 500, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, "G", unreal.MaterialProperty.MP_ROUGHNESS)):
            extra = {"sampler_type": kind} if kind else {}
            t = node(m, unreal.MaterialExpressionTextureSample, -600, y, texture=tex, **extra)
            mel.connect_material_property(t, pin, prop)
    return material(name, build)


def mundo(name, stem, uv, tint, rough=0.85, manchas=False):
    """textura proyectada por posicion del mundo (uv = expresion HLSL sobre P en cm), para piezas sin UV utiles"""
    bc = texture(stem + "_BC.png")
    def build(m):
        wp = node(m, unreal.MaterialExpressionWorldPosition, -900, 0)
        cu = node(m, unreal.MaterialExpressionCustom, -700, 0, code="return " + uv + ";",
                  output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT2)
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", "P")
        cu.set_editor_property("inputs", [ci])
        mel.connect_material_expressions(wp, "", cu, "P")
        t = node(m, unreal.MaterialExpressionTextureSample, -500, 0, texture=bc)
        mel.connect_material_expressions(cu, "", t, "UVs")
        k = node(m, unreal.MaterialExpressionConstant3Vector, -500, 250, constant=unreal.LinearColor(*tint, 1.0))
        mul = node(m, unreal.MaterialExpressionMultiply, -250, 0)
        mel.connect_material_expressions(t, "RGB", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        if manchas:
            cu2 = node(m, unreal.MaterialExpressionCustom, -700, 500, code="return (" + uv + ") * 0.11;",
                       output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT2)
            ci2 = unreal.CustomInput(); ci2.set_editor_property("input_name", "P")
            cu2.set_editor_property("inputs", [ci2])
            mel.connect_material_expressions(wp, "", cu2, "P")
            t2 = node(m, unreal.MaterialExpressionTextureSample, -500, 500, texture=bc)
            mel.connect_material_expressions(cu2, "", t2, "UVs")
            sq = node(m, unreal.MaterialExpressionMultiply, -250, 500, const_b=2.2)
            mel.connect_material_expressions(t2, "R", sq, "A")
            mul2 = node(m, unreal.MaterialExpressionMultiply, -100, 100)
            mel.connect_material_expressions(mul, "", mul2, "A")
            mel.connect_material_expressions(sq, "", mul2, "B")
            mul = mul2
        mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
        const(m, rough, 400, unreal.MaterialProperty.MP_ROUGHNESS)
    return material(name, build)


def piedra_ulua():
    st = FUE + "/lote_02/texturas_cc0/T_arenisca_sillares_cc0"
    muro = "float2(P.x + P.y, -P.z) / 900.0"
    return {"M_Sillar": mundo("M_MON_UluaSillar", st, muro, (.30, .26, .21), manchas=True),
            "M_Aplanado": mundo("M_MON_UluaMuro", st, muro, (.46, .38, .29), manchas=True),
            "M_Piso": mundo("M_MON_UluaPiso", st, "P.xy / 900.0", (.32, .28, .23), manchas=True)}


def glorieta(x, y, z, hacia):
    """disco de cantera con borde oscuro y jacarandas alrededor; deja libre la vista desde el camino"""
    libre = min(math.hypot(q[0][0] - x, q[0][1] - y) - q[1] for q in ruta())
    radio = max(18.0, min(45.0, libre - 1.0))
    st = FUE + "/lote_02/texturas_cc0/T_arenisca_sillares_cc0"
    cil = eal.load_asset("/Engine/BasicShapes/Cylinder")
    for nombre, r, alto, tinte in (("borde", radio, .16, (.30, .26, .22)), ("piso", radio - 3.0, .20, (.62, .55, .46))):
        a = actor(cil, "MON_Glorieta_" + nombre, "Monumentos", V(x, y, z + alto - .1), 0.0)
        a.set_actor_scale3d(unreal.Vector(r * 2, r * 2, .2))
        a.static_mesh_component.set_material(0, mundo("M_MON_Glorieta_" + nombre, st, "P.xy / 300.0", tinte))
    arbol = eal.load_asset("/Game/World/Polanco/Meshes/Arboles/SM_PK_Arbol_Jacaranda")
    frente = math.atan2(hacia[1] - y, hacia[0] - x)
    n = 0
    for i in range(16):
        ang = frente + math.tau * (i + .5) / 16
        if abs(math.atan2(math.sin(ang - frente), math.cos(ang - frente))) < math.radians(45):
            continue
        px, py = x + math.cos(ang) * (radio - 4), y + math.sin(ang) * (radio - 4)
        if arbol:
            actor(arbol, "MON_Jacaranda_%02d" % n, "Monumentos", V(px, py, z), i * 47.0)
            n += 1
    log("glorieta radio", round(radio), "jacarandas", n)


def cho():
    base = MON + "/cholula/texturas/T_cho_iglesia"
    if not os.path.exists(base + "_BC.png"):
        return {}
    cc0 = FUE + "/lote_02/texturas_cc0/T_%s_cc0"
    def foto(name, stem, tint):
        return pbr(name, texture(cc0 % stem + "_BC.png"), texture(cc0 % stem + "_N.png", normal=True),
                   texture(cc0 % stem + "_R.png", linear=True), tint=tint)
    return {"M_CHO_Pasto": foto("M_CHO_Pasto", "pasto", (.52, .66, .42)),
            "M_CHO_Piedra": foto("M_CHO_Piedra", "arenisca_sillares", (.85, .8, .7)),
            "M_CHO_Arbol": liso("M_CHO_Arbol", (.035, .095, .025), .9),
            "M_CHO_Iglesia": orm("M_CHO_Iglesia", base)}


def teo():
    base = MON + "/teotihuacan/texturas/T_teo_%s"
    if not os.path.exists(base % "piedra_BC.png"):
        return {}
    def foto(name, stem, tint=(1, 1, 1)):
        return pbr(name, texture(base % stem + "_BC.png"), texture(base % stem + "_N.png", normal=True),
                   texture(base % stem + "_R.png", linear=True), tint=tint)
    extra = {"M_TEO_" + k: orm("M_TEO_" + k, base % k.lower())
             for k in ("Sol", "Luna") if os.path.exists(base % (k.lower() + "_ORM.png"))}
    return {**extra, "M_TEO_Piedra": foto("M_TEO_Piedra", "piedra"), "M_TEO_Estuco": foto("M_TEO_Estuco", "estuco"),
            "M_TEO_Escalon": foto("M_TEO_Escalon", "piedra", (1.12, 1.08, 1.0)), "M_TEO_Plaza": foto("M_TEO_Plaza", "plaza")}


def ruta():
    meta = json.load(open(BASE + "/World/MundoAbierto/data/mundo.json", encoding="utf-8"))
    r = meta["rutas"][0]
    half = {"urbana": 8.0, "autopista": 11.3, "sierra": 4.5}
    return [(p, half[k]) for p, k in zip(r["p"] + P["ramal"]["p"], r["tipo"] + P["ramal"]["tipo"])]


def sitio(ficha, sugerido):
    """(x, y, z, yaw) del monumento: del lado sugerido del camino y mirando hacia el"""
    fondo = ficha["huella_m"][1]
    p, half = min(ruta(), key=lambda q: math.hypot(q[0][0] - sugerido[0], q[0][1] - sugerido[1]))
    dx, dy = sugerido[0] - p[0], sugerido[1] - p[1]
    d = math.hypot(dx, dy) or 1.0
    off = max(d, half + 8 + fondo / 2)
    x, y = p[0] + dx / d * off, p[1] + dy / d * off
    yaw = math.degrees(math.atan2(-dx, dy))          # el frente del modelo es -Y
    return x, y, p[2] - 0.15, yaw, p


def despejar(x, y, radio):
    """quita instancias (edificios, cajas, arboles, puestos) que caen dentro de la plaza"""
    total = 0
    for a in actors.get_all_level_actors():
        if TAG4 in [str(t) for t in a.tags]:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for _ in range(8):                  # al borrar, el HISM reordena: repasar hasta que no quede nada
                dentro = []
                for i in range(c.get_instance_count()):
                    loc = c.get_instance_transform(i, world_space=True).translation
                    if math.hypot(loc.x / 100 - x, -loc.y / 100 - y) < radio:
                        dentro.append(i)
                if not dentro:
                    break
                c.modify()
                for i in reversed(dentro):
                    c.remove_instance(i)
                total += len(dentro)
    return total


# x, y sugeridos (metros de juego), de los huecos que reviso la sesion del prototipo
SUGERIDO = {"angel": (700.0, None), "teotihuacan": (8766.0, -3274.0), "cholula": (23156.0, -10023.0)}


def main_mon():
    global DST
    DST = "/Game/World/Monumentos"
    M = materiales()
    if not levels.load_level(MAPA):
        raise RuntimeError("no abre " + MAPA)
    for a in actors.get_all_level_actors():
        if TAG4 in [str(t) for t in a.tags]:
            actors.destroy_actor(a)
    puestos = {}
    for nombre in ("angel", "teotihuacan", "cholula", "ulua"):
        f = "%s/%s/ficha.json" % (MON, nombre)
        if not os.path.exists(f):
            log("monumento sin entregar", nombre)
            continue
        ficha = json.load(open(f, encoding="utf-8"))
        if nombre == "ulua":                       # islote en el mar, frente al malecon
            x, y, z, yaw = 34560.0, P["ey"], P["zmar"], -90.0
            mira = (P["xcoast"] - 8, P["ey"], P["zmar"] + 2.4)
        else:
            sx, sy = SUGERIDO[nombre]
            if sy is None:
                p = min(ruta(), key=lambda q: abs(q[0][0] - sx))[0]
                sy = p[1] + 40.0
            x, y, z, yaw, mira = sitio(ficha, (sx, sy))
            radio = 65.0 if nombre == "angel" else max(ficha["huella_m"]) * 0.5 + 12   # el Angel pide plaza amplia
            log(nombre, "instancias despejadas", despejar(x, y, radio))
        piezas = [(p[0], p[1]) if isinstance(p, list) else (p["archivo"], p.get("pos", p.get("pos_m", [0, 0, 0])))
                  for p in ficha["piezas"]]
        # las versiones de Meshy (solo locales) sustituyen a las de codigo
        finas = {a: a.replace(".fbx", "_Meshy.fbx") for a, _ in piezas
                 if os.path.exists("%s/%s/%s" % (MON, nombre, a.replace(".fbx", "_Meshy.fbx")))}
        if "SM_Piramide_Luna.fbx" in finas:                  # ya trae la plataforma adosada
            piezas = [q for q in piezas if "Plataforma" not in q[0]]
        piezas = [(finas.get(a, a), pos) for a, pos in piezas]
        # en Teotihuacan la referencia es el Sol: queda junto al camino y la Luna detras
        ancla = next((pos for f_, pos in piezas if "Sol" in f_), [0, 0, 0]) if nombre == "teotihuacan" else [0, 0, 0]
        for archivo, pos in piezas:
            stem = os.path.splitext(archivo)[0]
            import_files(["%s/%s/%s" % (MON, nombre, archivo)], DST + "/" + nombre, fbx_options())
            m = eal.load_asset("%s/%s/%s" % (DST, nombre, stem))
            if not m:
                raise RuntimeError("no se importo " + stem)
            prepare(m, {**M, **piedra_ulua()} if nombre == "ulua" else M, nanite=True)
            dx, dy, dz = [pos[i] - ancla[i] for i in range(3)]
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            px, py = x + dx * c - dy * s, y + dx * s + dy * c
            actor(m, "MON_" + stem, "Monumentos", V(px, py, z + dz), yaw)
            bb = m.get_bounding_box()
            radio_pz = max(bb.max.x - bb.min.x, bb.max.y - bb.min.y) / 200
            camino = min(math.hypot(q[0][0] - px, q[0][1] - py) - q[1] for q in ruta())
            if nombre != "ulua" and camino < radio_pz * 0.75:
                log("AVISO pieza sobre el camino", stem, round(camino), round(radio_pz))
            if nombre == "teotihuacan":
                log(stem, "instancias despejadas", despejar(px, py, radio_pz))
        if nombre == "angel":
            glorieta(x, y, z, mira)
        puestos[nombre] = {"p": [x, y, z], "alto": ficha["altura_m"], "huella": max(ficha["huella_m"]), "mira_desde": list(mira[:3])}
        log("colocado", nombre, round(x), round(y), round(z), round(yaw))
    json.dump(puestos, open(ROOT + "/data/monumentos_pos.json", "w"), indent=1)
    levels.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LISTO MON", len(puestos))


try:
    main_mon()
except Exception:
    import traceback
    log("FALLO", traceback.format_exc())

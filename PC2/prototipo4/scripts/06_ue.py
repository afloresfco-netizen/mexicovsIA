"""Segunda tanda sobre L_MundoAbierto_P4: caseta, paradero, tacos, orillas y paisaje (piezas de PC2).
Idempotente (etiqueta MMP5). Se corre despues de 03_ue.py."""
import json, math, os, re
import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
src = open(HERE + "/03_ue.py", encoding="utf-8").read()
exec(src[:src.rindex("\ntry:\n    main4()")], globals())
TAG = TAG4 = "MMP5"
FUE = HERE + "/fuentes"

# funciones de material/importacion de la caseta (B1), sin su main
armar = open(FUE + "/heroe_caseta/unreal/armar_caseta_ue.py", encoding="utf-8").read()
cas = {"__file__": FUE + "/heroe_caseta/unreal/armar_caseta_ue.py", "__name__": "caseta"}
exec(armar[:armar.index("\ndef main():")].replace('RAIZ = "/Game/Heroe_Caseta"', 'RAIZ = "%s/Caseta"' % DST), cas)


def keep(a):
    a.set_editor_property("tags", ["MMMundo", TAG4])


def plano(name, rgb, rough=0.6, metal=0.0, emissive=0.0):
    def build(m):
        c = node(m, unreal.MaterialExpressionConstant3Vector, -500, 0, constant=unreal.LinearColor(*rgb, 1.0))
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        const(m, rough, 200, unreal.MaterialProperty.MP_ROUGHNESS)
        if metal:
            const(m, metal, 300, unreal.MaterialProperty.MP_METALLIC)
        if emissive:
            e = node(m, unreal.MaterialExpressionConstant3Vector, -500, 400,
                     constant=unreal.LinearColor(*[v * emissive for v in rgb], 1.0))
            mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    return material(name, build)


def foliage(name, tex):
    def build(m):
        t = node(m, unreal.MaterialExpressionTextureSample, -600, 0, texture=tex)
        mel.connect_material_property(t, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.connect_material_property(t, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
        const(m, 0.95, 300, unreal.MaterialProperty.MP_ROUGHNESS)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        m.set_editor_property("two_sided", True)
    return material(name, build)


def load_mesh(path, sub, mats, collide=True):
    name = os.path.splitext(os.path.basename(path))[0]
    import_files([path], DST + "/" + sub, fbx_options())
    m = eal.load_asset(DST + "/" + sub + "/" + name)
    if not m:
        raise RuntimeError("no se importo " + name)
    for i, s in enumerate(slots(m)):
        m.set_material(i, mats(s))
    body = m.get_editor_property("body_setup")
    if body and collide:
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    return m


def W(origin, t, n, x, y, z):
    """punto local (x a lo largo de t, y hacia n) en coordenadas de juego"""
    return origin[0] + t[0] * x + n[0] * y, origin[1] + t[1] * x + n[1] * y, origin[2] + z


def yaw_of(t):
    return math.degrees(math.atan2(t[1], t[0]))


def inst(x, y, z, yaw, s=1.0):
    return unreal.Transform(location=V(x, y, z), rotation=R(yaw), scale=unreal.Vector(s, s, s))


# ------------------------------------------------------------------ caseta completa en lugar del arco verde
def caseta():
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == "SM_Caseta":
            actors.destroy_actor(a)
    D = cas["D"]
    o, t = P["caseta_i"]["p"], P["caseta_i"]["t"]
    left = (-t[1], t[0])
    by = {}
    skip = ("SM_Auto_", "SM_Camioneta", "SM_Combi", "SM_Camion", "SM_Caseta_Pluma_Brazo")
    for p in D["piezas"]:
        if p["malla"].startswith(skip):
            continue
        x, y, z = p["pos"]
        q = W(o, t, left, x - 16.0, y, z)
        xf = unreal.Transform(location=V(*q), rotation=R(yaw_of(t) + p["rot"][2]), scale=unreal.Vector(*p["escala"]))
        by.setdefault((p["malla"], abs(y) < 11.5), []).append(xf)
    for (name, over_road), xf in by.items():
        try:
            m = cas["malla"](name)
        except RuntimeError as e:
            log("caseta sin", name, e)
            continue
        group("P5_%s_%d" % (name, over_road), "P5/Caseta", m, xf, 120000, not over_road)   # sobre el camino no estorba
    log("caseta lista")


# ------------------------------------------------------------------ gasolinera y llantera
def paradero():
    d = FUE + "/lote_06/paradero"
    rot = None
    tdir = d + "/texturas"
    pngs = sorted(f for f in os.listdir(tdir) if f.lower().endswith(".png")) if os.path.isdir(tdir) else []
    for f in pngs:
        if "rotulo" in f.lower() and ("_bc" in f.lower() or len(pngs) == 1):
            rot = texture(tdir + "/" + f)
    colors = {"Pintura_Blanca": (.72, .72, .68), "Pintura_Roja": (.45, .03, .02), "Pintura_Roja_Vieja": (.3, .05, .03),
              "Pintura_Azul": (.02, .1, .35), "Pintura_Naranja": (.75, .22, .02), "Pintura_Amarilla": (.75, .5, .02),
              "Aluminio": (.55, .56, .58), "Plastico_Negro": (.02, .02, .022), "Hule": (.012, .012, .012),
              "Hule_Blanco": (.6, .6, .56), "Hule_Rojo": (.35, .03, .02), "Hule_Amarillo": (.6, .42, .02), "Lamina": (.3, .32, .34),
              "Madera": (.18, .1, .045), "Madera_Vieja": (.14, .09, .05), "Vidrio": (.02, .035, .045), "Vidrio_Cabina": (.03, .05, .06),
              "Acero_Oxidado": (.12, .06, .03), "Laton": (.5, .34, .08), "Paleta": (.4, .25, .1), "Concreto": (.3, .29, .27),
              "Muro_Aplanado": (.6, .52, .4)}
    cache = {}

    def mat(slot):
        k = slot.replace("M_MA_", "")
        if k not in cache:
            if k.startswith("Rotulo") and rot:
                cache[k] = pbr("M_P5_" + k, rot, rough=0.45)
            elif k == "Paleta":
                cache[k] = cas["material"]("M_MA_Paleta")
            elif k.startswith("Luz"):
                cache[k] = plano("M_P5_" + k, (1.0, .8, .55), emissive=8.0)
            else:
                cache[k] = plano("M_P5_" + k, colors.get(k, (.35, .33, .3)), 0.35 if k.startswith(("Pintura", "Vidrio", "Alum")) else 0.8,
                                 0.7 if k in ("Aluminio", "Lamina") else 0.0)
        return cache[k]

    G = P["paradero"]
    t = G["t"]
    n = (-t[1] * G["lado"], t[0] * G["lado"])                # alejandose del camino
    o = (G["p"][0] + n[0] * 30, G["p"][1] + n[1] * 30, G["p"][2] - 0.3)
    t = (n[1], -n[0])                                        # eje X local del conjunto
    face = math.degrees(math.atan2(-n[0], n[1]))             # frente -Y de Blender mirando al camino
    layout = [("SM_Gas_Techo", 0, 0), ("SM_Gas_Isla_Bomba", -5, 0), ("SM_Gas_Isla_Bomba", 5, 0), ("SM_Gas_Tienda", -2, 11),
              ("SM_Gas_Totem", -14, -13), ("SM_Gas_Aire_Agua", 10, 6), ("SM_Llantera_Local", 24, 8), ("SM_Llantas_Pila", 19, 2),
              ("SM_Llantas_Pila", 29, 3), ("SM_Llantas_Torre_Letrero", 31, -12), ("SM_Compresor", 22, 2), ("SM_Gato_Patin", 25, 1),
              ("SM_Banco_Herramientas", 27.5, 5), ("SM_Tina_Agua_Llantas", 20.5, 4), ("SM_Llanta_Blanca", 23, -1), ("SM_Llanta", 26.5, -1.5)]
    meshes = {}
    for name, x, y in layout:
        if name not in meshes:
            meshes[name] = load_mesh(d + "/mallas/" + name + ".fbx", "Paradero", mat)
        q = W(o, t, n, x, y, 0)
        a = actor(meshes[name], "P5_" + name, "P5/Paradero", V(*q), face)
        keep(a)
    floor = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    a = actor(floor, "P5_Patio", "P5/Paradero", V(*W(o, t, n, 7, 0, -0.55)), yaw_of(t))
    a.set_actor_scale3d(unreal.Vector(56, 34, 1.0))
    a.static_mesh_component.set_material(0, eal.load_asset("/Game/World/MundoAbierto/Materials/M_MA_Concreto"))
    log("paradero listo")


# ------------------------------------------------------------------ puestos de tacos con mesas y sillas
def tacos():
    d = FUE + "/escena_tacos/mallas"
    cols = [plano("M_P5_Plastico_Rojo", (.4, .03, .02), .35), plano("M_P5_Plastico_Blanco", (.65, .65, .6), .35)]
    metal = plano("M_P5_Inox", (.5, .5, .5), .3, 0.8)

    def mat(slot):
        return cols[0] if "Mueble" in slot else (metal if "Metal" in slot or "Inox" in slot else cols[1])

    mesa = load_mesh(d + "/SM_Mesa_Monobloc.fbx", "Tacos", mat, False)
    silla = load_mesh(d + "/SM_Silla_Chispa.fbx", "Tacos", mat, False)
    servicio = load_mesh(d + "/SM_Servicio_Mesa.fbx", "Tacos", mat, False)
    puesto = eal.load_asset("/Game/World/PropsMX/PuestoTacos/SM_PuestoTacos/StaticMeshes/SM_PuestoTacos")
    bb = puesto.get_bounding_box()
    k = 250.0 / (bb.max.z - bb.min.z)
    mesas, sillas, serv = [], [], []
    for T in P["tacos"]:
        o, t, n = T["p"], T["t"], T["n"]
        a = actor(puesto, "P5_Taqueria", "P5/Tacos", V(o[0], o[1], o[2] - bb.min.z * k / 100.0), math.degrees(math.atan2(-n[0], n[1])))
        keep(a)
        a.set_actor_scale3d(unreal.Vector(k, k, k))
        for j, x in enumerate((3.2, 5.6, -3.4)):
            q = W(o, t, n, x, 0.3, 0.0)
            mesas.append(inst(q[0], q[1], q[2], yaw_of(t) + 7 * j))
            serv.append(inst(q[0], q[1], q[2] + 0.74, yaw_of(t)))
            for dx, dy, turn in ((0.65, 0, 90), (-0.65, 0, -90), (0, 0.65, 180)):
                c = W(o, t, n, x + dx, 0.3 + dy, 0.0)
                sillas.append(inst(c[0], c[1], c[2], yaw_of(t) + turn))
    group("P5_Mesas", "P5/Tacos", mesa, mesas, 40000, False)
    group("P5_Sillas", "P5/Tacos", silla, sillas, 40000, False)
    group("P5_Servicio", "P5/Tacos", servicio, serv, 20000, False)
    log("tacos listos", len(mesas))


# ------------------------------------------------------------------ orillas de la autopista (lote_05)
def orillas():
    d = FUE + "/lote_05/carretera_borde"
    tx = d + "/texturas/"

    def have(f):
        return os.path.exists(tx + f)

    def pb(name, base, rough=0.95):
        return pbr(name, texture(tx + base + "_BC.png"), texture(tx + base + "_N.png", normal=True) if have(base + "_N.png") else None,
                   texture(tx + base + "_R.png", linear=True) if have(base + "_R.png") else None, rough=rough)

    M = {"M_MA_Acotamiento": pb("M_P5_Acotamiento", "T_asfalto_acotamiento"), "M_MA_Grava": pb("M_P5_Grava", "T_grava_borde"),
         "M_MA_Talud": pb("M_P5_Talud", "T_talud"), "M_MA_Linea_Blanca": eal.load_asset("/Game/World/MundoAbierto/Materials/M_MA_Blanco"),
         "M_MA_Linea_Amarilla": eal.load_asset("/Game/World/MundoAbierto/Materials/M_MA_Amarillo")}
    mesh = load_mesh(d + "/mallas/SM_Acotamiento_Ext_4m.fbx", "Orillas", lambda s: M.get(s, M["M_MA_Grava"]), False)
    by = {}
    for x, y, z, dx, dy, dz in P["orillas"]:
        L = math.hypot(dx, dy) or 1.0
        tx_, ty_ = dx / L, dy / L
        for side in (1, -1):                                  # 1 izquierda, -1 derecha (LEEME del lote_05)
            nx, ny = -ty_ * side, tx_ * side
            k = 1 if side == 1 else 0                         # a la izquierda el origen va al final del modulo
            rot = unreal.MathLibrary.make_rot_from_xy(unreal.Vector(nx, -ny, 0), unreal.Vector(side * dx, -side * dy, side * dz))
            by.setdefault((int(x // 500), int(y // 500)), []).append(unreal.Transform(
                location=V(x + k * dx + nx * 8.2, y + k * dy + ny * 8.2, z + k * dz + 0.045), rotation=rot, scale=unreal.Vector(1, 1, 1)))
    for (i, j), xf in by.items():
        group("P5_Orilla_%d_%d" % (i, j), "P5/Orillas", mesh, xf, 70000, False, shadow=False)
    log("orillas listas", sum(len(v) for v in by.values()))


# ------------------------------------------------------------------ milpa, zacate y mogotes
def paisaje():
    d = FUE + "/paisaje_carretera"
    milpa = foliage("M_P5_Milpa", texture(d + "/texturas/T_milpa_seca_BC.png"))
    zacate = foliage("M_P5_Zacate", texture(d + "/texturas/T_zacate_seco_BC.png"))
    for name, mat, cull in (("SM_Zacate_Seco", zacate, 14000), ("SM_Milpa_Seca", milpa, 38000), ("SM_Mogote_Rastrojo", milpa, 60000)):
        mesh = load_mesh(d + "/mallas/" + name + ".fbx", "Paisaje", lambda s, m=mat: m, False)
        by = {}
        for x, y, z, yaw, s in P["paisaje"][name]:
            by.setdefault((int(x // 400), int(y // 400)), []).append(inst(x, y, z, yaw, s))
        for (i, j), xf in by.items():
            group("P5_%s_%d_%d" % (name[3:], i, j), "P5/Paisaje", mesh, xf, cull, False, shadow=False)
        log(name, sum(len(v) for v in by.values()))


def main5():
    if not levels.load_level(MAP + "_P4"):
        raise RuntimeError("primero corre 03_ue.py")
    for a in actors.get_all_level_actors():
        if TAG4 in [str(t) for t in a.tags]:
            actors.destroy_actor(a)
    for step in (caseta, paradero, tacos, orillas, paisaje):
        try:
            step()
        except Exception:
            import traceback
            log("FALLO paso", step.__name__, traceback.format_exc())
    levels.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LISTO P5")


main5()

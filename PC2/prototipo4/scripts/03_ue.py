"""Monta el prototipo de 4 estados en L_MundoAbierto_P4, una copia de L_MundoAbierto que se crea si no existe.
Nunca guarda el mapa principal. Idempotente: borra lo etiquetado MMP4 y lo rehace."""
import json, os, re
import unreal

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
ROOT = BASE + "/World/Prototipo4"
DST = "/Game/World/Prototipo4"
TAG4 = "MMP4"

# funciones del armado original (materiales, importacion, HISM) sin ejecutar su main
src = open(BASE + "/World/MundoAbierto/scripts/03_ue.py", encoding="utf-8").read()
src = re.sub(r'"[A-Z]:/[^"]*/World/MundoAbierto"', '"%s/World/MundoAbierto"' % BASE, src, count=1)
src = src[:src.rindex("\ntry:\n    main()")]
exec(src, globals())
ORIG_DST = DST_ORIG = "/Game/World/MundoAbierto"
DST = "/Game/World/Prototipo4"
TAG = TAG4
ROOT = BASE + "/World/Prototipo4"
P = json.load(open(ROOT + "/data/proto.json", encoding="utf-8"))
PZ = json.load(open(ROOT + "/data/piezas.json", encoding="utf-8"))
FUE = ROOT + "/fuentes"


def V(x, y, z):
    return unreal.Vector(x * 100, -y * 100, z * 100)


def R(yaw):
    return unreal.Rotator(roll=0, pitch=0, yaw=-yaw)


def keep(tag_actor):
    tag_actor.set_editor_property("tags", ["MMMundo", TAG4])   # MMMundo: el juego no le apaga luces ni lo esconde


# ------------------------------------------------------------------ texturas y materiales
def texture(path, normal=False, linear=False):
    name = os.path.splitext(os.path.basename(path))[0]
    import_files([path], DST + "/Textures")
    t = eal.load_asset(DST + "/Textures/" + name)
    if normal:
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    if normal or linear:
        t.set_editor_property("srgb", False)
    eal.save_loaded_asset(t)
    return t


def pbr(name, bc, n=None, r=None, tint=(1, 1, 1), rough=0.85, dirt=False):
    def build(m):
        s = node(m, unreal.MaterialExpressionTextureSample, -900, 0, texture=bc)
        k = node(m, unreal.MaterialExpressionConstant3Vector, -900, -200, constant=unreal.LinearColor(*tint, 1.0))
        mul = node(m, unreal.MaterialExpressionMultiply, -500, -80)
        mel.connect_material_expressions(s, "RGB", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        out = mul
        if dirt:                                             # color de vertice R = suciedad
            vc = node(m, unreal.MaterialExpressionVertexColor, -900, -350)
            comp = node(m, unreal.MaterialExpressionComponentMask, -700, -350, r=True, g=False, b=False, a=False)
            mel.connect_material_expressions(vc, "", comp, "")
            out = custom(m, "return Base * lerp(float3(1,1,1), float3(0.45,0.38,0.30), saturate(Mask));",
                         [("Base", mul), ("Mask", comp)], -200)
        mel.connect_material_property(out, "", unreal.MaterialProperty.MP_BASE_COLOR)
        if n:
            nn = node(m, unreal.MaterialExpressionTextureSample, -900, 250, texture=n,
                      sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            mel.connect_material_property(nn, "RGB", unreal.MaterialProperty.MP_NORMAL)
        if r:
            rr = node(m, unreal.MaterialExpressionTextureSample, -900, 500, texture=r,
                      sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
            mel.connect_material_property(rr, "R", unreal.MaterialProperty.MP_ROUGHNESS)
        else:
            const(m, rough, 600, unreal.MaterialProperty.MP_ROUGHNESS)
    return material(name, build)


WATER_N = """
float2 p = WP.xy/100.0; float2 g = 0;
float2 d[4] = {float2(-1,0.2), float2(-0.7,-0.6), float2(-0.3,0.9), float2(-0.9,0.5)};
float L[4] = {23.0, 11.0, 5.3, 2.4};
for (int i = 0; i < 4; i++) { float2 k = normalize(d[i]); float f = 6.2831/L[i];
  g += k * cos(dot(k,p)*f + T*sqrt(9.8*f)) * 0.07; }
return normalize(float3(-g, 1));
"""


def water():
    def build(m):
        const_c = node(m, unreal.MaterialExpressionConstant3Vector, -600, 0, constant=unreal.LinearColor(0.008, 0.055, 0.065, 1.0))
        mel.connect_material_property(const_c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        wp = node(m, unreal.MaterialExpressionWorldPosition, -800, 200)
        tm = node(m, unreal.MaterialExpressionTime, -800, 320)
        nn = custom(m, WATER_N, [("WP", wp), ("T", tm)], 200)
        m.set_editor_property("tangent_space_normal", False)
        mel.connect_material_property(nn, "", unreal.MaterialProperty.MP_NORMAL)
        const(m, 0.08, 400, unreal.MaterialProperty.MP_ROUGHNESS)
    return material("M_P4_Agua", build)


def terrain_p4():
    tex = texture(ROOT + "/data/albedo_ext.png")
    tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
    tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    eal.save_loaded_asset(tex)

    def build(m):
        t = node(m, unreal.MaterialExpressionTextureSample, -800, 0, texture=tex)
        wp = node(m, unreal.MaterialExpressionWorldPosition, -800, 250)
        s = node(m, unreal.MaterialExpressionConstant, -800, 350, r=260.0)
        a = node(m, unreal.MaterialExpressionConstant, -800, 420, r=0.45)
        n = custom(m, NOISE, [("Color", t), ("WP", wp), ("Size", s), ("Amount", a)])
        mel.connect_material_property(n, "", unreal.MaterialProperty.MP_BASE_COLOR)
        const(m, 0.95, 500, unreal.MaterialProperty.MP_ROUGHNESS)
        const(m, 0.15, 580, unreal.MaterialProperty.MP_SPECULAR)
    return material("M_P4_Terreno", build)


TINTES = {"ocre": (.95, .62, .26), "rojo": (.74, .27, .20), "azul": (.42, .60, .74), "crema": (.96, .88, .74),
          "coral": (.93, .50, .34), "turquesa": (.50, .74, .80)}


def materiales_p4():
    M = {"M_P4_Terreno": terrain_p4(), "M_P4_Agua": water()}
    for n in ("Asfalto", "Tierra", "Blanco", "Amarillo", "Concreto", "Metal"):
        M["M_MA_" + n] = eal.load_asset(ORIG_DST + "/Materials/M_MA_" + n)
    for name, rgb, rough in (("Piso", (0.36, 0.27, 0.18), 0.7), ("Blanco", (0.7, 0.7, 0.66), 0.5), ("Rojo", (0.42, 0.03, 0.02), 0.45),
                             ("Azul", (0.02, 0.12, 0.34), 0.45), ("Verde", (0.005, 0.13, 0.06), 0.5), ("Amarillo", (0.75, 0.42, 0.02), 0.45),
                             ("Madera", (0.17, 0.09, 0.04), 0.8), ("Tronco", (0.16, 0.12, 0.08), 0.95), ("Hoja", (0.035, 0.12, 0.012), 0.6),
                             ("Luz", (0.9, 0.75, 0.3), 0.2)):
        M["M_P4_" + name] = noisy("M_P4_" + name, rgb, rough, 60.0, 0.3)
    muros = FUE + "/lote_03/fachadas_superficies/muros/T_muro_%s_cc0_%s.png"
    tx = FUE + "/edificios_ciudad/texturas/T_%s.png"

    def set_(k):
        return (texture(muros % (k, "BC")), texture(muros % (k, "N"), normal=True), texture(muros % (k, "R"), linear=True))

    apl = set_("aplanado_cal_sucio")
    for t, rgb in TINTES.items():
        M["aplanado_" + t] = pbr("M_P4_Aplanado_" + t, *apl, tint=rgb, dirt=True)
    M["M_MA_Muro_Ladrillo"] = pbr("M_P4_Ladrillo", *set_("ladrillo_rojo_sucio"), dirt=True)
    M["M_MA_Muro_Concreto"] = pbr("M_P4_MuroConcreto", *set_("concreto_aparente"), dirt=True)
    M["M_MA_Muro_Estuco_Descascarado"] = pbr("M_P4_Estuco", *set_("estuco_descascarado"), dirt=True)
    M["M_MA_Ventana"] = pbr("M_P4_Ventana", texture(tx % "ventanas_ciudad_BC"), r=texture(tx % "ventanas_ciudad_R", linear=True))
    M["M_MA_Cortina"] = pbr("M_P4_Cortina", texture(tx % "cortina_metalica_BC"), texture(tx % "cortina_metalica_N", normal=True),
                            texture(tx % "cortina_metalica_R", linear=True))
    M["M_MA_Detalle"] = pbr("M_P4_Detalle", texture(tx % "detalle_ciudad_BC"), r=texture(tx % "detalle_ciudad_R", linear=True))
    M["M_MA_Rotulo_Ciudad"] = pbr("M_P4_Rotulos", texture(tx % "rotulos_ciudad_BC"), rough=0.6)
    return M


def slots(mesh):
    return [str(s.get_editor_property("material_slot_name")).split(".")[0] for s in mesh.get_editor_property("static_materials")]


def prepare(mesh, M, nanite=False):
    for i, s in enumerate(slots(mesh)):
        mat = M.get(s) or M.get("aplanado_crema" if s == "M_MA_Muro_Aplanado" else "")
        if mat:
            mesh.set_material(i, mat)
        else:
            log("ranura sin material", mesh.get_name(), s)
    body = mesh.get_editor_property("body_setup")
    if body:
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if nanite:
        ns = mesh.get_editor_property("nanite_settings")
        ns.set_editor_property("enabled", True)
        ns.set_editor_property("fallback_target", unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
        ns.set_editor_property("fallback_percent_triangles", 1.0)
        mesh.set_editor_property("nanite_settings", ns)


def mallas(M):
    out = {}
    import_files(["%s/meshes/%s.fbx" % (ROOT, p["n"]) for p in PZ], DST + "/Meshes", fbx_options())
    for p in PZ:
        m = eal.load_asset(DST + "/Meshes/" + p["n"])
        if not m:
            raise RuntimeError("no se importo " + p["n"])
        prepare(m, M, nanite=p["n"].startswith("SM_P4_Terreno"))
        out[p["n"]] = m
    d = FUE + "/edificios_ciudad/mallas"
    files = sorted(f for f in os.listdir(d) if f.endswith(".fbx"))
    o = fbx_options()
    o.get_editor_property("static_mesh_import_data").set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
    import_files([d + "/" + f for f in files], DST + "/Edificios", o)
    for f in files:
        m = eal.load_asset(DST + "/Edificios/" + f[:-4])
        if not m:
            raise RuntimeError("no se importo " + f)
        prepare(m, M, nanite=True)
        out[f[:-4]] = m
    return out


def actor(mesh, label, folder, loc, yaw=0.0):
    a = spawn(unreal.StaticMeshActor, loc, label, folder, R(yaw))
    keep(a)
    a.static_mesh_component.set_static_mesh(mesh)
    return a


def group(label, folder, mesh, xforms, cull, collide, mat_by_slot=None, shadow=True):
    n = hism(label, folder, mesh, xforms, cull, collide, shadow)
    a = [x for x in actors.get_all_level_actors() if x.get_actor_label() == label][-1]
    keep(a)
    if mat_by_slot:
        c = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        for i, s in enumerate(slots(mesh)):
            if s in mat_by_slot:
                c.set_material(i, mat_by_slot[s])
    return n


def edificios(ms, M):
    by = {}
    for fam, size, n, tint, x, y, z, yaw, zone in P["edificios"]:
        parts = [("PB", 0.0)] + [("PisoA" if k % 2 == 0 else "PisoB", 3.2 * (k + 1)) for k in range(n)] + [("Azotea", 3.2 * (n + 1))]
        for part, dz in parts:
            name = "SM_Ed_%s_%s_%s" % (fam, size, part)
            key = (name, tint if "M_MA_Muro_Aplanado" in slots(ms[name]) else "", int(x // 1500), int(y // 1500))
            by.setdefault(key, []).append(unreal.Transform(location=V(x, y, z + dz), rotation=R(yaw), scale=unreal.Vector(1, 1, 1)))
    for (name, tint, i, j), xf in by.items():
        over = {"M_MA_Muro_Aplanado": M["aplanado_" + tint]} if tint else None
        group("P4_%s_%s_%d_%d" % (name[6:], tint, i, j), "P4/Edificios", ms[name], xf, 220000, True, over, shadow=True)
    log("edificios", len(P["edificios"]), "grupos", len(by))


def cajas(M):
    cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    by = {}
    for h in P["casas"]:
        by.setdefault((h[6], int(h[0] // 1000), int(h[1] // 1000)), []).append(h)
    for (color, i, j), items in by.items():
        xf = [unreal.Transform(location=V(x, y, z + hh / 2), rotation=unreal.Rotator(roll=0, pitch=0, yaw=yaw),
                               scale=unreal.Vector(w, l, hh)) for x, y, z, w, l, hh, c, yaw in items]
        n = hism("Casas%d_%d_%d" % (color, i, j), "Casas", cube, xf, 400000, True, True,
                 eal.load_asset(ORIG_DST + "/Materials/M_MA_Casa%d" % color))
        keep([x for x in actors.get_all_level_actors() if x.get_actor_label() == "Casas%d_%d_%d" % (color, i, j)][-1])


def vestir(ms):
    # arboles que ya usa el Centro, puestos de Meshy que ya estaban importados
    def fit(path, height):
        m = eal.load_asset(path)
        if not m:
            log("falta", path)
            return None, 1.0, 0.0
        b = m.get_bounding_box()
        k = height * 100.0 / max(b.max.z - b.min.z, 1.0)
        return m, k, -b.min.z * k / 100.0

    def scatter_(label, meshes, pts, cull, collide):
        for idx, (m, k, lift) in enumerate(meshes):
            sel = pts[idx::len(meshes)]
            if m and sel:
                xf = [unreal.Transform(location=V(x, y, z + lift), rotation=R(yaw), scale=unreal.Vector(k, k, k)) for x, y, z, yaw in sel]
                group("P4_%s_%d" % (label, idx), "P4/" + label, m, xf, cull, collide)

    arb = "/Game/World/CentroBlock/Arboles/SM_Arbol_%s_Hojas"
    trees = [fit(arb % "Ficus", 7.0), fit(arb % "Fresno", 8.5)]
    scatter_("Arboles", trees, P["arboles"], 90000, False)
    puestos = []
    for n, h in (("PuestoTacos", 2.5), ("PuestoJugos", 2.4), ("PuestoQuesadillas", 2.4), ("PuestoTianguis", 2.6),
                 ("CarritoElotes", 1.7), ("KioscoPeriodicos", 2.6), ("CarritoTamales", 1.6)):
        puestos.append(fit("/Game/World/PropsMX/%s/SM_%s/StaticMeshes/SM_%s" % (n, n, n), h))
    scatter_("Puestos", puestos, P["puestos"], 50000, True)
    palm = ms["SM_P4_Palma"]
    xf = [unreal.Transform(location=V(x, y, z - 0.2), rotation=R(yaw), scale=unreal.Vector(s, s, s))
          for (x, y, z, yaw), s in zip(P["palmas"], [0.8 + 0.45 * ((i * 37) % 17) / 17 for i in range(len(P["palmas"]))])]
    group("P4_Palmas", "P4/Veracruz", palm, xf, 150000, False)

    xc, ey, zs = P["xcoast"], P["ey"], P["zmar"]
    actor(ms["SM_P4_Mar"], "P4_Mar", "P4/Veracruz", V(xc, ey, zs))
    actor(ms["SM_P4_Malecon"], "P4_Malecon", "P4/Veracruz", V(xc, ey, zs + 2.4))
    actor(ms["SM_P4_Faro"], "P4_Faro", "P4/Veracruz", V(xc - 14, ey - 330, zs + 2.4))
    actor(ms["SM_P4_Letras"], "P4_Letras", "P4/Veracruz", V(xc - 40, ey, zs + 2.4)).set_actor_scale3d(unreal.Vector(2.2, 2.2, 2.2))
    for i, (dx, dy, yaw) in enumerate(((22, 108, 0), (40, 134, 4), (70, 106, 176), (100, 135, 182), (30, -60, 70), (55, -150, 20),
                                       (160, 30, 130), (240, -90, 300))):
        actor(ms["SM_P4_LanchaRoja" if i % 2 else "SM_P4_LanchaAzul"], "P4_Lancha_%d" % i, "P4/Veracruz", V(xc + dx, ey + dy, zs), yaw)
    for n, s in enumerate(P["letreros"]):
        actor(ms["SM_P4_Letrero_%d" % n], "P4_Letrero_%d" % n, "P4/Letreros", V(*s["p"]), s["yaw"])


def main4():
    M = materiales_p4()
    ms = mallas(M)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
    proto = MAP + "_P4"
    if not eal.does_asset_exist(proto):
        if not levels.load_level(MAP):
            raise RuntimeError("no abre " + MAP)
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if not unreal.EditorLoadingAndSavingUtils.save_map(world, proto):
            raise RuntimeError("no se pudo copiar a " + proto)
    if not levels.load_level(proto):
        raise RuntimeError("no abre " + proto)
    gone = 0
    for a in actors.get_all_level_actors():
        label = a.get_actor_label()
        if TAG4 in [str(t) for t in a.tags] or label.startswith("Casas") or label.startswith(("SM_Terreno_13_", "SM_Terreno_14_")):
            actors.destroy_actor(a)
            gone += 1
    log("actores retirados", gone)
    for p in PZ:
        n = p["n"]
        if n.startswith(("SM_P4_Terreno", "SM_P4_Camino")):
            actor(ms[n], n, "P4/Terreno" if "Terreno" in n else "P4/Camino", unreal.Vector(*p["pos"]))
    edificios(ms, M)
    cajas(M)
    vestir(ms)
    levels.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LISTO P4")


try:
    main4()
except Exception:
    import traceback
    log("FALLO", traceback.format_exc())

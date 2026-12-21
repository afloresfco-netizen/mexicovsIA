"""Arma L_Heroe_Caseta en Unreal 5.9 desde layout_caseta.json.  *** SIN PROBAR EN UNREAL (PC-2 no tiene motor compilado) ***
Uso (consola Python del editor):  py "<repo>/PC2/heroe_caseta/unreal/armar_caseta_ue.py"
Solo escribe en /Game/Heroe_Caseta. Si el mapa ya existe, se detiene sin tocar nada. No abre ni modifica el mapa principal.
"""
import os, json
import unreal as ue

AQUI = os.path.dirname(os.path.abspath(__file__)); HC = os.path.dirname(AQUI); PC2 = os.path.dirname(HC)
RAIZ = "/Game/Heroe_Caseta"; MAPA = f"{RAIZ}/L_Heroe_Caseta"
T4 = f"{PC2}/lote_04/puestos_carretera/texturas"; TC = f"{HC}/texturas"
CONC = f"{PC2}/lote_03/fachadas_superficies/muros/T_muro_aplanado_cal_sucio_cc0"
D = json.load(open(f"{HC}/layout_caseta.json", encoding="utf8"))
EAL, MEL = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
AT = ue.AssetToolsHelpers.get_asset_tools()
MP = ue.MaterialProperty
# Candelas por watt de Blender: punto de partida, ajustar a ojo con la exposicion del nivel.
CD_POR_W = 3.0

TEXT = {  # ranura: (base, tiene normal, tiene rugosidad, rugosidad fija)
    "M_MA_Madera": (f"{T4}/T_madera_vieja", 1, 1, .8), "M_MA_Lamina": (f"{T4}/T_lamina_corrugada", 1, 1, .5),
    "M_MA_Lona": (f"{T4}/T_lona_puestos", 0, 1, .85), "M_MA_Paleta": (f"{T4}/T_paleta_puestos", 0, 0, .55),
    "M_MA_Letrero": (f"{T4}/T_letreros", 0, 0, .6), "M_MA_Rotulo": (f"{TC}/T_rotulos_caseta", 0, 0, .45), "M_MA_Concreto": (CONC, 1, 1, .9)}
EMI = {"M_MA_Luz_Calida": ((1, .56, .22), 26), "M_MA_Luz_Fria": ((.86, .93, 1), 9), "M_MA_Luz_Roja": ((1, .03, .015), 7),
       "M_MA_Luz_Verde": ((.05, 1, .25), 12), "M_MA_Luz_Faro": ((1, .86, .62), 10), "M_MA_Brasa": ((1, .16, .02), 9)}


def importar(ruta, destino, malla=False):
    nombre = os.path.splitext(os.path.basename(ruta))[0]; destino_full = f"{destino}/{nombre}"
    if EAL.does_asset_exist(destino_full):
        return EAL.load_asset(destino_full)
    if not os.path.exists(ruta) or os.path.getsize(ruta) < 500:
        raise RuntimeError(f"Falta el archivo real (puntero LFS?): {ruta}")
    t = ue.AssetImportTask()
    for k, v in dict(filename=ruta, destination_path=destino, automated=True, save=True, replace_existing=False).items():
        t.set_editor_property(k, v)
    if malla:
        o = ue.FbxImportUI()
        for k, v in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False).items():
            o.set_editor_property(k, v)
        o.static_mesh_import_data.set_editor_property("combine_meshes", True)
        t.set_editor_property("options", o)
    AT.import_asset_tasks([t])
    return EAL.load_asset(destino_full)


def textura(ruta, tipo):
    t = importar(ruta, f"{RAIZ}/Texturas")
    if tipo != "BC":
        t.set_editor_property("srgb", False)
        t.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_NORMALMAP if tipo == "N" else ue.TextureCompressionSettings.TC_MASKS)
    if "paleta" in ruta:                                  # sin mipmaps para que no se mezclen las celdas
        t.set_editor_property("mip_gen_settings", ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    EAL.save_loaded_asset(t); return t


def material(n):
    p = f"{RAIZ}/Materiales/{n}"
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = AT.create_asset(n, f"{RAIZ}/Materiales", ue.Material, ue.MaterialFactoryNew()); X = lambda c, y: MEL.create_material_expression(m, c, -400, y)

    def cte(v, prop, y):
        e = X(ue.MaterialExpressionConstant, y); e.set_editor_property("r", v); MEL.connect_material_property(e, "", prop)

    def color(c, prop, y, param=None):
        e = X(ue.MaterialExpressionVectorParameter, y); e.set_editor_property("parameter_name", param or "Color"); e.set_editor_property("default_value", ue.LinearColor(*c, 1)); MEL.connect_material_property(e, "", prop)
    if n in TEXT:
        b, nn, rr, rc = TEXT[n]
        for ok, suf, prop, st, y in ((1, "BC", MP.MP_BASE_COLOR, "SAMPLERTYPE_COLOR", 0), (nn, "N", MP.MP_NORMAL, "SAMPLERTYPE_NORMAL", 300), (rr, "R", MP.MP_ROUGHNESS, "SAMPLERTYPE_MASKS", 600)):
            if ok:
                e = X(ue.MaterialExpressionTextureSample, y); e.set_editor_property("texture", textura(f"{b}_{suf}.png", suf)); e.set_editor_property("sampler_type", getattr(ue.MaterialSamplerType, st))
                MEL.connect_material_property(e, "R" if suf == "R" else "RGB", prop)
        if not rr:
            cte(rc, MP.MP_ROUGHNESS, 600)
        if n == "M_MA_Lona":
            m.set_editor_property("two_sided", True)
    elif n in EMI:
        c, f = EMI[n]; color([v * f for v in c], MP.MP_EMISSIVE_COLOR, 0)
    elif n == "M_MA_Pintura":
        color((.4, .4, .4), MP.MP_BASE_COLOR, 0, "ColorPintura"); cte(.3, MP.MP_ROUGHNESS, 300); cte(.25, MP.MP_METALLIC, 450)
    elif n == "M_MA_Vidrio_Cabina":
        m.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("two_sided", True); color((.6, .75, .8), MP.MP_BASE_COLOR, 0); cte(.12, MP.MP_OPACITY, 300); cte(.05, MP.MP_ROUGHNESS, 450)
    else:                                                  # vidrio de coches y cualquier ranura no prevista
        color((.012, .016, .02), MP.MP_BASE_COLOR, 0); cte(.06, MP.MP_ROUGHNESS, 300)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); return m


def pintura(c):
    n = "MI_Pintura_" + "_".join(str(int(v * 1000)) for v in c[:3]); p = f"{RAIZ}/Materiales/{n}"
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    i = AT.create_asset(n, f"{RAIZ}/Materiales", ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, material("M_MA_Pintura")); MEL.set_material_instance_vector_parameter_value(i, "ColorPintura", ue.LinearColor(*c)); EAL.save_loaded_asset(i); return i


def malla(n):
    for c in (f"{HC}/mallas", f"{PC2}/lote_04/puestos_carretera/mallas", f"{PC2}/lote_05/carretera_borde/mallas"):
        if os.path.exists(f"{c}/{n}.fbx"):
            sm = importar(f"{c}/{n}.fbx", f"{RAIZ}/Mallas", True)
            for i, s in enumerate(sm.get_editor_property("static_materials")):
                sm.set_material(i, material(str(s.get_editor_property("imported_material_slot_name")).split(".")[0]))
            EAL.save_loaded_asset(sm); return sm
    raise RuntimeError("No encuentro " + n)


V = lambda p: ue.Vector(p[0] * 100, -p[1] * 100, p[2] * 100)      # Blender (m, mano derecha) -> Unreal (cm, mano izquierda)


def main():
    if EAL.does_asset_exist(MAPA):
        ue.log_warning(MAPA + " ya existe; borralo o renombralo antes de volver a armar."); return
    cache = {n: malla(n) for n in sorted({p["malla"] for p in D["piezas"]})}   # si algo falta, truena antes de crear el mapa
    ue.get_editor_subsystem(ue.LevelEditorSubsystem).new_level(MAPA)
    A = ue.get_editor_subsystem(ue.EditorActorSubsystem); S = A.spawn_actor_from_class
    for p in D["piezas"]:
        rx, ry, rz = p["rot"]; a = A.spawn_actor_from_object(cache[p["malla"]], V(p["pos"]), ue.Rotator(roll=rx, pitch=-ry, yaw=-rz)); a.set_actor_scale3d(ue.Vector(*p["escala"])); a.set_folder_path("Caseta/" + p["malla"])
        if "color" in p:
            c = a.static_mesh_component; i = c.get_material_index("M_MA_Pintura")
            if i >= 0:
                c.set_material(i, pintura(p["color"]))
    for l in D["luces"]:
        a = S(ue.PointLight, V(l["pos"])); c = a.point_light_component; a.set_folder_path("Caseta/Luces"); c.set_mobility(ue.ComponentMobility.MOVABLE)
        c.set_editor_property("intensity_units", ue.LightUnits.CANDELAS); c.set_intensity(l["watts"] * CD_POR_W); c.set_light_color(ue.LinearColor(*l["color"], 1)); c.set_editor_property("source_radius", l["radio"] * 100)
        c.set_attenuation_radius(900); c.set_cast_shadows(l["watts"] >= 30)      # 101 luces: solo las fuertes hacen sombra
    s = D["sol"]; sol = S(ue.DirectionalLight, ue.Vector(0, 0, 2000), ue.Rotator(pitch=-s["elevacion"], yaw=-s["hacia_azimut"] + 180, roll=0)); c = sol.light_component
    c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_light_color(ue.LinearColor(*s["color"], 1)); c.set_editor_property("atmosphere_sun_light", True)
    S(ue.SkyAtmosphere, ue.Vector()); S(ue.VolumetricCloud, ue.Vector())
    k = S(ue.SkyLight, ue.Vector(0, 0, 500)).light_component; k.set_mobility(ue.ComponentMobility.MOVABLE); k.set_editor_property("real_time_capture", True)
    f = S(ue.ExponentialHeightFog, ue.Vector()).component; f.set_editor_property("fog_density", .02); f.set_editor_property("enable_volumetric_fog", True)
    for n, k in D["camaras"].items():
        p, q = V(k["pos"]), V(k["mira"]); a = S(ue.CineCameraActor, p, ue.MathLibrary.find_look_at_rotation(p, q)); a.set_actor_label("Cam_" + n); a.get_cine_camera_component().set_editor_property("current_focal_length", k["lente"])
    for i, h in enumerate(D["humo"]):
        a = S(ue.TargetPoint, V(h["pos"])); a.set_actor_label(f"HUMO_{i}_alto_{h['alto']}m"); a.set_folder_path("Caseta/Humo")
    ue.get_editor_subsystem(ue.LevelEditorSubsystem).save_current_level(); ue.log("L_Heroe_Caseta armado: %d piezas" % len(D["piezas"]))


main()

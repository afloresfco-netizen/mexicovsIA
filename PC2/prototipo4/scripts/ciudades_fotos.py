"""Fotos de las 3 ciudades desde el editor (mismas camaras antes y despues). Variable MMCIU_OUT = antes | despues.
Salida: _capturas/ciudades/<MMCIU_OUT>/*.png. De paso apunta en el log las medidas de las mallas que usa ciudades_ue.py."""
import json, math, os, time
import unreal

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
OUT = BASE + "/_capturas/ciudades/" + os.environ.get("MMCIU_OUT", "despues")
os.makedirs(OUT, exist_ok=True)
META = json.load(open(BASE + "/World/MundoAbierto/data/mundo.json", encoding="utf-8"))
P = json.load(open(BASE + "/World/Prototipo4/data/proto.json", encoding="utf-8"))
ROUTE = META["rutas"][0]["p"] + P["ramal"]["p"]
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
levels.load_level("/Game/World/Maps/L_MundoAbierto_P4")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ue = lambda x, y, z: unreal.Vector(x * 100, -y * 100, z * 100)


def on_road(x, height, side=0.0, ahead=60.0, look=2.0):
    i = min(range(len(ROUTE)), key=lambda k: abs(ROUTE[k][0] - x))
    j = min(i + max(1, int(ahead / 5)), len(ROUTE) - 1)
    a, b = ROUTE[i], ROUTE[j]
    d = (b[0] - a[0], b[1] - a[1])
    n = math.hypot(*d) or 1.0
    return (a[0] - d[1] / n * side, a[1] + d[0] / n * side, a[2] + height), (b[0], b[1], b[2] + look)


SHOTS = {
    "cdmx_1_angel": on_road(610, 9.0, side=-4, ahead=95, look=12) if False else ((628.0, -150.0, 7.0), (712.0, -122.0, 14.0)),
    "cdmx_2_calle": on_road(1000, 3.2, side=-3, ahead=45),
    "cdmx_3_aire": on_road(850, 55.0, side=45, ahead=170, look=-6),
    "puebla_1_calle": on_road(23700, 3.2, side=-3, ahead=45),
    "puebla_2_aire": on_road(23900, 55.0, side=45, ahead=170, look=-6),
    "veracruz_1_calle": on_road(33850, 3.2, side=-3, ahead=45),
    "veracruz_2_aire": on_road(33800, 55.0, side=45, ahead=170, look=-6),
}
names = [n for n in SHOTS if n.startswith(tuple(os.environ.get("MMCIU_SOLO", "cdmx,puebla,veracruz").split(",")))]


def medidas():
    rutas = ["/Game/World/FacadeKit/SM_" + n for n in ("Balcon_Colonial", "Cantina_Entrada", "Farol_Poste", "Minisplit_Cables",
                                                        "Puesto_Periodicos", "Puerta_Colonial", "Ventana_Reja")]
    rutas += ["/Game/World/PropsMX/%s/SM_%s/StaticMeshes/SM_%s" % (n, n, n) for n in (
        "BoteBasuraCDMX", "CarritoCamotes", "CarritoElotes", "Garrafon", "CilindroGas", "SillasMesaPlastico", "SillaBolero", "PuestoTacos")]
    rutas += ["/Game/World/Polanco/Meshes/Arboles/SM_PK_Arbol_Jacaranda",
              "/Game/CitySampleVehicles/vehicle07_Car/Mesh/SM_vehCar_vehicle07_No_Wheel"]
    for r in rutas:
        m = unreal.load_asset(r)
        if not m:
            unreal.log_warning("MMMED falta " + r)
            continue
        b = m.get_bounding_box()
        unreal.log_warning("MMMED %s x %.0f %.0f y %.0f %.0f z %.0f %.0f" % (r.rsplit("/", 1)[1], b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z))


medidas()
cam = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0))
cam.camera_component.set_editor_property("field_of_view", 75.0)
cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
state = {"i": -1, "t0": 0.0, "shot": False}


def move(i):
    eye, look = SHOTS[names[i]]
    a, b = ue(*eye), ue(*look)
    rot = unreal.MathLibrary.find_look_at_rotation(a, b)
    cam.set_actor_location_and_rotation(a, rot, False, True)
    ed.set_level_viewport_camera_info(a, rot)


def tick(dt):
    if state["i"] < 0:
        state.update(i=0, t0=time.time())
        move(0)
        return
    t = time.time() - state["t0"]
    if not state["shot"] and t > (100.0 if state["i"] == 0 else 40.0):
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, OUT + "/" + names[state["i"]] + ".png", cam)
        unreal.log_warning("MMFOTO " + names[state["i"]])
        state.update(shot=True, t0=time.time())
    elif state["shot"] and t > 20.0:
        if state["i"] + 1 >= len(names):
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.quit_editor()
            return
        state.update(i=state["i"] + 1, shot=False, t0=time.time())
        move(state["i"])


handle = unreal.register_slate_post_tick_callback(tick)

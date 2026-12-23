"""Fotos 1600x900 del mar de Veracruz, antes (P4_Mar) y despues (AGUA_Mar) con las mismas camaras, y tiempo de cuadro.
En el editor (-ExecCmds="py <ruta>"). No guarda el mapa. Salida: _capturas/agua/*.png y lineas MMAGUAF en el log."""
import json, os, time
import unreal

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
OUT = BASE + "/_capturas/agua"
os.makedirs(OUT, exist_ok=True)
P = json.load(open(BASE + "/World/Prototipo4/data/proto.json", encoding="utf-8"))
XC, EY, ZS = P["xcoast"], P["ey"], P["zmar"]
UX = 34560.0
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
levels.load_level(os.environ.get("MMAGUA_MAPA", "/Game/World/Maps/L_MundoAbierto_P4"))
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ed.get_editor_world()
ue = lambda x, y, z: unreal.Vector(x * 100, -y * 100, z * 100)
mar = {a.get_actor_label(): a for a in actors.get_all_level_actors() if a.get_actor_label() in ("P4_Mar", "AGUA_Mar")}

# nombre: (ojo, mira) en metros de juego
VISTAS = {
    "ulua": ((UX - 166.5, EY - 54.0, ZS + 32.4), (UX, EY, ZS + 14.0)),
    "malecon": ((XC - 14.0, EY + 55.0, ZS + 9.0), (XC + 45.0, EY + 95.0, ZS)),
    "rocas": ((UX - 112.0, EY + 78.0, ZS + 11.0), (UX - 45.0, EY + 20.0, ZS)),
    "cenital": ((UX - 70.0, EY + 1.0, ZS + 150.0), (UX - 20.0, EY, ZS)),
}
ESTADOS = [e for e in os.environ.get("MMAGUA_ESTADOS", "antes,despues").split(",") if e]
TOMAS = [(e, v) for e in ESTADOS for v in VISTAS]

cam = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0))
cam.camera_component.set_editor_property("field_of_view", 70.0)
cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
levels.editor_set_game_view(True)


def ver(label, si):
    a = mar.get(label)
    if a:
        a.static_mesh_component.set_visibility(si)
        a.set_is_temporarily_hidden_in_editor(not si)


def poner(i):
    estado, vista = TOMAS[i]
    ver("P4_Mar", estado == "antes")
    ver("AGUA_Mar", estado == "despues")
    eye, look = VISTAS[vista]
    a, b = ue(*eye), ue(*look)
    rot = unreal.MathLibrary.find_look_at_rotation(a, b)
    cam.set_actor_location_and_rotation(a, rot, False, True)
    ed.set_level_viewport_camera_info(a, rot)


st = {"i": -1, "t0": 0.0, "fase": 0, "dt": []}


def tick(dt):
    levels.editor_invalidate_viewports()
    if st["i"] < 0:
        unreal.SystemLibrary.execute_console_command(world, "t.MaxFPS 0")
        unreal.SystemLibrary.execute_console_command(world, "r.VSync 0")
        st.update(i=0, t0=time.time())
        poner(0)
        return
    t = time.time() - st["t0"]
    estado, vista = TOMAS[st["i"]]
    espera = 80.0 if st["i"] == 0 else 20.0
    if st["fase"] == 0 and t > espera:
        st["dt"].append(dt)
        if t > espera + 8.0:
            ms = sorted(st["dt"])[len(st["dt"]) // 2] * 1000
            unreal.log_warning("MMAGUAF %s %s cuadro_mediana_ms %.2f (%d cuadros)" % (estado, vista, ms, len(st["dt"])))
            unreal.SystemLibrary.execute_console_command(world, "ProfileGPU")
            st.update(fase=1, t0=time.time(), dt=[])
    elif st["fase"] == 1 and t > 3.0:
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, "%s/%s_%s.png" % (OUT, estado, vista), cam)
        st.update(fase=2, t0=time.time())
    elif st["fase"] == 2 and t > 10.0:
        if st["i"] + 1 >= len(TOMAS):
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.quit_editor()
            return
        st.update(i=st["i"] + 1, t0=time.time(), fase=0)
        poner(st["i"])


handle = unreal.register_slate_post_tick_callback(tick)

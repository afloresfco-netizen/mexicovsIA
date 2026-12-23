"""Una foto por monumento colocado (-ExecutePythonScript en el editor). Salida: _capturas/monumentos/*.png"""
import json, math, os, time
import unreal

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
OUT = BASE + "/_capturas/monumentos"
os.makedirs(OUT, exist_ok=True)
POS = json.load(open(BASE + "/World/Prototipo4/data/monumentos_pos.json", encoding="utf-8"))
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
levels.load_level(os.environ.get("MMMON_MAPA", "/Game/World/Maps/L_MundoAbierto_P4"))
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ue = lambda x, y, z: unreal.Vector(x * 100, -y * 100, z * 100)
names = [n for n in POS if n in os.environ.get("MMFOTO_SOLO", ",".join(POS)).split(",")]


def shot(n):
    m, o = POS[n]["p"], POS[n]["mira_desde"]
    alto = POS[n]["alto"]
    dx, dy = o[0] - m[0], o[1] - m[1]
    d = math.hypot(dx, dy) or 1.0
    lejos, sube = {"angel": (58.0, 4.0), "teotihuacan": (330.0, 28.0), "ulua": (175.0, 30.0), "cholula": (290.0, 40.0)}.get(n, (max(d, alto * 1.7), 8.0))
    a = math.atan2(dy, dx) + math.radians(18)
    eye = (m[0] + math.cos(a) * lejos, m[1] + math.sin(a) * lejos, max(m[2], o[2]) + sube)
    return eye, (m[0], m[1], m[2] + alto * 0.45)


cam = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0))
cam.camera_component.set_editor_property("field_of_view", 70.0)
cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
state = {"i": -1, "t": 0.0, "shot": False}


def move(i):
    eye, look = shot(names[i])
    a, b = ue(*eye), ue(*look)
    rot = unreal.MathLibrary.find_look_at_rotation(a, b)
    cam.set_actor_location_and_rotation(a, rot, False, True)
    ed.set_level_viewport_camera_info(a, rot)


def tick(dt):
    state["t"] = time.time() - state.setdefault("t0", time.time())
    if state["i"] < 0:
        state.update(i=0, t=0.0, t0=time.time())
        move(0)
        return
    wait = 90.0 if state["i"] == 0 else 40.0
    if not state["shot"] and state["t"] > wait:
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, OUT + "/" + names[state["i"]] + ".png", cam)
        unreal.log_warning("MMFOTO " + names[state["i"]])
        state.update(shot=True, t=0.0, t0=time.time())
    elif state["shot"] and state["t"] > 30.0:
        if state["i"] + 1 >= len(names):
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.quit_editor()
            return
        state.update(i=state["i"] + 1, t=0.0, shot=False, t0=time.time())
        move(state["i"])


handle = unreal.register_slate_post_tick_callback(tick)

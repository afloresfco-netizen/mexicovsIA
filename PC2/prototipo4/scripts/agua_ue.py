"""Agua de Veracruz: olas, reflejo, color con profundidad y espuma en orilla y rocas. Etiqueta MMAGUA; se puede repetir.
Correr despues de agua_datos.py (y de 03_ue.py, que vuelve a mostrar el mar plano):
  UnrealEditor-Cmd <uproject> -run=pythonscript -script=<ruta>/agua_ue.py -AllowCommandletRendering
Mapa: variable MMAGUA_MAPA (la laptop usa /Game/World/Maps/L_MundoAbierto). No borra el mar anterior (P4_Mar): lo esconde."""
import json, os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
src = open(HERE + "/03_ue.py", encoding="utf-8").read()
exec(src[:src.rindex("\ntry:\n    main4()")], globals())
TAG = TAG4 = "MMAGUA"                      # spawn() y keep() etiquetan con esto
AG = HERE + "/data/agua"
RECT = json.load(open(AG + "/agua.json", encoding="utf-8"))["rect"]
MAPA = os.environ.get("MMAGUA_MAPA", "/Game/World/Maps/L_MundoAbierto_P4")


def keep(a):
    a.set_editor_property("tags", ["MMMundo", "MMAGUA"])


# ------------------------------------------------------------------ HLSL (metros de juego: x = WP.x/100, y = -WP.y/100)
COMUN = """
float2 p = WP.xy / 100.0;
float2 g = float2(p.x, -p.y);
float2 uvS = (g - float2(%.1f, %.1f)) / float2(%.1f, %.1f);
""" % (RECT[0], RECT[2], RECT[1] - RECT[0], RECT[3] - RECT[2])

# olas largas (mueven la malla y se suman a la normal). d = distancia a la orilla en metros
OLAS = """
float2 D[4] = {float2(-0.97, 0.24), float2(-0.80, -0.60), float2(-0.99, -0.12), float2(-0.55, 0.83)};
float L[4] = {37.0, 21.3, 13.1, 8.3};
float A[4] = {0.13, 0.075, 0.042, 0.022};
float alto = 0; float2 grad = 0;
for (int i = 0; i < 4; i++) {
  float2 k = normalize(D[i]); float f = 6.2831853 / L[i];
  float2 q = p + 3.0 * float2(sin(p.y / 47.0 + i), sin(p.x / 59.0 + 2.0 * i));
  float fase = dot(k, q) * f + T * sqrt(9.8 * f);
  alto += A[i] * sin(fase);
  grad += k * cos(fase) * A[i] * f;
}
"""

WPO = COMUN + """
float s = Texture2DSampleLevel(Orilla, OrillaSampler, uvS, 0).r;
float d = s * s * 60.0;
float cerca = saturate(1.0 - (length(g - float2(%.1f, %.1f)) - 260.0) / 80.0);
""" % (RECT[0] + 140.0, (RECT[2] + RECT[3]) / 2) + OLAS + """
return float3(0, 0, alto * 100.0 * cerca * lerp(0.2, 1.0, saturate(d / 9.0)));
"""

# R = espuma, G = distancia a la orilla (m), B = altura de ola
ESPUMA = COMUN + OLAS + """
float s = Texture2DSample(Orilla, OrillaSampler, uvS).r;
float d = s * s * 60.0;
float m1 = Texture2DSample(Esp, EspSampler, p / 31.0 + T * float2(0.008, 0.003)).g;
float m2 = Texture2DSample(Esp, EspSampler, p / 9.0 - T * float2(0.011, 0.017)).b;
float enc1 = Texture2DSample(Esp, EspSampler, p / 7.3 + T * float2(0.020, -0.013)).r;
float enc2 = Texture2DSample(Esp, EspSampler, p / 3.1 - T * float2(0.031, 0.022)).r;
float encaje = saturate(enc1 * 0.75 + enc2 * 0.65);
// franja pegada a la orilla que sube y baja, y lineas de rompiente que avanzan hacia tierra
float vaiven = 0.55 + 0.45 * sin(T * 1.25 + m1 * 9.0);
float borde = saturate(1.0 - d / (1.8 + 2.6 * vaiven * m2));
float linea = pow(saturate(sin(d * 1.15 + T * 1.35 + m1 * 8.0 + m2 * 2.0)), 5.0) * pow(saturate(1.0 - d / 9.0), 1.3) * smoothstep(0.30, 0.62, m1);
float mancha = saturate(1.0 - d / 6.0) * 0.55;
float cubre = saturate(borde * 1.6 + linea * 1.1 + mancha);
float espu = saturate((encaje + cubre - 0.88) * 2.6) * saturate(cubre * 2.0);
espu = max(espu, saturate(1.0 - d / 1.1) * (0.6 + 0.4 * m2));
return float3(espu, d, alto);
"""

NORMAL = COMUN + OLAS + """
float2 pend = grad * 0.75 * (1.0 - saturate((length(WP - Cam) / 100.0 - 80.0) / 220.0));
float viento = Texture2DSample(Esp, EspSampler, p / 263.0 + T * float2(0.0016, 0.0007)).g;
float2 escala[3] = {float2(41.0, 0.31), float2(14.7, -0.83), float2(5.3, 1.93)};
float2 vel[3] = {float2(-1.6, 0.35), float2(-1.05, -0.55), float2(-0.75, 0.40)};
float peso[3] = {0.55, 0.50, 0.34};
for (int i = 0; i < 3; i++) {
  float c = cos(escala[i].y), sn = sin(escala[i].y);
  float2 q = p + vel[i] * T + (i == 0 ? 0.0 : 2.2 * float2(sin(p.y / 23.0), sin(p.x / 29.0)));
  float2 uv = float2(c * q.x - sn * q.y, sn * q.x + c * q.y) / escala[i].x;
  float3 n = Texture2DSample(Ole, OleSampler, uv).xyz * 2.0 - 1.0;
  float2 v = n.xy / max(n.z, 0.2);
  pend += float2(c * v.x + sn * v.y, -sn * v.x + c * v.y) * peso[i] * (0.45 + 1.1 * viento);
}
float lejos = saturate((length(WP - Cam) / 100.0 - 150.0) / 1200.0);
pend *= lerp(1.0, 0.45, lejos) * (1.0 - 0.6 * Foam.r);
return normalize(float3(pend, 1.0));
"""

COLOR = COMUN + """
float3 orilla = float3(0.050, 0.120, 0.100);
float3 medio = float3(0.013, 0.056, 0.064);
float3 hondo = float3(0.007, 0.024, 0.040);
float d = Foam.g;
float banco = Texture2DSample(Esp, EspSampler, p / 97.0).g;
float3 c = lerp(orilla, medio, smoothstep(0.0, 1.0, saturate(d / (6.0 + 6.0 * banco))));
c = lerp(c, hondo, smoothstep(0.0, 1.0, saturate((d - 8.0) / 30.0)));
c *= 0.78 + 0.44 * Texture2DSample(Esp, EspSampler, p / 211.0 + 0.37).g;
c += float3(0.004, 0.022, 0.017) * saturate(Foam.b * 4.0);
return lerp(c, float3(0.60, 0.63, 0.61), saturate(Foam.r));
"""

RUGOSIDAD = """
float lejos = saturate((length(WP - Cam) / 100.0 - 80.0) / 900.0);
return lerp(lerp(0.075, 0.24, lejos), 0.75, saturate(Foam.r));
"""


def codigo(m, code, inputs, y, tipo=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
    n = custom(m, code, inputs, y)
    n.set_editor_property("output_type", tipo)
    return n


def mar_material(T_):
    def build(m):
        m.set_editor_property("tangent_space_normal", False)

        def tex(t, y):
            return node(m, unreal.MaterialExpressionTextureObject, -1100, y, texture=t)

        wp = node(m, unreal.MaterialExpressionWorldPosition, -900, 0)
        tm = node(m, unreal.MaterialExpressionTime, -900, 120)
        cam = node(m, unreal.MaterialExpressionCameraPositionWS, -900, 200)
        orilla, ole, esp = tex(T_["orilla"], 300), tex(T_["oleaje"], 450), tex(T_["espuma"], 600)
        f = codigo(m, ESPUMA, [("WP", wp), ("T", tm), ("Orilla", orilla), ("Esp", esp)], 0)
        nn = codigo(m, NORMAL, [("WP", wp), ("T", tm), ("Cam", cam), ("Ole", ole), ("Esp", esp), ("Foam", f)], 250)
        col = codigo(m, COLOR, [("WP", wp), ("Foam", f), ("Esp", esp)], 500)
        ru = codigo(m, RUGOSIDAD, [("WP", wp), ("Cam", cam), ("Foam", f)], 750, unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        wpo = codigo(m, WPO, [("WP", wp), ("T", tm), ("Orilla", orilla)], 950)
        mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.connect_material_property(nn, "", unreal.MaterialProperty.MP_NORMAL)
        mel.connect_material_property(ru, "", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.connect_material_property(wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
        const(m, 0.25, 850, unreal.MaterialProperty.MP_SPECULAR)     # F0 del agua = 0.02
    return material("M_AGUA_Mar", build)


def tex_agua(name, clamp=False):
    t = texture("%s/%s.png" % (AG, name), linear=True)
    t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
    if clamp:
        t.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
        t.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    eal.save_loaded_asset(t)
    return t


def main_agua():
    global DST
    DST = "/Game/World/Agua"
    M = mar_material({"orilla": tex_agua("T_agua_orilla", True), "oleaje": tex_agua("T_agua_oleaje_N"),
                      "espuma": tex_agua("T_agua_espuma")})
    import_files([AG + "/SM_P4_MarVivo.fbx"], DST + "/Meshes", fbx_options())
    mesh = eal.load_asset(DST + "/Meshes/SM_P4_MarVivo")
    if not mesh:
        raise RuntimeError("no se importo SM_P4_MarVivo")
    mesh.set_material(0, M)
    mesh.set_editor_property("positive_bounds_extension", unreal.Vector(0, 0, 60))
    mesh.set_editor_property("negative_bounds_extension", unreal.Vector(0, 0, 60))
    eal.save_loaded_asset(mesh)
    if not levels.load_level(MAPA):
        raise RuntimeError("no abre " + MAPA)
    viejo = None
    for a in actors.get_all_level_actors():
        if "MMAGUA" in [str(t) for t in a.tags]:
            actors.destroy_actor(a)
        elif a.get_actor_label() == "P4_Mar":
            viejo = a
    if not viejo:
        raise RuntimeError("no esta P4_Mar en " + MAPA + " (correr antes 03_ue.py)")
    viejo.set_actor_hidden_in_game(True)
    c = viejo.static_mesh_component
    c.set_editor_property("visible", False)
    c.set_editor_property("cast_shadow", False)
    c.set_editor_property("affect_distance_field_lighting", False)
    a = actor(mesh, "AGUA_Mar", "P4/Veracruz", viejo.get_actor_location() * 1.0)
    c = a.static_mesh_component
    c.set_editor_property("cast_shadow", False)
    c.set_editor_property("affect_distance_field_lighting", False)
    c.set_collision_profile_name("NoCollision")      # la colision sigue siendo la del mar anterior
    levels.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LISTO AGUA", viejo.get_actor_location())


try:
    main_agua()
except Exception:
    import traceback
    log("FALLO", traceback.format_exc())

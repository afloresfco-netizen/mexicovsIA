"""Calle completa en el primer tramo de CDMX al salir de Polanco: banqueta, guarnicion, fachadas pegadas a la calle,
bardas en los huecos, postes con cables, arboles y puestos. Idempotente (etiqueta MMP6). Se corre despues de 06_ue.py."""
import json, math, os, random
import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
src = open(HERE + "/03_ue.py", encoding="utf-8").read()
exec(src[:src.rindex("\ntry:\n    main4()")], globals())
TAG4 = TAG = "MMP6"
FUE = HERE + "/fuentes"
XA, XB = -1296.0, -700.0                       # metros; Polanco termina en x=-1306
HALF = 8.0                                     # media calzada urbana
RNG = random.Random(61)
MUNDO = json.load(open(HERE + "/../MundoAbierto/data/mundo.json", encoding="utf-8"))
ROAD = [p[:2] for p in MUNDO["rutas"][0]["p"]]
SPUR = [p[:2] for p in MUNDO["rutas"][1]["p"]]
S = [0.0]
for a, b in zip(ROAD, ROAD[1:]):
    S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
SA = next(S[i] for i, p in enumerate(ROAD) if p[0] >= XA)
SB = next(S[i] for i, p in enumerate(ROAD) if p[0] >= XB)
SIZES = {"S": (10, 10), "M": (14, 12), "L": (17, 15)}


def punto(s):
    """punto del eje, tangente y normal izquierda a la distancia s"""
    i = 1
    while i < len(S) - 1 and S[i] < s:
        i += 1
    a, b = ROAD[i - 1], ROAD[i]
    k = (s - S[i - 1]) / max(S[i] - S[i - 1], 0.01)
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), t, (-t[1], t[0])


def off(s, side, d):
    p, t, n = punto(s)
    return (p[0] + n[0] * side * d, p[1] + n[1] * side * d), t, n


def clear(p, d):
    return all((p[0] - a) ** 2 + (p[1] - b) ** 2 > d * d for a, b in SPUR)


def clear_road(p, d):
    return all((p[0] - a) ** 2 + (p[1] - b) ** 2 > d * d for a, b in ROAD)


def xf(p, z, yaw, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(location=V(p[0], p[1], z), rotation=R(yaw), scale=unreal.Vector(sx, sy, sz))


def yaw_of(t):
    return math.degrees(math.atan2(t[1], t[0]))


def world_mat(name, tex, metros, tint=(1, 1, 1)):
    """textura proyectada desde arriba, sin estirarse con la escala de la pieza"""
    def build(m):
        wp = node(m, unreal.MaterialExpressionWorldPosition, -1100, 0)
        uv = custom(m, "return P.xy / %f;" % (metros * 100.0), [("P", wp)])
        uv.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
        s = node(m, unreal.MaterialExpressionTextureSample, -600, 0, texture=tex)
        mel.connect_material_expressions(uv, "", s, "UVs")
        k = node(m, unreal.MaterialExpressionConstant3Vector, -600, -200, constant=unreal.LinearColor(*tint, 1.0))
        mul = node(m, unreal.MaterialExpressionMultiply, -300, -80)
        mel.connect_material_expressions(s, "RGB", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
        const(m, 0.9, 300, unreal.MaterialProperty.MP_ROUGHNESS)
    return material(name, build)


def calle():
    cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    slot = slots(cube)[0]
    pk = "/Game/World/Polanco/Textures/"
    piso = world_mat("M_P6_Banqueta", eal.load_asset(pk + "T_PK_Concreto_BaseColor"), 2.0, (0.85, 0.82, 0.78))
    guarn = world_mat("M_P6_Guarnicion", eal.load_asset(pk + "T_PK_Concreto_BaseColor"), 1.0, (1.15, 1.12, 1.05))
    losa, borde = [], []
    s = SA
    while s < SB:
        for side in (-1, 1):
            p, t, _ = off(s + 2, side, HALF + 2.45)
            losa.append(xf(p, 0.03, yaw_of(t), 4.15, 4.5, 0.24))          # tope a 0.15 m
            p, t, _ = off(s + 2, side, HALF + 0.11)
            borde.append(xf(p, 0.05, yaw_of(t), 4.12, 0.22, 0.24))        # tope a 0.17 m
        s += 4.0
    group("P6_Banqueta", "P6/Calle", cube, losa, 60000, True, {slot: piso}, shadow=False)
    group("P6_Guarnicion", "P6/Calle", cube, borde, 60000, True, {slot: guarn}, shadow=False)


def fachadas():
    d = DST + "/Edificios/"
    tintes = {k: eal.load_asset(DST + "/Materials/M_P4_Aplanado_" + k) for k in ("crema", "ocre", "azul", "coral", "rojo", "turquesa")}
    for k in list(tintes):
        if not tintes[k]:
            tintes.pop(k)
    by, huecos = {}, []
    for side in (-1, 1):
        s = SA + 4
        while s < SB - 4:
            size = RNG.choices(["S", "M", "L"], [5, 4, 1])[0]
            fx, fy = SIZES[size]
            p, t, n = off(s + fx / 2, side, HALF + 4.5 + fy / 2)
            if RNG.random() < 0.14 or not clear(p, fy) or not clear_road(p, HALF + 4.0 + fy / 2 - 1.0):
                huecos.append((side, s, s + fx * 0.6))                    # terreno bardeado
                s += fx * 0.6
                continue
            fam = RNG.choice(["Comercio", "Comercio", "Depa70", "Vecindad", "Oficina", "Condominio"])
            pisos = RNG.randint(1, 5)
            tint = RNG.choice(sorted(tintes) or [""])
            face = (-side * n[0], -side * n[1])
            yaw = math.degrees(math.atan2(face[0], -face[1]))
            parts = [("PB", 0.0)] + [("PisoA" if k % 2 == 0 else "PisoB", 3.2 * (k + 1)) for k in range(pisos)] + [("Azotea", 3.2 * (pisos + 1))]
            for part, dz in parts:
                name = "SM_Ed_%s_%s_%s" % (fam, size, part)
                by.setdefault((name, tint), []).append(xf(p, 0.12 + dz, yaw))
            s += fx + 0.15
    for i, ((name, tint), lst) in enumerate(sorted(by.items())):
        mesh = eal.load_asset(d + name)
        if not mesh:
            log("falta", name)
            continue
        over = {"M_MA_Muro_Aplanado": tintes[tint]} if tint and "M_MA_Muro_Aplanado" in slots(mesh) else None
        group("P6_%s_%d" % (name[6:], i), "P6/Fachadas", mesh, lst, 150000, True, over)
    log("fachadas", len(by), "huecos", len(huecos))
    return huecos


def mueblar(huecos):
    lote = FUE + "/lote_01"

    def imp(name):
        import_files([lote + "/mallas/" + name + ".fbx"], DST + "/Calle", fbx_options())
        return eal.load_asset(DST + "/Calle/" + name)

    ladrillo = eal.load_asset(DST + "/Materials/M_P4_Ladrillo")            # ya existe; el de lote_01 no esta descargado
    madera = eal.load_asset("/Game/World/MundoAbierto/Materials/M_MA_Tierra")
    barda = imp("SM_barda_block")
    import_files([FUE + "/heroe_caseta/mallas/SM_Poste_Madera.fbx"], DST + "/Calle", fbx_options())
    poste = eal.load_asset(DST + "/Calle/SM_Poste_Madera")
    if not barda or not poste:
        raise RuntimeError("no se importo barda o poste")
    for m, mat in ((barda, ladrillo), (poste, madera)):
        for i in range(len(slots(m))):
            m.set_material(i, mat)
    lst = []
    for side, a, b in huecos:
        s = a
        while s < b:
            p, t, _ = off(s, side, HALF + 4.8)
            lst.append(xf(p, 0.12, yaw_of(t)))
            s += 3.0
    group("P6_Bardas", "P6/Calle", barda, lst, 60000, True)
    bb = poste.get_bounding_box()
    alto = 8.0 * 100.0 / max(bb.max.z - bb.min.z, 1.0)               # poste de 8 m
    lst, s = [], SA + 6
    while s < SB - 20:
        a, t, _ = off(s, 1, HALF + 0.55)
        lst.append(xf(a, 0.15 - bb.min.z * alto / 100.0, yaw_of(t), 1.0, 1.0, alto))
        s += 20.0
    group("P6_Postes", "P6/Calle", poste, lst, 80000, False)

    def fit(path, height):
        m = eal.load_asset(path)
        if not m:
            return None
        bb = m.get_bounding_box()
        k = height * 100.0 / max(bb.max.z - bb.min.z, 1.0)
        return m, k, -bb.min.z * k / 100.0

    def sembrar(label, items, ss, side, d, cull):
        by = {}
        for n, s in enumerate(ss):
            it = items[n % len(items)]
            p, t, nn = off(s, side, d)
            face = (-side * nn[0], -side * nn[1])
            by.setdefault(n % len(items), []).append(
                xf(p, 0.15 + it[2], math.degrees(math.atan2(face[0], -face[1])), it[1], it[1], it[1]))
        for j, l in by.items():
            group("%s_%d_%d" % (label, side, j), "P6/Calle", items[j][0], l, cull, False)

    arb = "/Game/World/CentroBlock/Arboles/SM_Arbol_%s_Hojas"
    arboles = [x for x in (fit(arb % "Jacaranda", 7.5), fit(arb % "Ficus", 6.5), fit(arb % "Fresno", 7.5)) if x]
    puestos = [x for x in (fit("/Game/World/PropsMX/%s/SM_%s/StaticMeshes/SM_%s" % (n, n, n), 2.45)
                           for n in ("PuestoTacos", "PuestoJugos", "PuestoQuesadillas")) if x]
    for side in (-1, 1):
        ss = [SA + 10 + 13.0 * i + (5 if side > 0 else 0) for i in range(int((SB - SA - 20) / 13))]
        if arboles:
            sembrar("P6_Arboles", arboles, ss, side, HALF + 1.5, 90000)
        if puestos:
            sembrar("P6_Puestos", puestos, [SA + 40 + 85.0 * i + (38 if side > 0 else 0) for i in range(7)
                                            if SA + 78 + 85.0 * i < SB], side, HALF + 3.3, 40000)
    log("arboles", len(arboles), "puestos", len(puestos))


def main6():
    if not levels.load_level(MAP + "_P4"):
        raise RuntimeError("primero corre 03_ue.py")
    for a in actors.get_all_level_actors():
        if TAG4 in [str(t) for t in a.tags]:
            actors.destroy_actor(a)
    log("tramo", round(SA), "a", round(SB))
    calle()
    mueblar(fachadas())
    levels.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LISTO P6")


main6()

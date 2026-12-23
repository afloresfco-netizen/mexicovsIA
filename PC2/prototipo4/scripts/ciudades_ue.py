"""Ciudades junto a la ruta (CDMX alrededor del Angel, Puebla y Veracruz): suelo, banquetas, calles interiores,
fachadas pegadas a la calle, plantas bajas, mobiliario, puestos, arboles, coches estacionados y gente.
Todo con piezas que ya existen. Etiqueta MMCIU; se puede repetir. Correr despues de 03_ue.py, 06_ue.py, 07_ue.py
y monumentos_ue.py:
  UnrealEditor-Cmd <uproject> -run=pythonscript -script=<ruta>/ciudades_ue.py -AllowCommandletRendering
Mapa: variable MMCIU_MAPA (la laptop usa /Game/World/Maps/L_MundoAbierto)."""
import json, math, os, random
import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
src = open(HERE + "/03_ue.py", encoding="utf-8").read()
exec(src[:src.rindex("\ntry:\n    main4()")], globals())
TAG = TAG4 = "MMCIU"
FUE = HERE + "/fuentes"
MAPA = os.environ.get("MMCIU_MAPA", "/Game/World/Maps/L_MundoAbierto_P4")
KIT = "/Game/World/Prototipo4"
RNG = random.Random(2412)
HALF = 8.0                       # media calzada urbana
ACERA = 12.9                     # fin de la banqueta y frente de las fachadas
FONDO = 50.0                     # hasta donde se quitan los edificios viejos
SIZES = {"S": (10, 10), "M": (14, 12), "L": (17, 15)}
MUNDO = json.load(open(HERE + "/../MundoAbierto/data/mundo.json", encoding="utf-8"))
ROUTE = MUNDO["rutas"][0]["p"] + P["ramal"]["p"]
KIND = MUNDO["rutas"][0]["tipo"] + P["ramal"]["tipo"]
S = [0.0]
for _a, _b in zip(ROUTE, ROUTE[1:]):
    S.append(S[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))

ZONAS = {   # nombre: (x0, x1, familias, pisos, tintes)
    "cdmx_poniente": (-700, -185, ["Comercio", "Comercio", "Depa70", "Vecindad", "Oficina", "Condominio"], (1, 5),
                      ["crema", "ocre", "azul", "coral", "rojo", "turquesa"]),
    "cdmx": (205, 2200, ["Comercio", "Comercio", "Depa70", "Vecindad", "Oficina", "Condominio"], (1, 5),
             ["crema", "ocre", "azul", "coral", "rojo", "turquesa"]),
    "puebla": (23330, 25380, ["Vecindad", "Vecindad", "Comercio"], (1, 2), ["ocre", "rojo", "crema", "azul", "coral"]),
    "veracruz": (33720, 34335, ["Vecindad", "Comercio", "Comercio"], (1, 2), ["crema", "turquesa", "coral", "azul"]),
}
ANGEL = (700.0, -126.5)
GLORIETA = 27.5
PLAZA_ANGEL = 55.0
CHOLULA = (23185.0, -9977.0)
TACOS = [t["p"] for t in P["tacos"]]
CUBE = None


# ------------------------------------------------------------------ geometria del camino
def punto(s):
    """punto del eje (x, y, z), tangente unitaria, normal izquierda y pendiente en grados"""
    lo, hi = 1, len(S) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if S[m] < s:
            lo = m + 1
        else:
            hi = m
    a, b = ROUTE[lo - 1], ROUTE[lo]
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    k = min(max((s - S[lo - 1]) / L, 0.0), 1.0)
    t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    return ([a[i] + (b[i] - a[i]) * k for i in range(3)], t, (-t[1], t[0]), math.degrees(math.atan2(b[2] - a[2], L)))


def off(s, side, d):
    p, t, n, pend = punto(s)
    return (p[0] + n[0] * side * d, p[1] + n[1] * side * d, p[2]), t, (side * n[0], side * n[1]), pend


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


EJE = {}                         # celdas de 20 m con puntos del eje cada 2 m (todo el camino y el ramal)


def indexar():
    pts = []
    s = 0.0
    while s < S[-1]:
        pts.append(punto(s)[0])
        s += 2.0
    pts += [p[:3] for p in MUNDO["rutas"][1]["p"]]
    for p in pts:
        EJE.setdefault((int(p[0] // 20), int(p[1] // 20)), []).append((p[0], p[1]))


def al_eje(x, y, tope=60.0):
    """distancia al camino mas cercano, hasta tope"""
    r, best = int(tope // 20) + 1, tope
    cx, cy = int(x // 20), int(y // 20)
    for i in range(cx - r, cx + r + 1):
        for j in range(cy - r, cy + r + 1):
            for q in EJE.get((i, j), ()):
                best = min(best, math.hypot(q[0] - x, q[1] - y))
    return best


def yaw_de(t):
    return math.degrees(math.atan2(t[1], t[0]))


def mira(face):
    """yaw para una pieza hecha en Blender con el frente en -Y"""
    return math.degrees(math.atan2(face[0], -face[1]))


def xf(p, z, yaw, sx=1.0, sy=1.0, sz=1.0, pitch=0.0):
    return unreal.Transform(location=V(p[0], p[1], z), rotation=unreal.Rotator(roll=0, pitch=pitch, yaw=-yaw),
                            scale=unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ lotes de instancias
LOTES = {}                       # (zona, nombre) -> [mesh, [transform], cull, colision, material, sombra]


def pon(zona, nombre, mesh, t, cull=60000, col=False, mats=None, sombra=True):
    if not mesh:
        return
    key = (zona, nombre, int(t.translation.x // 60000))
    LOTES.setdefault(key, [mesh, [], cull, col, mats, sombra])[1].append(t)


def vaciar():
    n = 0
    for (zona, nombre, i), (mesh, lst, cull, col, mats, sombra) in sorted(LOTES.items(), key=lambda kv: str(kv[0])):
        group("CIU_%s_%s_%d" % (zona, nombre, i), "Ciudades/" + zona, mesh, lst, cull, col, mats, shadow=sombra)
        n += len(lst)
    log("instancias", n, "grupos", len(LOTES))


def world_mat(name, tex, metros, tint=(1, 1, 1), rough=0.9):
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
        const(m, rough, 300, unreal.MaterialProperty.MP_ROUGHNESS)
    return material(name, build)


def liso(name, rgb, rough=0.7):
    def build(m):
        c = node(m, unreal.MaterialExpressionConstant3Vector, -500, 0, constant=unreal.LinearColor(*rgb, 1.0))
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        const(m, rough, 200, unreal.MaterialProperty.MP_ROUGHNESS)
    return material(name, build)


def fit(path, height):
    """(mesh, escala, levante) para que mida height metros y apoye en el piso"""
    m = eal.load_asset(path)
    if not m:
        log("falta", path)
        return None
    b = m.get_bounding_box()
    k = height * 100.0 / max(b.max.z - b.min.z, 1.0)
    return m, k, -b.min.z * k / 100.0


def mueble(zona, nombre, it, p, z, yaw, cull=12000, col=False):
    if it:
        m, k, lift = it
        pon(zona, nombre, m, xf(p, z + lift, yaw, k, k, k), cull, col)


# ------------------------------------------------------------------ piezas que ya existen
def cargar():
    global CUBE
    CUBE = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    A = {}
    pk = "/Game/World/Polanco/Textures/"
    concreto = eal.load_asset(pk + "T_PK_Concreto_BaseColor")
    cantera = eal.load_asset(KIT + "/Textures/T_muro_cantera_calida_cc0_BC") or \
        texture(FUE + "/lote_03/fachadas_superficies/muros/T_muro_cantera_calida_cc0_BC.png")
    A["banqueta"] = world_mat("M_CIU_Banqueta", concreto, 2.0, (0.85, 0.82, 0.78))
    A["guarnicion"] = world_mat("M_CIU_Guarnicion", concreto, 1.0, (1.15, 1.10, 0.75))
    A["patio_cdmx"] = world_mat("M_CIU_Patio", concreto, 3.5, (0.50, 0.48, 0.46))
    A["patio_cdmx_poniente"] = A["patio_cdmx"]
    A["patio_puebla"] = world_mat("M_CIU_Adoquin", cantera, 2.5, (0.62, 0.52, 0.44))
    A["patio_veracruz"] = world_mat("M_CIU_Cantera", cantera, 3.0, (0.95, 0.88, 0.74))
    A["asfalto"] = eal.load_asset("/Game/World/MundoAbierto/Materials/M_MA_Asfalto")
    A["blanco"] = eal.load_asset("/Game/World/MundoAbierto/Materials/M_MA_Blanco")
    A["toldos"] = [liso("M_CIU_Toldo%d" % i, c) for i, c in enumerate(
        ((.45, .02, .02), (.02, .12, .40), (.01, .20, .08), (.80, .42, .02), (.70, .68, .62), (.55, .03, .22)))]
    A["tintes"] = {k: eal.load_asset(KIT + "/Materials/M_P4_Aplanado_" + k) for k in ("crema", "ocre", "azul", "coral", "rojo", "turquesa")}
    A["ed"] = {}
    for fam in ("Comercio", "Depa70", "Vecindad", "Oficina", "Condominio"):
        for size in SIZES:
            for part in ("PB", "PisoA", "PisoB", "Azotea"):
                A["ed"][(fam, size, part)] = eal.load_asset(KIT + "/Edificios/SM_Ed_%s_%s_%s" % (fam, size, part))
    mx = "/Game/World/PropsMX/%s/SM_%s/StaticMeshes/SM_%s"
    alto = {"PuestoTacos": 2.45, "PuestoJugos": 2.4, "PuestoQuesadillas": 2.4, "PuestoTianguis": 2.6, "CarritoElotes": 1.6,
            "CarritoTamales": 1.55, "CarritoCamotes": 1.7, "KioscoPeriodicos": 2.6, "BoteBasuraCDMX": 1.05, "Garrafon": .5,
            "CilindroGas": 1.2, "SillasMesaPlastico": .95, "SillaBolero": 1.9}
    A["mx"] = {n: fit(mx % (n, n, n), h) for n, h in alto.items()}
    fk = "/Game/World/FacadeKit/SM_"
    A["fk"] = {n: fit(fk + n, h) for n, h in (("Farol_Poste", 4.6), ("Balcon_Colonial", 1.3), ("Puerta_Colonial", 2.9),
                                             ("Ventana_Reja", 1.6), ("Cantina_Entrada", 3.15), ("Minisplit_Cables", .75),
                                             ("Puesto_Periodicos", 2.3))}
    arb = "/Game/World/CentroBlock/Arboles/SM_Arbol_%s_Hojas"
    pka = "/Game/World/Polanco/Meshes/Arboles/SM_PK_Arbol_%s"
    for k in ("Jacaranda", "Ficus"):          # a escala 1 ya miden bien (su caja viene en otra unidad)
        m = eal.load_asset(pka % k)
        A[k.lower()] = (m, 1.0, 0.0) if m else None
    A["fresno"] = fit(arb % "Fresno", 7.5)
    A["palma"] = eal.load_asset(KIT + "/Meshes/SM_P4_Palma")
    return A


# ------------------------------------------------------------------ quitar lo que sustituimos
def despejar_zonas():
    quitadas, otras = {}, {}
    for a in actors.get_all_level_actors():
        tags = [str(t) for t in a.tags]
        if TAG4 in tags or "MMMON" in tags:
            continue
        folder = str(a.get_folder_path())
        label = a.get_actor_label()
        edif = "P4/Edificios" in folder or label.startswith("Casas")
        verde = "P4/Arboles" in folder or "P4/Puestos" in folder or any(k in label for k in ("Arbol", "Nopal", "Maguey", "Pino", "Zacate", "Milpa", "Mogote", "Pasto", "Matorral", "Mata_"))
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for _ in range(8):
                dentro = []
                for i in range(c.get_instance_count()):
                    loc = c.get_instance_transform(i, world_space=True).translation
                    x, y = loc.x / 100.0, -loc.y / 100.0
                    if not any(z[0] - 15 <= x <= z[1] + 15 for z in ZONAS.values()):
                        continue
                    d = al_eje(x, y)
                    if (edif or verde) and d < FONDO:
                        dentro.append(i)
                    elif d < 30:
                        otras[folder + "|" + label[:18]] = otras.get(folder + "|" + label[:18], 0) + 1
                if not dentro:
                    break
                c.modify()
                for i in reversed(dentro):
                    c.remove_instance(i)
                quitadas[folder] = quitadas.get(folder, 0) + len(dentro)
    log("instancias quitadas", quitadas)
    log("quedan cerca del camino", dict(sorted(otras.items(), key=lambda kv: -kv[1])[:25]))


# ------------------------------------------------------------------ suelo, banquetas y calles
def tramo(x0, x1):
    idx = [i for i, p in enumerate(ROUTE) if x0 <= p[0] <= x1 and KIND[i] == "urbana"]
    return (S[idx[0]], S[idx[-1]]) if idx else None


def cruces(sa, sb):
    """[(s, lado)] de las calles interiores"""
    out, s, i = [], sa + 45.0, 0
    while s < sb - 45.0:
        for side in (-1, 1):
            cerca = off(s, side, 30)[0]
            if dist(cerca, ANGEL) > PLAZA_ANGEL + 12 and dist(cerca, CHOLULA) > 135:
                if all(al_eje(*off(s, side, d)[0][:2]) > d - 6 for d in (30, 45, 58)):     # no se cruza con otro camino
                    out.append((s, side))
        s += 88.0 + (i % 3) * 9
        i += 1
    return out


def placa(zona, nombre, c, z, yaw, largo, ancho, alto, mat, tope, pitch=0.0, cull=90000, col=True):
    """losa con la cara de arriba a la altura tope"""
    pon(zona, nombre, CUBE, xf(c, z + tope - alto / 2, yaw, largo, ancho, alto, pitch), cull, col, {SLOT: mat}, False)


def suelo(zona, A, sa, sb, calles):
    s = sa
    while s < sb:
        for side in (-1, 1):
            # banqueta y guarnicion (cortadas en las bocacalles)
            boca = any(cl == side and abs(s + 2 - cs) < 5.0 for cs, cl in calles)
            p, t, _, pend = off(s + 2, side, (HALF + ACERA) / 2)
            if not boca and dist(p, ANGEL) > GLORIETA and dist(p, CHOLULA) > 118:
                placa(zona, "banqueta", p, p[2], yaw_de(t), 4.2, ACERA - HALF, .5, A["banqueta"], .15, pend)
                q = off(s + 2, side, HALF + .11)[0]
                placa(zona, "guarnicion", q, q[2], yaw_de(t), 4.18, .22, .5, A["guarnicion"], .17, pend)
            # patio de fondo en dos franjas para que las curvas no abran huecos
            for k, (d0, d1) in enumerate(((ACERA - .1, 33.0), (32.8, 56.0), (55.8, 80.0))):
                p, t, _, pend = off(s + 2, side, (d0 + d1) / 2)
                if al_eje(p[0], p[1]) > (d0 + d1) / 2 - (d1 - d0) / 2 + 1.0 and dist(p, CHOLULA) > 125:
                    placa(zona, "patio", p, p[2], yaw_de(t), 5.2, d1 - d0, .6, A["patio_" + zona], -.03 - .004 * k, pend)
        s += 4.0


def calles_interiores(zona, A, calles):
    for cs, side in calles:
        p0, t, n, _ = off(cs, side, 0)
        yaw = yaw_de(n)
        for d in range(8, 58, 5):
            c = (p0[0] + n[0] * (d + 2.5), p0[1] + n[1] * (d + 2.5))
            placa(zona, "calle", c, p0[2], yaw, 5.05, 8.0, .6, A["asfalto"], .012)
            if d % 10 == 8:
                placa(zona, "rayas", c, p0[2], yaw, 2.4, .14, .6, A["blanco"], .016, col=False)
            for lado in (-1, 1):
                if d >= ACERA - 1:
                    q = (c[0] + t[0] * lado * 5.4, c[1] + t[1] * lado * 5.4)
                    placa(zona, "banqueta", q, p0[2], yaw, 5.05, 2.8, .5, A["banqueta"], .15)
        for k in range(6):                                                                   # paso de cebra
            c = (p0[0] + n[0] * 10.4 + t[0] * (k * 1.3 - 3.25), p0[1] + n[1] * 10.4 + t[1] * (k * 1.3 - 3.25))
            placa(zona, "rayas", c, p0[2], yaw, 3.0, .55, .6, A["blanco"], .018, col=False)


# ------------------------------------------------------------------ edificios
def edificio(zona, A, c, z, face, fam, size, pisos, tint, cull=200000):
    yaw = mira(face)
    for part, dz in [("PB", 0.0)] + [("PisoA" if k % 2 == 0 else "PisoB", 3.2 * (k + 1)) for k in range(pisos)] + [("Azotea", 3.2 * (pisos + 1))]:
        m = A["ed"].get((fam, size, part))
        if not m:
            continue
        mat = A["tintes"].get(tint)
        over = {"M_MA_Muro_Aplanado": mat} if mat and "M_MA_Muro_Aplanado" in slots(m) else None
        pon(zona, "Ed_%s_%s_%s_%s" % (fam, size, part, tint if over else ""), m, xf(c, z + dz, yaw), cull, True, over)


def vestir_fachada(zona, A, p, z, face, ancho, pisos, colonial):
    """p = centro del frente; u corre a lo largo de la fachada; todo pegado o justo delante del muro"""
    u = (-face[1], face[0])

    def en(du, sale):
        return (p[0] + u[0] * du + face[0] * sale, p[1] + u[1] * du + face[1] * sale)

    yaw = mira(face)
    fk = A["fk"]
    r = RNG.random()
    if r < (0.35 if colonial else 0.55):                                                      # toldo de tienda
        w = min(RNG.uniform(3.0, 6.0), ancho - 1.0)
        c = en(RNG.uniform(-1, 1) * (ancho - w) / 2, .65)
        mat = RNG.choice(A["toldos"])
        pon(zona, "toldo%d" % A["toldos"].index(mat), CUBE,
            unreal.Transform(location=V(c[0], c[1], z + 2.75), rotation=unreal.MathLibrary.make_rot_from_xz(
                unreal.Vector(u[0], -u[1], 0), unreal.Vector(face[0] * .28, -face[1] * .28, 1.0)),
                scale=unreal.Vector(w, 1.35, .07)), 30000, False, {SLOT: mat})
    if colonial:
        for k, du in enumerate((-ancho / 2 + 2.2, ancho / 2 - 2.2)):
            if pisos >= 1 and RNG.random() < .8:
                mueble(zona, "balcon", fk["Balcon_Colonial"], en(du, .02), z + 3.2, yaw, 18000)
            if RNG.random() < .35:
                mueble(zona, "puerta" if k else "ventana", fk["Puerta_Colonial" if k else "Ventana_Reja"],
                       en(du, .02), z + (0 if k else .9), yaw, 14000)
    else:
        if RNG.random() < .12:
            mueble(zona, "cantina", fk["Cantina_Entrada"], en(RNG.uniform(-2, 2), .02), z, yaw, 14000)
        for _ in range(RNG.randint(0, 2)):
            if pisos >= 1:
                mueble(zona, "minisplit", fk["Minisplit_Cables"], en(RNG.uniform(-ancho / 2 + 1, ancho / 2 - 1), .02),
                       z + 3.2 * RNG.randint(1, pisos) + .3, yaw, 9000)
    mx = A["mx"]
    for _ in range(RNG.randint(1, 2)):                                                        # cosas arrimadas al muro
        n, c = RNG.choice((("Garrafon", .35), ("CilindroGas", .4), ("SillasMesaPlastico", .75), ("BoteBasuraCDMX", .45)))
        mueble(zona, n, mx[n], en(RNG.uniform(-ancho / 2 + 1, ancho / 2 - 1), c), z + .15, yaw + RNG.uniform(-20, 20), 6000)


def fila(zona, A, sa, sb, calles, cfg):
    """primera fila pegada a la banqueta y segunda fila detras"""
    x0, x1, fams, (p0, p1), tints = cfg
    colonial = zona in ("puebla", "veracruz")
    n = 0
    for side in (-1, 1):
        for primera, frente in ((True, ACERA), (False, 33.0)):
            s = sa + (0 if primera else 7)
            while s < sb:
                size = RNG.choices(["S", "M", "L"], [5, 4, 1])[0]
                fx, fy = SIZES[size]
                corte = [cs for cs, cl in calles if cl == side and cs - 8.0 - fx < s < cs + 8.0]
                if corte:
                    s = corte[0] + 8.0
                    continue
                c, t, fuera, _ = off(s + fx / 2, side, frente + fy / 2)
                face = (-fuera[0], -fuera[1])
                if (dist(c, ANGEL) < PLAZA_ANGEL or dist(c, CHOLULA) < 135 or al_eje(c[0], c[1]) < frente + fy / 2 - 1.6):
                    s += 5.0
                    continue
                pisos = RNG.randint(p0, p1) + (0 if primera or colonial else 2)
                edificio(zona, A, c, c[2] + .10, face, RNG.choice(fams), size, pisos, RNG.choice(tints), 200000 if primera else 130000)
                n += 1
                if primera:
                    vestir_fachada(zona, A, (c[0] + face[0] * fy / 2, c[1] + face[1] * fy / 2), c[2], face, fx, pisos, colonial)
                s += fx + .15
    for cs, side in calles:                                                                   # fachadas de las calles interiores
        p, t, nn, _ = off(cs, side, 0)
        for lado in (-1, 1):
            d = 30.0
            while d < 56.0:
                size = RNG.choice(["S", "S", "M"])
                fx, fy = SIZES[size]
                c = (p[0] + nn[0] * (d + fx / 2) + t[0] * lado * (6.9 + fy / 2), p[1] + nn[1] * (d + fx / 2) + t[1] * lado * (6.9 + fy / 2))
                face = (-t[0] * lado, -t[1] * lado)
                if al_eje(*c) > 28 and dist(c, CHOLULA) > 135:
                    pisos = RNG.randint(p0, p1)
                    edificio(zona, A, c, p[2] + .10, face, RNG.choice(fams), size, pisos, RNG.choice(tints), 130000)
                    n += 1
                    vestir_fachada(zona, A, (c[0] + face[0] * fy / 2, c[1] + face[1] * fy / 2), p[2], face, fx, pisos, colonial)
                d += fx + .15
    log(zona, "edificios", n, "calles", len(calles))


# ------------------------------------------------------------------ banqueta: arboles, faroles, puestos
def libre(p, r=9.0):
    return dist(p, ANGEL) > GLORIETA + 1 and dist(p, CHOLULA) > 120 and all(dist(p, q) > r for q in TACOS)


def mobiliario(zona, A, sa, sb, calles, gente):
    mx = A["mx"]
    arboles = {"puebla": ("fresno", "jacaranda", "fresno"), "veracruz": ("ficus",)}.get(zona, ("jacaranda", "ficus", "fresno"))
    puestos = ["PuestoTacos", "CarritoElotes", "PuestoJugos", "PuestoQuesadillas", "CarritoTamales", "PuestoTianguis",
               "CarritoCamotes", "KioscoPeriodicos"]
    n = 0
    for side in (-1, 1):
        s = sa + (6 if side > 0 else 2)
        i = 0
        while s < sb:
            boca = any(cl == side and abs(s - cs) < 7.0 for cs, cl in calles)
            if not boca:
                p, t, fuera, _ = off(s, side, HALF + .9)
                yaw = mira((-fuera[0], -fuera[1]))
                if libre(p):
                    if i % 4 == 2:
                        mueble(zona, "farol", A["fk"]["Farol_Poste"], p, p[2] + .15, yaw_de(t), 40000, True)
                    elif zona == "veracruz" and i % 2 == 0 and A["palma"]:
                        pon(zona, "palma", A["palma"], xf(p, p[2] - .05, RNG.uniform(0, 360), .8, .8, .8), 90000)
                    elif i % 2 == 0:
                        a = arboles[(i // 2) % len(arboles)]
                        mueble(zona, a, A[a], p, p[2] + .05, RNG.uniform(0, 360), 70000)
                if i % 7 == 3:
                    q, t, fuera, _ = off(s + 1.5, side, HALF + 1.35)
                    if libre(q):
                        nom = puestos[(n + (3 if side > 0 else 0)) % len(puestos)]
                        mueble(zona, nom, mx[nom], q, q[2] + .15, mira((-fuera[0], -fuera[1])) + 180, 30000, True)
                        g = off(s + 1.5, side, HALF + 3.6)[0]
                        gente.append((g, yaw_de((fuera[0] * -1, fuera[1] * -1)), "quieto"))
                        gente.append(((g[0] + t[0] * 1.1, g[1] + t[1] * 1.1, g[2]), yaw_de((-t[0], -t[1])), "quieto"))
                        n += 1
                if i % 11 == 5 and libre(p):
                    mueble(zona, "bote", mx["BoteBasuraCDMX"], off(s + 2, side, HALF + .7)[0], p[2] + .15, yaw, 9000)
                if i % 13 == 8:
                    q, t, fuera, _ = off(s, side, ACERA - .9)
                    if libre(q):
                        k = RNG.choice(("KioscoPeriodicos", "SillaBolero", "Puesto_Periodicos"))
                        it = mx.get(k) or A["fk"].get(k)
                        mueble(zona, k, it, q, q[2] + .15, mira((-fuera[0], -fuera[1])), 20000, True)
                if i % 5 == 1:                                                                # gente paseando
                    d = RNG.uniform(HALF + 2.0, ACERA - .8)
                    q, t, _, _ = off(s + RNG.uniform(-2, 2), side, d)
                    if libre(q, 4.0):
                        sent = RNG.choice((-1, 1))
                        gente.append((q, yaw_de((t[0] * sent, t[1] * sent)), "anda" if RNG.random() < .65 else "quieto"))
            s += 4.5
            i += 1
    log(zona, "puestos", n)


def coches(zona, A, calles):
    """estacionados en las calles interiores (en la avenida estorbarian al trafico)"""
    modelos = [("vehicle07_Car", "vehCar_vehicle07"), ("vehicle03_Car", "vehCar_vehicle03"), ("vehicle05_Car", "vehCar_vehicle05"),
               ("vehicle06_Car", "vehCar_vehicle06"), ("vehicle02_Car", "vehCar_vehicle02"), ("vehicle04_Truck", "vehTruck_vehicle04")]
    piezas = []
    for d, i in modelos:
        base = "/Game/CitySampleVehicles/%s/Mesh/" % d
        ms = [eal.load_asset(base + n) for n in ["SM_%s_No_Wheel" % i, "SM_All_Trans_" + i] +
              ["SM_Wheel_%s_%s" % (w, i) for w in ("Front_L", "Front_R", "Rear_L", "Rear_R")]]
        if ms[0]:
            piezas.append([m for m in ms if m])
    n = 0
    for cs, side in calles:
        p, t, nn, _ = off(cs, side, 0)
        for lado in (-1, 1):
            d = 17.0
            while d < 54.0:
                if RNG.random() < .5:
                    c = (p[0] + nn[0] * d + t[0] * lado * 2.9, p[1] + nn[1] * d + t[1] * lado * 2.9)
                    k = RNG.randrange(len(piezas))
                    for j, m in enumerate(piezas[k]):
                        pon(zona, "coche%d_%d" % (k, j), m, xf(c, p[2] + .012, yaw_de(nn) + (180 if lado > 0 else 0)), 30000, j == 0)
                    n += 1
                d += 6.4
    log(zona, "coches", n)


def plaza_angel(A, gente):
    """gente, puestos y arboles en la plaza, fuera de la glorieta"""
    mx = A["mx"]
    puestos = ["CarritoElotes", "PuestoJugos", "CarritoTamales", "CarritoCamotes", "KioscoPeriodicos", "PuestoTacos"]
    z = -0.03
    for i in range(-11, 12):                                            # pavimento de toda la plaza, sin pisar la avenida
        for j in range(-11, 12):
            c = (ANGEL[0] + i * 6.0, ANGEL[1] + j * 6.0)
            if dist(c, ANGEL) < 66.0 and al_eje(*c) > HALF + 5.0:
                placa("cdmx", "plaza", c, 0.0, 0.0, 6.05, 6.05, .6, A["banqueta"], -.022 - .002 * ((i + j) % 2))
    n = 0
    for k in range(36):
        a = math.tau * k / 36
        for r, que in ((31.0, "gente"), (37.0, "puesto" if k % 4 == 1 else "gente"), (46.0, "arbol")):
            x, y = ANGEL[0] + math.cos(a) * r, ANGEL[1] + math.sin(a) * r
            if al_eje(x, y) < ACERA + 1:
                continue
            hacia = (ANGEL[0] - x, ANGEL[1] - y)
            if que == "arbol":
                mueble("cdmx", "jacaranda", A["jacaranda"], (x, y), z, k * 47.0, 70000)
            elif que == "puesto":
                nom = puestos[n % len(puestos)]
                mueble("cdmx", nom, mx[nom], (x, y), z, mira(hacia) + 180, 30000, True)
                n += 1
            elif RNG.random() < .45:
                gente.append(((x + RNG.uniform(-2, 2), y + RNG.uniform(-2, 2), 0.0), RNG.uniform(0, 360),
                              "quieto" if RNG.random() < .7 else "anda"))


# ------------------------------------------------------------------ gente quieta (la que camina la pone el juego)
NOMBRES = ["Man1", "Man2", "Man3", "Woman1", "Woman2", "Chacal", "Montachoques", "Gotica", "Karen", "Homeless", "Marimbero"]
CARGADOS = {}


def carga_npc(nombre, clip):
    key = (nombre, clip)
    if key not in CARGADOS:
        d = "/Game/Characters/NPC/%s/" % nombre
        CARGADOS[key] = (eal.load_asset(d + "SK_" + nombre), eal.load_asset(d + "Anims/A_%s_%s" % (nombre, clip)))
    return CARGADOS[key]


def poblar(zona, gente):
    n = 0
    for p, rumbo, modo in gente:
        nombre = RNG.choice(NOMBRES if zona == "veracruz" else NOMBRES[:-1])
        if modo == "anda":
            clip = "Walk"
        else:
            clip = RNG.choice(["Idle", "Idle", "Phone", "Call"])
        mesh, anim = carga_npc(nombre, clip)
        if not anim:
            mesh, anim = carga_npc(nombre, "Idle")
        if not mesh or not anim:
            continue
        a = spawn(unreal.SkeletalMeshActor, V(p[0], p[1], p[2] + .15), "CIU_Gente_%s_%03d" % (zona, n), "Ciudades/%s/Gente" % zona,
                  unreal.Rotator(roll=0, pitch=0, yaw=-rumbo - 90.0))
        keep(a)
        c = a.skeletal_mesh_component
        c.set_skeletal_mesh_asset(mesh)
        c.override_animation_data(anim, True, True, RNG.random() * anim.get_play_length(), 1.0)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("visibility_based_anim_tick_option",
                              unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
        c.set_editor_property("ld_max_draw_distance", 9000.0)
        n += 1
    log(zona, "gente", n)


def main_ciu():
    global DST, SLOT
    DST = "/Game/World/Ciudades"
    if not levels.load_level(MAPA):
        raise RuntimeError("no abre " + MAPA)
    for a in actors.get_all_level_actors():
        if TAG4 in [str(t) for t in a.tags]:
            actors.destroy_actor(a)
    indexar()
    A = cargar()
    SLOT = slots(CUBE)[0]
    despejar_zonas()
    for zona, cfg in ZONAS.items():
        r = tramo(cfg[0], cfg[1])
        if not r:
            log(zona, "sin tramo urbano")
            continue
        sa, sb = r
        calles = cruces(sa, sb)
        gente = []
        suelo(zona, A, sa, sb, calles)
        calles_interiores(zona, A, calles)
        fila(zona, A, sa, sb, calles, cfg)
        mobiliario(zona, A, sa, sb, calles, gente)
        coches(zona, A, calles)
        if zona == "cdmx":
            plaza_angel(A, gente)
        poblar(zona, gente)
        log(zona, "tramo", round(sa), "a", round(sb))
    vaciar()
    levels.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LISTO CIUDADES")


try:
    main_ciu()
except Exception:
    import traceback
    log("FALLO", traceback.format_exc())

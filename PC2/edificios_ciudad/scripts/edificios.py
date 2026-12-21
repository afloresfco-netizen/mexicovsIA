"""Edificios modulares de ciudad (Claude B1, PC-2). blender -b --python edificios.py -- <salida_mallas>
6 familias x 3 plantas (S 10x10, M 14x12, L 17x15 m) x 4 modulos (PB, PisoA, PisoB, Azotea), 3.2 m por piso.
Pivote al centro de la base, frente hacia -Y, metros. La PB baja 1.2 m bajo el pivote para terreno inclinado."""
import sys, json, random, os
import bpy
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True)
H = 3.2; SK = -1.2; PLANTA = dict(S=(10, 10), M=(14, 12), L=(17, 15)); INFO = {}
# textura del muro -> metros por tile (u, v); v divide 3.2 exacto: no hay costura entre pisos
TILE = dict(Aplanado=(3.2, 3.2), Ladrillo=(1.6, .8), Concreto=(6.4, 3.2), Estuco_Descascarado=(3.2, 3.2), Estuco_Ladrillo=(3.2, 3.2), Cantera=(1.6, 1.6))
CEL = {k: i for i, k in enumerate("aluminio herreria tinaco_negro tinaco_beige varilla imper_rojo losa concreto puerta_verde puerta_cafe blanco gas zoclo cantera block toldo".split())}
Z = Vector((0, 0, 1))


class Pieza:
    def __init__(s, name, seed):
        s.name = name; s.v = []; s.f = []; s.uv = []; s.g = []; s.m = []; s.mats = []; s.r = random.Random(seed); s.off = s.r.random() * 6

    def q(s, pts, mat, uv=None, g=(0, 0, 0, 0), cell=None):
        i = len(s.v); n = len(pts); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i + n))); name = "M_MA_" + mat
        if name not in s.mats:
            s.mats.append(name)
        s.m.append(s.mats.index(name)); g = (tuple(g) + (0,) * n)[:n]
        if cell is not None:                                     # celda del atlas de detalle, a escala
            a = (Vector(pts[1]) - Vector(pts[0])).length; b = (Vector(pts[-1]) - Vector(pts[0])).length
            du, dv = min(.94, max(.05, a / 3)), min(.94, max(.05, b / 3)); u0 = .03 + s.r.random() * (.94 - du); v0 = .03 + s.r.random() * (.94 - dv)
            r, c = divmod(CEL[cell], 4)
            uv = [((c + u0 + x * du) / 4, 1 - (r + 1 - (v0 + y * dv)) / 4) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))[:n]]
        s.uv += uv; s.g += g

    def done(s):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f)
        for m in s.mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set("material_index", s.m); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", [c for t in s.uv for c in t])
        ca = me.color_attributes.new("Suciedad", 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set("color_srgb", [c for g in s.g for c in (g, g, g, 1)])
        me.validate(); ob = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/{s.name}.fbx", use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                                 axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='STRIP', colors_type='SRGB')
        me.calc_loop_triangles(); c = [v.co for v in me.vertices]
        INFO[s.name] = dict(tris=len(me.loop_triangles), min=[round(min(p[i] for p in c), 3) for i in range(3)], max=[round(max(p[i] for p in c), 3) for i in range(3)], ranuras=s.mats)
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)


class Cara:
    """Una fachada. Coordenadas locales: u = derecha vista desde fuera, d = hacia afuera, z = arriba."""
    def __init__(s, p, lado, W, D):
        s.p = p; s.L = W if lado in "FB" else D; prof = D if lado in "FB" else W
        s.n = Vector(dict(F=(0, -1, 0), B=(0, 1, 0), R=(1, 0, 0), L=(-1, 0, 0))[lado]); s.r = Vector(dict(F=(1, 0, 0), B=(-1, 0, 0), R=(0, 1, 0), L=(0, -1, 0))[lado])
        s.o = s.n * prof / 2; s.off = p.off + "FBRL".index(lado) * 1.37

    def P(s, u, d, z):
        return s.o + s.r * u + s.n * d + Z * z

    def uvm(s, mat, pts):
        t = TILE.get(mat[5:], (1.28, 1.28)); return [((a + s.off) / t[0], b / t[1]) for a, b in pts]

    def pared(s, mat, z0, z1, huecos=(), d=0, u0=None, u1=None, zoclo=0):
        """Pano con huecos recortados de verdad; pinta suciedad por vertice (bajo repisas, base y remate)."""
        a, b = -s.L / 2 if u0 is None else u0, s.L / 2 if u1 is None else u1
        us = sorted({a, b, *[h[i] for h in huecos for i in (0, 1)]}); zs = sorted({z0, z1, *([zoclo] if zoclo else []), *[h[i] for h in huecos for i in (2, 3)]})

        def mugre(u, z):
            g = .30 if z >= z1 - .01 else 0
            if z < .05 and z0 < 0:
                g = .75
            elif zoclo and z <= zoclo + .01:
                g = .35
            for h in huecos:
                if h[0] - .01 <= u <= h[1] + .01 and abs(z - h[2]) < .02 and z > .3:
                    g = max(g, .70)
            return g
        for i in range(len(us) - 1):
            for j in range(len(zs) - 1):
                x0, x1, y0, y1 = us[i], us[i + 1], zs[j], zs[j + 1]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                if any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in huecos):
                    continue
                pts = ((x0, y0), (x1, y0), (x1, y1), (x0, y1)); P3 = [s.P(x, d, y) for x, y in pts]; g = [mugre(*q) for q in pts]
                if zoclo and cy < zoclo:
                    s.p.q(P3, "Detalle", cell="zoclo", g=g)
                else:
                    s.p.q(P3, mat, s.uvm(mat, pts), g)

    def caja(s, u0, u1, d0, d1, z0, z1, mat="Detalle", cell="concreto", caras="FLRTB", g=.15):
        P = s.P; C = dict(F=((u0, d1, z0), (u1, d1, z0), (u1, d1, z1), (u0, d1, z1)), R=((u1, d1, z0), (u1, d0, z0), (u1, d0, z1), (u1, d1, z1)),
                          L=((u0, d0, z0), (u0, d1, z0), (u0, d1, z1), (u0, d0, z1)), T=((u0, d1, z1), (u1, d1, z1), (u1, d0, z1), (u0, d0, z1)),
                          B=((u0, d0, z0), (u1, d0, z0), (u1, d1, z0), (u0, d1, z0)), A=((u1, d0, z0), (u0, d0, z0), (u0, d0, z1), (u1, d0, z1)))
        for k in caras:
            c = C[k]; uv = None
            if mat != "Detalle":
                uv = s.uvm(mat, [((a if k in "FTBA" else b), (z if k not in "TB" else b)) for a, b, z in c])
            s.p.q([P(*q) for q in c], mat, uv, (g,) * 4, cell=cell if mat == "Detalle" else None)

    def hueco(s, h, prof, mat):
        u0, u1, z0, z1 = h; P = s.P; D = -prof; g = (.2, .5, .5, .2)
        for c, uv in ((((u0, 0, z0), (u0, D, z0), (u0, D, z1), (u0, 0, z1)), ((0, z0), (prof, z0), (prof, z1), (0, z1))), (((u1, D, z0), (u1, 0, z0), (u1, 0, z1), (u1, D, z1)), ((0, z0), (prof, z0), (prof, z1), (0, z1))),
                      (((u0, 0, z0), (u1, 0, z0), (u1, D, z0), (u0, D, z0)), ((u0, 0), (u1, 0), (u1, prof), (u0, prof))), (((u0, D, z1), (u1, D, z1), (u1, 0, z1), (u0, 0, z1)), ((u0, 0), (u1, 0), (u1, prof), (u0, prof)))):
            s.p.q([P(*q) for q in c], mat, s.uvm(mat, uv), g)

    def vidrio(s, u0, u1, d, z0, z1):
        r, c = divmod(s.p.r.randrange(16), 4); a = .012; e = 1 - a
        s.p.q([s.P(u0, d, z0), s.P(u1, d, z0), s.P(u1, d, z1), s.P(u0, d, z1)], "Ventana", [((c + x) / 4, 1 - (r + 1 - y) / 4) for x, y in ((a, a), (e, a), (e, e), (a, e))])

    def ventana(s, h, mat, prof=.18, hojas=2, marco="aluminio", repisa=True, dintel=None, ancho=.05, antep=0):
        u0, u1, z0, z1 = h; s.hueco(h, prof, mat); w = ancho; d = -prof + .05
        s.caja(u0, u1, d - .04, d, z1 - w, z1, cell=marco, caras="FB"); s.caja(u0, u1, d - .04, d, z0, z0 + w, cell=marco, caras="FT")
        s.caja(u0, u0 + w, d - .04, d, z0 + w, z1 - w, cell=marco, caras="FR"); s.caja(u1 - w, u1, d - .04, d, z0 + w, z1 - w, cell=marco, caras="FL")
        zz = z0
        if antep:
            s.caja(u0 + w, u1 - w, d - .04, d - .01, z0 + w, z0 + antep, cell="blanco", caras="F"); s.caja(u0 + w, u1 - w, d - .04, d, z0 + antep, z0 + antep + w, cell=marco, caras="FTB"); zz = z0 + antep
        for k in range(hojas):                                    # un vidrio (y un interior) por cada par de hojas
            a, b = u0 + (u1 - u0) * k / hojas, u0 + (u1 - u0) * (k + 1) / hojas
            if k:
                s.caja(a - w / 2, a + w / 2, d - .04, d, zz + w, z1 - w, cell=marco, caras="FLR")
            if k % 2 == 0:
                s.vidrio(a, min(u1, a + 2 * (b - a)), d - .035, zz, z1)
        if repisa:
            s.caja(u0 - .08, u1 + .08, 0, .07, z0 - .07, z0, g=.45)
        if dintel:
            s.caja(u0 - .16, u1 + .16, 0, .05, z1, z1 + .2, cell=dintel); s.caja(u0 - .16, u0, 0, .05, z0, z1, cell=dintel, caras="FLR"); s.caja(u1, u1 + .16, 0, .05, z0, z1, cell=dintel, caras="FLR")

    def reja(s, u0, u1, z0, z1, d=.07, paso=.16):
        for z in (z0 + .08, (z0 + z1) / 2, z1 - .08):
            s.caja(u0, u1, d - .015, d + .01, z - .015, z + .015, cell="herreria", caras="FTB")
        n = max(2, round((u1 - u0) / paso))
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n; s.caja(u - .009, u + .009, d - .009, d + .012, z0, z1, cell="herreria", caras="FLR")

    def balcon(s, u0, u1, z, sal=.9, losa="concreto", ciego=False):
        s.caja(u0, u1, 0, sal, z - .14, z, cell=losa, g=.4)
        if ciego:
            s.caja(u0, u1, sal - .1, sal, z, z + .95, "Muro_Aplanado", caras="FLRTA"); s.caja(u0, u0 + .1, 0, sal - .1, z, z + .95, "Muro_Aplanado", caras="LRT"); s.caja(u1 - .1, u1, 0, sal - .1, z, z + .95, "Muro_Aplanado", caras="LRT"); return
        s.caja(u0, u1, sal - .05, sal, z + .95, z + 1.0, cell="herreria"); s.caja(u0, u1, sal - .04, sal - .01, z + .08, z + .11, cell="herreria", caras="FTB")
        n = round((u1 - u0) / .15)
        for i in range(n + 1):
            u = u0 + .015 + (u1 - u0 - .03) * i / n; s.caja(u - .009, u + .009, sal - .035, sal - .015, z, z + .95, cell="herreria", caras="FLR")
        for u in (u0, u1 - .04):
            s.caja(u, u + .04, 0, sal, z + .95, z + 1.0, cell="herreria", caras="LRTB")
            for k in range(1, 5):
                e = sal * k / 5; s.caja(u + .01, u + .03, e - .01, e + .01, z, z + .95, cell="herreria", caras="FLRA")

    def cortina(s, h, mat):
        u0, u1, z0, z1 = h; s.hueco(h, .2, mat); d = -.16; P = [(u0, z0), (u1, z0), (u1, z1 - .3), (u0, z1 - .3)]
        s.p.q([s.P(a, d, b) for a, b in P], "Cortina", [((a + s.off) / 1.28, b / 1.28) for a, b in P], (.6, .6, .1, .1))
        s.caja(u0, u1, d, -.02, z1 - .3, z1, cell="aluminio", caras="FB"); s.caja(u0, u0 + .06, d, d + .06, z0, z1 - .3, cell="aluminio", caras="FR"); s.caja(u1 - .06, u1, d, d + .06, z0, z1 - .3, cell="aluminio", caras="FL")

    def puerta(s, h, mat, cell):
        u0, u1, z0, z1 = h; s.hueco(h, .2, mat); d = -.15; s.caja(u0, u1, d - .02, d, z0, z1, cell=cell, caras="F"); m = (u0 + u1) / 2
        for a, b in ((u0 + .08, m - .04), (m + .04, u1 - .08)):
            for c, e in ((z0 + .15, z0 + .95), (z0 + 1.1, z1 - .15)):
                s.caja(a, b, d, d + .025, c, e, cell=cell)
        s.caja(m + .05, m + .09, d, d + .07, z0 + 1.0, z0 + 1.15, cell="aluminio")

    def rotulo(s, u0, u1, z0, z1, d=.08, k=None):
        k = s.p.r.randrange(40) if k is None else k; r, c = divmod(k, 4); s.caja(u0, u1, 0, d, z0, z1, cell="aluminio", caras="LRTB")
        s.p.q([s.P(u0, d, z0), s.P(u1, d, z0), s.P(u1, d, z1), s.P(u0, d, z1)], "Rotulo_Ciudad", [((c + x) / 4, 1 - (r + 1 - y) / 16) for x, y in ((.004, .01), (.996, .01), (.996, .99), (.004, .99))])

    def minisplit(s, u, z):
        s.caja(u, u + .8, .04, .34, z, z + .55, cell="blanco"); s.caja(u + .1, u + .5, .34, .345, z + .08, z + .47, cell="herreria", caras="F"); s.caja(u + .7, u + .73, 0, .04, z - 1.2, z, cell="blanco", caras="FLR", g=.5)


def vanos(L, n, w, margen=.5):
    """Centros de n vanos repartidos en el largo."""
    p = (L - 2 * margen) / n; return [(-L / 2 + margen + p * (i + .5)) for i in range(n)]


FAM = {   # muro frente, muro lados
    "Depa70": ("Muro_Aplanado", "Muro_Aplanado"), "Autoconstruido": ("Muro_Aplanado", "Muro_Ladrillo"), "Comercio": ("Muro_Aplanado", "Muro_Aplanado"),
    "Oficina": ("Muro_Concreto", "Muro_Concreto"), "Vecindad": ("Muro_Aplanado", "Muro_Estuco_Descascarado"), "Condominio": ("Muro_Ladrillo", "Muro_Ladrillo")}
NV = dict(S=3, M=4, L=5)


def lados(p, fam, t, z0, pb):
    """Colindancias y fachada trasera: pocas ventanas chicas, como en una colindancia real."""
    W, D = PLANTA[t]; m = FAM[fam][1]
    for l in "LRB":
        c = Cara(p, l, W, D); hs = []; n = {'B': NV[t], 'L': 2 if t != "S" else 1, 'R': 2 if t != "S" else 1}[l]
        if fam == "Oficina" and not pb:
            n = NV[t]
        for i, u in enumerate(vanos(c.L, n, 1.2, .8)):
            if p.r.random() < .16 and fam != "Oficina":
                continue
            chica = (i % 2 == 1) and fam != "Oficina"; w, a, b = (.35, 1.75, 2.35) if chica else ((.75, 1.05, 2.3) if fam != "Oficina" else (c.L / n / 2 - .35, 1.0, 2.6))
            hs.append((u - w, u + w, a, b))
        c.pared(m, SK if pb else 0, H, hs)
        for h in hs:
            c.ventana(h, m, prof=.14, hojas=1 if h[1] - h[0] < .8 else 2)
            if pb:
                c.reja(h[0], h[1], h[2], h[3])
        if fam in ("Autoconstruido", "Condominio"):               # castillos y trabe de concreto a la vista
            c.caja(-c.L / 2, c.L / 2, 0, .02, H - .28, H, cell="concreto", caras="FB")
            for u in [-c.L / 2 + .12, *([0] if n < 3 else []), c.L / 2 - .12]:
                if not any(h[0] - .15 < u < h[1] + .15 for h in hs):
                    c.caja(u - .12, u + .12, 0, .02, SK if pb else 0, H - .28, cell="concreto", caras="FLR")
        if not pb and l != "B" and p.r.random() < .5:             # bajada de agua
            u = c.L / 2 - .5; c.caja(u, u + .1, 0, .1, 0, H, cell="blanco", caras="FLR", g=.4)


def pb(fam, t):
    p = Pieza(f"SM_Ed_{fam}_{t}_PB", f"{fam}{t}pb"); W, D = PLANTA[t]; c = Cara(p, "F", W, D); m = FAM[fam][0]; n = NV[t]; cs = vanos(W, n, 0, .35); bw = (W - .7) / n; hs = []; k = []
    ent = p.r.choice((0, n - 1))
    for i, u in enumerate(cs):
        if fam == "Oficina":
            h, q = ((u - bw / 2 + .2, u + bw / 2 - .2, .0 if i == n // 2 else .45, 2.75), "e" if i == n // 2 else "v")
        elif i == ent:
            w = min(1.25 if fam == "Autoconstruido" else .75, bw / 2 - .2); h, q = (u - w, u + w, 0, 2.35), "p"
        elif fam in ("Comercio", "Depa70", "Autoconstruido") and not (fam == "Autoconstruido" and i == n // 2 and n > 3):
            h, q = (u - bw / 2 + .2, u + bw / 2 - .2, 0, 2.5), "c"
        elif fam == "Vecindad" and i % 2 == 0:
            h, q = (u - bw / 2 + .35, u + bw / 2 - .35, 0, 2.55), "c"
        else:
            h, q = (u - .65, u + .65, .95, 2.45), "r"
        hs.append(h); k.append(q)
    c.pared(m, SK, H, hs, zoclo=.7 if fam in ("Depa70", "Comercio", "Vecindad", "Autoconstruido") else 0)
    for i, (h, q) in enumerate(zip(hs, k)):
        if q == "c":
            if fam == "Comercio" and i % 2:                      # local abierto: aparador
                c.ventana(h, m, prof=.3, hojas=3, repisa=False, antep=.45)
            else:
                c.cortina(h, m)
            if fam != "Vecindad" or p.r.random() < .6:
                a = min((h[1] - h[0]) / 2, 1.5); u = (h[0] + h[1]) / 2; hh = a / 2 if fam == "Comercio" else a * .42; z = 2.86 if fam == "Comercio" else 2.82; c.rotulo(u - a, u + a, z - min(hh, .56) / 2, z + min(hh, .56) / 2)
        elif q == "p":
            c.puerta(h, m, p.r.choice(("puerta_verde", "puerta_cafe", "herreria")))
            c.caja(h[0] - .15, h[1] + .15, 0, .45, 2.45, 2.55, g=.4)
        elif q == "r":
            c.ventana(h, m, prof=.2, dintel="cantera" if fam == "Vecindad" else None); c.reja(h[0], h[1], h[2], h[3])
        else:
            c.ventana(h, m, prof=.35, hojas=2, marco="herreria", repisa=False, ancho=.06)
    if fam == "Comercio":                                        # marquesina corrida
        c.caja(-W / 2, W / 2, 0, 1.0, H - .06, H + .12, g=.35); c.caja(-W / 2, W / 2, 1.0, 1.04, H - .12, H + .16, cell="toldo", caras="FLRTBA")
    if fam == "Oficina":
        c.caja(-W / 2, W / 2, 0, .5, 2.85, H, "Muro_Concreto", caras="FLRTB")
    lados(p, fam, t, 0, True); p.done()


def piso(fam, t, v):
    p = Pieza(f"SM_Ed_{fam}_{t}_Piso{v}", f"{fam}{t}{v}"); W, D = PLANTA[t]; c = Cara(p, "F", W, D); m = FAM[fam][0]; n = NV[t]; bw = (W - .7) / n; cs = vanos(W, n, 0, .35); hs = []; bal = []
    for i, u in enumerate(cs):
        b = (i + (v == "B")) % 2 == 0
        if fam == "Depa70":
            hs.append((u - bw / 2 + .3, u + bw / 2 - .3, .95, 2.55)); bal.append(False)
        elif fam == "Autoconstruido":
            w = .9 if b else .65; hs.append((u - w, u + w, .1 if b and i == n // 2 else .95, 2.35)); bal.append(b and i == n // 2)
        elif fam == "Comercio":
            hs.append((u - bw / 2 + .12, u + bw / 2 - .12, 1.0, 2.5)); bal.append(False)
        elif fam == "Oficina":
            hs.append((u - bw / 2 + .1, u + bw / 2 - .1, .85, 2.75)); bal.append(False)
        elif fam == "Vecindad":
            hs.append((u - .55, u + .55, .12 if b else .8, 2.6)); bal.append(b)
        else:
            w = bw / 2 - .45; hs.append((u - w, u + w, .08 if b else .95, 2.45)); bal.append(b)
    c.pared(m, 0, H, hs)
    for h, b, u in zip(hs, bal, cs):
        if fam == "Depa70":
            c.ventana(h, m, hojas=4); c.caja(h[0] - .1, h[1] + .1, 0, .04, .28, .84, cell="blanco", g=.35)   # antepecho resaltado
        elif fam == "Comercio":
            c.ventana(h, m, hojas=3, repisa=False)
        elif fam == "Oficina":
            c.ventana(h, m, prof=.3, hojas=2, marco="herreria", repisa=False, antep=.4, ancho=.06)
        elif fam == "Vecindad":
            c.ventana(h, m, prof=.25, marco="puerta_cafe", dintel="cantera", repisa=not b, ancho=.07)
        else:
            c.ventana(h, m, hojas=2 if h[1] - h[0] < 2 else 3, repisa=not b)
        if b:
            s = .62 if fam == "Vecindad" else .95; w = (h[1] - h[0]) / 2 + (.25 if fam == "Vecindad" else .3); c.balcon(u - w, u + w, .1, s, losa="cantera" if fam == "Vecindad" else "concreto", ciego=fam == "Autoconstruido")
        elif p.r.random() < (.35 if fam in ("Depa70", "Oficina", "Comercio") else .15) and fam != "Vecindad":
            c.minisplit(u - .4, .12 if fam != "Depa70" else .27)
    if fam == "Depa70":
        c.caja(-W / 2, W / 2, 0, .12, -.12, .1, g=.4)
    elif fam == "Comercio":
        c.caja(-W / 2, W / 2, 0, .1, .84, .98, g=.45); c.caja(-W / 2, W / 2, 0, .1, 2.52, 2.66, g=.3)
    elif fam == "Oficina":                                       # parteluces
        for i in range(n + 1):
            u = -W / 2 + .35 + bw * i; c.caja(u - .1, u + .1, 0, .38, 0, H, "Muro_Concreto", caras="FLR")
        c.caja(-W / 2, W / 2, 0, .3, H - .22, H, "Muro_Concreto", caras="FTB")
    elif fam == "Vecindad":
        c.caja(-W / 2, W / 2, 0, .1, H - .2, H - .06, cell="cantera", g=.4)
    elif fam in ("Autoconstruido", "Condominio"):
        c.caja(-W / 2, W / 2, 0, .06, H - .26, H, cell="concreto", g=.35)
        if fam == "Condominio":
            for i in range(n + 1):
                u = -W / 2 + .35 + bw * i; c.caja(u - .15, u + .15, 0, .05, 0, H - .26, cell="concreto", caras="FLR", g=.25)
    lados(p, fam, t, 0, False); p.done()


def cil(p, x, y, z, r, h, cell, seg=12, tapa=.18):
    import math
    P = [(x + r * math.cos(2 * math.pi * i / seg), y + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    for i in range(seg):
        a, b = P[i], P[(i + 1) % seg]; k = .55; A, B = [(x + (q[0] - x) * k, y + (q[1] - y) * k) for q in (a, b)]
        p.q([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], "Detalle", cell=cell, g=(.5, .5, .1, .1)); p.q([(*a, z + h), (*b, z + h), (*B, z + h + tapa), (*A, z + h + tapa)], "Detalle", cell=cell)
    p.q([(x + (q[0] - x) * .55, y + (q[1] - y) * .55, z + h + tapa) for q in P[::seg // 4]], "Detalle", cell=cell)


def azotea(fam, t):
    p = Pieza(f"SM_Ed_{fam}_{t}_Azotea", f"{fam}{t}az"); W, D = PLANTA[t]; m, ml = FAM[fam]; hp = dict(Depa70=.9, Autoconstruido=.45, Comercio=1.1, Oficina=1.0, Vecindad=1.0, Condominio=.9)[fam]
    p.q([(-W / 2, -D / 2, .05), (W / 2, -D / 2, .05), (W / 2, D / 2, .05), (-W / 2, D / 2, .05)], "Detalle", cell="losa" if fam in ("Autoconstruido", "Oficina") else "imper_rojo", g=(.4,) * 4)
    for l in "FBLR":
        c = Cara(p, l, W, D); mm = m if l == "F" else ml; e = .15 if l in "LR" else 0; c.caja(-c.L / 2 + e, c.L / 2 - e, -.15, 0, 0, hp, mm, caras="FA", g=.45)
        c.caja(-c.L / 2 - .03, c.L / 2 + .03, -.19, .04, hp, hp + .08, g=.5)
        if l == "F":
            if fam == "Vecindad":
                for a, b, s in ((.0, .12, .28), (.12, .22, .2), (-.12, 0, .16)):
                    c.caja(-W / 2, W / 2, 0, s, .1 + a, .1 + b, cell="cantera", g=.4)
            elif fam == "Comercio":
                c.rotulo(-W / 2 + .6, -W / 2 + 4.6, .08, 1.02, .12)
            elif fam in ("Depa70", "Oficina"):
                c.caja(-W / 2, W / 2, 0, .16, -.1, .16, g=.4)
    ca = Cara(p, "F", 0, 0)                                       # ejes del mundo: u = x, d = -y
    x, y = p.r.choice((-1, 1)) * (W / 2 - 2.6), D / 2 - 2.4       # cuarto de azotea y tinacos
    mc = "Muro_Ladrillo" if fam in ("Autoconstruido", "Condominio") else "Muro_Aplanado" if fam != "Oficina" else "Muro_Concreto"
    ca.caja(x - 1.5, x + 1.5, -y - 1.3, -y + 1.3, .05, 2.45, mc, caras="FLRA", g=.25); ca.caja(x - 1.7, x + 1.7, -y - 1.5, -y + 1.5, 2.45, 2.6, g=.45)
    ca.caja(x - .9, x - .1, -y + 1.3, -y + 1.33, .05, 2.1, cell=p.r.choice(("puerta_verde", "puerta_cafe"))); ca.caja(x + .3, x + 1.1, -y + 1.29, -y + 1.31, 1.2, 1.9, cell="herreria", caras="F")
    tn = "tinaco_beige" if fam in ("Vecindad", "Depa70") else "tinaco_negro"; cil(p, x - .65, y + .1, 2.6, .52, 1.15, tn)
    if t != "S":
        cil(p, x + .65, y - .1, 2.6, .52, 1.15, "tinaco_negro")
    s = -1 if x > 0 else 1
    if fam == "Oficina":
        for i in range(2 + (t == "L")):
            a = s * (W / 2 - 2 - i * 2.0); ca.caja(a - .8, a + .8, -1.2, .4, .2, 1.25, cell="blanco"); ca.caja(a - .6, a + .6, .4, .41, .35, 1.1, cell="herreria", caras="F")
    else:
        for i in range(2):                                       # cilindros de gas
            cil(p, x - s * -1.95, y - .5 + i * .45, .05, .17, .85, "gas", 8, .1)
        a, b = s * (W / 2 - 1.2), s * (W / 2 - 5); yy = p.r.uniform(-1, 1.5)                                         # tendedero
        for q in (a, b):
            ca.caja(q - .025, q + .025, -yy - .025, -yy + .025, .05, 1.95, cell="varilla", caras="FLRA")
        u0, u1 = min(a, b), max(a, b); u = u0 + .3
        for z in (1.9,):
            ca.caja(u0, u1, -yy - .006, -yy + .006, z - .006, z + .006, cell="herreria", caras="FATB")
        while u < u1 - .9:
            w, h = p.r.uniform(.45, .85), p.r.uniform(.5, 1.05); cell = p.r.choice(("blanco", "toldo", "puerta_verde", "tinaco_beige", "cantera")); ca.caja(u, u + w, -yy - .01, -yy + .01, 1.88 - h, 1.88, cell=cell, caras="FA"); u += w + p.r.uniform(.08, .3)
    if fam == "Autoconstruido":                                  # varillas en espera
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                if sx == 0 and sy == 0:
                    continue
                bx, by = sx * (W / 2 - .15), sy * (D / 2 - .15); ca.caja(bx - .13, bx + .13, -by - .13, -by + .13, hp - .2, hp + .5, cell="concreto", caras="FLRTA")
                for dx in (-.08, .08):
                    for dy in (-.08, .08):
                        hh = p.r.uniform(.6, 1.1); ca.caja(bx + dx - .008, bx + dx + .008, -by + dy - .008, -by + dy + .008, hp + .5, hp + .5 + hh, cell="varilla", caras="FLRA")
    ax = -x * .4; ca.caja(ax - .02, ax + .02, -.02, .02, .05, 3.3, cell="aluminio", caras="FLRA")                    # antena
    for i in range(5):
        ca.caja(ax - .5 + i * .06, ax + .5 - i * .06, -.01 + i * .16, .01 + i * .16, 3.1, 3.12, cell="aluminio", caras="FTBA")
    ca.caja(ax - .012, ax + .012, -.05, .75, 3.09, 3.11, cell="aluminio", caras="LRTB"); p.done()


bpy.ops.wm.read_factory_settings(use_empty=True)
for fam in FAM:
    for t in PLANTA:
        pb(fam, t); piso(fam, t, "A"); piso(fam, t, "B"); azotea(fam, t)
json.dump(INFO, open(f"{OUT}/_medidas_edificios.json", "w"), indent=1, ensure_ascii=False)
tr = [i['tris'] for i in INFO.values()]; print("PIEZAS", len(INFO), "tris min/max", min(tr), max(tr))
for f in FAM:
    print(f, {t: [INFO[f"SM_Ed_{f}_{t}_{q}"]['tris'] for q in ("PB", "PisoA", "PisoB", "Azotea")] for t in PLANTA})

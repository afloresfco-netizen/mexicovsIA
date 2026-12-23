"""Datos del agua de Veracruz (todo propio, generado por codigo; sin recursos de terceros). Dos pasos, en WSL:
  1) blender -b --factory-startup -P agua_datos.py    -> malla del mar con vertices para las olas y corte de Ulua
  2) python3 agua_datos.py                            -> texturas: distancia a la orilla, oleaje y espuma
Salida en data/agua/."""
import json, math, pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "data" / "agua"
OUT.mkdir(parents=True, exist_ok=True)
META = json.loads((ROOT / "data" / "proto.json").read_text(encoding="utf-8"))
ZS, XC, EY = META["zmar"], META["xcoast"], META["ey"]
ULUA_X = 34560.0                                   # mismo sitio que monumentos_ue.py (yaw -90)
# rectangulo cubierto por la textura de distancia (metros de juego)
SX0, SX1, SY0, SY1 = XC - 60.0, XC + 540.0, EY - 800.0, EY + 800.0


def malla_y_corte():
    import bpy
    BASE = ROOT.parents[1]
    g = {"bpy": bpy, "np": np, "math": math, "OUT": OUT}
    src = (BASE / "World" / "MundoAbierto" / "scripts" / "02_blender.py").read_text(encoding="utf-8")
    exec(src[src.index("pieces = []"):src.index("# ------------------------------------------------------------------ terreno")], g)

    def eje(a, fino0, fino1, b, paso):             # fino cerca del puerto, creciendo hacia el horizonte
        v = list(np.arange(fino0, fino1 + 0.01, paso))
        for fin, s in ((b, 1), (a, -1)):
            x, h = v[-1 if s > 0 else 0], paso
            while (fin - x) * s > 1e-6:
                h *= 1.18
                x = fin if (fin - x) * s < h * 1.3 else x + s * h
                v.insert(len(v) if s > 0 else 0, x)
        return [float(q) for q in v]

    xs, ys = eje(-30.0, -30.0, 330.0, 9000.0, 2.5), eje(-7000.0, -420.0, 420.0, 7000.0, 3.0)
    b = g["Builder"]()
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            b.quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), "M_AGUA_Mar")
    g["emit"]("SM_P4_MarVivo", b, (0, 0, 0))
    print("AGUA malla", len(xs), len(ys), len(b.f), "quads")

    # triangulos de Ulua que cruzan el nivel del agua (murallas y escollera)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.fbx(filepath=str(ROOT / "fuentes" / "monumentos" / "ulua" / "SM_San_Juan_de_Ulua.fbx"))
    tris = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        me = o.data
        me.calc_loop_triangles()
        v = np.array([tuple(o.matrix_world @ p.co) for p in me.vertices])
        for t in me.loop_triangles:
            p = v[list(t.vertices)]
            if p[:, 2].min() < 0.25 and p[:, 2].max() > -0.25:
                tris.append(p[:, :2])
    np.save(OUT / "ulua_corte.npy", np.array(tris))
    allv = np.array(tris).reshape(-1, 2)
    print("AGUA corte ulua", len(tris), "tris", allv.min(0).round(1), allv.max(0).round(1))


def ruido(n, beta, seed):
    """ruido sin costuras de n x n, espectro 1/f^beta, normalizado 0..1"""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n
    k = np.hypot(*np.meshgrid(f, f))
    k[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * k ** -beta).real
    a -= a.min()
    return a / a.max()


def oleaje(n=1024):
    """pendientes de un oleaje de viento (suma de ondas con fases al azar, FFT: sin costuras) como normal map"""
    r = np.random.default_rng(7)
    f = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(f, f)
    k = np.hypot(kx, ky)
    k[0, 0] = 1
    viento = np.abs((kx * 0.94 + ky * 0.34) / k) ** 2 * 0.8 + 0.2
    amp = np.sqrt(viento) * k ** -1.9 * np.exp(-(6.0 / k) ** 2) * np.exp(-(k / 220.0) ** 2)
    spec = amp * np.exp(2j * math.pi * r.random((n, n)))
    spec[0, 0] = 0
    sx = np.fft.ifft2(spec * 1j * kx).real
    sy = np.fft.ifft2(spec * 1j * ky).real
    esc = 0.22 / math.sqrt((sx ** 2 + sy ** 2).mean())        # pendiente rms
    nx, ny = -sx * esc, -sy * esc
    nz = np.ones_like(nx)
    v = np.stack([nx, ny, nz], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return ((v * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)


def espuma(n=1024):
    """R: burbujas y encaje de espuma; G: ruido de manchas; B: ruido fino"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(11)
    g = (np.arange(n) + 0.5) / n
    q = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    warp = np.stack([ruido(n, 1.8, 1), ruido(n, 1.8, 2)], -1).reshape(-1, 2) * 0.06
    q = (q + warp) % 1.0
    capas = np.zeros(n * n)
    for celdas, peso in ((14, 0.6), (37, 0.4)):
        d, _ = cKDTree(r.random((celdas * celdas, 2)), boxsize=1.0).query(q, 2)
        borde = np.clip(1.0 - (d[:, 1] - d[:, 0]) * celdas * 1.8, 0, 1)      # filamentos entre celdas
        capas += peso * borde
    capas = capas.reshape(n, n)
    capas = np.clip(capas * (0.45 + 1.1 * ruido(n, 1.5, 3)), 0, 1)
    return (np.stack([capas, ruido(n, 1.7, 4), ruido(n, 1.0, 5)], -1) * 255 + 0.5).astype(np.uint8)


def distancia(w=2048, h=4096):
    """distancia (m) de cada punto del mar a tierra, malecon, muelle o piedra de Ulua"""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt, map_coordinates
    dx, dy = (SX1 - SX0) / w, (SY1 - SY0) / h
    x = SX0 + (np.arange(w) + 0.5) * dx
    y = SY0 + (np.arange(h) + 0.5) * dy                  # fila 0 = y de juego menor
    X, Y = np.meshgrid(x, y)
    t = np.load(ROOT / "data" / "terreno_ext.npz")
    d = float(t["d"])
    z = map_coordinates(t["z"], [(Y - float(t["ymin"])) / d, (X - float(t["xmin"])) / d], order=1, mode="nearest")
    tierra = z > ZS
    tierra |= (np.abs(Y - EY) <= 400) & (X <= XC + 3.0)  # muro del malecon
    for xx in np.arange(3.0, 123.0, 6.0):                # pilotes del muelle
        for s in (-3.6, 3.6):
            tierra |= (np.abs(X - XC - xx) < 0.35) & (np.abs(Y - EY - 120.0 - s) < 0.35)
    img = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(img)
    for tri in np.load(OUT / "ulua_corte.npy"):          # local (lx, ly) con yaw -90 -> (X + ly, Y - lx)
        pts = [((ULUA_X + ly - SX0) / dx, (EY - lx - SY0) / dy) for lx, ly in tri]
        dr.polygon(pts, fill=255, outline=255)
    tierra |= np.asarray(img) > 0
    dist = distance_transform_edt(~tierra, sampling=(dy, dx))
    return (np.sqrt(np.clip(dist / 60.0, 0, 1)) * 255 + 0.5).astype(np.uint8)


def texturas():
    from PIL import Image
    Image.fromarray(oleaje()).save(OUT / "T_agua_oleaje_N.png")
    Image.fromarray(espuma()).save(OUT / "T_agua_espuma.png")
    s = distancia()
    Image.fromarray(np.stack([s, s, s], -1)).save(OUT / "T_agua_orilla.png")
    (OUT / "agua.json").write_text(json.dumps({"rect": [SX0, SX1, SY0, SY1]}), encoding="utf-8")
    print("AGUA texturas listas", (s == 0).mean().round(3), "tierra")


try:
    import bpy  # noqa: F401
    malla_y_corte()
except ImportError:
    texturas()

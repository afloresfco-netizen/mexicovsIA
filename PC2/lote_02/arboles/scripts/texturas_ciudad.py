"""Texturas de cerca para ficus y jacaranda (Claude B2, PC-2). Hoja a tamano real.
blender -b --python texturas_ciudad.py -- <carpeta_texturas>
Reutiliza Canvas y utilidades de texturas_arboles.py (misma carpeta).
"""
import os

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "texturas_arboles.py"), encoding="utf-8").read()
exec(_src.split('\natlas("ahuehuete"')[0])


# ---------------- ficus: celda de 1024 px = 1.25 m, hoja de 9-12 cm (75-100 px)
def racimo_ficus(cv, ox, oy, C, cell, rng):
    tallo = col(104, 90, 66)
    cx, cy = ox + C * 0.5, oy + C * 0.52
    hojas = []
    base = (ox + C * 0.5, oy + C * 0.95)
    top = (cx + rng.uniform(-40, 40), oy + C * 0.14)
    eje = curve(base, top, rng.uniform(-35, 35))
    cv.stem(eje, 3.6, tallo)
    ramitas = [eje]
    for i in range(10):
        s = 0.12 + 0.82 * i / 10
        x, y, a = pt_on(eje, s)
        sd = 1 if i % 2 == 0 else -1
        ab = a + sd * rng.uniform(0.7, 1.15)
        L = C * rng.uniform(0.22, 0.33) * (1 - 0.3 * s)
        r = curve((x, y), (x + np.cos(ab) * L, y + np.sin(ab) * L), rng.uniform(-18, 18), 8)
        cv.stem(r, 2.2, tallo)
        ramitas.append(r)
    for r in ramitas:
        for j in range(15 if r is not eje else 18):
            s = rng.uniform(0.12, 1.0)
            x, y, a = pt_on(r, s)
            sd = 1 if j % 2 == 0 else -1
            hojas.append((x, y, a + sd * rng.uniform(0.5, 1.35), rng.uniform(70, 102)))
        x, y, a = pt_on(r, 1.0)
        hojas.append((x, y, a + rng.uniform(-0.3, 0.3), rng.uniform(66, 88)))
    rng.shuffle(hojas)
    n = len(hojas)
    for k, (x, y, a, L) in enumerate(hojas):
        u = k / n                                  # las de atras mas oscuras
        c = lerp(col(40, 74, 32), col(86, 128, 46), np.array(u * rng.uniform(0.7, 1.0)))
        if rng.random() < 0.05:
            c = col(134, 156, 58)                  # brote nuevo
        # que no invada la celda vecina
        ex, ey = x + np.cos(a) * L, y + np.sin(a) * L
        if not (ox + 24 < ex < ox + C - 24 and oy + 24 < ey < oy + C - 24):
            continue
        cv.leaf(x, y, a, L, L * rng.uniform(0.25, 0.31), jitter(c, rng, 0.08), p=0.85, q=0.72, rib=True, shade=0.2)


# ---------------- jacaranda: celda de 1024 px = 1.2 m, hoja compuesta de 35-45 cm, foliolo ~2.5 cm
def fronda(cv, x, y, ang, L, rng, ox, oy, C, escala=1.0):
    fin = (x + np.cos(ang) * L, y + np.sin(ang) * L)
    eje = curve((x, y), fin, rng.uniform(-22, 22), 10)
    cv.stem(eje, 1.7, col(94, 106, 58))
    tono = col(70, 116, 48) if rng.random() < 0.6 else col(100, 140, 54)
    for i in range(9):
        s = 0.08 + 0.88 * i / 9
        px, py, a = pt_on(eje, s)
        for sd in (-1, 1):
            ab = a + sd * rng.uniform(0.85, 1.15)
            Lp = L * 0.30 * (1 - 0.4 * s) * escala
            pin = [(px + np.cos(ab) * Lp * k / 4, py + np.sin(ab) * Lp * k / 4) for k in range(5)]
            ex, ey = pin[-1]
            if not (ox + 20 < ex < ox + C - 20 and oy + 20 < ey < oy + C - 20):
                continue
            cv.stem(pin, 1.0, col(96, 112, 60))
            for j in range(1, 10):
                sx, sy, sa = pt_on(pin, j / 10)
                for sd2 in (-1, 1):
                    cv.leaf(sx, sy, sa + sd2 * 1.05, rng.uniform(19, 26), 4.6, jitter(tono, rng, 0.1), p=0.7, q=0.8, rib=False, shade=0.12)


def racimo_jacaranda(cv, ox, oy, C, cell, rng):
    cx, cy = ox + C * 0.5, oy + C * 0.55
    flor = cell >= 2
    eje = curve((cx, oy + C * 0.95), (cx + rng.uniform(-60, 60), oy + C * 0.28), rng.uniform(-50, 50))
    cv.stem(eje, 3.6, col(92, 84, 60))
    nf = 4 if flor else 11
    for i in range(nf):
        s = 0.15 + 0.85 * (i + 0.5) / nf
        x, y, a = pt_on(eje, s)
        sd = 1 if i % 2 == 0 else -1
        ang = a + sd * rng.uniform(0.3, 1.3)
        fronda(cv, x, y, ang, C * rng.uniform(0.28, 0.38), rng, ox, oy, C)
    if flor:
        for r in range(9):
            x0, y0, a = pt_on(eje, rng.uniform(0.3, 1.0))
            gx = float(np.clip(x0 + rng.uniform(-260, 260), ox + 150, ox + C - 150))
            gy = float(np.clip(y0 + rng.uniform(-170, 130), oy + 140, oy + C - 160))
            cv.stem(curve((x0, y0), (gx, gy), rng.uniform(-20, 20), 8), 1.8, col(110, 92, 120))
            for i in range(34):
                fx = gx + rng.normal(0, 46)
                fy = gy + rng.normal(0, 54)
                if not (ox + 50 < fx < ox + C - 50 and oy + 50 < fy < oy + C - 50):
                    continue
                c = lerp(col(112, 82, 180), col(172, 138, 222), np.array(rng.uniform()))
                a2 = np.pi / 2 + rng.uniform(-0.9, 0.9)   # campanillas colgando
                cv.leaf(fx, fy, a2, rng.uniform(34, 46), rng.uniform(10, 14), c, p=0.55, q=1.5, rib=False, shade=0.25)


atlas("ficus", racimo_ficus, 133)
atlas("jacaranda", racimo_jacaranda, 122)


# ---------------- cortezas sin bandas: manchas a varias escalas, sin patron repetido visible
def corteza_cerca(nombre, oscuro, claro, musgo, seed, k, surco):
    rng = np.random.default_rng(seed)
    grande = fnoise(rng, 2.2)
    medio = fnoise(rng, 1.7)
    fino = fnoise(rng, 0.7)
    fib = norm01(blur(rng.standard_normal((N, N)), 3.0, 30))
    grieta = smooth((norm01(blur(rng.standard_normal((N, N)), 7, 55)) - 0.66) * 5)
    h = 0.40 * medio + 0.22 * fib + 0.14 * fino - surco * grieta
    t = smooth((0.55 * medio + 0.30 * fib + 0.15 * fino - 0.25) * 1.7)
    c = lerp(oscuro, claro, t)
    c = lerp(c, musgo, smooth((grande - 0.62) * 3) * 0.45)
    c = c * (0.92 + 0.16 * fino)[..., None] * (1 - 0.35 * surco * grieta)[..., None]
    write_png(f"{OUT}/T_corteza_{nombre}_BC.png", c)
    write_png(f"{OUT}/T_corteza_{nombre}_N.png", normal_from_height(blur(h, 1.0), k))
    write_png(f"{OUT}/T_corteza_{nombre}_R.png", np.clip(0.84 + 0.14 * fino, 0, 1))
    print("[OK] corteza", nombre)


corteza_cerca("lisa_gris", col(92, 84, 72), col(158, 148, 130), col(122, 124, 96), 61, 9.0, 0.35)
corteza_cerca("jacaranda", col(70, 58, 46), col(138, 120, 100), col(112, 108, 84), 62, 11.0, 0.8)
print("LISTO")

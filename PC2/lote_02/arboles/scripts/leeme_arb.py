import json, os
D = os.path.expanduser("~/mexicovsIA/PC2/lote_02/arboles")
info = json.load(open(f"{D}/mallas/_arboles_info.json", encoding="utf-8"))
L = ["LOTE 02 (parte 2) - ARBOLES Y PLANTAS - Claude B (PC-2) - 20 dic 2026", "=" * 70,
     "Todo original, generado por script propio en Blender 5.2.2 LTS + numpy (scripts/). Sin descargas, sin licencias externas.",
     "", "MALLAS (mallas/*.fbx) - metros, +Z arriba, pivote en la base del tronco (el tronco entra 0.12 m bajo el suelo",
     "para no flotar en pendientes). Presupuesto: <= 2,900 triangulos por arbol (limite del acuerdo: ~3,000).",
     "Hojas = cartas (2 tris c/u) con alfa. En Unreal: material MASKED (Opacity Mask = alfa de la textura), TWO SIDED",
     "o Shading Model 'Two Sided Foliage', y Pixel Normal Offset/ normales hacia afuera si se ven planas.",
     "Cada FBX trae UNA malla con material slots (solo nombres, sin shader): ver 'slots'. Importar sin crear materiales",
     "y asignar a mano: slot de corteza -> corteza tileable; slot de hojas -> atlas de hojas (alfa).", ""]
tot = 0
for n, d in info.items():
    tot += d["tris"]
    L.append(f"{n}.fbx")
    L.append(f"   medidas: {d['ancho_x']} x {d['fondo_y']} x {d['alto_z']} m | triangulos: {d['tris']} | z_min: {d['z_min']} m")
    L.append(f"   slots: {', '.join(d['slots'])}")
    L.append(f"   texturas: {', '.join(d['texturas'].values())}")
    L.append(f"   {d['notas']}")
    L.append("")
L += ["TEXTURAS (texturas/*.png)", "-" * 70,
      "- T_hojas_<especie>_BC.png: RGBA 2048x2048 = atlas 2x2 de 4 ramitas (alfa = recorte). Los pixeles transparentes",
      "  llevan el color medio de la hoja (evita halos oscuros). Especies: ahuehuete, jacaranda (celdas 3 y 4 con flor",
      "  morada, 1 y 2 solo hojas), ficus, pirul.",
      "- T_corteza_surcada_parda_(BC|N|R).png y T_corteza_lisa_gris_(BC|N|R).png: corteza sin costuras 2K (tile en vertical;",
      "  el UV del tronco ya da 1 repeticion = 2 m de tronco). Normal DirectX.",
      "- T_nopal_BC.png y T_maguey_BC.png: 1024x1024, NO tilean (UV propio de cada planta).",
      "", "previews/ = renders de revision (Cycles, 640x800) de cada FBX con sus texturas. No van al juego.", "",
      "LIMITES HONESTOS",
      "- Son arboles estilizados de juego (siluetas y follaje con cartas), no fotogrametria. A distancia media/larga",
      "  funcionan; en primer plano se ve la carta plana. Para primer plano habria que subir triangulos y hojas 3D.",
      "- Las hojas y flores son dibujadas por codigo: reconocibles pero esquematicas. Mejorable con fotos CC0 de ramas.",
      "- Sin LODs ni billboard de lejos todavia (siguiente paso si hace falta: LOD1 con 1/3 de cartas).",
      "- Alturas reales de referencia: ahuehuete 25-40 m (aqui ~23 m), jacaranda 8-12 m, ficus 10-15 m, pirul 6-10 m.",
      "", f"Total de triangulos de los 7 modelos: {tot}"]
open(f"{D}/LEEME.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
os.remove(f"{D}/mallas/_arboles_info.json")
print("ok", len(L))

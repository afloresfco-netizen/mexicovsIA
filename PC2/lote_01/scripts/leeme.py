import json, os, sys
D = os.path.expanduser("~/mexicovsIA/PC2/lote_01")
info = json.load(open(f"{D}/mallas/_mallas_info.json", encoding="utf-8"))
L = []
L.append("LOTE 01 - Claude B (PC-2) - 20 dic 2026")
L.append("=" * 60)
L.append("Todo es ORIGINAL, generado por script propio en Blender 5.2.2 LTS + numpy (carpeta scripts/).")
L.append("Licencia: sin fuentes externas, sin descargas, sin marcas reales. Uso libre en Mexico Magico.")
L.append("")
L.append("MALLAS  (carpeta mallas/)  -  FBX, metros, +Z arriba, pivote en la base, SIN materiales")
L.append("-" * 60)
L.append("Export: escala 1.0 'FBX All', ejes -Y adelante / +Z arriba. Al importar en UE: 1 m = 100 uu,")
L.append("sin crear materiales, sin 'combine meshes' (los espectaculares traen 2 mallas).")
L.append("Medidas = caja envolvente X (ancho) x Y (fondo) x Z (alto), en metros.")
L.append("")
tot = 0
for name, d in info.items():
    tot += d["tris"]
    L.append(f"{name}.fbx")
    L.append(f"   medidas: {d['ancho_x']} x {d['fondo_y']} x {d['alto_z']} m | triangulos: {d['tris']} | mallas: {', '.join(d['objetos'])}")
    L.append(f"   {d['notas']}")
    L.append("")
L.append(f"Total de triangulos del lote (mallas): {tot}")
L.append("")
L.append("Notas de uso")
L.append("- Los postes con cables traen el cable hasta el siguiente poste (+25 m / +20 m en X): repetir en fila y")
L.append("  rotar la copia para curvas; el ultimo poste de la fila deja cables colgando (poner el remate a mano).")
L.append("- 'Cara_publicidad' (espectaculares) es un plano con UV 0-1 sin material: ahi va la imagen de la marca")
L.append("  FICTICIA. No hay logos reales en ningun archivo.")
L.append("- Bardas y topes llevan UV en metros (cara de caja) / u=largo, v=ancho: las texturas tilean solas.")
L.append("")
L.append("TEXTURAS  (carpeta texturas/)  -  PNG 2048x2048, sin costuras (verificadas en mosaico 2x2)")
L.append("-" * 60)
L.append("Sufijos: _BC = color base (sRGB) | _N = normal DirectX (Unreal; verde invertido vs OpenGL) |")
L.append("         _R = rugosidad (gris 8 bit, usar como lineal). Sin sombras horneadas ni luz pintada.")
L.append("Todas son procedurales (numpy, ruido periodico por FFT): tilean exactos. Escala real sugerida:")
tex = [
    ("T_pasto_verde", "Pasto verde corto con hojas finas y algo de variacion. Cubre 2.0 x 2.0 m."),
    ("T_talavera_azulejo", "Azulejo estilo talavera poblana (azul cobalto + amarillo sobre crema), 8x8 azulejos con 3 motivos rotados al azar y juntas. Azulejo de 15 cm -> la textura cubre 1.2 x 1.2 m."),
    ("T_ladrillo_poblano", "Ladrillo rojo (muros de Puebla), hiladas a tizon con junta de mortero. Ladrillo de 24x12 cm -> la textura cubre 1.9 x 1.9 m."),
    ("T_cantera_gris", "Cantera gris verdosa en sillares (4 por hilada, 8 hiladas), juntas finas, vetas y poros. Sillar de 60x30 cm -> cubre 2.4 x 2.4 m."),
    ("T_aplanado_ocre / T_aplanado_almagre", "Aplanado de cal pintado: ocre y rojo almagre (colores tipicos de fachadas coloniales), con humedad y desconchados. Comparten T_aplanado_N y T_aplanado_R. Cubre 2.0 x 2.0 m."),
]
for n, t in tex:
    L.append(f"- {n}: {t}")
L.append("")
for f in sorted(os.listdir(f"{D}/texturas")):
    sz = os.path.getsize(f"{D}/texturas/{f}") / 1e6
    L.append(f"  texturas/{f}  ({sz:.1f} MB)")
L.append("")
L.append("PENDIENTE del lote siguiente: arboles (ahuehuete, jacaranda, ficus, pirul, nopal, maguey) con hojas en cartas alfa;")
L.append("texturas de las marcas ficticias para las Cara_publicidad; semaforos, bancas, botes, casetas.")
open(f"{D}/LEEME.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
os.remove(f"{D}/mallas/_mallas_info.json")
print("LEEME ok", len(L), "lineas")

"""Segunda variante (_b) de ahuehuete, ficus y pirul. Reutiliza las funciones de arboles_lote02.py (misma carpeta).
blender -b --python variantes_b.py -- <mallas> <texturas> <previews>
"""
import os, json

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arboles_lote02.py"), encoding="utf-8").read()
exec(_src.split("\njobs = [")[0])          # define funciones y especies sin generar nada

AHUEHUETE_B = dict(AHUEHUETE, trunk_h=17, r_base=1.3, r_top=0.4, lean=0.9, wander=0.7, N1=18, z_br0=3.5, z_br1=15,
                   el0=4, el1=46, R=9.6, crown='redonda', crown_cz=9.5, spread=1.8)
FICUS_B = dict(FICUS, trunk_h=5.4, r_base=0.5, lean=0.55, wander=0.45, N1=15, z_br0=1.8, z_br1=5.2, el0=15, el1=45,
               R=5.9, crown='paraguas', crown_cz=5.0)
PIRUL_B = dict(PIRUL, trunk_h=6.4, r_base=0.36, lean=-1.5, wander=0.8, N1=11, z_br0=2.7, z_br1=6.3, el0=22, el1=46,
               R=5.0, droop=0.34, crown_cz=5.4)

build_tree("SM_arbol_ahuehuete_b", AHUEHUETE_B, 21, 0.0, "Ahuehuete variante B: mas bajo y ancho, copa redonda, tronco inclinado.")
build_tree("SM_arbol_ficus_b", FICUS_B, 33, 0.0, "Ficus variante B: bajo y extendido, copa en sombrilla.")
build_tree("SM_arbol_pirul_b", PIRUL_B, 44, 0.0, "Pirul variante B: inclinado al lado contrario, mas bajo y ancho.")
with open(f"{OUT}/_variantes_b_info.json", "w", encoding="utf-8") as fh:
    json.dump(INFO, fh, ensure_ascii=False, indent=1)
print("LISTO", len(INFO))

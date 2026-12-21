"""Ficus y jacaranda para camara cercana (Claude B2, PC-2). Mismos nombres y ranuras que antes.
blender -b --python ciudad_cerca.py -- <mallas> <texturas> <previews>
Reutiliza las funciones de arboles_lote02.py (misma carpeta). Cambios: cartas mas chicas (hoja real),
menos triangulos en ramas y mas en follaje, tronco con sombreado suave.
"""
import os, json

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arboles_lote02.py"), encoding="utf-8").read()
exec(_src.split("\njobs = [")[0])

BUDGET = 2980
preview = lambda *a: None                      # las capturas se hacen con render_cerca.py

_finish = finish_export


def finish_export(name, ob, notas, tex):
    for f in ob.data.polygons:
        f.use_smooth = f.material_index == 0   # tronco y ramas sin facetas
    _finish(name, ob, notas, tex)


LIGERO = dict(seg_br=4, k2=2, seg_trunk=12)
F = dict(FICUS, **LIGERO, s=1.25, spread=0.72, r_base=0.34, flare=0.22)
FB = dict(F, trunk_h=5.4, r_base=0.4, lean=0.55, wander=0.45, N1=15, z_br0=2.2, z_br1=5.2, el0=18, el1=45,
          R=5.9, crown='paraguas', crown_cz=5.0)
J = dict(JACARANDA, **LIGERO, s=1.25, spread=0.75, bark="T_corteza_jacaranda_BC.png")

build_tree("SM_arbol_ficus", F, 8, 0.0, "Ficus/laurel de la India para camara cercana.")
build_tree("SM_arbol_ficus_b", FB, 33, 0.0, "Ficus variante B: bajo y extendido.")
build_tree("SM_arbol_jacaranda", J, 5, 0.0, "Jacaranda verde para camara cercana.")
build_tree("SM_arbol_jacaranda_flor", J, 5, 0.7, "Jacaranda en flor (70 % de cartas con flor).")
with open(f"{OUT}/_ciudad_cerca_info.json", "w", encoding="utf-8") as fh:
    json.dump(INFO, fh, ensure_ascii=False, indent=1)
print("LISTO", len(INFO))

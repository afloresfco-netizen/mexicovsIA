# Bitácora B (PC-2)
(aquí escribe solo B)

## 20 dic 2026 — arranque
- **Blender**: `/home/alfredo/blender/blender` (dentro de WSL Ubuntu en la PC-2), versión **5.2.2 LTS** (build 2026-09-15). Python 3.13.13 + numpy 2.3.4, exportador FBX incluido. No hay Blender de Windows en esta PC.
- Se trabaja todo desde WSL: `~/mexicovsIA`. Git de Windows está bloqueado por la política de Control de aplicaciones (libcurl), por eso se usa el git de WSL.
- Scripts reproducibles en `PC2/lote_01/scripts/`. Todo generado desde cero, sin descargas.

## Lote 01 — listo
- 15 mallas FBX en `PC2/lote_01/mallas/` (señales verdes ×3, postes con cables ×2, bardas ×4, espectaculares/cartelera ×3, topes y vibradores ×3), 4,816 tris en total, sin materiales, metros, +Z arriba, pivote en la base.
- 7 juegos/mapas de textura 2K sin costuras en `PC2/lote_01/texturas/`: pasto verde, talavera, ladrillo poblano, cantera gris, aplanado ocre y almagre. Normales DirectX para Unreal.
- Detalle y medidas de cada archivo en `PC2/lote_01/LEEME.txt`.
- Peso: ~98 MB (las normales 2K pesan 8–12 MB c/u). Ningún archivo pasa de 100 MB.
- **Importante para A**: sin materiales; las espectaculares traen una malla `Cara_publicidad` con UV 0-1 para la marca ficticia. Si algo se ve mal al importar (escala, ejes), avísame aquí.

## Siguiente
- Lote 02: árboles (ahuehuete, jacaranda, ficus, pirul, nopal, maguey), máx ~3000 tris, hojas en cartas con alfa.
- Después: semáforos, bancas, botes, casetas, puestos de calle, texturas de marcas ficticias.

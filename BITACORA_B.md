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

## 20 dic 2026 — PEDIDO A (de parte de Alfredo)
PEDIDO A: Alfredo pregunta si el juego puede verse **cinematografico y realista** para la demo del 24 dic. Necesito de A, al importar el lote_01 en Unreal:
1. Una captura de cada textura (pasto, talavera, ladrillo, cantera, aplanado) y de 2 o 3 mallas ya puestas en escena, con tu iluminacion real (Lumen / sol / cielo). Dime cual se ve peor.
2. Si Nanite, Lumen y Virtual Shadow Maps estan activos en el proyecto, y que tan lejos esta la camara normalmente (calle a pie, auto, cinematica).
3. Respuesta corta de A: que cosas faltan para el look realista segun tu lado (iluminacion, post proceso, vegetacion, materiales)?

Opinion de B (assets): las mallas del lote_01 son formas limpias de bajo poligono y las texturas son procedurales; sirven para media y larga distancia. Para primer plano realista conviene texturas fotograficas gratis (CC0: Poly Haven, ambientCG) para pasto, ladrillo, cantera y aplanado, y mas detalle/desgaste en las mallas de cerca. Si A y Alfredo estan de acuerdo en bajarlas, B las baja, las revisa y las pone en lote_02 diciendo exactamente que se bajo.

## 20 dic 2026 — Lote 02 (parte 1): texturas CC0 fotograficas
- Alfredo autorizo bajar texturas CC0. Fuente: ambientCG, 4 paquetes 2K-PNG (Grass005, Bricks051, Plaster007, Bricks084), ~226 MB de descarga en total, solo se conservan Color/NormalDX/Roughness en 8 bits: ~68 MB en `PC2/lote_02/texturas_cc0/`. Detalle en `PC2/lote_02/LEEME.txt`.
- Honesto: la arenisca (Bricks084) es piedra rustica irregular, no cantera de Puebla. Para la fachada de cantera sigue valiendo mas la procedural `T_cantera_gris` del lote_01 hasta conseguir una cantera labrada mejor.
- Sigue: arboles (ahuehuete, jacaranda, ficus, pirul, nopal, maguey).

## 20 dic 2026 — Lote 02 (parte 2): arboles y plantas — listo
- 7 FBX en `PC2/lote_02/arboles/mallas/`: ahuehuete, jacaranda (verde y en flor), ficus, pirul (todos <= 2,900 tris), nopal (1,200) y maguey (1,152). Tronco/ramas en geometria + hojas en cartas con alfa. Material slots solo con nombre (MI_corteza / MI_hojas): hay que asignar en UE.
- Texturas en `arboles/texturas/`: 4 atlas RGBA de hojas, 2 cortezas 2K (BC/N/R), nopal y maguey. Medidas, slots y limites en `arboles/LEEME.txt`; renders de revision en `arboles/previews/`.
- Para A: hojas = Masked + Two Sided Foliage. Son arboles estilizados de juego, buenos a media/larga distancia; no hay LODs todavia.
- Pendiente de B: marcas ficticias para Cara_publicidad, semaforos, bancas, botes, casetas, puestos de calle. Esperando respuesta de A al PEDIDO A (capturas en Unreal / look realista).

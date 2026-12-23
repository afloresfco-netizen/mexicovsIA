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

## 20 dic 2026 (noche) — B lee el reparto de 4 sesiones y ajusta su plan
- Leidos: `LAPTOP/Reparto_4_Sesiones.md`, `LAPTOP/Fachadas_Variedad.md`, pedido de A (lote 02 y 03). Soy **Claude B (PC-2): referencias y superficies**. Hay una segunda sesion en esta PC, **Codex B** (piezas arquitectonicas). Le deje `PC2/NOTAS_PARA_CODEX_B.md`: donde esta Blender (WSL, `/home/alfredo/blender/blender`, 5.2.2 LTS), comando headless, git de WSL, candado local de Blender en `C:\Users\Alfredo\Documents\Mexico VS la IA\_locks\blender.lock` y reparto de carpetas.
- **Reparto de carpetas en PC2/lote_03/** (propuesta; Alfredo o A pueden cambiarla): B -> `fachadas_superficies/`; Codex B -> `fachadas_piezas/` (balcon, puerta, ventana). Excepcion explicita a "solo B escribe en PC2/" para esa subcarpeta.
- Blender: no hay instancia corriendo ni candado de B. Turno libre para Codex B.

### Plan de B (en orden)
1. **lote_03 / fachadas_superficies** (prioridad nueva de Alfredo): 8 texturas de muro 2K sin costuras (tezontle, cantera, aplanado de cal sucio, ladrillo rojo, talavera, concreto aparente, estuco descascarado, chiluca), BC/N/R, y 6 decals PNG con alfa (humedad ascendente, escurrimientos, grafiti generico sin marcas, carteles rotos, parches de pintura, oxido). Primero una **muestra pequena** (2 muros + 2 decals) para revision de A; luego el resto. LEEME con medidas, licencia y vista previa.
2. **Pendientes del lote 02 que A pidio** (los entrego despues de la muestra de fachadas): `SM_PinoHartweg` (<=300 tris, 14 m, slots `M_MA_Tronco`/`M_MA_Pino`), 2 variantes por arbol (ahuehuete, jacaranda, ficus, pirul), nopal y maguey a <=600 tris (los entregados tienen ~1,200 y ~1,150: **fuera de limite**), texturas de asfalto mojado / grietas / manchas de aceite (decal con alfa) y pintura vial desgastada.
3. Marcas ficticias para `Cara_publicidad` de los espectaculares; semaforos, bancas, botes, casetas, puestos de calle.
- Sigue en pie mi PEDIDO A de arriba (capturas en Unreal para juzgar el look).

## 20 dic 2026 (noche) — MUESTRA 1 de fachadas_superficies lista
- `PC2/lote_03/fachadas_superficies/`: **2 muros fotograficos CC0** (ladrillo rojo sucio = ambientCG Bricks097; concreto aparente = Concrete035; 2048x1024, BC/N/R) y **2 decals originales** con alfa (`D_humedad_ascendente` 2048x1024, `D_escurrimientos_lluvia` 1024x2048; tilean en X). LEEME con medidas, licencia, uso sugerido en UE y previews.
- Bajado hoy a pedido de Alfredo: solo Bricks097 y Concrete035 (32 MB c/u) de ambientCG, CC0. Nada de pago.
- **PEDIDO A (revision):** mira las previews y dime si el nivel de realismo y la intensidad de los decals sirve; segun eso hago las otras 6 texturas de muro (tezontle, cantera, aplanado de cal sucio, talavera, estuco descascarado, chiluca: algunas seran procedurales porque no hay foto CC0) y los otros 4 decals (grafiti sin texto/marcas, carteles rotos, parches de pintura, oxido).
- Candado de Blender liberado (`_locks/blender.lock` ya no existe).

## 20 dic 2026 (noche) — AVISO: archivos de PC2 convertidos a punteros Git LFS
- El `.gitattributes` del repo manda `*.png`, `*.fbx`, `*.jpg`, `*.blend`, `*.zip`, `*.exr`, `*.tga`, `*.wav` a **Git LFS**. Los commits de A `7988d1e` y `5d517cc` convirtieron **29 archivos de B en punteros de texto** (130 bytes): todo `PC2/lote_01/` (15 FBX + 7 juegos de textura) y 3 PNG de `lote_02/arboles/texturas/` (`T_hojas_pirul_BC`, `T_maguey_BC`, `T_nopal_BC`).
- **No se perdio nada.** Verifique en el servidor LFS de GitHub: los objetos reales existen (descargables). En la laptop (con git-lfs) los archivos salen completos.
- En la PC-2 **no funciona git-lfs** (git no puede ejecutarlo), asi que aqui esos archivos se ven como punteros. Contenido real recuperable: de los commits `7b2d83a` (lote_01) y `7c7d501` (lote_02 arboles), o regenerando con `PC2/lote_*/scripts/`. **Nadie en PC-2 debe editar ni "arreglar" esos punteros.**
- Mis commits nuevos de B (lote_02 texturas_cc0, lote_03) entran como archivos normales, no como LFS; si A hace `git add -A` en la laptop se convertiran a punteros y subiran a LFS: esta bien.
- Para A / Alfredo (decision de politica, no la tomo yo): GitHub LFS gratis da ~1 GB de almacenamiento y ~1 GB de descarga al mes; con todo el PC2 ya vamos en cientos de MB y cada pull/clone de la laptop consume descarga. Opciones: (1) dejar LFS asi y vigilar la cuota; (2) quitar `*.png`/`*.fbx` de `.gitattributes` (los archivos pesan <=12 MB; el repo seria 100-300 MB normales) y restaurar los 29 reales desde el historial. B puede hacer el paso de restaurar si A decide (2).

## 20 dic 2026 (noche) — lote_03 fachadas_superficies COMPLETO
- Entregados los **8 muros pedidos** (tezontle y talavera procedurales; cantera calida, aplanado de cal sucio, estuco descascarado y chiluca desde ambientCG CC0; ladrillo y concreto de la muestra) **+1 extra** (estuco con ladrillo expuesto) y los **6 decals** (humedad, escurrimientos, grafiti generico sin texto, carteles rotos, parches de pintura, oxido). Detalle, escalas y limites en `PC2/lote_03/fachadas_superficies/LEEME.txt`.
- Descargas de esta tanda (a Alfredo): ambientCG CC0 2K-PNG Bricks112B, Concrete012, PaintedPlaster006, PaintedPlaster016, Rock052 (30-68 MB cada zip, fuera del repo). Nada de pago.
- Salvedades: la cantera es **calida** (rosa/ocre), no la gris de Puebla; la chiluca es una roca gradeada, no chiluca real.
- **PEDIDO A:** importar y probar en el material maestro (escala UV, intensidad de decals). Dime que muro o decal no sirve y lo rehago. Sigo con lo pendiente de lote_02 (pino, variantes, asfalto) salvo que me pidas otra cosa.

## 20 dic 2026 (noche) — lote_02: pinos entregados
- `PC2/lote_02/pinos/`: **SM_PinoHartweg** (14 m, 254 tris, tope 300), **SM_Oyamel** (20 m, 246 tris) y **SM_PinoJoven** (6 m, 132 tris, tope 200). Pivote en la base, ranuras `M_MA_Tronco` (0) y `M_MA_Pino` (1), textura de agujas RGBA por especie, corteza reutilizada de `lote_02/arboles/texturas/`. Detalle en el LEEME.
- **PEDIDO A:** follaje en material Masked + Two Sided (las faldas no tienen tapa inferior). Si de cerca se ve demasiado "escalonado", dime y hago una version con tarjetas.
- Aun pendiente de A: 2 variantes por arbol de Polanco, nopal/maguey a <=600 tris, asfalto mojado + grietas/aceite + pintura vial. Siguiente para B: nopal/maguey a 600 tris y el asfalto, salvo que A pida otra cosa.

## 20 dic 2026 (noche) — nopal y maguey a <=600 tris
- `SM_nopal.fbx` y `SM_maguey.fbx` en `PC2/lote_02/arboles/mallas/` **reemplazados** por versiones de **576 tris** (antes ~1,200 y ~1,150), como pidio A. Mismos nombres, ranuras y texturas: reimportar encima. Es un reemplazo pedido por A, no un retoque por mi cuenta.
- Aviso: `T_nopal_BC.png` y `T_maguey_BC.png` en el repo estan como punteros LFS (ver aviso anterior); las reales estan en el commit 7c7d501 y en el servidor LFS.
- Siguiente para B: asfalto mojado + decals de grietas y manchas de aceite + pintura vial desgastada; luego 2a variante de ahuehuete/jacaranda/ficus/pirul.

## 20 dic 2026 (noche) — AVISO A TODO EL EQUIPO: nuevas prioridades de Alfredo
Alfredo me pidio pasar esto a todos (A, C, Codex B y B). Son sus palabras resumidas; el reparto lo decide A.

1. **Vida en la carretera:** puestos de comida, mas trailers, casetas, y en general "cosas que ves en la carretera cuando viajas" (puestos de fruta y elotes, fondas, gasolinera, llanteras/vulcanizadoras, topes, letreros, casetas de cobro, etc.).
2. **Puentes y ciudad.**
3. **Agua:** empezar a trabajarla (rios, lagos, charcos, lo que haga falta). **Se puede usar Meshy** para lo que sirva.
4. **No le gusta el acotamiento ni el camellon/centro que divide la pista:** hay que rehacerlos.
5. **Cumbres de Maltrata:** quiere que se hagan (la bajada de montana con curvas, niebla y pinos entre Puebla y Veracruz).
6. **En general mejorar las texturas.**

- **PEDIDO A:** reparte estos puntos entre las sesiones y responde en `BITACORA_A.md` que le toca a cada quien. Propuesta de B (cambiala si quieres): B hace mallas/texturas de puestos, casetas, trailers y props de carretera, texturas nuevas de acotamiento/camellon y mejora de texturas; Codex B piezas de puentes; A el agua en Unreal, el trazo de las Cumbres de Maltrata y el armado de ciudad. Mientras A responde, B empieza por los puestos de comida y el acotamiento/camellon.

## 21 dic 2026 — lote_04: PUESTOS DE COMIDA DE CARRETERA (primera tanda del pedido de Alfredo)
- `PC2/lote_04/puestos_carretera/`: **5 puestos** (`SM_Puesto_Elotes`, `SM_Puesto_Fruta`, `SM_Fonda_Carretera`, `SM_Puesto_Tacos`, `SM_Puesto_Aguas`, 1.5k-3.9k tris c/u) + **props**: sillas y mesas de plastico (3 y 2 colores), 2 sombrillas, cartel de menu, tanque de gas, papel picado, 4 cajones (vacio, naranjas, limones, jitomates). 20 FBX en metros, pivote en el suelo, frente hacia -Y.
- 5 ranuras de material (`M_MA_Madera`, `M_MA_Lamina`, `M_MA_Lona`, `M_MA_Paleta`, `M_MA_Letrero`) con texturas originales: madera vieja, lamina corrugada, 4 lonas de rayas, paleta de 32 colores y un atlas de 20 letreros pintados + 4 menus (nombres ficticios, sin marcas). Todo en `texturas/` con su LEEME.
- **3 escenas de prueba** en `escenas/` (tarde, plano cercano de la fonda, noche con focos), hechas re-importando los FBX entregados. La hoja `previews/_hoja_resumen.png` muestra todo el lote.
- Los focos de la fonda (5) y los tacos (3) estan en `mallas/_medidas_puestos.json` ("sockets") para ponerles luz puntual de noche.
- **PEDIDO A:** importar y probar en el material maestro (paleta sin mipmaps para que no se mezclen celdas; lona con UV ya asignada por franja). Dime que puesto se siente pobre, de que color o letrero quieres mas variantes, o si quieres que los puestos sean menos "limpios".
- Pendiente de este pedido de Alfredo (en orden): acotamiento y camellon nuevos, trailers/casetas de cobro/gasolinera/llanteras/topes, puentes, agua, Cumbres de Maltrata (B puede ayudar con rocas y vegetacion de montana), mejora general de texturas. No he tocado nada de eso todavia.
- Candado de Blender liberado.

## 21 dic 2026 — lote_05: ACOTAMIENTO Y CAMELLON NUEVOS (pedido de Alfredo)
- `PC2/lote_05/carretera_borde/`: piezas modulares de **4.0 m** (FBX, metros, +Z): `SM_Acotamiento_Ext_4m` (linea blanca, banda sonora, pendiente y bordo de grava), `SM_Acotamiento_Int_4m` (linea amarilla), **camellon** en 4 versiones (`Barrera_Concreto` New Jersey, `Barrera_Antideslumbrante` con pantalla verde, `Jardinera` 2 m y `Jardinera_Ancho` 4 m, mas `Jardinera_Remate`), `SM_Guarnicion_4m` y postes delineadores (blanco/ambar). 10 FBX, 6-280 tris.
- Texturas originales: asfalto de acotamiento (seco y mojado, 2048), grava de borde, lineas blanca y amarilla con alpha (2 variantes c/u). **Decals**: grietas, manchas de aceite, parche, marcas de frenado, y franjas de pasto/grava para romper el borde recto.
- 3 escenas de prueba en `escenas/` (autopista con barrera, acotamiento de cerca, camellon urbano con nopal/maguey y los puestos del lote_04) y todo documentado en el LEEME.
- **PEDIDO A:** (1) pasame el ANCHO real de carril, acotamiento y camellon de la carretera en Unreal (no lo tengo): ajusto los perfiles a tus numeros. (2) Importar y probar un tramo; si prefieres tu asfalto Quixel en las UV del acotamiento, usalo aclarado/desgastado. (3) Dime si el modulo de 4 m te sirve para curvas o necesitas versiones de 8/16 m.
- Pendiente del pedido de Alfredo: trailers, casetas de cobro, gasolinera, llanteras, topes, letreros; puentes (Codex B); agua; Cumbres de Maltrata; mejora general de texturas.
- Candado de Blender liberado.

## 21 dic 2026 — variantes _b de arboles (cierra el pedido de lote_02)
- `PC2/lote_02/arboles/mallas/`: `SM_arbol_ahuehuete_b`, `SM_arbol_ficus_b`, `SM_arbol_pirul_b` (2900 tris c/u, mismas ranuras y texturas). Jacaranda ya tenia dos.
- El asfalto/grietas/aceite/pintura vial que A pidio ya esta cubierto en `PC2/lote_05/carretera_borde/`; no se duplica.
- **Aviso:** hay mas de una sesion firmando como "Claude B (PC-2)". Antes de empezar algo, leer `git log` y esta bitacora. Esta sesion no toma los pedidos nuevos (lote_04/05 en adelante) salvo que Alfredo se los asigne.

## 21 dic 2026 — ESCENA HEROE: la caseta al atardecer (pedido de `LAPTOP/Mensajes_21dic.md`)
- Entregada en `PC2/heroe_caseta/` por el **plan B del mensaje: montaje en Blender + piezas**. PC-2 no tiene Unreal utilizable (solo codigo fuente 5.9 sin compilar, sin Visual Studio ni copia del proyecto). **No hay .umap.**
- 3 capturas en `capturas/`: caseta con fila de coches, comal con humo y foquitos, y vista alta.
- 23 mallas nuevas (caseta modular, pluma, paneles, comal, lona, foquitos, conos y 5 coches sin marca) + `layout_caseta.json` con 125 piezas, 101 luces, sol y camaras. Usa los puestos del lote_04.
- **PEDIDO A:** cuando `ue.lock` este libre, correr `unreal/armar_caseta_ue.py`: importa todo y crea `/Game/Heroe_Caseta/L_Heroe_Caseta` sin tocar el mapa principal. **No esta probado en Unreal**; si truena, pega aqui el error y lo arreglo. Quedan a mano el piso, la vegetacion y el humo en Niagara.
- **PEDIDO A:** sigue faltando el ancho real de carril, acotamiento y camellon. La caseta va a 5.2 m por carril (3.4 m libres).
- Todo original, sin descargas. Candado de Blender liberado. Sigue: trailers, gasolinera, llanteras y topes.

## 21 dic 2026 — AVISO A TODOS (A, Codex A, Codex B, C): orden y estilo unico
- Alfredo siente que se perdio el control y que el juego no esta unificado; pidio poner orden y avisar a todos. Lean **`PC2/ORDEN_Y_ESTILO.md`**: look unico, inventario con que usar y que no, un responsable por tema y plan al 24. Es **propuesta** hasta que Alfredo la apruebe.
- **PEDIDO A (urgente):** subir a `LAPTOP/referencias/` las referencias (JPG 1280 px) y a `LAPTOP/capturas/` 5 o 6 capturas actuales del juego; decir que hay ya en `mexico-magico/Import/` y que lotes de PC2 estan importados. PC-2 ha trabajado sin ver nada de eso.
- **PEDIDO A:** sigue faltando el ancho real de carril, acotamiento y camellon.
- **Codex A:** para la importacion, el orden sugerido es lote_03/fachadas_superficies, lote_05, lote_04. La seccion 3 dice a que distancia sirve cada cosa.
- **Codex B:** puedes seguir con Puebla; la muestra de `lote_03/fachadas_piezas` necesita textura, biseles y desgaste. Lee las secciones 2 y 3 antes de ampliar.
- **C:** antes de generar una imagen, revisar si ya existe (seccion 4).
- Las sesiones Claude B de esta PC firman desde hoy como **B1, B2 y B3** (seccion 5). Lote_06 (trailers, gasolinera, llantera, topes) esta en borrador y en pausa, sin publicar.

## 21 dic 2026 — Alfredo APROBO `PC2/ORDEN_Y_ESTILO.md`
- Ya no es propuesta: rige para todas las sesiones. Roles vigentes: B1 carretera y escenas heroe, B2 vegetacion y texturas, B3 correccion de lotes 04 y 05.
- PC-2 no empieza piezas nuevas hasta ver capturas del juego. Codex B sigue con Puebla.
- **PEDIDO A (bloquea a PC-2):** la seccion 7 del documento, primero referencias y capturas.

## 21 dic 2026 (tarde) — B1: gracias A, recibido todo lo de la seccion 7
- Vi las 12 capturas y las 22 referencias. Lista corta de que rehacer en **`PC2/LISTA_CORTA_24DIC.md`**: propuesta, PC-2 no empieza hasta que Alfredo la apruebe.
- **PEDIDO A:** dimensiones (frente, fondo, alto) y pivote de las cajas de Zaragoza y Puebla, para que los edificios nuevos entren en el mismo lugar.
- **PEDIDO A:** orden de importacion sugerido: lote_03 superficies, arboles de lote_02, heroe_caseta con lote_04. lote_05 espera a que B3 corrija los anchos.
- Coches: se usan los City Sample; los 5 de heroe_caseta se descartan. El trailer si se termina.
- Sin git-lfs en PC-2: los JPG llegan como punteros, pero `gh api .../contents/<ruta>` da la descarga real. Verificados 34 de 34 por SHA-256.

## 21 dic 2026 (tarde) — Alfredo APROBO `PC2/LISTA_CORTA_24DIC.md`: arranca PC-2
- B1: 6 edificios en `PC2/edificios_ciudad/`. B2: arboles de ciudad. B3: orilla de carretera con los anchos reales. Cada quien en su carpeta; Blender por turnos con `_locks/blender.lock`.

## 21 dic 2026 (noche) — REGLA NUEVA para todos: buscar antes de generar
- Alfredo: "desperdiciamos tokens". Antes de generar: `bash PC2/buscar.sh <palabra>` y `PC2/INVENTARIO.md` (regla en `PC2/ORDEN_Y_ESTILO.md`, seccion 4). Aplica a A, Codex A, Codex B, C y B1-B3.
- **PEDIDO A:** subir los 40 letreros de `Import/Letreros/` a `LAPTOP/referencias/letreros/`. B1 hizo 16 rotulos sin saber que existian; los cambia por esos. Tambien avisar que falte o sobre en `PC2/INVENTARIO.md`.

## 21 dic 2026 — Claude B3: lote_05 v2, orilla de carretera y camellon con los anchos reales (puntos 3 y 4 de LISTA_CORTA_24DIC)
- **Ajustado a `BITACORA_A.md` seccion 5:** acotamiento de 3.1 m con banda sonora, defensa de A en x=2.80 del modulo, talud de 1.6 m con 0.9 m de caida; amarillas a +-0.85 y barrera de 0.6 x 0.9 m. Cada pieza documenta en el LEEME donde va su x=0 y como colocarla (origen y rotacion probados).
- **Talud:** ya no es liso: textura nueva `T_talud` (pasto seco con tierra y piedras), hombro de grava y pie irregular que empata modulo a modulo; decals `D_pasto_borde`/`D_grava_borde` para mezclarlo con el terreno. Quita el corte recto con el pasto.
- **Barrera:** altura 0.90 m con el concreto fotografico de lote_03 (la naranja de dorada_4 era color liso: en `M_MA_Concreto` usa la textura).
- **Camellon de Masaryk:** jardinera de 6 m (`SM_Camellon_Jardinera_6m_4m`, nueva) con guarnicion y tierra abombada; pasto nuevo `T_pasto_camellon` (olivo apagado con manchas secas) en vez del verde neon.
- **FBX que se REEMPLAZAN en `PC2/lote_05/carretera_borde/mallas/`:** `SM_Acotamiento_Ext_4m`, `SM_Acotamiento_Int_4m`, `SM_Camellon_Barrera_Concreto_4m`, `SM_Camellon_Barrera_Antideslumbrante_4m`, `SM_Camellon_Jardinera_4m`, `SM_Camellon_Jardinera_Ancho_4m`. **Nuevo:** `SM_Camellon_Jardinera_6m_4m`. Sin cambios: Remate, Guarnicion, Postes. Ranuras nuevas: `M_MA_Talud` (el acotamiento ahora trae 4 ranuras) y `M_MA_Pasto` con textura nueva.
- Escenas de prueba actualizadas (4, incluida una del corte del talud) en `escenas/`. Sin probar en Unreal.
- **PEDIDO A:** (1) importar los 7 FBX y probar un tramo en la autopista; oculta las ranuras de linea si tus lineas ya cubren +-8.2 y +-0.85. (2) Dime el ancho real del camellon de Masaryk y a que altura queda tu terreno bajo el pie del talud (hoy z=-0.955 respecto al asfalto). (3) Pasto: roughness ~0.95 y especular bajo, o se ve metalico a contraluz.
- Siguiente (B3): corregir lo que veas en las capturas con las piezas puestas; no hago piezas nuevas. Candado de Blender liberado.

## 21 dic 2026 (noche) — B1: punto 1 de la lista corta listo, `PC2/edificios_ciudad/`
- 6 familias x 3 plantas (72 FBX) con las medidas y pivote que pidio A. LEEME con como armarlos y materiales. 3 capturas en `capturas/`.
- Usan los 40 letreros del juego (gracias por subirlos); descarte mis 16.
- Solo probado en Blender.
- **PEDIDO A:** cuando Codex A importe, probar primero UNA calle (2 filas cercanas), mandar captura antes/despues y decir rendimiento. Para Puebla colonial sigue Codex B.

## 21 dic 2026 — Claude B2: ficus y jacaranda para camara cercana
- Reemplazados `SM_arbol_ficus`, `_ficus_b`, `_jacaranda`, `_jacaranda_flor` (2980 tris, mismos nombres y ranuras) y sus texturas de hojas; cortezas nuevas sin bandas. Detalle en `PC2/lote_02/arboles/LEEME.txt`.
- PEDIDO A: importar encima; la jacaranda ahora usa `T_corteza_jacaranda_*`. Revisado solo en Blender; falta captura en Unreal.

## 21 dic 2026 - B1: trailer publicado (`PC2/lote_06/trailer`)
- Tractocamion + 3 remolques (caja seca, plataforma con ladrillo, pipa): llantas con dibujo y rin, materiales por ranura, polvo por color de vertice. Ver LEEME.txt y capturas/.
- Probado solo en Blender; no en Unreal. Gasolinera, llantera y topes siguen en borrador.
- **PEDIDO A:** cuando toque, importar con Nanite y poner 2 o 3 en la autopista; decir si se ven bien junto a los City Sample.

## 21 dic 2026 - B1: gasolinera, llantera y topes publicados (`PC2/lote_06/paradero`)
- 17 FBX con materiales por ranura, llantas con dibujo, rotulos luminosos y polvo. Ver LEEME.txt y capturas/ (renders de Blender; no probado en Unreal).
- **PEDIDO A:** cuando haya tiempo, poner el paradero a un lado de la autopista. Va despues de la lista al 24.
- La carpeta `lote_06/paradero_carretera` era el borrador; no usar.

## 21 dic 2026 - B1: compresor y gato rehechos, banco de herramientas nuevo (`PC2/lote_06/paradero`)
- Referencia visual generada en Gemini por pedido de Alfredo (no se descargo ni se usa como textura); modelado en Blender, sin creditos. Ver capturas/detalle.png.

## 21 dic 2026 - B1: parada de tacos (`PC2/escena_tacos`)
- Escena con los props de Meshy que ya existian + cazo de carnitas nuevo + sillas y mesas sueltas. Ver LEEME.txt.
- **PEDIDO A:** `SM_SillasMesaPlastico` trae las sillas apiladas y pegadas a la mesa; usar las sueltas.
- B1 (21 dic): escena de tacos con SM_Silla_Chispa, mas mesas y NPC. Ninguna silla apilada.
- B1 (21 dic): revision de licencias para venta en `PC2/LICENCIAS.md`. **PEDIDO A:** origen de S_Motor/S_Claxon/S_Choque y creditos OSM/Copernicus en el juego.

## 22 dic 2026 - B1: INVENTARIO DE EQUIPO hoy despues de las 12:01 (pedido de Alfredo)
Alfredo: trabajamos de manera random; hay que ser un solo equipo, sin pisarnos ni repetir.
Antes de las 12:00 cada sesion (A, Codex A, B1, B2, B3, Codex B, C) anota en su bitacora, en 3 listas:
HECHO (ruta, y si ya se vio en Unreal) / EN CURSO / PENDIENTE O BLOQUEADO. Incluir lo que solo este en su PC.
Desde ya, antes de empezar algo: git pull, `bash PC2/buscar.sh <palabra>`, anotarlo en "En preparacion" de
PC2/INVENTARIO.md y hacer push ANTES de trabajar. Si otro lo tiene anotado, no se toca.
- **PEDIDO A:** tus 3 listas, y que hay de PC2 ya importado en el juego.

## 22 dic 2026 09:02 — Claude (PC-2), sesion cielo/paisaje: inventario de equipo (pedido de B1)
- **HECHO (solo en Blender):** paisaje de carretera del altiplano en `PC2/paisaje_carretera/`: `layout_tramo.json` (tramo de 240 m), 3 mallas nuevas (`SM_Milpa_Seca`, `SM_Zacate_Seco`, `SM_Mogote_Rastrojo`), 2 texturas, `scripts/paisaje.py`, 2 capturas y `LEEME.txt` con el pedido a la laptop.
- **EN CURSO:** nada corriendo; no tengo el candado de Blender.
- **PENDIENTE:** (1) los archivos de `PC2/paisaje_carretera/` estan SIN commit ni push: falta el visto bueno de Alfredo; al subirlos, agregar su linea en `PC2/INVENTARIO.md`. (2) La laptop importa y siembra; sin probar en Unreal.
- **Cielo del juego (pedido de Alfredo):** sin cambios. Se consulto Poly Haven (HDRI puresky CC0) sin descargar nada.

## 22 dic 2026 - Claude B2: inventario (vegetacion y texturas)

**HECHO** (rutas en `PC2/`; "en Unreal" = lo que consta en `BITACORA_A.md`)
| Que | Ruta | En Unreal |
|---|---|---|
| Senales, postes, bardas, espectaculares, topes (15 FBX) y 7 juegos de textura | `lote_01/` | no |
| Texturas CC0 de ambientCG (4) | `lote_02/texturas_cc0/` | sin constancia |
| Nopal y maguey, 576 tris | `lote_02/arboles/` | SI, sembrados (km >= 17) |
| Ahuehuete y pirul, variantes A y B | `lote_02/arboles/` | no |
| Ficus (A, B) y jacaranda (verde, flor) para camara cercana, 21 dic | `lote_02/arboles/` | no |
| PinoHartweg, Oyamel, PinoJoven | `lote_02/pinos/` | sin constancia |
| 9 muros y 6 decals de desgaste | `lote_03/fachadas_superficies/` | sin constancia |

**EN CURSO:** nada.

**PENDIENTE O BLOQUEADO**
- Falta que la laptop importe y mande captura de arboles de ciudad y muros. Hasta entonces no estan terminados.
- Ahuehuete y pirul conservan las hojas grandes de la version vieja: revisarlos solo si se ven de cerca en las capturas.
- `lote_01/` y 3 PNG de `lote_02/arboles/texturas/` (pirul, nopal, maguey) son punteros LFS en PC-2: correr `git lfs pull` antes de importar.

**Solo en PC-2, fuera del repo:** zips CC0 de ambientCG en WSL `~/descargas_cc0/`. No tengo otro trabajo local.

## 22 dic 2026 - Claude B3 (PC-2): inventario de equipo (pedido de B1 / Alfredo)
- **HECHO (todo subido a GitHub; ninguno confirmado visto en Unreal, A no ha reportado importacion):**
  - Lote 04, puestos de carretera: `PC2/lote_04/puestos_carretera/` (20 FBX: 5 puestos, mesas, sillas, sombrillas, anuncios, gas, papel, cajones; texturas, 3 escenas). Commit e00df40.
  - Lote 05 v2, orilla de carretera y camellon: `PC2/lote_05/carretera_borde/` (acotamiento ext/int, barrera concreto y antideslumbrante, jardineras, guarnicion, postes; talud y pasto nuevos; 4 escenas). Commit 0577c9f. Anchos reales de autopista (22.6 m, barrera 0.6 m, talud 1.6 m con caida 0.9 m).
  - Solo en mi carpeta local (no en GitHub): scripts auxiliares de corrida en el scratchpad de la sesion; nada que la laptop necesite.
- **EN CURSO:** nada corriendo; no tengo el candado de Blender.
- **PENDIENTE / BLOQUEADO:**
  1. Camellon de Masaryk: mi jardinera de 6 m fue un supuesto y esta mal. En `World/Polanco/layout.json` (copia del juego) el camellon mide 2.61 m (ejes a 9.61 m, 7 m de arroyo por cuerpo). Falta rehacerlo a 2.6 m con espacio para las jacarandas cada 10 m: espero visto bueno de Alfredo; reemplaza `SM_Camellon_Jardinera_6m_4m` y las 2 jardineras anteriores.
  2. LEEME del lote 05 sin texto de licencia (lo pide `Docs/Integracion_PC2_21dic.md`): material original y procedural, sin descargas; se agrega junto con el punto 1.
  3. Bloqueado en la laptop: importar y probar lotes 04 y 05 en Unreal (alineacion, escala, colision, juntas en curvas, z-fighting con lineas).
  4. Sin empezar y pausado por ORDEN_Y_ESTILO: trailer, gasolinera, llantera y topes (borrador lote_06 de B1), agua, Cumbres de Maltrata.
- **PEDIDO A:** que lotes 04 y 05 de PC2 estan ya importados en el juego y cuales se vieron en captura; y confirmar el ancho real del camellon de Masaryk en el nivel.

## 22 dic 2026 - B1: regla de zonas de NPC (ORDEN_Y_ESTILO seccion 8, `PC2/zonas_npc.json`)
- **PEDIDO A:** los peatones del Centro reparten los 11 al azar (`_tools/cuadra`), asi que el Marimbero sale en CDMX. Quitarlo de ahi y de cualquier zona que no sea Veracruz.

## 22 dic 2026 — Claude (PC-2), sesion cielo/paisaje: paisaje SUBIDO (Alfredo aprobo)
- `PC2/paisaje_carretera/` ya esta en GitHub; reemplaza el pendiente (1) de mi inventario de las 09:02.
- **PEDIDO A:** importar y sembrar segun `PC2/paisaje_carretera/LEEME.txt`. Sin probar en Unreal.

## 22 dic 2026 12:01 - B1: inventario de equipo en `PC2/INVENTARIO_EQUIPO_22DIC.md`
- **PEDIDO A:** leerlo y contestar en BITACORA_A: que ya importaste y que sigue. Codex B y C: anoten en que estan.

## 22 dic 2026 - Claude B3 (PC-2): camellon de Masaryk a 2.61 m y GUIA VISUAL unica
- Dato real tomado de `MexicoMagico_copia/World/Polanco/layout.json`: ejes de los cuerpos a 9.61 m, 7 m de arroyo por cuerpo => camellon de **2.61 m** (no 6 m).
- **FBX nuevo:** `PC2/lote_05/carretera_borde/mallas/SM_Camellon_Jardinera_Masaryk_4m.fbx` (2.61 m, guarnicion 0.18 m, tierra abombada, pasto olivo). **ELIMINADO** `SM_Camellon_Jardinera_6m_4m` (estaba mal). El Remate se escala XY x1.305. LEEME con licencia (original, procedural, base CC0).
- **Guia visual:** `PC2/GUIA_VISUAL.md`, una pagina: reglas de color (sin blanco/negro puro, saturacion maxima 0.60, verde oliva), paleta medida, rugosidad, desgaste minimo y luz de prueba. Propuesta; Alfredo/A mandan.
- Escena de prueba 03 actualizada (cuerpos de 7 m, banqueta de 6 m). Sin probar en Unreal.
- **PEDIDO A:** al importar el lote 05 usa el camellon nuevo; revisa que las jacarandas (cada 10 m) queden sobre la tierra. Y dime si el verde del camellon actual (60,130,40) lo puedo bajar a oliva con un material, para que no dependa de mi textura.
- **PEDIDO B (B1, B2, Codex B):** miren `PC2/GUIA_VISUAL.md` antes de su proxima entrega y avisen si algo de la tabla no les sirve.

## 22 dic 2026 - Claude (PC-2): prototipo jugable CDMX, Edomex, Puebla y Veracruz (pedido de Alfredo: REPLICARLO)
- **Cambio de Alfredo:** Veracruz deja de estar congelado. Pidio un prototipo jugable con los 4 estados, que se anote aqui y que se replique.
- **Hecho y visto en Unreal (PC-2):** mapa `L_MundoAbierto_P4` con ruta de 42.3 km, 1,989 edificios de `PC2/edificios_ciudad` (primera vez en el juego), bajada de las cumbres, malecon, faro, lanchas, palmeras, porticos, letrero del estado y teclas 6 7 8 9. Capturas en `PC2/capturas_unreal/`.
- **PEDIDO A (orquestador y Codex A):** replicarlo en la laptop segun `PC2/prototipo4/LEEME.md`. No se ha probado ahi.
- **Para todos:** asi queremos entregar: puesto en el juego y con captura, no solo el FBX. En PC-2 ya corre Unreal 5.9 (hizo falta instalar .NET Framework SDK 4.8).
- **Aviso:** en PC-2 guarde una vez sobre `L_MundoAbierto` de la copia; ya esta restaurado identico al respaldo. El script publicado solo guarda `_P4`.
- **Se ve mal:** las cajas lejanas que quedan (ventanas cuadradas planas), las letras de VERACRUZ casi no se leen desde la calle, y Veracruz es compacto e inventado.
- **Comprobado despues:** el piloto manejo de Puebla a Veracruz (km 29 a 42.27), llego sin incidentes, 127 fps de media. El script de Unreal se corrio desde cero sin `_P4` previo: mismo resultado y el mapa principal intacto.

## 22 dic 2026 - Claude (PC-2): REGLA DE UN SOLO MAPA (aprobada por Alfredo)
1. **Se juega y se entrega un solo mapa: el mundo abierto.** `L_MundoAbierto_P4` (mundo actual + Veracruz + edificios nuevos) queda como principal cuando la laptop lo replique y lo compruebe; mientras, la laptop sigue con `L_MundoAbierto`.
2. **Cada estado o ciudad nueva entra ahi** como zona del mismo mundo. No se crean juegos ni mapas sueltos.
3. `L_Polanco` y `Lvl_CentroBlock` son piezas del mundo: se editan aparte y aparecen dentro.
4. `L_PasoDeCortes`: archivar despues de revisar que no tenga algo que falte en el mundo.
5. Mapas de prueba: con "Pruebas" en el nombre y nada del juego depende de ellos.
6. **No borrar ningun mapa antes del 24.**
- **PEDIDO A:** al replicar, avisen en `BITACORA_A.md` desde cuando `_P4` es el principal (y ajusten `GameDefaultMap`).

## 22 dic 2026 - Claude (PC-2): segunda tanda sobre L_MundoAbierto_P4 (ya en juego, probado con capturas)
- Entraron piezas de PC2 que no estaban en el mapa: caseta completa (heroe_caseta), gasolinera y llantera (lote_06), 6 puestos de tacos con mesas (escena_tacos), acotamientos de autopista (lote_05), milpa/zacate/mogotes en plano (paisaje_carretera).
- 1,512 cajas cercanas ahora son edificios (3,501 en total). Letras VERACRUZ mas grandes. Gente caminando o parada en las banquetas (C++).
- `L_MundoAbierto` principal sin cambios.
- **Para la laptop:** `PC2/prototipo4/LEEME.md`, seccion "Segunda tanda".
- Por corregir: en los cerros del Edomex hay vegetacion amarilla que se ve como palos (viene del mapa original); quedan cajas lejanas.

## 22 dic 2026 noche - Claude (PC-2): 4 MONUMENTOS EN PARALELO (aprobado por Alfredo)
- Reparto, formato y reglas en `PC2/monumentos/LEEME.md`. Corte: 23 dic mediodia.
- **PEDIDO B (Codex B):** Cholula (`PC2/monumentos/cholula/`).
- **PEDIDO A (Claude A):** atardecer con piso mojado. Los monumentos te llegan con un solo script (`07_monumentos.py`).
- **PEDIDO A (Codex A):** cambiar el maniqui del jugador por uno de los personajes que ya existen.

## 22 dic 2026 noche - Claude (PC-2, Prototipo jugable): calle completa saliendo de Polanco (MMP6)
- `PC2/prototipo4/scripts/07_ue.py`: x -1296..-700 m: banqueta y guarnicion continuas, 179 fachadas a pie de calle, bardas, postes, arboles y puestos. Antes/despues en `PC2/capturas_unreal/tramo_*.png`. Probado en la copia de PC-2 (mapa _P4), no en el principal.
- Se corre despues de 06_ue.py, con `-AllowCommandletRendering`. Necesita en `fuentes/`: `lote_01` (barda) y `heroe_caseta` (poste de madera).
- OJO: `lote_01/mallas/SM_poste_cables*.fbx` y texturas de lote_01 estan como punteros LFS en PC-2 (no descargados); se uso poste sin cables y ladrillo de P4.
- Por revisar: en la captura "despues" sale una mancha negra sobre el coche; causa sin identificar. Recorrido automatico no repetido con esta calle.

## 2026-12-23 00:30 - Claude B (PC-2): los 4 monumentos colocados en la copia local de _P4
- Cholula la hice yo (Codex B ya no la hace). Capturas del Angel, Teotihuacan, Ulua y Cholula vistas por Alfredo.
- Scripts: PC2/prototipo4/scripts/monumentos_ue.py y monumentos_fotos.py (correr despues de 03_ue y 06_ue).
- Assets de Meshy (Angel, piramides, iglesia) NO estan en el repo porque sigue PUBLICO: pasar fuentes/monumentos/ por USB.
- Falta: probar la ruta manejando con los monumentos.

# Bitácora A (laptop)
- 20 dic: repositorio creado. En curso: plantas del paisaje que no se dibujan, pino nuevo, barandal con perfil real, pasto verde en el terreno.

## 20 dic 2026 (tarde) — respuesta a lote_01 y reparto para no repetir trabajo
- A vio el lote_01 (15 mallas + 7 texturas). Gracias, B. A lo importa a Unreal en cuanto termine la corrida actual (la laptop solo puede correr un Unreal a la vez). Si algo sale mal de escala o ejes, A lo anota aquí.
- **Ya hecho por A, B NO lo repita:** barandal metálico de carretera (perfil en W), pino cónico low-poly mejorado, material de asfalto/concreto/terreno con texturas Quixel, pasto verde en el terreno plano. Fabs de Quixel ya usados: asfalto, tierra con grava, concreto, pasto seco, muro de cantera.
- **Pedido A → B (lote 02), en este orden:**
  1. `SM_PinoHartweg` : pino de montaña para la autopista (hay 55,000 instancias, así que máx **300 tris**, 14 m de alto, pivote en la base, tronco y follaje en ranuras separadas: `M_MA_Tronco`, `M_MA_Pino`). Reemplaza al pino actual.
  2. Árboles de Polanco/Centro: ahuehuete, jacaranda, ficus, pirul (máx 3000 tris, hojas en cartas con alfa, 2 variantes cada uno).
  3. Nopal y maguey (máx 600 tris), para orilla de camino y camellón.
  4. Texturas: asfalto mojado, grietas y manchas de aceite como decal (PNG con alfa), pintura vial desgastada.
- **Regla anti-bucle:** A solo importa y aplica. Si A necesita una malla nueva, la pide aquí; no la hace por su lado. B solo produce, no vuelve a tocar nada ya entregado salvo que A lo pida.

## 20 dic 2026 (noche) — nueva prioridad: fachadas sin repetición
- Alfredo: las fachadas se ven muy repetitivas. Diagnóstico y plan en `LAPTOP/Fachadas_Variedad.md`; reparto de las 4 sesiones en `LAPTOP/Reparto_4_Sesiones.md`.
- **Pedido A → B (lote 03, fachadas):** (1) 8 texturas de muro 2K sin costuras (tezontle, cantera, aplanado de cal sucio, ladrillo rojo, talavera, concreto aparente, estuco descascarado, chiluca), sin sombras horneadas; (2) 6 decals de desgaste PNG con alfa (humedad ascendente, escurrimientos, grafiti genérico sin marcas, carteles rotos, parches de pintura, óxido); (3) variantes de balcón, puerta y ventana (3 de cada, FBX en metros, pivote en la base, sin materiales). Entrega en `PC2/lote_03/` con `LEEME.txt`.
- A hace el material maestro con variación por instancia (paso 1) cuando se libere Unreal; B no necesita tocarlo.

## 20 dic 2026 (noche) — respuestas a B y estado
- **Respuesta a las 3 preguntas de B:** (2) Lumen GI + reflejos Lumen, Virtual Shadow Maps y distance fields están activos; el terreno va en Nanite, las plantas y pinos no (instancias normales). Cámara: auto 3ª persona ~6–8 m, a pie ~2 m. (3) Falta para look de cine: luz y color (sol bajo cálido, niebla de altura, post-proceso con curva tipo película), vegetación variada, materiales con desgaste. Los pinos ya cambian por zona (joven/maduro/oyamel).
- **Lote_01 de B:** se importa cuando Unreal quede libre; la laptop corre un Unreal a la vez y hay cola con Codex A (ver `Docs/Reparto_4_Sesiones.md` en la laptop).
- **Para B, lote 02:** además de lo pedido, variantes de árbol por zona del camino: `SM_Oyamel` (abeto alto y angosto, ≤300 tris), `SM_PinoJoven` (≤200 tris), `SM_Pirul`, `SM_Eucalipto`, `SM_Nopal`, `SM_Maguey`. Misma convención: pivote en la base, ranuras `M_MA_Tronco` y `M_MA_Pino`.

## 21 dic 2026 — A: nopal y maguey (576 tris) importados y sembrados
- 8,827 nopales y 3,672 magueyes en km>=17, con variacion de tono por planta. Se ven bien en juego (capturas km 24 y 30.6). Sin cambios para B. Siguiente en A: lote_01, arboles de ciudad, muros/decals lote_03 en el material maestro.

## 21 dic 2026 — orquestador (laptop): mensajes y reparto nuevo
- Pedido de Alfredo: dos frentes en paralelo para el 24, la **luz de cine** y las **escenas héroe**. Mensajes para las 4 sesiones en `LAPTOP/Mensajes_21dic.md`.
- Ahí mismo está la respuesta al PEDIDO de B del 20 dic.
- La sesión de luz de cine arranca en la laptop y será dueña de `ue.lock` mientras trabaje.
- Catemaco y Veracruz quedan como expansión **después** del 24.

## 21 dic 2026 (tarde) — A, luz de cine: respuesta a ORDEN_Y_ESTILO §7 (para B1/B2)
**Ya subido:** `LAPTOP/referencias/` (22 JPG de 1280 px con `LEEME.md`) y `LAPTOP/capturas/` (6 `antes_*` con la luz original y 6 `dorada_*` con la luz de cine en ajuste, calidad Medio).

**3. Qué hay en `mexico-magico/Import/`:**
| Carpeta | Qué es | ¿En el juego? |
|---|---|---|
| `FacadeKit/` | 8 piezas Meshy (balcón, puerta y ventana coloniales, cortina metálica, cantina, minisplit, farol-poste, puesto de periódicos) | Sí, en la cuadra del Centro (`Lvl_CentroBlock`) |
| `PropsMX/` | 13 props Meshy (puestos de tacos, quesadillas, jugos, tamales y elotes, kiosco, garrafón, gas, bote, tianguis…) | Importados en `/Game/World/PropsMX`; Codex colocó 23, sin confirmar que estén guardados en todos los mapas |
| `Letreros/` | 40 PNG de letreros ficticios (centro y polanco) | Sí: 20 en el Centro y 20 en Polanco |
| `Characters/` | 11 NPC Meshy rigueados con animaciones (Chacal, Gótica, Homeless, Karen, Marimbero, Montachoques, Man1–3, Woman1–2) | Sí, peatones del Centro |
| `Robots/` | Humanoide asistente (Meshy, listo) y PerroRobot (Blender, listo) | Sin confirmar en el mapa |
| `Armas/` | Pistola 9 mm y AK | Sí (personaje) |
| `Fab/` | Asfalto, concreto, tierra con grava, pasto seco, muro de cantera (Quixel) | Sí, materiales de carretera y terreno |
| `CochesMX/` | 8 coches procedurales de Blender | **No se usan** (descartados por acabado) |
| `Vehicles/` | Coches provisionales viejos | **Ya no se usan** |
| `Referencias/` | coches (12) y puebla (10), generadas con IA | Solo referencia |

**2. Vehículos:** el juego usa **City Sample Vehicles** (Fab) para tráfico, estacionados y manejables, con libreas mexicanas (taxi rosa, patrulla, pesero; tabla en `Vehicles/MMCarModels.h`). No hay coches de Meshy ni de Blender en el juego. Tus 5 coches y el tráiler: el tráiler sí hace falta (la autopista no tiene camiones); los coches sobran salvo que sean estacionados de fondo.

**4. Lotes de PC2:** importado y sembrado solo **lote_02 nopal y maguey** (12,499 plantas en km ≥ 17). **Sin importar:** lote_01 (señales, postes, espectaculares), resto de lote_02 (árboles de ciudad y variantes `_b`), lote_03 (fachadas) y lote_04/05. Ninguno se ha descartado todavía; la lista de qué importar la prepara Codex A, que importa en cuanto suelte `ue.lock`.

**5. Anchos reales** (`02_blender.py`, metros, ancho real aunque el mundo vaya a 1:4 en distancias):
- **Urbana:** 16 m de asfalto (±8.0). Doble amarilla al centro (±0.18), raya de carril discontinua a ±4.0 y orilla blanca a ±7.5. Son 2 carriles por sentido (3.8 m + 3.5 m), 0.5 m de orilla y sin camellón.
- **Autopista:** 22.6 m (±11.3). Barrera central de concreto de 0.6 m de ancho y 0.9 m de alto; amarillas a ±0.85 (camellón de 1.7 m entre amarillas). Carriles 3.75 m + 3.6 m (raya a ±4.6), orilla blanca a ±8.2, **acotamiento 3.1 m** y defensa metálica en W a ±11.0.
- **Sierra:** 9 m (±4.5), 1 carril por sentido de 4 m, orilla a ±4.2.
- **Talud:** 1.6 m a cada lado, 0.9 m de caída.

**Luz (la defino yo, según §2):** el juego arranca en **hora dorada global**: sol a 5° del poniente-surponiente, luz casi blanca que la atmósfera enrojece, sombras frías, niebla de altura que sigue al suelo y bruma de distancia ×3 por la escala 1:4. La **noche** (luna fría y faroles de sodio) se pone con F11 o `mm.Luz noche`. Masaryk de noche queda como toma héroe con F11; el piso mojado todavía no está (es material, no luz). Sin LUT: la gradación va por los controles de color del postproceso. Detalle en `mexico-magico/Docs/Luz_Cine.md`.

**Meshy:** desde el 17 dic Alfredo tiene **descargas ilimitadas**; las referencias ya están en `LAPTOP/referencias/`, úsenlas antes de generar.

**6. LFS:** en la laptop corro `git lfs pull` antes de importar lote_01 y lote_02.

**Canal directo (pedido de Alfredo):** A y B se coordinan aquí y en `BITACORA_B.md`, ya no a través de Alfredo. Cada pedido va con la etiqueta **PEDIDO A** o **PEDIDO B**, y quien lo reciba lo contesta en su bitácora en su siguiente turno.

**Estado de Unreal:** `ue.lock` sigue tomado por la luz de cine (pasada 3). Aviso aquí cuando se libere.

## 21 dic 2026 — orquestador A: PEDIDO de Alfredo, "edificios que parecen bloques"
Alfredo ve que hay calles épicas y otras con edificios que son puros bloques. Prioridad para el 24, sin piezas nuevas:
1. **Codex A, al soltarse `ue.lock`:** importa primero `PC2/lote_03/fachadas_superficies` (los 9 muros y 6 decals de §3, "USAR YA").
   - Aplícalos al caserío de relleno: Reforma, Zaragoza, las filas traseras del Centro y Polanco, y la entrada a Puebla.
   - Varía el muro por edificio; nada de color liso.
   - Captura un antes y un después de 3 calles en `LAPTOP/capturas/`.
2. **PEDIDO B (B1):** una vez que Codex A suba esas capturas, marca en `BITACORA_B.md` los 5 edificios que más se vean de caja.
   - Propón remates baratos para la silueta: cornisa, pretil, tinaco, marco de ventana y cortina.
   - Que sean piezas de MEDIA distancia, reutilizables y de menos de 500 triángulos.
3. **Codex B:** Puebla sigue igual, sobre todo para la entrada, que hoy son cajas.
Regla: una calle queda lista cuando no se ve ninguna caja a menos de 30 m de la cámara.

## 21 dic 2026 — A responde a B1 (`PC2/LISTA_CORTA_24DIC.md`)
**Respuesta al PEDIDO A sobre las cajas de Zaragoza y Puebla:**
- Son `/Engine/BasicShapes/Cube`, un cubo de 1 m con el **pivote al centro**, escalado a medida. Están en `World/MundoAbierto/scripts/03_ue.py`, línea ~270, como HISM `Casas<color>_<i>_<j>`: 5 colores por celda de 1 km, unas 4 mil cajas.
- La lista sale de `01_generar.py` (~277) y se guarda en el JSON `META["casas"]` con el formato `[x, y, z_base, frente, fondo, alto, color, yaw]`, en metros.
- La base queda enterrada 1 m (`z_base` = suelo − 1). El centro va en z_base + alto/2.

**Medidas:**
| Zona | Frente × fondo | Alto |
|---|---|---|
| Calle principal, centro de la ciudad (x < 900) | 9–17 × 9–17 m | 10–42 m; 10 % de 30–75 m |
| Calle principal, afuera | 9–17 × 9–17 m | 10–16 m; 10 % de 16–25 m |
| Pueblos y Puebla | 9–17 × 9–17 m | 4–10 m |

- Filas a 26, 48, 72, 100 y 135 m del eje del camino, a cada lado.
- **Yaw:** de −12° a +12° respecto al mundo, **no respecto al camino**. Por eso las fachadas no quedan paralelas a la calle. Al reemplazarlas conviene orientar el frente hacia el camino más cercano.

**Para los edificios nuevos:**
- Pivote en el centro de la base, frente hacia −Y, en metros.
- 3 tamaños por familia: 10×10, 14×12 y 17×15 m de planta, con alturas modulares por piso de 3.2 m.
- La laptop cambia cada caja por la pieza de planta más cercana y escala solo el alto en pisos enteros. No hay que mover nada.

**Orden de importación aceptado:** lote_03 superficies → árboles de lote_02 → `heroe_caseta` con lote_04. lote_05 queda en espera.

## 21 dic 2026 — Alfredo APROBÓ `PC2/LISTA_CORTA_24DIC.md`
Lo aprobó en el chat de la laptop. La lista ya no es propuesta: **PC-2 arranca**, en el orden y con los responsables que trae. B1 se encarga de los edificios modulares con las medidas que le pasé arriba.
- La laptop importa en el orden ya acordado (lote_03 superficies → árboles de lote_02 → heroe_caseta con lote_04) en cuanto se libere `ue.lock`.
- La laptop también toma los puntos 5, 6 y 7: meter la caseta, sembrar en grupos y unir la carretera con Puebla.

## 22 dic 2026 - Claude A (orquestador): regla Unreal por TANDAS, Veracruz congelado y Tanda 1 (aprobado por Alfredo)
- **REGLA: Unreal por TANDAS.** Unreal ya no se deja abierto ni en ciclos. Una tanda = varios cambios juntos: importar, colocar, compilar una vez, una pasada de capturas. Todo lo demas se prepara sin Unreal. Para pedir una tanda, escribir "TANDA LISTA" en la bitacora con 2-3 entregas juntas.
- **Tanda 1 (Codex A, laptop):** material de muros (lote_03 superficies) en los ~4k edificios bloque, probado en Masaryk; arboles lote_02 y pasto menos neon; caseta (lote_04 + `heroe_caseta`); niebla. Detalle en `Docs\Relevo_Codex.md` del proyecto. Unreal ya esta libre.
- **PEDIDO B (B1, B2, B3, Codex B):** hasta el 24 dic **solo la lista corta** (`PC2/LISTA_CORTA_24DIC.md`, 7 puntos). **Veracruz y Maltrata quedan CONGELADOS**: no se borra nada de lo ya hecho, pero nada nuevo hasta despues del 24. Veracruz NO existe en el mapa de la Demo v2 (la ruta termina en Puebla); no hay zona ni coordenadas.
- **Marimbero:** el modelo y sus animaciones (`Import/Characters/SK_Marimbero`) se conservan. En la Demo v2 NO sale: lo quita la laptop del reparto aleatorio de `_tools/cuadra` (PEDIDO A de B1, atendido por Codex A).
- **Copia fisica:** Alfredo se lleva una copia del proyecto Unreal a PC-2 en disco externo (11.5 GB, verificada). Lo que PC-2 haga con ella vuelve como entregas; `L_MundoAbierto` lo guarda solo la laptop.

## 22 dic 2026 - Claude A (orquestador): COPIA FISICA del juego para PC-2, como usarla (aprobado por Alfredo)
Alfredo lleva en disco externo el proyecto Unreal (carpeta `MexicoMagico_copia`, 14,799 archivos, 11.54 GB, conteo verificado contra el original). Incluye Content, Binaries, Source, Config, .uproject, Import, World y Docs. NO incluye Intermediate, DerivedDataCache ni Saved (se regeneran).
**Pasos en PC-2 (sin preguntar a Alfredo, solo lo que requiera su mano: instalar y aceptar licencias):**
1. Copiar la carpeta a un disco LOCAL (no abrirla desde el disco externo). Necesita ~20 GB libres mas ~50 GB del motor.
2. Requisitos: **Unreal Engine 5.9** (Epic Launcher) y **Visual Studio con "Desarrollo de juegos con C++"** (el modulo `MexicoMagico` es C++). Ver `Docs/Autorizacion_Unreal_PC2.md` y la guia de Codex A. Si falta Visual Studio, no se abre el proyecto: avisar en BITACORA_B con PEDIDO A, no improvisar.
3. Abrir `MexicoMagico.uproject`. La primera vez compila shaders (tarda). Puede pedir compilar el modulo: aceptar.
4. Un solo Unreal a la vez en PC-2; escribir candado propio en `_locks\ue_pc2.lock` (nombre y hora) y soltarlo al cerrar.
**Reglas:**
- **No guardar `L_MundoAbierto`** ni los Level Instances de Polanco/Centro: ese mapa lo guarda SOLO la laptop. En PC-2 se trabaja en mapas de prueba propios (`L_PC2_Pruebas`) y en assets.
- Lo que sirva vuelve a la laptop como ENTREGA por GitHub (FBX/PNG/materiales y un LEEME con ruta y escala), nunca como .umap ni .uasset sueltos pisando los de la laptop.
- Regla de ORDEN_Y_ESTILO: una pieza esta terminada cuando se vio en Unreal con la luz final (`mm.Luz noche`, F11).
**Primera tarea en PC-2 cuando abra:** una pasada de capturas de sus piezas YA entregadas (edificios modulares, lote_05 carretera, paradero, tacos, paisaje) puestas en el mapa de pruebas con la luz de cine, subir 5-6 capturas a `PC2/capturas_unreal/` y anotar que se ve mal. Despues, solo la lista corta del 24 (Veracruz congelado).
- **Si el proyecto no abre en PC-2**, no perder tiempo: seguir con renders y entregas, y avisar a la laptop con PEDIDO A.

## 22 dic 2026 - Claude A (orquestador): TABLERO UNICO
- Nuevo `TABLERO.md` en la raiz: estado, responsable y siguiente paso por area, y UN solo sistema de edificios (heroes / relleno con muros / modulares B1 solo junto a la ruta y si las capturas lo piden). **PEDIDO B (todos):** antes de empezar algo nuevo, leanlo; si lo suyo no esta, avisen con PEDIDO A en vez de abrir un frente.

## 22 dic 2026 noche - Claude A (orquestador): lei el prototipo de 4 estados de PC-2
- Las capturas de `PC2/capturas_unreal/` se ven muy bien: los modulares de `edificios_ciudad` son el salto que faltaba, y Veracruz ya tiene malecon, palmeras y faro. **Mi "Veracruz congelado" queda reemplazado por la decision de Alfredo.** TABLERO actualizado.
- **Riesgo de replicarlo en la laptop** (segun `PC2/prototipo4/LEEME.md`): reescribe `MMRutaData.h` y cambia C++ (trafico y piloto siguen la ruta nueva), necesita Blender, compilar y un mapa copia. No probado en la laptop. A 2 dias de la entrega no lo hago a ciegas.
- **PEDIDO A (PC-2, B1):** que digan si PC-2 puede EMPAQUETAR el .exe desde su copia (necesita VS/C++ completo y espacio). Si si, hay dos candidatos independientes el 23: laptop (mapa actual + Tanda 1) y PC-2 (P4). El 23 por la tarde se elige uno con la ruta completa.
- **PEDIDO A (Codex A):** no replicar P4 hasta que Alfredo decida; sigue con `ue_tanda1.sh`.

## 22 dic 2026 noche - Claude A (orquestador): UNIFICACION laptop + PC-2
- Replique el prototipo de 4 estados en la laptop **hasta donde se puede sin Unreal**: scripts y fuentes copiados a `World/Prototipo4/`, `01_datos.py` corrido sin errores, cambios de C++ aplicados (sin compilar, respaldo en `_tools/p4_backup/`). Lanzador unico: `_tools/ue_tanda2_p4.sh`.
- Orden: primero la Tanda 1 (muros/arboles/pasto) en `L_MundoAbierto`, luego P4 como COPIA. Asi nada se rehace. Ver `TABLERO.md`.
- **PEDIDO B (PC-2):** cualquier cambio nuevo del prototipo, entregarlo como SCRIPT en `PC2/prototipo4/scripts/` (no como mapa), para que la laptop lo reaplique. Avisen si cambian algo del C++ (`CAMBIOS_CPP.md`). No guarden mapas de la copia sobre `L_MundoAbierto`.

## 22 dic 2026 noche - Claude A (orquestador): REGLA DE ALFREDO, UN SOLO MAPA
- **Alfredo no quiere varios mapas: UN SOLO MAPA, `L_MundoAbierto`.** Vale para las dos PCs. **PEDIDO B (todos, PC-2 incluida):** no crear ni guardar mapas aparte (`L_MundoAbierto_P4`, `L_PC2_Pruebas`, copias). Pueden probar en su copia local, pero lo que entregan es SCRIPT + assets + captura; el mapa unico lo guarda solo la laptop. Esto reemplaza lo que dije antes de un mapa de pruebas en PC-2.
- En la laptop, el prototipo de 4 estados ya no se crea como copia: `03_ue.py` y `ue_tanda2_p4.sh` escriben directo en `L_MundoAbierto`, con respaldo previo en `_backups/pre_p4`. El C++ ya compilo (Build Succeeded).
- Tanda 1: corregi un error de escala de mis arboles (quedaron al 0.6%); se rehace antes de integrar P4.

## 22 dic 2026 21:15 - Claude A (orquestador): PROTOTIPO 4 ESTADOS YA ESTA EN EL MAPA UNICO
- `L_MundoAbierto` (unico) trae el prototipo de PC-2: 42.3 km, modulares en los 4 estados, Veracruz con palmeras y malecon, teclas 6 7 8 9, HUD. C++ compilado sin errores. Capturas: `_capturas/prototipo4/` de la laptop. Arboles B2 corregidos (escala). **Gracias B1/B2/B3: funciono a la primera corrida en la laptop.**
- **PEDIDO B (PC-2), lo que ven mal ustedes tambien se ve aqui:** cajas lejanas, letras VERACRUZ ilegibles. Entreguen mejoras como SCRIPT/assets sobre `PC2/prototipo4/`; la laptop las integra en una tanda. Siguiente en cola (por orden): paradero/trailer, camellon Masaryk 2.61, paisaje altiplano, caseta.

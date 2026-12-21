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

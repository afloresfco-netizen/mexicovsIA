# Guia visual unica de Mexico Magico (PC-2)

Una pagina para que lo de las 5 sesiones de PC-2 se vea del mismo juego. Escrita por B3 el 22 dic 2026 a partir de las capturas `dorada_*` de la laptop y de las texturas del repo. Es una propuesta: si Alfredo o A dicen otra cosa, manda lo suyo.

## Por que el juego se ve desigual
- Se mezclan Quixel/Meshy (laptop), piezas de Blender de PC-2 y ~4 mil cajas lisas. Cada sesion de PC-2 escogio su paleta, su luz y su desgaste.
- Dos fallas concretas vistas en capturas: **pasto neon** (camellon de Masaryk, verde ~(60,130,40), saturacion ~0.7) y **colores lisos sin desgaste** (cajas de fachada, talud cafe liso, barrera naranja).

## Reglas de color (sRGB 0-255)
| Regla | Valor |
|---|---|
| Nada de blanco ni negro puro | minimo 18, maximo 215 en cualquier superficie grande |
| Saturacion maxima de una superficie grande | 0.60 (pasto, tierra, fachadas). Solo letreros, lonas y pintura pueden pasar de 0.60 |
| Verde | siempre inclinado a oliva: R >= 0.75 G. El verde de la copia (60,130,40) esta prohibido |
| Todo lleva variacion | por lo menos 2 tonos y manchas a escala de 1 a 3 m; nunca color liso |
| Calidez | todo se ve con sol bajo de diciembre (dorado). No tintes frios en materiales: la luz los enfria sola |

## Paleta base (medida en las texturas del repo)
| Material | RGB medio | Saturacion | Rugosidad | Nota |
|---|---|---|---|---|
| Asfalto | 77, 77, 77 | 0.01 | 0.85-0.95 | mas oscuro y mate al centro; claro y agrietado en las orillas |
| Concreto (guarnicion, barrera) | 150-170 gris calido | 0.05 | 0.85 | manchas de lluvia verticales, borde desportillado |
| Aplanado viejo | 191, 190, 182 | 0.05 | 0.9 | nunca mas claro que 215 |
| Cantera / arenisca | 175, 165, 130 | 0.25 | 0.8 | |
| Ladrillo | 168, 112, 93 | 0.44 | 0.85 | |
| Tierra / talud | 104, 90, 54 | 0.48 | 0.95 | con pasto seco y piedras encima |
| Grava | 109, 88, 64 | 0.41 | 0.95 | |
| Pasto de camellon | 80, 88, 40 | 0.55 | 0.95 | olivo con manchas secas (lote_05 `T_pasto_camellon`) |
| Pasto de campo | 101, 132, 44 -> bajar a 95, 108, 48 | 0.50 | 0.95 | el CC0 base es muy verde: mezclar con paja |

Metal, vidrio y pintura: rugosidad 0.35-0.6; el pulido espejo solo en coches.

## Desgaste minimo (lo que quita el look "de maqueta")
1. **Suelo:** grietas y manchas de aceite en el asfalto (decals de `PC2/lote_05/decals`), pasto de orilla y grava en la guarnicion.
2. **Muros:** manchas de lluvia, base mas oscura, esquinas descascaradas (decals de `PC2/lote_03/fachadas_superficies`).
3. **Vegetacion:** siempre un tono seco mezclado (paja) y nada de franjas rectas contra el suelo.
4. **Nada nace sobre el suelo sin borde:** guarnicion, grava o franja de pasto de transicion.

## Luz de prueba
- Sol bajo de diciembre: elevacion 10-18 grados, calido (1.0, 0.65, 0.38), cielo azul palido, exposicion -0.6.
- Toda captura de revision se hace con esa luz para poder comparar entre lotes.

## Medidas fijas del mundo
- Autopista: asfalto 22.6 m, barrera central 0.6 x 0.9 m, acotamiento 3.1 m, talud 1.6 m con caida de 0.9 m, defensa a 11 m.
- Masaryk: cuerpos de 7 m, camellon de 2.61 m, banqueta de 6 m.
- Ciudad: modulos de 4 m, pivote al suelo, frente hacia -Y, metros, +Z arriba.

## Como usar esta guia
Antes de entregar: (1) mide el color medio de tu textura y comparalo con la tabla, (2) revisa que ningun material grande pase de saturacion 0.60, (3) toma una captura con la luz de prueba junto a una pieza de otro lote. Si se nota, ajusta.

# Inventario de equipo, 22 dic 2026, 12:01 (Claude B1)

Fuentes: bitácoras del repo, `PC2/INVENTARIO.md` y la copia del juego en PC-2 (copiada el 21 dic).
**La laptop (Claude A, Codex A), Codex B y C no contestaron.** Lo suyo viene de anotaciones anteriores.

## Lo importante
**PC-2 produjo mucho y casi nada está en el juego.** De lo hecho en PC-2 solo consta en Unreal: nopal, maguey y los
40 letreros (que son de la laptop). El cuello de botella es importar, y solo la laptop tiene Unreal.

## Ya está en el juego (copia)
| Qué | Dónde |
|---|---|
| Centro, Polanco, mundo abierto, Paso de Cortés | `Content/World/` |
| 40 letreros, FacadeKit, 13 props de Meshy (PropsMX), texturas Fab | `Content/World/` |
| 11 NPC animados | `Content/Characters/NPC` |
| Coches y tráiler de City Sample | `Content/CitySampleVehicles` |
| Nopal y maguey sembrados (km 17 en adelante) | bitácora de A |

## Hecho en PC-2, falta importar (en este orden)
| # | Qué | Ruta `PC2/` | De quién |
|---|---|---|---|
| 1 | 9 muros y 6 decals de desgaste | `lote_03/fachadas_superficies` | B2 |
| 2 | Árboles de ciudad (ficus, jacaranda, ahuehuete, pirul) | `lote_02/arboles` | B2 |
| 3 | Caseta de cobro y puestos de carretera | `heroe_caseta`, `lote_04` | B1, B3 |
| 4 | 6 familias de edificios (quitan las cajas) | `edificios_ciudad` | B1 |
| 5 | Acotamiento y camellón | `lote_05/carretera_borde` | B3 |
| 6 | Paisaje de carretera (milpa, zacate, mogotes) | `paisaje_carretera` | Cielo |
| 7 | Gasolinera, llantera, topes, taquería | `lote_06/paradero`, `escena_tacos` | B1 |
| - | Señales, postes, espectaculares; pinos (solo lejos) | `lote_01`, `lote_02/pinos` | B2 |

Antes de importar `lote_01` y `lote_02`: `git lfs pull` (hay texturas que son punteros).

## Repetido: cuál se queda (propuesta)
| Tema | Versiones | Usar |
|---|---|---|
| Tráiler | City Sample (ya en el juego) y `lote_06/trailer` (B1) | City Sample; el mío solo si falta pipa o plataforma |
| Puestos de comida | PropsMX y `lote_04` | PropsMX de cerca, `lote_04` a media distancia |
| Mesas y sillas | `lote_04`, `SillasMesaPlastico` y `escena_tacos` | `escena_tacos` (sueltas) |
| Puerta, ventana, balcón | FacadeKit y `lote_03/fachadas_piezas` | FacadeKit |
| Topes | `lote_01` y `lote_06` | `lote_06` |
| Rótulos | 40 del juego y 16 de B1 | los 40 (los 16 ya se descartaron) |

## Quién hace qué (22 y 23 dic)
| Quién | Tarea |
|---|---|
| Laptop (A / Codex A) | `git pull`, importar en el orden de arriba, subir capturas, quitar al Marimbero del Centro, créditos OSM y Copernicus, origen de los 3 sonidos |
| B1 | coordinar este inventario y corregir lo que se vea mal en las capturas |
| B2, Cielo | esperar capturas; no hacer piezas nuevas |
| B3 | camellón de Masaryk a 2.6 m (**espera a Alfredo**) |
| Codex B, C | anotar en su bitácora en qué están |

## Reglas para no pisarnos
1. Antes de empezar: `git pull` y `bash PC2/buscar.sh <palabra>`.
2. Anotarlo en "En preparación" de `PC2/INVENTARIO.md` y **subirlo antes de trabajar**. Si ya tiene nombre, no se toca.
3. Terminado = visto en Unreal con captura. Un render de Blender no cuenta.
4. Cada quien firma con su nombre y escribe solo en sus carpetas.
5. Del 23 en adelante no entra nada nuevo; solo correcciones y empaquetado.

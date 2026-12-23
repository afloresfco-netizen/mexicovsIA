# Lo que ya existe — revisar ANTES de generar

Una linea por cosa. Quien haga algo nuevo agrega su linea en el mismo commit. Buscar: `bash PC2/buscar.sh <palabra>`.

## Solo en la laptop (`mexico-magico/Import/`, no esta en GitHub: se pide, no se rehace)
Fuente: respuesta de A en `BITACORA_A.md`, 21 dic.

| Que | Donde | En el juego |
|---|---|---|
| 40 letreros ficticios de Centro y Polanco (PNG) | `Letreros/` | si, 20 y 20 |
| Fachada: balcon, puerta y ventana coloniales, cortina metalica, cantina, minisplit, farol-poste, puesto de periodicos (Meshy) | `FacadeKit/` | si, Centro |
| 13 props: puestos de tacos, quesadillas, jugos, tamales y elotes, kiosco, garrafon, gas, bote, tianguis (Meshy) | `PropsMX/` | importados |
| 11 personajes NPC rigueados y animados (Meshy) | `Characters/` | si |
| Humanoide asistente y perro robot | `Robots/` | sin confirmar |
| Pistola y AK | `Armas/` | si |
| Asfalto, concreto, grava, pasto seco, muro de cantera (Quixel) | `Fab/` | si |
| Coches: City Sample Vehicles. No hacer coches | Fab | si |

## En GitHub
| Que | Donde |
|---|---|
| Piramides del Sol y la Luna, Teotihuacan, v1 procedural: 4 FBX, plataforma y plaza, texturas de piedra (B3; detalle Meshy pendiente) | `PC2/monumentos/teotihuacan/` |
| Guia visual unica: paleta, saturacion maxima, rugosidad, desgaste y luz de prueba (B3) | `PC2/GUIA_VISUAL.md` |
| Referencias IA: 12 coches y 10 de Puebla | `LAPTOP/referencias/` |
| Capturas del juego | `LAPTOP/capturas/` |
| Senales verdes, postes, bardas, espectaculares, topes; texturas pasto, talavera, ladrillo, cantera, aplanado | `PC2/lote_01/` |
| Arboles (ahuehuete, jacaranda, ficus, pirul, nopal, maguey), pinos, texturas CC0 | `PC2/lote_02/` |
| Ficus y jacaranda para camara cercana (hoja real), corteza de jacaranda | `PC2/lote_02/arboles/` |
| Arboles de hoja real y pinos del lote 02 ya puestos en Unreal (L_MundoAbierto_P4 de PC-2, 23 dic; script local World/ArbolesLuz/arboles_ue.py, repetirlo si se vuelve a sembrar) | solo en PC-2, `/Game/World/ArbolesLuz` |
| 9 muros y 6 decals de desgaste | `PC2/lote_03/fachadas_superficies/` |
| Muestra de balcon, puerta y ventana (Codex B) | `PC2/lote_03/fachadas_piezas/` |
| Puestos de comida, sillas, mesas, sombrillas, cajones; 20 letreros de puesto | `PC2/lote_04/` |
| Acotamiento (3.1 m, talud), camellon (barrera 0.9 m, jardinera 2/4 m y Masaryk 2.61 m), guarnicion, delineadores; asfalto, grava, talud, pasto de camellon, lineas, decals (v2 con anchos reales, B3) | `PC2/lote_05/` |
| Caseta de cobro, pluma, comal, lona, foquitos, conos; layout | `PC2/heroe_caseta/` |
| 6 edificios de ciudad modulares x 3 plantas (72 FBX), ventanas con interior, cortina metalica; usan los 40 letreros | `PC2/edificios_ciudad/` |
| 40 letreros en JPG | `LAPTOP/referencias/letreros/` |
| Paisaje de carretera del altiplano: tramo de 240 m (layout), milpa seca, zacate, mogote de rastrojo | `PC2/paisaje_carretera/` |

## En preparacion (no duplicar)
| Que | Quien |
|---|---|
| Orilla de carretera y camellon | B3 |
| Puebla colonial | Codex B |
| Trailer: tractocamion + caja seca, plataforma, pipa (`PC2/lote_06/trailer`), publicado | B1 |
| Gasolinera, llantera, topes, 17 FBX (`PC2/lote_06/paradero`), publicado | B1 |
| Cazo de carnitas (Meshy), silla y mesa de plastico sueltas, servicio de mesa; escena de parada de tacos (`PC2/escena_tacos`), publicado | B1 |

## Prototipo de 4 estados
| Que | Donde |
|---|---|
| Ruta a Veracruz, malecon, faro, lanchas, palmera, porticos de estado, teclas de viaje; como replicarlo | `PC2/prototipo4/` |
| Capturas en Unreal de los 4 estados | `PC2/capturas_unreal/` |
- prototipo4 (segunda tanda, 22 dic): scripts 05_datos.py y 06_ue.py integran caseta, lote_04/05/06, tacos y paisaje en L_MundoAbierto_P4; peatones en CAMBIOS_CPP.md
- San Juan de Ulua (monumento Veracruz, 11k tris, FBX + ficha) | `PC2/monumentos/ulua/` | no
| Angel de la Independencia (monumento, ~45 m) | `PC2/monumentos/angel/` | no, falta colocar |
| Cholula: cerro-piramide y santuario (monumento) | PC2/monumentos/cholula/ (FBX privado solo en PC-2) | si, en copia local P4 |
- Agua de Veracruz (23 dic): mar con olas, color por profundidad y espuma en orilla y rocas, texturas propias por codigo; `PC2/prototipo4/scripts/agua_datos.py`, `agua_ue.py`, `agua_fotos.py`. En copia local P4; correr despues de 03_ue.py
- Ciudades junto a la ruta (CDMX con plaza del Angel, Puebla, Veracruz): banquetas, calles interiores, fachadas, mobiliario, puestos, arboles, coches y gente con piezas existentes. Correr al final: PC2/prototipo4/scripts/ciudades_ue.py (etiqueta MMCIU); fotos con ciudades_fotos.py. Aplicado solo en L_MundoAbierto_P4 de PC-2

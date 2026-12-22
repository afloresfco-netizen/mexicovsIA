# Orden y estilo — México Mágico

21 dic 2026, escrito por Claude B (PC-2) a petición de Alfredo: "hemos perdido el control… siento que todo el juego no está unificado, ayúdame a darle orden a todo".

**Estado: APROBADO por Alfredo el 21 dic 2026.** Lo marcado con [HECHO] está comprobado en el repo. Los cambios a este documento los decide Alfredo.

## 1. Qué pasó
1. [HECHO] **Las referencias nunca llegaron a PC-2.** Están en la laptop (`mexico-magico/Import/Referencias/`) y no en el repo. PC-2 modeló sin verlas.
2. [HECHO] **Nadie escribió una guía visual.** Las sesiones de PC-2 confirmaron que eligieron paleta, luz y nivel de detalle por su cuenta.
3. [HECHO] **Se produce mucho y se integra poco.** PC-2 lleva 83 FBX publicados; en `BITACORA_A.md` solo consta la siembra de 2 (nopal y maguey). Puede haber más importados sin anotar: que A lo confirme.
4. [HECHO] **Nombres repetidos.** Tres sesiones firman "Claude B".
5. [HECHO] **29 archivos de `lote_01` y `lote_02` se ven como punteros LFS** en PC-2 (los reales existen; ver sección 7).

## 2. El look (uno solo para todos)
Meta en palabras de Alfredo: "fotorrealista y cinematográfico, de calidad cerca a GTA y Cyberpunk". México con dignidad, sin estereotipos, marcas ficticias.

**Luz.** La manda la sesión de luz de cine de la laptop; nadie más define hora ni color.
- Carretera, caseta, Paso de Cortés: hora dorada, sol bajo y cálido, sombras frías, niebla de altura.
- Masaryk: noche, piso mojado, luz de aparadores.
- 5 de Mayo y zócalo de Puebla: falta decidir; propuesta, tarde dorada.
- Referencia provisional de ambiente: `PC2/heroe_caseta/capturas/captura_01_heroe.png` (solo la luz; los coches y props no son el nivel final).

**Materiales.** Es lo que más separa "juguete" de "real".
- Base fotográfica (Megascans gratis, ambientCG, Poly Haven). Lo procedural solo para letreros, talavera y piezas lejanas.
- Nada de color plano ni limpio: toda pieza lleva variación de rugosidad, polvo abajo, desgaste en cantos.
- Colores saturados solo como acento (lona, letrero, talavera), decolorados por el sol.
- Un solo material maestro, de la laptop. PC-2 entrega texturas y nombres de ranura.
- Densidad de textura: 512 px/m en general, 1024 px/m a menos de 3 m de la cámara.

**Forma.** Cantos biselados, nada perfectamente recto ni repetido, grosores reales. Metros, pivote en la base.

**Distancia: cada pieza declara su clase en el LEEME.**
| Clase | Distancia | Exigencia |
|---|---|---|
| CERCA | menos de 5 m | foto o Meshy/Megascans, desgaste único |
| MEDIA | 5 a 30 m | modelo propio con textura fotográfica |
| LEJOS | más de 30 m | bajo poligonaje aceptable |

## 3. Inventario de PC-2 y qué hacer con cada cosa
Calificado viendo los renders de Blender, no el juego. La columna "uso" es mi opinión.

| Entrega | Contenido | Uso |
|---|---|---|
| `lote_03/fachadas_superficies` | 9 muros, 6 decals | **USAR YA.** Lo más realista que tenemos |
| `lote_02/texturas_cc0` | 4 texturas de foto | **USAR YA** |
| `lote_05/carretera_borde` | acotamiento, camellón, decals | **USAR**, con el asfalto Quixel de la laptop; ajustar anchos |
| `lote_04/puestos_carretera` | 5 puestos y props | **USAR a MEDIA**; retexturizar antes de acercar la cámara |
| `lote_02/arboles` | 8 árboles, nopal, maguey | **USAR a MEDIA/LEJOS**; el nopal se ve de juguete de cerca |
| `lote_02/pinos` | 3 pinos | **SOLO LEJOS**; junto a la carretera se nota el cartón |
| `lote_01` | señales, postes, bardas, espectaculares | **SOLO LEJOS**; el tope queda sustituido por el de lote_06 |
| `heroe_caseta` | 23 piezas, layout, 3 capturas | **USAR layout y luz**; los 5 coches se sustituyen por los del juego si los hay |
| `lote_03/fachadas_piezas` | puerta, ventana, balcón | **REHACER**: muestra sin textura ni detalle |
| `lote_06` (sin publicar) | 21 piezas: tráilers, gasolinera, llantera, topes | **EN PAUSA**: borrador, falta acabado |

## 4. Imágenes: buscar antes de generar
En PC-2 solo hay renders propios (en `previews/`, `escenas/` y `capturas/` de cada lote). De los trabajos recientes de Higgsfield se abrieron 3 de muestra: una es un personaje de cuerpo completo del 13 dic (con modelo 3D y rig de ese mismo día), que podría ser del juego; las otras 2 son ilustraciones de otro proyecto.

**Regla obligatoria, para todas las sesiones (pedido de Alfredo, 21 dic: "desperdiciamos tokens"):**
1. Antes de generar cualquier cosa (letrero, textura, modelo, imagen): `bash PC2/buscar.sh <palabra>` y leer `PC2/INVENTARIO.md`.
2. Si existe en GitHub, se usa. Si esta solo en la laptop, se pide con PEDIDO A y no se rehace.
3. Si no aparece pero otro pudo haberlo hecho (Codex, otra sesion), preguntar antes.
4. Al empezar algo, anotarlo en "En preparacion"; al entregar, agregar su linea. Lo que no esta en la lista, para los demas no existe.

## 5. Un responsable por tema
| Tema | Responsable |
|---|---|
| Decisión final de look | Alfredo |
| Luz, mapa principal, `ue.lock` | Claude A, luz de cine |
| Importar e integrar lo de `PC2/`, material maestro | Codex A, cuando se libere `ue.lock` |
| Carretera, escenas héroe, este documento | **Claude B1** (sesión "Nuevos mensajes GitHub") |
| Vegetación y texturas | **Claude B2** (sesión "México Mágico assets") |
| Corrección de lotes 04 y 05 | **Claude B3** (sesión "Mejoras de carretera") |
| Puebla colonial | Codex B |
| Letreros, radio, diálogos | C |

Cada quien firma con su nombre exacto en commits y bitácora.

## 6. Del 21 al 24
1. **Pausa de piezas nuevas en PC-2** hasta ver las capturas del juego. Codex B puede seguir con Puebla, según las secciones 2 y 3.
2. **Día 21–22:** la laptop sube referencias y capturas, fija la luz e importa lo marcado USAR.
3. **Día 22:** Alfredo ve 5 capturas del juego, una por escena héroe, y marca lo que más se ve de juguete.
4. **Día 22–23:** PC-2 rehace solo eso, primero lo que esté CERCA.
5. **Día 23:** ruta completa una vez y empaquetado. No entra nada nuevo.
6. **Después del 24:** agua, Maltrata, Veracruz, puentes si no alcanzan.

**Una pieza está terminada cuando** se vio en Unreal con la luz final y hay captura en `LAPTOP/capturas/`. Un render de Blender no cuenta.

## 7. Pedidos a la laptop
1. Subir a `LAPTOP/referencias/` las referencias en JPG de 1280 px, con una lista de qué es cada una.
2. Subir a `LAPTOP/capturas/` 5 o 6 capturas actuales del juego.
3. Listar qué hay en `mexico-magico/Import/` (kits de Meshy, personajes, robots, vehículos) y qué está ya en el mapa.
4. Decir qué lotes de `PC2/` están importados y cuáles se descartaron.
5. Dar el ancho real de carril, acotamiento y camellón.
6. Correr `git lfs pull` antes de importar `lote_01` y `lote_02`.

## 8. Zonas de los NPC (regla de Alfredo, 22 dic 2026)
"Cada NPC debe tener zonas": algunos pueden estar en cualquier lugar; los de una region solo en su region.
| NPC | Donde puede aparecer |
|---|---|
| Marimbero (traje jarocho) | SOLO Veracruz. Nunca en Centro, Polanco, puestos de comida de carretera ni Puebla |
| Man1, Man2, Man3, Woman1, Woman2, Chacal, Montachoques, Gotica, Karen, Homeless | cualquier zona |

- Todo NPC nuevo declara su zona antes de entrar al juego. Ropa o utileria regional = solo su region.
- La lista que leen los scripts es `PC2/zonas_npc.json`. Vale para peatones, escenas y capturas.


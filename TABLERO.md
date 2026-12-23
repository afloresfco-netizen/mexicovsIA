# TABLERO ÚNICO
> **REGLA DE ALFREDO: UN SOLO MAPA, `L_MundoAbierto`.** Nadie crea ni guarda otros mapas del mundo (nada de `_P4`, `_Pruebas`, copias). Lo nuevo se entrega como SCRIPT o assets y se aplica al mapa único en una tanda. Los Level Instances (Polanco, Centro) son partes de ese mapa, no mapas aparte.
 — Demo v2, 24 dic 2026
**Este es el único lugar donde se ve el estado. Si algo no está aquí, no cuenta.** Lo actualiza Claude A (orquestador) al final de cada tanda; los demás solo escriben sus entregas en su bitácora y yo las paso aquí.
Regla de oro: una pieza está terminada cuando se vio en Unreal con la luz final (ORDEN_Y_ESTILO). Estados: **EN JUEGO** (visto en captura) · **IMPORTADO** (en el proyecto, sin ver) · **ENTREGADO** (en GitHub, sin importar) · **PAUSADO**.

## Un solo sistema de edificios (decisión, 22 dic)
| Capa | Qué es | Dónde | Estado |
|---|---|---|---|
| 1. Héroes | Centro y Polanco hechos a mano (Level Instances) | laptop | EN JUEGO |
| 2. Relleno | ~4k cubos con muros reales (lote_03, 5 materiales) | laptop | IMPORTADO, falta ver en captura |
| 3. Modulares B1 | 6 tipos x 3 tamaños por piso (`PC2/edificios_ciudad`), 72 piezas | PC-2 | **EN JUEGO en PC-2** (`L_MundoAbierto_P4`, 1,989 edificios, capturas en `PC2/capturas_unreal/`); falta en la laptop |
Los modulares reemplazan cubos SOLO junto a la ruta (Masaryk, acceso al Centro, entrada a Puebla) y SOLO si las capturas de hoy muestran que los cubos con muros no bastan. Nada más.

## Áreas y responsable (uno por área)
| Área | Responsable | Estado | Siguiente paso |
|---|---|---|---|
| Luz de cine | Claude A | EN JUEGO | solo ajustes en código |
| Muros de relleno | Codex A | IMPORTADO | ver captura |
| Árboles (ficus/jacaranda B2) | Codex A | IMPORTADO | `ue_tanda1.sh` (cambia mallas, baja pasto) |
| Carretera: borde, camellon 2.61 m | B3 → Codex A | ENTREGADO | importar y ver (Tanda 2) |
| Paisaje altiplano (milpa, zacate) | B2 → Codex A | ENTREGADO | importar y sembrar (Tanda 2) |
| Caseta | Codex A | ENTREGADO, sin probar | decidir mañana a.m. tras capturas |
| Paradero, tráiler, tacos | B1/B3 → Codex A | ENTREGADO | solo si sobra tiempo |
| Puebla colonial | Codex B | EN CURSO | lo que esté listo el 23 a mediodía |
| Prototipo 4 estados (CDMX, Edomex, Puebla, Veracruz) | PC-2 (hecho) | **EN JUEGO en PC-2**, ruta de 42.3 km | **DECISIÓN DE ALFREDO 22 dic noche:** cómo entra a la Demo (ver BITACORA_A). Veracruz ya NO está congelado (lo descongeló Alfredo) |
| Marimbero | Codex A | quitado del reparto de CDMX | solo en Veracruz |

## Calendario (fijo)
- **22 noche:** Tanda 1 (una corrida de Unreal + capturas antes/después).
- **23 mañana:** Tanda 2 (importar carretera + paisaje + lo que decidan las capturas) y arreglos. **23 tarde:** ruta completa UNA vez. **23 noche:** empaquetar .exe.
- **Nada nuevo entra después del mediodía del 23.**

## Canal
- Pedidos entre sesiones: BITACORA_A / BITACORA_B (PEDIDO A / PEDIDO B). Alfredo no es mensajero.
- Unreal: tandas, un candado (`_locks/ue.lock`), >90 min sin proceso = abandonado.

## Un solo camino de integración (22 dic noche)
1. **Tanda 1** en `L_MundoAbierto` (muros ya puestos, árboles B2, pasto) → capturas.
2. **Tanda 2** = el prototipo de 4 estados de PC-2 se escribe DIRECTO en `L_MundoAbierto` (un solo mapa, con respaldo previo): hereda lo de la laptop y suma modulares, Veracruz y teclas 6-9. Scripts y C++ ya preparados en la laptop (sin compilar). Nada se tira: lo de PC-2 y lo de la laptop terminan en el mismo mapa.
3. La Demo sale de `L_MundoAbierto`. Si algo falla, se restaura el respaldo `_backups/pre_p4`.

## ESTADO 22 dic 21:15 (laptop, un solo mapa)
- **HECHO y visto en captura:** `L_MundoAbierto` ya trae el prototipo de 4 estados: ruta de 42.3 km, modulares de B1 en CDMX/Edomex/Puebla/Veracruz, palmeras y malecon, teclas 6-9, HUD del estado, arboles de B2 a escala correcta (2,930), muros del lote_03 en las cajas que quedan. C++ compilado. Capturas en `_capturas/prototipo4/`. Respaldo previo en `_backups/pre_p4` (el `_P4` copia se movio a `_backups/p4_copia`; ya no existe como mapa).
- **Pendiente:** pasto neon (no se encontro la linea del material), caseta, paradero/trailer, ruta completa del 23, empaquetado.

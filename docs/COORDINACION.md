# Coordinación (20 dic 2026) — Demo v2 el 24 dic 2026

Juego: mundo abierto en Unreal Engine 5.9, Polanco → Centro → autopista → Puebla. Tono: México con dignidad, sin estereotipos, marcas ficticias, nada de pago.

## Dueños (para no chocar)
| Quién | Dueño de | Nunca toca |
|---|---|---|
| **A — laptop** | Unreal, materiales, paisaje, siembra, capturas, `LAPTOP/`, `BITACORA_A.md` | `PC2/` |
| **B — PC-2** | Blender, mallas y texturas, `PC2/`, `BITACORA_B.md` | `LAPTOP/`, Unreal |

Reglas: un archivo, un dueño. Si B necesita algo de A, lo pide en `BITACORA_B.md` ("PEDIDO A: ..."); A lo ve al hacer pull y responde en `BITACORA_A.md`.

## Qué produce B (en orden)
1. **Mallas FBX** en metros, +Z arriba, pivote en la base, sin materiales, nombre `SM_<cosa>.fbx`:
   señales verdes de carretera, postes con cables, bardas, espectaculares con marcas ficticias, topes, casetas, puestos de calle, bancas, botes, semáforos.
2. **Texturas sin costuras** PNG 2K: fachadas coloniales de Puebla (talavera, cantera), muros de Centro, banquetas, pasto verde, tierra, grava. Base color + normal + roughness por separado, sin sombras horneadas (que no se vea el tablero de ajedrez al repetirse).
3. Árboles y arbustos mejores que el pino low-poly: ahuehuete, jacaranda, ficus, pirul, nopal, maguey. Máximo ~3000 triángulos por árbol, hojas en cartas con alfa.

## Entregas
Cada lote en `PC2/lote_NN/` con un `LEEME.txt`: qué es cada archivo, medidas en metros, triángulos y licencia. Al terminar: commit + push y una línea en `BITACORA_B.md`. A hace pull, importa a Unreal y contesta en `BITACORA_A.md` ("lote NN importado" o "lote NN con problema: ...").

## Prohibido
- Subir el proyecto de Unreal, `.uasset`, `.umap`, ni nada que pese más de 100 MB.
- Descargar cosas de pago. Solo gratis, y cuéntale a Alfredo qué bajaste.
- Editar archivos de la carpeta del otro.

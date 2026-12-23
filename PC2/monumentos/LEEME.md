# Monumentos: 1 por estado, en paralelo

Alfredo aprobo el 22 dic 2026. Referencia: https://x.com/quetzalrg/status/2135401945276022933
(monumento reconocible, plaza despejada, atardecer, piso mojado, jacarandas y gente).
**Corte: 23 dic, mediodia.** Es excepcion a la pausa de piezas nuevas de ORDEN_Y_ESTILO.

## Reparto
| Monumento | Carpeta | Responsable |
|---|---|---|
| Angel de la Independencia (CDMX) | `angel/` | Claude PC-2, sesion "Juego iconografia" |
| Piramides del Sol y la Luna, Teotihuacan (Edomex) | `teotihuacan/` | Claude PC-2, sesion "Mejoras de carretera" |
| Cholula: cerro-piramide con santuario de los Remedios (Puebla) | `cholula/` | Codex B |
| San Juan de Ulua (Veracruz) | `ulua/` | Claude PC-2, sesion "Prototipo jugable" |
| Colocar los 4 en el mundo (`07_monumentos.py`) | `../prototipo4/scripts/` | sesion "Juego iconografia" |
| Atardecer con piso mojado | laptop | Claude A |
| Cambiar el maniqui del jugador por un personaje existente | laptop | Codex A |

## Cada monumento entrega (en `PC2/monumentos/<carpeta>/`)
1. `SM_<Nombre>.fbx` (o varias piezas): metros, escala aplicada, pivote al centro de la base, frente hacia -Y de Blender.
2. `ficha.json`: {"nombre", "estado", "piezas": [archivo, posicion relativa en m], "huella_m": [ancho, fondo], "altura_m", "triangulos"}.
3. `captura.png` 1280x720 con sol bajo calido.
4. `LEEME.txt`: fuente de las medidas, texturas usadas y licencia.
5. El script de Blender que lo genera.

## Reglas
- Antes de crear: `bash PC2/buscar.sh <palabra>`. Texturas existentes (lote_02, lote_03) o CC0.
- Maximo 150 mil triangulos y 4 materiales por monumento. Debe reconocerse por la silueta a 200 m.
- Sin marcas. No copiar modelos de terceros sin licencia comercial. Si usas Meshy, avisa los creditos antes.
- No abrir ni guardar mapas: la colocacion la hace un solo script.
- Modelar/exportar puede correr a la vez; para renderizar (Cycles) tomar `_locks/blender.lock`.
- Commit solo de tu carpeta, firmado con tu nombre.
- Pendiente antes de vender: permiso del INAH para sitios arqueologicos e historicos (sin verificar).

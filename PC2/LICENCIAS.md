# Licencias para vender México Mágico (revisión del 21 dic 2026, Claude B1)

Revisé la copia del juego en PC-2 y el repo. No es asesoría legal. No abrí el proyecto en Unreal,
así que no comprobé qué archivos entran en el paquete final.

No encontré nada que claramente prohíba la venta. Faltan confirmar o corregir los puntos de abajo.

## Antes de vender
| # | Qué | Riesgo | Qué hacer |
|---|---|---|---|
| 1 | Modelos de Meshy (props, personajes, fachadas, robots) | Si se generaron en plan gratis son CC BY 4.0: se pueden vender dando crédito. En plan de pago son tuyos (si no los publicaste en Meshy Community). | Confirmar el plan. Según Meshy, al suscribirte puedes cambiar a privados los que hiciste gratis. |
| 2 | OpenStreetMap (calles y manzanas del Centro) | Licencia ODbL: crédito obligatorio. Si se distribuyen los datos modificados, van con la misma licencia. | Crédito "© OpenStreetMap contributors, ODbL" en el juego. No incluir los .json de OSM en el paquete. |
| 3 | Relieve Copernicus DEM (Paso de Cortés) | Pide aviso de atribución. No leí su texto vigente. | Añadir el aviso a los créditos. |
| 4 | Audio: S_Motor, S_Claxon, S_Choque | No encontré de dónde salieron. | Que la laptop diga el origen o se reemplazan. |
| 5 | Fuentes de Windows (Arial, Impact, Segoe UI) en calcas de coches_mx y mapa de Paso de Cortés | Zona gris para juegos. | Regenerar con DejaVu o Liberation (libres). |
| 6 | "CDMX / LIMPIA CDMX" en botes de basura | Parece señalética oficial. | Cambiar por un nombre inventado. |
| 7 | Edificios y nombres reales (Torre Latinoamericana, Banco de México, Sanborns, Salón Corona) | Marcas de terceros si aparecen rotuladas. No revisé las texturas de esos edificios. | Revisarlas en el juego y quitar rótulos reales. |
| 8 | Coches de coches_mx "que recuerdan a íconos" | Bajo: sin logos ni nombres. Docs dice que ya no se usan. | No empaquetarlos. |
| 9 | Import/Referencias (fotos de coches y Puebla) | Origen desconocido. | Solo referencia; no empaquetar. |

## Se puede vender
- **Fab (texturas de suelo):** la licencia estándar permite distribuir el juego con ellas; no revenderlas sueltas.
  Falta revisar la ficha de cada una.
- **City Sample Vehicles:** solo en productos hechos con Unreal (lo sé por fuentes secundarias; confirmar en su ficha de Fab).
- **Higgsfield (cazo):** no reclama propiedad ni limita el uso comercial. Puede usar lo generado para entrenar.
- **Imágenes de concepto de Gemini:** solo se usaron como referencia. No leí los términos de Google.
- **Contenido de plantillas de Epic (maniquíes, armas, variantes):** para juegos en Unreal. No releí el EULA.
- **Hecho por script en este repo, DejaVu/Liberation y marcas inventadas** (Don Beto, La Chispa, letreros).

## Fuentes leídas
- https://help.meshy.ai/en/articles/9992001-can-i-use-my-generated-assets-for-commercial-projects
- https://www.meshy.ai/terms-of-use (actualizado 4 dic 2026)
- https://higgsfield.ai/terms-of-use-agreement (16 dic 2026)
- https://www.fab.com/eula (solo el resumen)
- https://www.openstreetmap.org/copyright
- Fuentes de Windows: https://learn.microsoft.com/typography/fonts/font-faq (vista por buscador)
- City Sample: https://www.fab.com/listings/008fe959-5511-428e-93bd-f99b1179f6d5 (vista por buscador)

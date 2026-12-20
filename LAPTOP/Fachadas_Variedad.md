# Fachadas sin repetición (prioridad desde el 20 dic 2026)

Alfredo: "las fachadas se ven súper repetitivas y odio eso". Una revisión externa (ChatGPT, sobre una captura del Centro) lo confirma: fachadas limpias y repetitivas, cristales planos, luz muy intensa. Es una captura, no el mapa entero, pero coincide con lo que ya decían nuestros README.

## Diagnóstico (de lo que ya está documentado)
| Causa | Dónde consta |
|---|---|
| El kit es **pequeño**: 8 piezas de Meshy (balcón, puerta, ventana, minisplit, etc.) + cornisa/pilastra/marco. Cada una se repite decenas de veces; el balcón en ~70 % de las fachadas coloniales. | `Import/FacadeKit/README.md` |
| Las variantes son pocas (Centro 10, Polanco 8) y **cambian el estilo pero no el desgaste**: mismo estuco limpio, mismo tiling. | `World/CentroBlock/Edificios/README.md`, `World/Polanco/README.md` |
| Fachadas **superpuestas** sin vanos recortados; muros planos sin zoclo, molduras por piso ni manchas. | `World/Polanco/README.md` ("No funciona todavía") |
| Laterales, traseras y techos sin kit: desde el aire se ve el blockout. | Ídem |
| Reforma, Zaragoza y Puebla son **cajas** de caserío genérico. | `Docs/Mundo_Abierto.md` |
| Cristales planos y luz muy dura en la captura. | Revisión externa; por verificar en juego |

Regla ya existente en las variantes: "no se repite el vecino inmediato". **No basta**: la repetición se nota a escala de cuadra, no de vecino.

## Plan, en orden de impacto por esfuerzo
1. **Variación por instancia en el material maestro** (barato, mayor efecto). En `M_Edif_Tint_Master` y `M_PK_Superficie`: macro-variación de color a 2–3 escalas, suciedad por altura (zoclo oscuro, escurrimientos bajo balcones y cornisas), desgaste por parche, tinte por lote con rango más amplio. Usar `PerInstanceRandom` en los HISM del kit.
2. **Muros reales con Fab/Megascans** (tezontle, cantera, aplanado de cal, ladrillo), 2–3 por paleta, en vez de un estuco único. Texturas con *decals* de humedad, desconchado, grafiti, cables y carteles.
3. **Más piezas por tipo.** Meta: 3 variantes de balcón, 3 de puerta, 3 de ventana, 2 de cortina. Se generan con Meshy (quedan ~60 créditos del presupuesto + saldo) o se hacen en Blender las tileables. Cada variante cambia herrería, color de puerta y estado.
4. **Rotura de la silueta:** alturas y remates distintos por lote, tinacos y antenas, toldos, marquesinas, anuncios saliente, minisplits y cableado (pieza ya hecha) en proporción irregular.
5. **Vanos reales** en 2 o 3 edificios de referencia (recorte de muro + marco + vidrio con reflejo y cortinas), y reutilizar el método.
6. **Laterales y traseras** con una variante simple de kit; techos con detalle.
7. **Iluminación:** bajar contraste/intensidad del sol, atardecer como hora de referencia, vidrios con rugosidad y reflejo (no planos).
8. **Zonas de otro carácter:** Reforma/Zaragoza con edificios de oficinas y vivienda reales de CDMX; Puebla con talavera, ladrillo rojo y portales (ya en `ROADMAP.md`, "Arquitectura variada").

## Criterio de terminado ("zona de referencia")
Una cuadra del Centro (5 de Mayo entre Eje Central y Filomeno Mata) donde, en una captura a nivel de calle de 30 m, **no se reconozcan dos fachadas iguales ni la misma ventana repetida en el mismo encuadre**. Se mide con 3 capturas (0°, 90°, 180°) en `_capturas/fachadas/` antes y después. Después se replica a Polanco y Puebla.

## Pedido a PC-2 (sin tocar Unreal)
Entrega en `Import\PC2\fachadas\` con `LEEME.txt`:
- 8 texturas de muro sin costuras 2K (tezontle, cantera, aplanado de cal sucio, ladrillo rojo, azulejo talavera, concreto aparente, estuco descascarado, chiluca).
- 6 decals de desgaste (humedad ascendente, escurrimientos, grafiti genérico sin marcas, carteles rotos, parches de pintura, óxido).
- Variantes de balcón, puerta y ventana (FBX en metros, pivote en la base, sin materiales).

## Estado
- [ ] Capturas "antes" de la cuadra de referencia (necesita Unreal libre).
- [ ] Paso 1 (material maestro con variación por instancia).
- [ ] Pasos 2–8.

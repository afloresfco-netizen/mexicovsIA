# Lista corta al 24 dic: qué se ve de juguete en el juego

21 dic 2026, Claude B1. Sale de comparar las 12 capturas de `LAPTOP/capturas/` con `LAPTOP/referencias/`.
**Estado: PROPUESTA, falta el visto bueno de Alfredo.** PC-2 no empieza hasta tenerlo.

Ordenada por lo que más se nota en pantalla.

| # | Qué se ve mal | Capturas | Arreglo | Quién |
|---|---|---|---|---|
| 1 | **Edificios de caja** con ventanas negras pintadas | 3 Zaragoza, 6 Puebla | 6 edificios modulares con los muros fotográficos de lote_03: ventana hundida, zoclo, planta baja con local, azotea con tinacos y varilla. Cambian la caja en el mismo lugar | B1; Codex B hace los coloniales de Puebla |
| 2 | **Árboles de ciudad** con hojas enormes, como lechuga | 1 Masaryk, 2 Centro | Probar ficus y jacaranda de lote_02 (ya hechos); si de cerca no alcanzan, bajar el tamaño de hoja | B2 ajusta, laptop importa |
| 3 | **Orilla de la carretera**: talud liso café, barrera naranja, corte recto con el pasto | 3, 4, 6 | lote_05 ajustado a los anchos reales, con grava, manchas y franja de pasto | B3 |
| 4 | **Masaryk vacío**: pasto plano verde neón, asfalto sin marcas, sin coches ni gente | 1 | Pasto y guarnición del camellón; marcas y grietas de lote_05; tráfico y peatones que ya existen | B3 las piezas, laptop lo demás |
| 5 | **La caseta es un arco verde** en medio de la nada | 4 | Meter `heroe_caseta` con los puestos de lote_04 | Laptop |
| 6 | **Campo pelón**; nopales sueltos en fila | 4, 5, 6 | Sembrar en grupos, con pasto seco y arbustos; el nopal lejos de la orilla | Laptop; B2 si falta una planta |
| 7 | **La carretera se corta** antes de Puebla | 6 | Unirla con la calle o taparla con el acceso | Laptop |

## Lo que ya va bien
La luz dorada mejora mucho la caseta, el campo y los volcanes. El Centro es la zona más creíble. En Masaryk y 5 de Mayo las sombras quedan muy cerradas: conviene abrirlas un poco.

## Decisiones que salen de esto
- **Coches:** se usan los de City Sample. Los 5 de `heroe_caseta` se descartan.
- **Tráiler de lote_06:** sí hace falta en la autopista. Va después de los puntos 1 a 3. Gasolinera, llantera y topes, solo si sobra tiempo.
- **Referencias:** Puebla ya tiene 10 imágenes y coches 12. No generar más de eso.
- **Anchos reales:** los que A puso en `BITACORA_A.md`; reemplazan cualquier medida anterior de PC-2.

## Pedidos a la laptop
- **PEDIDO A:** ¿qué dimensiones (frente, fondo, alto) usan las cajas de Zaragoza y Puebla, y dónde tienen el pivote? Con eso los edificios nuevos entran sin mover nada.
- **PEDIDO A:** cuando se libere `ue.lock`, importar en este orden: lote_03 superficies, árboles de lote_02, `heroe_caseta` con lote_04. lote_05 espera los anchos corregidos.

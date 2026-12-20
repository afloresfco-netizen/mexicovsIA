# Reparto de cuatro sesiones — México Mágico

20 diciembre 2026. Este reparto complementa `Plan_Produccion.md`, `Fachadas_Variedad.md`, `Relevo_Codex.md` y `Coordinacion_2PC.md`. Meta: un juego mexicano muy jugable, fotorrealista, cinematográfico y ligero, con fachadas variadas. Las sesiones no se comunican automáticamente: cada una debe leer el relevo y registrar lo que hace. No significa que estas cuatro sesiones ya estén iniciadas o trabajando.

## Asignación

### 1. Laptop — Claude A: paisaje y carretera
- Continúa la tarea ya en curso de visibilidad del paisaje y suelo de carretera. Termina su prueba y capturas, registra el resultado y libera su propio `ue.lock`.
- Entrega: estado de las plantas, cambios realizados, mapa y capturas, incidencias y medición disponible. No comenzar otro trabajo de Unreal antes de consultar la cola.
- Mantén los actores y cambios de Codex; no regenerar `L_MundoAbierto` ni ejecutar `ue.sh mundo`.

### 2. Laptop — Codex A: integración y auditoría
- Mientras Claude A usa Unreal: revisar documentos, preparar criterios de prueba y plan de variedad sin tocar archivos del proyecto que estén siendo editados.
- Cuando Unreal esté libre y se haya verificado el candado: confirmar estado real de los 23 props y letreros asignados en el relevo; evitar duplicarlos. Cargar de nuevo el mapa antes de editar. Ejecutar una auditoría breve de movimiento, cámara, conducción, interacción, vida urbana, fachadas y rendimiento; capturas y reporte.
- Tras acordar la cola: llevar la cuadra de referencia y variación de materiales a Unreal. El material maestro tiene un solo responsable a la vez. Importar únicamente entregas revisadas de PC-2; no tocar C++ de tráfico, rescate, personaje ni CitySampleVehicles mientras continúe la reserva.
- Entrega: informe de auditoría con defectos, prioridades y evidencia; después comparativa de la cuadra y mediciones.

### 3. PC-2 — Claude B: referencias y superficies
- Primero confirma si ve la carpeta compartida `Import/PC2/`; si no, trabaja localmente y avisa a Alfredo para copiar por USB o nube. No asumir que los candados se comparten o se sincronizan en tiempo real.
- Crear el lote de texturas y decals pedido en `Fachadas_Variedad.md`: comenzar con una pequeña muestra de muros y desgaste, luego ampliar tras revisión. Incluir referencias, medidas, mapas, resolución, licencia y vista previa en `LEEME.txt`. No utilizar logotipos o marcas reales.
- Preparar el lote en carpeta propia `fachadas_superficies/`; no editar contenido de Unreal ni archivos del otro productor. Confirmar la disponibilidad de Blender antes de usarlo y coordinar con Codex B; se permite trabajar en imágenes y documentación mientras tanto.

### 4. PC-2 — Codex B: piezas arquitectónicas y validación
- Confirmar acceso a la carpeta y leer el pedido en `Fachadas_Variedad.md`. Preparar un primer conjunto pequeño de variaciones de balcón, puerta y ventana para Centro, priorizando siluetas y proporciones diferentes. Continuar con las cantidades del pedido solo después de revisar la muestra.
- Coordinar con Claude B el uso exclusivo de Blender en esa PC. No abrir el proyecto de Unreal. Preparar FBX en metros, pivote coherente, orientación y medidas documentadas; incluir capturas, fuente, licencia, número de piezas y materiales/texturas necesarios en `LEEME.txt`.
- Entregar en carpeta propia `fachadas_piezas/`. Antes de avisar de un lote, validar que abre, medidas, geometría, nombres y dependencias. No prometer compatibilidad con Unreal hasta que la laptop lo importe y pruebe.

## Orden y límites compartidos
1. Claude A termina la tarea activa; Codex A no arranca Unreal/UBT mientras el candado indique uso. No eliminar un candado ajeno ni interpretar su antigüedad como liberación: verificar con el dueño o proceso.
2. Hay un solo Unreal y un solo Blender por PC. Las sesiones de cada PC acuerdan turnos. En laptop respetar `_locks/ue.lock` y `_locks/blender.lock` y las instrucciones de ejecución del relevo; no compilar con juego abierto.
3. En PC-2, nadie toca `MexicoMagico/`, ni ejecuta scripts que cambien el proyecto. Las entregas se preparan en carpetas separadas, se señalan como listas solo al terminar y se pasan a laptop para revisión e importación.
4. No sobrescribir bitácoras ni editar simultáneamente el mismo archivo. Al empezar y terminar, registrar responsable, equipo, alcance, archivos, fecha, estado, prueba y siguiente paso en el canal de relevo acordado. Si la carpeta no está compartida o hay conflicto, cada sesión prepara su nota local y Alfredo o Codex A la incorpora en una sola pasada.
5. Antes de modificar archivos existentes, respaldo verificable. No borrar ni rehacer actores `MMPaisaje`, `MM_PropsMX_*` o `MMMundo`; respetar propiedad de los demás trabajos. No descargar recursos de pago; respetar la regla existente de consultar antes de descargar recursos de Fab y documentar licencias.
6. Primero una muestra pequeña y medible; luego se amplía. Para evitar fachadas repetitivas, cambiar proporciones, entradas, ritmo de ventanas, alturas y remates, además de materiales. No dar por cerrado un trabajo sin prueba apropiada.
7. Presupuesto provisional: apuntar a 30 FPS sostenidos o más en la laptop a 1080p de salida en calidad media; medir tiempos de cuadro, memoria y tirones en juego y versión empaquetada. 60 FPS es una aspiración sujeta a perfil. No confundir el FPS histórico con el actual.

## Mensajes listos para copiar

**Claude A — laptop:** «Continúa tu tarea actual de paisaje. Antes de editar, lee `Docs/Reparto_4_Sesiones.md` y el relevo. Termina con prueba y capturas, anota qué quedó hecho y libera tu candado. No empieces otra tarea de Unreal hasta coordinar la cola.»

**Codex A — laptop:** «Lee `Docs/Reparto_4_Sesiones.md`, `Docs/Relevo_Codex.md` y el plan de fachadas. Mientras Claude usa Unreal, prepara la auditoría. Cuando el candado esté libre, confirma props y letreros y prueba juego/rendimiento sin duplicar ni regenerar mapas. Reporta evidencia y prepara la cuadra de referencia.»

**Claude B — PC-2:** «Lee el reparto y `Docs/Fachadas_Variedad.md`; confirma si ves `Import/PC2/`. Encárgate de una muestra de texturas y decals para fachadas, con vista previa, licencia y LEEME, en tu propia carpeta. No abras Unreal. Coordina Blender con Codex B.»

**Codex B — PC-2:** «Lee el reparto y `Docs/Fachadas_Variedad.md`; confirma si ves `Import/PC2/`. Prepara una muestra de balcones, puertas y ventanas variados con medidas, FBX y LEEME, en tu propia carpeta. No abras Unreal. Coordina Blender con Claude B.»

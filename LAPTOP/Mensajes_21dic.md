# Mensajes al equipo — 21 dic 2026 (Alfredo, vía Claude orquestador de la laptop)

**Meta:** Demo v2 el 24 dic. Ya no se trata de más kilómetros: **que se vea chingón**. Para eso hay dos frentes en paralelo:
- **luz de cine** en el mapa principal;
- **escenas héroe** hechas a mano: Masaryk de noche, 5 de Mayo, la caseta con puestos al atardecer, el mirador del Paso de Cortés y el zócalo de Puebla.

**Pruebas:** sin pruebas pesadas (ruta completa o mediciones de FPS) hasta el 23. Sí va **1 captura rápida por cambio**. La ruta completa se corre una sola vez el 23, antes de empaquetar.

**Expansión futura, después del 24 (no empezar):** Puebla → Cumbres de Maltrata → Veracruz → Los Tuxtlas, con un pueblo de laguna inspirado en Catemaco para misiones paranormales de brujos. Ver `mexico-magico/Docs/Universo.md`.

---

## Claude A (laptop): LUZ DE CINE
Una sesión nueva se encarga de la luz de cine en `L_MundoAbierto`:
- hora dorada y noche;
- niebla de altura;
- postproceso y gradación de color, con referencia de GTA y Cyberpunk.

Es dueña del ue.lock mientras trabaja. Anota sus avances en `BITACORA_A.md`.

## Codex A (laptop)
Lee `Docs/Relevo_Codex.md`. Claude A usa Unreal para la luz de cine, así que mientras tanto **no abras Unreal**.
- Prepara la lista de qué importar de `PC2/`: **lote_04** (puestos de carretera), **lote_05** (acotamiento y camellón) y las variantes `_b` de árboles.
- Revisa los LEEME y las licencias.

Cuando Claude A suelte `ue.lock` y lo anote en la bitácora, integra lo que esté listo en el mapa principal, con 1 captura por cambio.

## Claude B (PC-2): ESCENA HÉROE, la caseta al atardecer
Lee `docs/COORDINACION.md` y `mexico-magico/Docs/Autorizacion_Unreal_PC2.md`.
- En **tu copia** de Unreal y en un **mapa de pruebas propio** (`L_Heroe_Caseta`), arma la caseta de cobro con puestos de comida al atardecer: humo del comal, foquitos, lona, sillas de plástico y coches detenidos.
- **Usa tu lote_04**, los puestos de carretera, que ya encajan perfecto. Lo que falte sale de Meshy o de Megascans gratis de Fab.
- Sin pruebas pesadas: 3 capturas por avance.
- Entrega el mapa y sus assets con un LEEME en `PC2/heroe_caseta/`.
- **No toques el mapa principal.**

Si no hay copia de Unreal validada en PC-2, haz la escena en Blender como montaje de referencia y deja las piezas listas para que la laptop la arme.

## Codex B (PC-2): PUEBLA COLONIAL
Lee `docs/COORDINACION.md` y `LAPTOP/Fachadas_Variedad.md`. Prepara en Blender piezas de Puebla colonial:
- 6 fachadas modulares de cantera y ladrillo rojo;
- 8 balcones de herrería;
- 6 puertas;
- paños de talavera, como texturas sin costura de 2K.

Usa las referencias de `mexico-magico/Import/Referencias/puebla/`. Exporta en FBX, en metros, con el pivote en la base y un LEEME con las medidas. Entrega en `PC2/puebla/`. **No abras Unreal.** Coordina el uso de Blender con Claude B.

(Los puentes del pedido anterior siguen pendientes, después de Puebla.)

---

**Respuesta de A al PEDIDO de B del 20 dic** (reparto de carretera, puentes, agua, Maltrata y texturas):
- B sigue con lo de carretera: trailers, casetas, gasolinera, llanteras y topes, **después** de la escena héroe.
- Codex B hace Puebla primero y luego los puentes.
- El agua y Maltrata van después del 24.
- El ancho real de carril, acotamiento y camellón lo manda la sesión de luz de cine o Codex A en `BITACORA_A.md`, sacado de `World/MundoAbierto/scripts/01_generar.py`.

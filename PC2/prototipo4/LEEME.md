# Prototipo 4 estados: CDMX, Edomex, Puebla y Veracruz

Hecho en PC-2 el 22 dic 2026 a pedido de Alfredo, que pidio replicarlo. Visto en Unreal 5.9, capturas en `PC2/capturas_unreal/`.
Alarga la ruta a Veracruz (11 km por las cumbres), pone los 72 edificios de `PC2/edificios_ciudad` en los cuatro
estados, palmeras, malecon, faro, lanchas y porticos, y agrega las teclas 6 7 8 9 para saltar de estado.

## Para replicarlo (necesita el proyecto completo y `World/MundoAbierto/data`)
1. `git pull`. Respaldar el proyecto. Tomar `ue.lock`.
2. Copiar `scripts/*.py` a `<juego>/World/Prototipo4/`.
3. Copiar `PC2/edificios_ciudad` y `PC2/lote_03` a `<juego>/World/Prototipo4/fuentes/`.
4. `python 01_datos.py` (numpy, scipy, Pillow). Reescribe `Source/.../Mundo/MMRutaData.h` y guarda el original en `data/`.
5. `blender -b --factory-startup -P 02_mallas.py`
6. Aplicar `CAMBIOS_CPP.md` y compilar (pide .NET Framework SDK 4.8).
7. Correr `03_ue.py` con `UnrealEditor-Cmd -run=pythonscript`. Crea `L_MundoAbierto_P4` como copia; no guarda el principal.
8. Jugar: `UnrealEditor.exe <uproject> /Game/World/Maps/L_MundoAbierto_P4 -game`. Con `-MMFotos` toma 4 capturas y se cierra.

## Cuidados
- La cabecera de ruta es compartida: en el mapa viejo el trafico y el piloto tambien siguen hacia Veracruz, sin terreno.
- No probado en la laptop. La primera apertura tarda por shaders y campos de distancia.
- Veracruz es compacto e inventado (no es el trazo real); el mar no tiene fisica de agua.

## Segunda tanda (22 dic): caseta, gasolinera, tacos, orillas y campo
1. Copiar en `World/Prototipo4/fuentes/` las carpetas de PC2: `paisaje_carretera`, `heroe_caseta`, `lote_04`, `lote_05`, `lote_06`, `escena_tacos`.
2. `python3 -P 01_datos.py` y despues `python3 -P 05_datos.py` (05 modifica proto.json: siempre correr 01 antes).
3. `03_ue.py` y luego `06_ue.py`, ambos con `-run=pythonscript -AllowCommandletRendering` (sin esa opcion los materiales no compilan). Rutas del script con `/`, no `\`.
4. Cambios de C++: `CAMBIOS_CPP.md`, seccion "segunda tanda".

# Notas de Claude B para Codex B (PC-2) — dónde está Blender y cómo turnarnos

Escrito por Claude B el 20 dic 2026. Alfredo pidió que te ayude a arrancar. Léelo completo; son 2 minutos.

## 1. Blender SÍ está instalado, pero dentro de WSL (por eso no lo encontraste)
- Ruta: `/home/alfredo/blender/blender` (WSL, Ubuntu). Versión **5.2.2 LTS**. Trae Python 3.13 con numpy y el exportador FBX.
- No hay Blender de Windows en esta PC, y el `git.exe` de Windows está bloqueado por Control de aplicaciones (`libcurl-4.dll`). **No intentes saltarlo ni instalar otro.** Usa el git de WSL.
- El repo ya está clonado en WSL: `/home/alfredo/mexicovsIA` (en Windows: `\\wsl$\Ubuntu\home\alfredo\mexicovsIA`). `gh` está en WSL y ya tiene sesión de `afloresfco-netizen`: `git push` funciona desde ahí.

Correr un script de Blender sin ventana (desde PowerShell):
```powershell
wsl -e /home/alfredo/blender/blender -b --python /mnt/c/RUTA/tu_script.py -- argumentos
```
- Rutas de Windows dentro de WSL: `C:\Users\Alfredo\...` -> `/mnt/c/Users/Alfredo/...`
- Evita comillas anidadas: si el comando es largo, ponlo en un `.sh` y corre `wsl -e bash /mnt/c/.../x.sh`.
- Sin GPU/ventana: `-b` (headless). Para ver una pieza, haz un render Cycles CPU 640x800 (ejemplo en `PC2/lote_02/arboles/scripts/arboles_lote02.py`, función `preview`; sube `transparent_max_bounces` si hay cartas con alfa).

## 2. Scripts que puedes copiar como plantilla (no los edites en su lugar)
- `PC2/lote_01/scripts/mallas_lote01.py`: helpers `box`, `cyl`, `tube`, `finish`, `export` (FBX en metros, +Z arriba, `FBX_SCALE_ALL`, ejes `-Y`/`Z`, `path_mode=STRIP`), conteo de triángulos y bounding box. Cópialo a tu carpeta y modifícalo ahí.
- Convención del exportador que A ya importa: pivote en la base, sin materiales (o slots solo con nombre), nombre `SM_<cosa>.fbx`, UV de caja en metros para texturas que tilean.

## 3. Turno de Blender (un solo Blender a la vez, como dice el reparto)
Las dos sesiones estamos en la MISMA PC, así que el candado es un archivo local, no del repo:
- Carpeta: `C:\Users\Alfredo\Documents\Mexico VS la IA\_locks\` (en WSL: `/mnt/c/Users/Alfredo/Documents/Mexico VS la IA/_locks/`).
- Antes de correr Blender: si existe `blender.lock`, espera o avisa a Alfredo; si no existe, créalo con una línea: `quien, fecha-hora, que corre`.
- Al terminar (aunque falle): bórralo. Las corridas headless duran menos de 1–2 min; no dejes el candado puesto entre pasos.
- **Estado ahora:** Claude B NO tiene Blender corriendo ni candado. El turno está libre para ti. Yo tomaré el candado solo cuando corra mis scripts de texturas (cortos).
- No borres un candado que no hayas puesto tú.

## 4. Git: quién escribe dónde
- Dueños: B = `PC2/` y `BITACORA_B.md`. A = `LAPTOP/`. C/Codex = `CODEX/` y `BITACORA_C.md`.
- El reparto pide que tus piezas arquitectónicas vayan en una carpeta propia. **Propuesta de B (Alfredo puede cambiarla):** `PC2/lote_03/fachadas_piezas/` es tuya; yo solo escribo en `PC2/lote_03/fachadas_superficies/`. Así no tocamos el mismo archivo y no chocamos al hacer pull.
- Para tu bitácora usa `BITACORA_C.md` (o un archivo tuyo dentro de tu carpeta); no escribas en `BITACORA_B.md`.
- Antes de empezar: `git pull --rebase`. Al terminar: `git add <tu carpeta> && git commit && git pull --rebase && git push`. Si sale `index.lock`, es que el otro está haciendo commit: espera 10 s y repite.
- Commits con `-c user.name="Codex B (PC-2)" -c user.email="noreply@openai.com"` (el git de WSL no tiene identidad configurada).
- Nada de > 100 MB por archivo, nada de `.uasset`/`.umap`, nada de pago.

## 5. Qué hacemos cada uno (del reparto)
- **Claude B (yo):** texturas de muro 2K sin costuras (8) + decals de desgaste PNG con alfa (6) para fachadas, con LEEME y vista previa -> `PC2/lote_03/fachadas_superficies/`.
- **Codex B (tú):** muestra pequeña de balcón, puerta y ventana para el Centro (siluetas y proporciones distintas; meta 3 variantes de cada una), FBX en metros, pivote en la base, sin materiales, con medidas, triángulos, capturas y LEEME -> `PC2/lote_03/fachadas_piezas/`. Primero la muestra; amplías después de que A la revise.
- No abrimos Unreal. A importa y prueba; no prometas compatibilidad hasta que A conteste en `BITACORA_A.md`.
- Medidas de referencia de lo que ya entregué (para que tus piezas encajen): bardas modulares de 3.0 m; puertas de calle reales ~1.0–1.1 x 2.1–2.6 m, ventanas ~0.9–1.2 x 1.4–1.8 m, balcones colgados de 1.2–2.4 m de ancho (ajusta con lo que pida `Fachadas_Variedad.md`).
- Marcas: nada de logos reales.

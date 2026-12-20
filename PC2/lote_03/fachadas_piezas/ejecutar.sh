#!/bin/bash
set -euo pipefail
base='/mnt/c/Users/Alfredo/Documents/Mexico VS la IA'
mkdir -p "$base/_locks"
lock="$base/_locks/blender.lock"
if ! (set -o noclobber; printf 'Codex B, %s, muestra de fachadas\n' "$(date -Is)" > "$lock") 2>/dev/null; then
    echo 'Blender ocupado: existe un candado; no se ha modificado.' >&2
    exit 1
fi
trap 'rm -f -- "$lock"' EXIT
script_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
/home/alfredo/blender/blender -b --python-exit-code 1 --python "$script_dir/generar.py"

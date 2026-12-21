#!/bin/bash
# Uso: bash PC2/buscar.sh letrero [otra palabra...]   -> que hay ya hecho antes de generar algo
cd "$(dirname "$0")/.." || exit 1
timeout 60 git fetch -q origin || echo "AVISO: no se pudo actualizar desde GitHub; la busqueda puede estar vieja"
for w in "$@"; do
  echo "===== $w: en la lista (PC2/INVENTARIO.md)"; git show origin/main:PC2/INVENTARIO.md | grep -i -- "$w" || echo "  nada"
  echo "===== $w: archivos en GitHub"; git ls-tree -r --name-only origin/main | grep -i -- "$w" | head -25 || echo "  nada"
  echo "===== $w: menciones en bitacoras"; git grep -i -n -- "$w" origin/main -- 'BITACORA_*.md' | cut -c1-200 | head -10 || echo "  nada"
done

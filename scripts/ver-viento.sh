#!/bin/sh
# Abrir la entrega existente sin regenerar árboles ni escribir en sus GLB.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
project=${1:-"$root/artifacts/produccion/viento-02/godot"}
engine=${GODOT_BIN:-"$HOME/repos/godot/openworld-forever/.tools/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64"}
if [ ! -f "$project/e.res" ] || [ ! -f "$project/d.res" ]; then
    echo "Faltan las mallas de viento en $project. Comprueba el montaje o prepara el proyecto con scripts/oak_wind.py." >&2
    exit 1
fi
exec "$engine" --audio-driver Dummy --path "$project"

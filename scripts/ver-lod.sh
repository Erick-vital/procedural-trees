#!/bin/sh
# Abrir un maduro ya preparado sin repetir las exportaciones.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
project=${1:-"$root/artifacts/produccion/lod-01/3100/godot"}
engine=${GODOT_BIN:-"$HOME/repos/godot/openworld-forever/.tools/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64"}
for asset in lod0.res lod1.res lod2.res lod3.res impostor.png; do
    if [ ! -f "$project/$asset" ]; then
        echo "Falta $asset en $project. Comprueba el montaje o prepara la familia con scripts/oak_lod.py." >&2
        exit 1
    fi
done
exec "$engine" --audio-driver Dummy --disable-vsync --max-fps 60 --path "$project"

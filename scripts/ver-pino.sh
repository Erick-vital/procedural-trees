#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
delivery=pino-p1-03
builder=pine_distribution.py
if [ "${1:-}" = "--adulto" ]; then
    shift
    delivery=pino-p2-02
    builder=pine_layers.py
fi
project=${1:-"$root/artifacts/produccion/$delivery/godot"}
engine=${GODOT_BIN:-"$HOME/repos/godot/openworld-forever/.tools/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64"}
if [ ! -f "$project/cameras.json" ]; then
    echo "Falta el visor. Comprueba el montaje o genera las muestras con scripts/$builder." >&2
    exit 1
fi
exec "$engine" --audio-driver Dummy --path "$project"

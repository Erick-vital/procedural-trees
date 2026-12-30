#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
delivery=abedul-a1-03
builder=birch_distribution.py
if [ "${1:-}" = "--uniones" ]; then
    shift
    delivery=abedul-a4-01
    builder=birch_joints.py
elif [ "${1:-}" = "--a3" ]; then
    shift
    delivery=abedul-a3-04
    builder=birch_joints.py
elif [ "${1:-}" = "--adulto" ]; then
    shift
    delivery=abedul-a2-04
    builder=birch_clusters.py
fi
project=${1:-"$root/artifacts/produccion/$delivery/godot"}
engine=${GODOT_BIN:-"$HOME/repos/godot/openworld-forever/.tools/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64"}
if [ ! -f "$project/cameras.json" ]; then
    echo "Falta el visor de abedul. Comprueba el montaje o genera la muestra con scripts/$builder." >&2
    exit 1
fi
exec "$engine" --audio-driver Dummy --path "$project"

#!/bin/sh
# Comparar ramas (S1) o árboles completos (S2, S4 y S5) del sauce adulto 7100–7103.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
delivery=sauce-cascada-03
builder=willow_cascade.py
variants="reference foliage"
if [ "${1:-}" = "--s5" ]; then
    shift
    delivery=sauce-s5-01
    builder="willow_layers.py --s5"
    variants="optimized detail open-optimized open-detail"
elif [ "${1:-}" = "--s4" ]; then
    shift
    delivery=sauce-s4-01
    builder=willow_layers.py
    variants="dome optimized detail"
elif [ "${1:-}" = "--adulto" ]; then
    shift
    delivery=sauce-boveda-02
    builder=willow_dome.py
fi
project=${1:-"$root/artifacts/produccion/$delivery/godot"}
engine=${GODOT_BIN:-"$HOME/repos/godot/openworld-forever/.tools/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64"}
for seed in 7100 7101 7102 7103; do
    for variant in $variants; do
        if [ ! -f "$project/$seed-$variant.res" ]; then
            echo "Faltan modelos del sauce en $project. Comprueba el montaje o ejecuta scripts/$builder." >&2
            exit 1
        fi
    done
done
exec "$engine" --audio-driver Dummy --path "$project"

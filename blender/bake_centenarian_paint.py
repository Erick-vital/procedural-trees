"""Rehornear las 24 proyecciones con color centenario y máscara histórica fija."""
import json
import argparse
from pathlib import Path
import sys
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'blender')]
from oak_crossed_trial import bake

def main():
    target=ROOT/'assets/roble-centenario/v0.1.0'
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=target/'foliage.png')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.output.exists():raise ValueError('El atlas congelado ya existe; usar un destino nuevo')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    frozen=json.loads((ROOT/'assets/roble-pintado/v0.3.0/templates.json').read_text())
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bake(frozen['templates'],args.output,target/'source-foliage.png')

if __name__=='__main__':main()

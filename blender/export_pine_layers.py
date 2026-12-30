"""P2 y referencia pintada 2.3.0 para el visor de viento."""
import json
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from export_birch_clusters import export, write
from pine_painted_sample import painted
from treegen.pine_layers import VERSION, budget


if __name__ == '__main__':
    folder = Path(sys.argv[-1])
    data = json.loads((folder.parent/'sample.json').read_text())
    if (data['version'] != VERSION or data['budget'] != budget(data['recipe'])
            or len(data['wood']) != 49 or len(data['foliage']) != 579 or len(data['reference']) != 435):
        raise ValueError('Contrato incorrecto del pino')
    export(folder/'actual',data['reference_wood'],data['reference'],material=painted,name='PaintedPine',smooth=False)
    export(folder/'estratificada',data['wood'],data['foliage'],material=painted,name='PaintedPine')
    write(folder/'blender.json',dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode()))

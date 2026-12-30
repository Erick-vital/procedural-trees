"""Resumen y láminas de las comparaciones de ramillas a partir de los tres lotes revisados."""
import argparse
from pathlib import Path
from statistics import median

from review_detail_oaks import SEEDS, LABELS, VIEWS, NAMES, OPTIMIZED, read, write, sheet, sha


def summarize(out, target, *, optimized=False):
    names = OPTIMIZED if optimized else NAMES
    pair = 'be' if optimized else 'cd'
    trees = {}
    summary = {}
    for age, seeds in SEEDS.items():
        report = read(out/age/'results.json')
        if report['captures'] != len(seeds)*len(LABELS):
            raise ValueError('Lote incompleto')
        trees.update(report['trees'])
        for seed in seeds:
            for variant in names:
                key = f'{age}-{seed}-{variant}'
                item = trees[key]
                folder = out/item['folder']
                if sha(folder/(key+'-batch')/key/'tree.glb') != item['sha256']:
                    raise ValueError('Modelo alterado '+key)
                if not all((folder/'captures'/f'{key}--{view}.png').is_file() for view in LABELS):
                    raise ValueError('Falta una vista de '+key)
        stats = {}
        for view in VIEWS:
            ratios, differences = [], []
            for seed in seeds:
                before, after = [trees[f'{age}-{seed}-{v}']['views'][view] for v in pair]
                ratios.append(after['area']/before['area'])
                differences.append(after['gap']-before['gap'])
            stats[view] = dict(median_area_ratio=median(ratios), median_gap_delta=median(differences),
                               more_area=sum(r>1 for r in ratios), less_background=sum(x<0 for x in differences))
        summary[age] = stats
    target.mkdir(parents=True, exist_ok=False)
    write(target/'control.json', dict(godot=report['godot'], renderer=report['renderer'],
          stats=summary, trees=trees))
    for name, views, ages, variants in (
            ('maduro', ('frente','hojas'), ('maduro',), names),
            ('familia', ('frente',), ('joven','maduro','centenario'), names if optimized else pair),
            ('copas', ('arriba','abajo','sombra'), ('joven','maduro','centenario'), pair[-1])):
        rows = []
        for view in views:
            for age in ages:
                line = []
                for v in variants:
                    key = f'{age}-3100-{v}'
                    item = trees[key]
                    label = f"{age.title()} / {names[v]} / {sum(item['triangles'].values())} tris"
                    line.append((item['folder']+f'/captures/{key}--{view}.png',label))
                rows.append(line)
        if name == 'copas':
            rows = [[cell[0] for cell in rows[i:i+3]] for i in range(0,len(rows),3)]
        sheet(out, target/(name+'.jpg'), len(rows[0]), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--optimizadas', action='store_true', help='Comparar E con el contorno de B y mostrar D')
    args = parser.parse_args()
    summarize(args.output.resolve(), args.target.resolve(), optimized=args.optimizadas)

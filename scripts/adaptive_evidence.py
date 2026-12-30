"""Resumen reproducible del estudio A/B/C. Escribir solo en una carpeta nueva."""
import argparse
from pathlib import Path
from statistics import median

from adaptive_batch import SEEDS,VARIANTS
from review_oak_bark import read, sheet, write, sha
from review_oak_fullness import mask


def summarize(out, report):
    trees = {}
    stats = {}
    for age, seeds in SEEDS.items():
        folder = out/age
        data = read(folder/'results.json')
        if data['captures'] != len(seeds)*3*13:
            raise ValueError('Faltan vistas de '+age)
        for seed in seeds:
            for v in VARIANTS:
                key = f'{age}-{seed}-{v.lower()}'
                row = data['trees'][key]
                case = folder/(key+'-batch')/key
                m = read(case/'manifest.json')
                if m['glb_sha256'] != row['sha256'] or sha(case/'tree.glb') != row['sha256']:
                    raise ValueError('GLB cambiado '+key)
                diag = read(folder/(key+'-plan')/'diagnostics.json')[key]
                t = sum(row['triangles'].values())
                if (diag['geometry'] != m['prepared_geometry_sha256'] or diag['triangles'] != t
                        or not (10000<=t<=12000 if v=='C' else 0<t<7000) or len(row['triangles'])!=2
                        or not all(row['checks'].values())):
                    raise ValueError('Validación incompleta '+key)
                tree = read(case/'prepared-canopy.json')
                base = [mesh for b,mesh in zip(tree['structure']['branches'],tree['wood']) if b['order']<2]
                if v=='A':
                    original = base
                elif base != original:
                    raise ValueError('Cambió el tronco o las primarias '+key)
                trees[key] = {k:x for k,x in row.items() if k!='checks'}
                trees[key]['silhouette_px'] = {
                    view:mask(folder/'captures'/f'{key}--{view}.png').histogram()[255]
                    for view in row['views']}
        stats[age] = {}
        for v in VARIANTS:
            rows = [trees[f'{age}-{s}-{v.lower()}'] for s in seeds]
            totals = [sum(r['triangles'].values()) for r in rows]
            stats[age][v] = dict(triangles=[min(totals),max(totals)],
                                 median_gaps={view:median(r['views'][view] for r in rows)
                                              for view in rows[0]['views']})
    report.mkdir(parents=True,exist_ok=False)
    write(report/'control.json',dict(godot=data['godot'],renderer=data['renderer'],stats=stats,trees=trees))
    for view in ('frente','arriba','madera','sombra','hojas','interior'):
        rows = []
        for age in ('joven','maduro','centenario'):
            row = []
            for v,label in VARIANTS.items():
                key = f'{age}-3100-{v.lower()}'
                t = sum(trees[key]['triangles'].values())
                row.append((f'{age}/captures/{key}--{view}.png',f'{age.title()}   /   {v}   {label}   /   {t} tris'))
            rows.append(row)
        sheet(out,report/(view+'.jpg'),3,rows)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('report',type=Path)
    args = parser.parse_args()
    summarize(args.output,args.report)

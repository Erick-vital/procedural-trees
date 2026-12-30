"""P1. Generar y comparar las ramas de cuatro pinos pintados en Godot."""
import argparse
from pathlib import Path

from birch_distribution import export, review, ROOT, read, write, load_blueprint, resolve_blueprint
from treegen import pine_distribution as pine
from treegen.pine_distribution_evaluation import inspect

PROTOCOL = ROOT/'configs/verification/pine-painted-cards-v1.json'


def build(out):
    matrix = read(PROTOCOL)
    blueprint = load_blueprint(ROOT/matrix['blueprint'])
    if [c['instance']['seeds']['base'] for c in matrix['cases']] != list(range(5100,5104)):
        raise ValueError('Se requieren las cuatro semillas de pino')
    out.mkdir(parents=True)
    cases = dict(export(out,resolve_blueprint(blueprint,c['instance']),pine,inspect) for c in matrix['cases'])
    write(out/'branches.json',dict(version=pine.VERSION,primary=pine.PRIMARY,resources=blueprint['resources'],cases=cases))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--review-only',action='store_true')
    args = parser.parse_args()
    out = args.output.resolve()
    if not args.review_only:
        build(out)
    sources = [Path(__file__).resolve(),ROOT/read(PROTOCOL)['blueprint'],
               *(ROOT/'src/treegen'/(name+'.py') for name in ('pine_distribution','pine_distribution_evaluation',
                 'pine_painted','pine_painted_sample','pine_painted_cards','pine_painted_volume','pine_painted_wood',
                 'pine_structure_v2','oak_crossed_evaluation','oak_foliage_evaluation'))]
    review(out,pine,PROTOCOL,'Pino · P1 · Distribución de acículas',sources)

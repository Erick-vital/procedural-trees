"""Comparación de robles adaptativos y ramillas. Un plan F4 aislado por receta y semilla."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SEEDS = {'maduro': (3100,5,11,22), 'joven': (3100,3101,3102,3103), 'centenario': (3100,0,6,24)}
VARIANTS = {'A':'actual','B':'optimizado','C':'detalle'}


def instance(age, variant):
    if variant == 'E':
        path = f'adaptativo/{age}-ramillas-optimizadas'
    elif variant == 'D':
        path = f'adaptativo/{age}-ramillas'
    else:
        path = (f'tonos/{age}' if variant=='A' else f'adaptativo/{age}-{VARIANTS[variant]}')
    return json.loads((ROOT / f'presets/blueprints/{path}.json').read_text())


def batch(out, age, seeds, workers, *, sprigs=False, optimized=False):
    out.mkdir(parents=True,exist_ok=False)
    keys = []
    if optimized:
        variants = {'E': 'ramillas optimizadas'}
        prompt = 'Trasladar las ramillas curvas al roble optimizado.'
    elif sprigs:
        variants = {'D': 'ramillas curvas'}
        prompt = 'Continuar con el atlas y la rama curva aprobados en el roble de detalle.'
    else:
        variants = VARIANTS
        prompt = 'Comparar la receta actual con crecimiento adaptativo optimizado y con 10 000 a 12 000 triángulos.'
    for seed in seeds:
        for variant,label in variants.items():
            recipe = instance(age,variant)
            key = f'{age}-{seed}-{variant.lower()}'
            keys.append((key,recipe['blueprint_version']))
            inputs = dict(recipe['seeds'],base=seed)
            proposal = dict(profile=recipe['profile'],changes=[],explanation=(
                f'Roble {age} {seed}, variante {variant} ({label}). Perfil fijo para comparar a igual '
                'estructura inicial, distribución y pintura de referencia. Sin ajuste individual.'))
            if sprigs:
                proposal['explanation'] = (f'Roble {age} {seed}. Aplicar ramillas curvas sobre la misma madera '
                                           'del control C para comparar luz, silueta y huecos de la copa.')
            if optimized:
                proposal['explanation'] = (f'Roble {age} {seed}. Conservar la madera de B, aplicar el atlas de D '
                                           'y limitar los pliegues para no superar 6999 triángulos.')
            request = dict(version='1.0.0',origin='codex-session',
                           request=prompt,
                           cases=[dict(id=key,seeds=inputs,proposal=proposal)])
            (out/(key+'.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2)+'\n')
    def process(item):
        key,version = item
        plan = out/(key+'-plan')
        args = (['plan-blueprints',f'blueprints/roble_copa_ancha/{version}.json','--request',out/(key+'.json'),'--output',plan]
                if planning else ['generate-blueprint-plan',plan,'--output',out/(key+'-batch')])
        with (out/(key+('-plan.log' if planning else '-batch.log'))).open('w') as log:
            result = subprocess.run([sys.executable,'-m','treegen',*args],cwd=ROOT,env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),
                                    stdout=log,stderr=subprocess.STDOUT,timeout=180)
        print(args[0],key,result.returncode,flush=True)
        return result.returncode
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for planning in (True,False):
            if any(list(pool.map(process,keys))):
                raise RuntimeError('Falló la matriz, consultar los diagnósticos en '+str(out))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('age',choices=SEEDS)
    parser.add_argument('--workers',type=int,choices=range(1,9),default=4)
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument('--optimizadas', action='store_true', help='Solo la candidata E de ramillas optimizadas')
    variant.add_argument('--ramillas', action='store_true', help='Solo la candidata D de detalle')
    parser.add_argument('--pilot', action='store_true', help='Solo el control 3100')
    options = parser.parse_args()
    batch(options.output.resolve()/options.age,options.age,(3100,) if options.pilot else SEEDS[options.age],
          options.workers,sprigs=options.ramillas,optimized=options.optimizadas)

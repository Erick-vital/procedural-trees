#!/usr/bin/env python3
"""C2: auditar repetición, madera aprobada y evidencia de la rama centenaria."""
import argparse
from pathlib import Path
import shutil
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from review_pine_painted import read,write,sha
from foliage_evidence import sheet
from treegen.oak_crown_contract import load_growth_preset
from treegen.oak_growth_v5 import generate
from treegen.oak_centenarian_sample import build
from treegen.oak_crossed_production import validate_resources,PATHS
from treegen.oak_foliage_cards import prepare_templates
from PIL import Image


def close(sample,repeat,ev,tests):
    ev.mkdir(parents=True,exist_ok=False)
    m,r=read(sample/'manifest.json'),read(repeat/'manifest.json')
    approval=read(ROOT/'docs/evidence/roble-centenario/c1/user-acceptance.json')
    checks={'sample-export':m['status']=='completed' and all(m['checks'].values()),
            'repeat-export':r['status']=='completed' and all(r['checks'].values()),
            'same-sources':m['source_inventory']==r['source_inventory'],
            'approved-bare-reference':m['variants']['reference']['glb_sha256']==approval['approved_bare_glbs_sha256']['centenario-3100']}
    for folder,manifest in ((sample,m),(repeat,r)):
        assert all(sha(ROOT/p)==h for p,h in manifest['source_inventory'].items())
        for name,item in manifest['variants'].items():assert sha(folder/name/'tree.glb')==item['glb_sha256']
    for name in m['variants']:checks[name+'-repeat']=m['variants'][name]['glb_sha256']==r['variants'][name]['glb_sha256']
    checks['same-layout']=read(sample/'layout.json')==read(repeat/'layout.json')
    checks['same-structure']=read(sample/'o5-structure.json')==read(repeat/'o5-structure.json')
    review=read(sample/'review.json');checks['godot']=review['passed'] and len(review['captures_sha256'])==36
    assert all(sha(sample/'captures'/p)==h for p,h in review['captures_sha256'].items())
    resources=validate_resources(m['resources'])
    with Image.open(ROOT/PATHS['foliage']) as image:prepared=prepare_templates(resources['templates'],image.convert('RGBA'))
    controls=[]
    for seed in range(3100,3104):
        spec={**m['spec'],'seed':seed};structure=generate(load_growth_preset(ROOT/spec['preset']),seed)
        result=build(structure,spec,resources['templates'],prepared=prepared);ledger=result['ledger']
        checks[f'planned-budget-{seed}']=ledger['tree_projected_triangles']<=6999 and sum(ledger['axis_quotas'].values())==264
        controls.append({'seed':seed,'wood_triangles':ledger['tree_wood_triangles'],'reserved_foliage_triangles':1584,
                         'projected_total_triangles':ledger['tree_projected_triangles'],'sample_groups':len(result['groups']),
                         'required_axes':ledger['required_axes'],'covered_axes':ledger['covered_axes']})
    for name,count in [('tests-c2.txt',4),('tests-j3.txt',5)]:
        log=(tests/name).read_text();checks[name]=f'Ran {count} tests' in log and log.rstrip().endswith('OK')
        shutil.copy2(tests/name,ev/name)
    shots=[s['id'] for s in review['shots']]
    for name in ('bare','painted','foliage'):
        sheet(sample,sample/(name+'-all.jpg'),4,[[(f'captures/{name}--{v}.png',f'C2 {name} | {v}') for v in shots[i:i+4]] for i in range(0,len(shots),4)])
    summary={'version':'centenarian-sample-closure-1.0','date':'2026-11-04','passed':all(checks.values()),'checks':checks,
             'sample_checks':m['checks'],'spec':m['spec'],'groups':m['group_count'],'ledger':m['ledger'],
             'exports':m['variants'],'maximum_contact_error_m':read(sample/'contacts-audit.json')['maximum_error_m'],
             'generation_sources_sha256':m['source_inventory'],'closure_script_sha256':sha(Path(__file__)),
             'controls_planned_only':controls,'full_tree_foliage_integrated':False,'wood_acceptance':'bare-only-accepted',
             'sample_artistic_acceptance':'pending_user','visual_review':'pending_agent','no_performance_tests':True,
             'tests':{'count':9,'passed':checks['tests-c2.txt'] and checks['tests-j3.txt']},
             'captures_sha256':review['captures_sha256'],'sample_study':str(sample.relative_to(ROOT)),
             'repeat_study':str(repeat.relative_to(ROOT))}
    write(ev/'summary.json',summary);assert summary['passed'],checks
    write(ev/'review-protocol.json',{'shots':review['shots'],'godot':review['godot'],
          'generation_script_sha256':sha(ROOT/'scripts/prepare_oak_centenarian_sample.py'),
          'camera_helper_sha256':sha(ROOT/'scripts/review_pine_painted.py'),
          'runtime_adapter_sha256':sha(sample/'godot/review_painted_pine.gd')})
    for name in ('comparison.jpg','appearance.jpg','painted-all.jpg'):shutil.copy2(sample/name,ev/name)
    shutil.copy2(sample/'captures/painted--perspective.png',ev/'perspective.png')
    print('C2:',len(checks),'comprobaciones de cierre correctas,9 pruebas y36 capturas; arte pendiente.',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('sample','repeat','evidence','tests'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();close(*[getattr(a,k).resolve() for k in ('sample','repeat','evidence','tests')])
if __name__=='__main__':main()

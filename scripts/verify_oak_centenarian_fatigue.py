#!/usr/bin/env python3
"""C4: centralidad y fatiga reproducibles, conservación de bare y comparación Godot."""
import argparse
from collections import Counter
import math
import os
from pathlib import Path
import shutil
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from treegen.language import load_plan
from treegen.branch_tree_audit import raw_channels
from review_pine_painted import read,write,sha,run
from verify_oak_centenarian_canopy import review as review_family
from verify_foliage_unit import GODOT
from foliage_evidence import sheet


def audit(out,baseline):
    _,_,rows=load_plan(out/'plan');assert all(read(out/p/'batch.json')['status']=='completed' for p in ('trees','repeat'))
    checks={};cases={}
    for row in rows:
        name=row['id'];folder=out/'trees'/name;m=read(folder/'manifest.json');r=read(out/'repeat'/name/'manifest.json');old=read(baseline/'trees'/name/'manifest.json')
        for base,manifest in ((folder,m),(out/'repeat'/name,r),(baseline/'trees'/name,old)):
            assert all(sha(base/p)==h for p,h in manifest['files_sha256'].items());assert all(manifest['export_validation']['checks'].values())
        checks[name+'-repeat']=m['glb_sha256']==r['glb_sha256'] and m['export_validation']==r['export_validation']
        checks[name+'-inputs']=m['resolved_blueprint']['instance_request']==r['resolved_blueprint']['instance_request']==row['instance']
        checks[name+'-sources']=m['sources_sha256']==r['sources_sha256']
        full=raw_channels(folder/'tree.glb')['Painted_Bark'];original=raw_channels(baseline/'trees'/name/'tree.glb')['Painted_Bark']
        checks[name+'-original-wood-subset']=not(Counter(original)-Counter(full))
        d=read(folder/'prepared-canopy.json');b=read(baseline/'trees'/name/'prepared-canopy.json');diag=d['diagnostics']
        checks[name+'-added-wood']=d['structure']['branches'][:len(b['wood'])]==b['structure']['branches'] and d['ledger']['added_central_wood_triangles']==237 and m['metrics']['triangles']==old['metrics']['triangles']+237
        central=[g for g in d['groups'] if g['role']=='central-upper']
        from treegen.oak_foliage_cards import rooted_panels
        checks[name+'-central-protection']=len(central)==54 and all(v[2]>=6.75 for g in central for c in rooted_panels(g,g['template_index']) for v in c['vertices'])
        weak=diag['fatigued_arms'];state=diag['sectors'];reductions={}
        for bid in weak:
            old_groups=[g for g in b['groups'] if g['parent_branch_id']==bid or g['parent_branch_id'].startswith(bid+'/')]
            new_groups=[g for g in d['groups'] if g['sector_id']==bid]
            reductions[bid]={'before_groups':len(old_groups),'after_groups':len(new_groups)}
        checks[name+'-fatigue']=len(weak) in (1,2) and len(diag['active_arms'])==2 and all(x['after_groups']<x['before_groups']*.35 for x in reductions.values()) and all(g['parent_t']<.70 for g in d['groups'] if g['vigor_state']=='fatigued')
        previous_central=sum(math.hypot(*g['anchor_m'][:2])<4.5 and g['anchor_m'][2]>7.8 for g in b['groups'])
        checks[name+'-more-central']=diag['central_anchor_count']>previous_central
        checks[name+'-budget']=m['metrics']['triangles']<=6999 and len(m['metrics']['triangles_by_material'])==2 and len(d['groups'])==264
        cases[name]={'seeds':row['instance']['seeds'],'triangles':m['metrics']['triangles'],'materials':m['metrics']['triangles_by_material'],
            'glb_sha256':m['glb_sha256'],'geometry_sha256':m['export_validation']['geometry_sha256'],'baseline_triangles':old['metrics']['triangles'],
            'maximum_contact_error_m':m['export_validation']['maximum_contact_error_m'],'fatigue_reductions':reductions,'sectors':state,
            'central_anchors_before':previous_central,'central_anchors_after':diag['central_anchor_count'],'central_groups':54}
    checks['distinct-geometries']=len({c['geometry_sha256'] for c in cases.values()})==4
    checks['regression-330']=read(out/'regression-330/manifest.json')['glb_sha256']==read(baseline/'trees/centenario-3100/manifest.json')['glb_sha256']
    for version,path,case in [('320','docs/evidence/roble-joven/j3/user-acceptance.json','joven-3100'),('300','docs/evidence/roble-central/familia-01/user-acceptance.json','maduro-3100')]:
        checks['regression-'+version]=read(out/('regression-'+version)/'manifest.json')['glb_sha256']==read(ROOT/path)['approved_glbs_sha256'][case]
    result={'version':'centenarian-fatigue-audit-1.0','date':'2026-11-04','passed':all(checks.values()),'checks':checks,'cases':cases,
         'artistic_acceptance':'pending-user','visual_review':'pending-agent','no_performance_tests':True,
         'baseline':str(baseline.relative_to(ROOT)),'recipe_sha256':sha(ROOT/'blueprints/roble_copa_ancha/3.4.0.json'),
         'generation_sources_sha256':m['sources_sha256']}
    if (out/'verification.json').exists():
        old=read(out/'verification.json')
        for key in ('godot_reports','captures_sha256','review_protocol_sha256','visual_captures_generated','comparison_reports','comparison_protocol_sha256'):
            if key in old:result[key]=old[key]
    write(out/'verification.json',result);assert result['passed'],checks
    print('C4 auditado:',len(checks),'checks; fatiga/centro y repeticiones correctas.',flush=True)


def review(out,baseline):
    review_family(out);result=read(out/'verification.json');project=out/'godot';protocol=read(out/'review-protocol.json')
    shots=[s for s in protocol['shots'] if s['id'] in ('front','side','perspective','top','near','medium','far')]
    write(out/'comparison-protocol.json',{'baseline':str(baseline),'candidate':str(out),'common_shots':shots,
           'comparison_script_sha256':sha(Path(__file__)),'review_script_sha256':sha(ROOT/'scripts/verify_oak_centenarian_canopy.py')})
    env=dict(os.environ,XDG_DATA_HOME=str(out/'xdg/data'),XDG_CONFIG_HOME=str(out/'xdg/config'),XDG_CACHE_HOME=str(out/'xdg/cache'))
    for name in result['cases']:
        m=read(baseline/'trees'/name/'manifest.json');assert sha(baseline/'trees'/name/'tree.glb')==m['glb_sha256'];shutil.copy2(baseline/'trees'/name/'tree.glb',project/('baseline-'+name+'.glb'))
    run([GODOT,'--headless','--path',project,'--editor','--import'],out/'logs/comparison-import.log',env)
    reports=[]
    for name in result['cases']:
        m=read(baseline/'trees'/name/'manifest.json');identifier='baseline-'+name;config=out/'inputs'/(identifier+'.json');report=out/(identifier+'-godot.json')
        write(config,{'output':str(out/'captures'),'report':str(report),'center':protocol['center'],'span':protocol['span'],
          'original_low':protocol['bounds_blender'][0],'shots':shots,'assets':[{'id':identifier,'resource':'res://'+identifier+'.glb','metrics':m['metrics']}]})
        run([GODOT,'--path',project,'--audio-driver','Dummy','--script','res://review_painted_oak_pilot.gd','--',config,'--visual'],out/'logs'/(identifier+'.log'),env)
        r=read(report);assert r['passed'] and len(r['captures'])==7;reports.append(r)
    sheet(out,out/'comparison.jpg',4,[[(f'captures/{prefix}{name}--{view}.png',label+' | '+name+' | '+view) for name in result['cases']]
          for view in ('perspective','top') for prefix,label in [('baseline-','C3 anterior'),('','C4 centro/fatiga')]])
    for name in result['cases']:
        sheet(out,out/(name+'-comparison.jpg'),2,[[(f'captures/{prefix}{name}--{view}.png',label+' | '+view) for prefix,label in [('baseline-','C3 anterior'),('','C4 centro/fatiga')]] for view in ('front','side','perspective','top','near','medium','far')])
    result.update(comparison_reports=reports,comparison_protocol_sha256=sha(out/'comparison-protocol.json'),captures_sha256={p.name:sha(p) for p in sorted((out/'captures').glob('*.png'))})
    assert len(result['captures_sha256'])==120;write(out/'verification.json',result)
    p=out/'index.html';text=p.read_text().replace('Roble3.3.0','Roble3.4.0').replace('madera y rama p:0 previamente aprobadas','bare original conservado como subconjunto; redistribución C4 solicitada')
    text=text.replace('</h1>','</h1><h2>C3 anterior / C4 centro y fatiga</h2><img src="comparison.jpg">',1)
    p.write_text(text)
    print('C4 Godot:120 capturas con comparación y cámaras idénticas.',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline',type=Path,default=ROOT/'artifacts/roble-centenario/c3-completo-01');p.add_argument('--stage',choices=('audit','review'),required=True);a=p.parse_args()
    (audit if a.stage=='audit' else review)(a.output.resolve(),a.baseline.resolve())
if __name__=='__main__':main()

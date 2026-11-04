#!/usr/bin/env python3
"""C6: fatiga moderada sobre madera/centro y pintura C5; auditoría y Godot."""
import argparse
import os
from pathlib import Path
import shutil
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from treegen.branch_tree_audit import raw_channels
from treegen.oak_crossed_evaluation import channels
from treegen.language import load_plan
from review_pine_painted import read,write,sha,run
from verify_oak_centenarian_canopy import review as review_family
from verify_foliage_unit import GODOT
from foliage_evidence import sheet

def audit(out,baseline):
    _,_,rows=load_plan(out/'plan');checks={};cases={}
    for row in rows:
        name=row['id'];folder=out/'trees'/name
        m=read(folder/'manifest.json');r=read(out/'repeat'/name/'manifest.json');old=read(baseline/'trees'/name/'manifest.json')
        for base,manifest in ((folder,m),(out/'repeat'/name,r),(baseline/'trees'/name,old)):
            assert all(sha(base/p)==h for p,h in manifest['files_sha256'].items())
            assert all(manifest['export_validation']['checks'].values())
        checks[name+'-repeat']=m['glb_sha256']==r['glb_sha256'] and m['export_validation']==r['export_validation']
        checks[name+'-wood-exact']=raw_channels(folder/'tree.glb')['Painted_Bark']==raw_channels(baseline/'trees'/name/'tree.glb')['Painted_Bark']
        checks[name+'-sources']=m['sources_sha256']==r['sources_sha256']
        checks[name+'-inputs']=m['resolved_blueprint']['instance_request']==row['instance']==r['resolved_blueprint']['instance_request']
        d=read(folder/'prepared-canopy.json');b=read(baseline/'trees'/name/'prepared-canopy.json')
        checks[name+'-central-exact']=([g for g in d['groups'] if g['role']=='central-upper']==[g for g in b['groups'] if g['role']=='central-upper'] and d['foliage'][-162:]==b['foliage'][-162:])
        checks[name+'-paint-exact']=m['resources']==old['resources'] and m['resolved_blueprint']['appearance']==old['resolved_blueprint']['appearance']
        doc,_,_,images=channels(folder/'tree.glb')
        checks[name+'-textures']=set(images)=={m['resources'][k]['sha256'] for k in ('foliage','bark')}
        checks[name+'-budget']=m['metrics']['triangles']==old['metrics']['triangles']<=6999 and len(doc['materials'])==2 and len(d['groups'])==264
        weak=d['diagnostics']['fatigued_arms'];active=d['diagnostics']['active_arms'];comparisons={}
        for bid in weak:
            ng=[g for g in d['groups'] if g['sector_id']==bid];og=[g for g in b['groups'] if g['sector_id']==bid]
            comparisons[bid]={'before_groups':len(og),'after_groups':len(ng),'before_max_t':max(g['parent_t'] for g in og),'after_max_t':max(g['parent_t'] for g in ng)}
        checks[name+'-moderated-fatigue']=(weak==b['diagnostics']['fatigued_arms'] and active==b['diagnostics']['active_arms'] and all(v['after_groups']>=3*v['before_groups'] and v['after_max_t']>.84 for v in comparisons.values()) and all(d['ledger']['primary_quotas'][bid]<b['ledger']['primary_quotas'][bid] for bid in active))
        cases[name]={'seeds':row['instance']['seeds'],'triangles':m['metrics']['triangles'],'materials':m['metrics']['triangles_by_material'],
                     'glb_sha256':m['glb_sha256'],'maximum_contact_error_m':m['export_validation']['maximum_contact_error_m'],
                     'fatigue_comparison':comparisons,'sectors':d['diagnostics']['sectors']}
    result={'version':'centenarian-balance-audit-1.0','date':'2026-11-04','passed':all(checks.values()),'checks':checks,'cases':cases,
            'baseline':str(baseline.relative_to(ROOT)),'recipe_sha256':sha(ROOT/'blueprints/roble_copa_ancha/3.5.0.json'),
            'painting_acceptance':'docs/evidence/roble-centenario/c5/user-acceptance.json','artistic_acceptance':'pending-user',
            'visual_review':'pending-agent','generation_sources_sha256':m['sources_sha256'],'no_performance_tests':True}
    if (out/'verification.json').exists():
        old=read(out/'verification.json')
        for key in ('godot_reports','captures_sha256','review_protocol_sha256','visual_captures_generated','comparison_reports','comparison_protocol_sha256'):
            if key in old:result[key]=old[key]
    write(out/'verification.json',result);assert result['passed'],checks
    print('C6:',len(checks),'checks correctos; madera/centro/pintura exactos y GLB repetidos idénticos.',flush=True)

def review(out,baseline):
    review_family(out);result=read(out/'verification.json');project=out/'godot';protocol=read(out/'review-protocol.json')
    views=('front','side','perspective','top','near','medium','far')
    shots=[s for s in protocol['shots'] if s['id'] in views]
    write(out/'comparison-protocol.json',{'baseline':str(baseline),'candidate':str(out),'common_shots':shots,'script_sha256':sha(Path(__file__))})
    env=dict(os.environ,XDG_DATA_HOME=str(out/'xdg/data'),XDG_CONFIG_HOME=str(out/'xdg/config'),XDG_CACHE_HOME=str(out/'xdg/cache'))
    for name in result['cases']:shutil.copy2(baseline/'trees'/name/'tree.glb',project/('baseline-'+name+'.glb'))
    run([GODOT,'--headless','--path',project,'--editor','--import'],out/'logs/comparison-import.log',env)
    reports=[]
    for name in result['cases']:
        identifier='baseline-'+name;config=out/'inputs'/(identifier+'.json');report=out/(identifier+'-godot.json')
        m=read(baseline/'trees'/name/'manifest.json')
        write(config,{'output':str(out/'captures'),'report':str(report),'center':protocol['center'],'span':protocol['span'],
                     'original_low':protocol['bounds_blender'][0],'shots':shots,'assets':[{'id':identifier,'resource':'res://'+identifier+'.glb','metrics':m['metrics']}]})
        run([GODOT,'--path',project,'--audio-driver','Dummy','--script','res://review_painted_oak_pilot.gd','--',config,'--visual'],out/'logs'/(identifier+'.log'),env)
        r=read(report);assert r['passed'] and len(r['captures'])==7;reports.append(r)
    for name in result['cases']:
        sheet(out,out/(name+'-comparison.jpg'),2,[[(f'captures/{prefix}{name}--{view}.png',label+' | '+view) for prefix,label in [('baseline-','3.4.1 fatiga anterior'),('','3.5.0 equilibrado')]] for view in views])
    sheet(out,out/'comparison.jpg',4,[[(f'captures/{prefix}{name}--perspective.png',label+' | '+name) for name in result['cases']] for prefix,label in [('baseline-','3.4.1 fatiga anterior'),('','3.5.0 equilibrado')]])
    result.update(comparison_reports=reports,captures_sha256={p.name:sha(p) for p in sorted((out/'captures').glob('*.png'))},comparison_protocol_sha256=sha(out/'comparison-protocol.json'))
    assert len(result['captures_sha256'])==120;write(out/'verification.json',result)
    p=out/'index.html';s=p.read_text().replace('Roble3.3.0','Roble3.5.0').replace('madera y rama p:0 previamente aprobadas','pintura aprobada; fatiga moderada con madera y centro intactos')
    p.write_text(s.replace('</h1>','</h1><h2>3.4.1 / 3.5.0 equilibrado</h2><img src="comparison.jpg">',1))
    print('C6:120 capturas Godot; comparación con cámaras y luces idénticas.',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--baseline',type=Path,default=ROOT/'artifacts/roble-centenario/c5-pintura-02');p.add_argument('--stage',choices=('audit','review'),required=True)
    a=p.parse_args();(audit if a.stage=='audit' else review)(a.output.resolve(),a.baseline.resolve())
if __name__=='__main__':main()

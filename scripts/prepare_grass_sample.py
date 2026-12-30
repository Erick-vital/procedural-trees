#!/usr/bin/env python3
"""G0: preparar contrato, exportar/repetir matas y revisar composición Godot."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from treegen.grass_sample import atlas_regions,build,validate_config,placements as spaced
from treegen.oak_crossed_evaluation import channels,validate_wood_faces
from treegen.branch_tree_audit import raw_channels
from treegen.runner import BLENDER
from verify_foliage_unit import GODOT
from foliage_evidence import sheet

def read(p):return json.loads(Path(p).read_text())
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(args,log,timeout):
    with log.open('w') as f:subprocess.run(list(map(str,args)),cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)

def generate(out,spread=False):
    c=validate_config(read(ROOT/'configs/grass/sample-v1.json'))
    out.mkdir(parents=True,exist_ok=False);texture=ROOT/c['texture']
    regions=atlas_regions(texture);geometry={str(s):build(s,regions,c['height_m'],spread=spread) for s in c['seeds']}
    write(out/'source.json',{'config':c,'spread':spread,'regions':regions,'texture_sha256':sha(texture),
        'sources_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'src/treegen/grass_sample.py',ROOT/'blender/generate_grass_sample.py',ROOT/'godot/review_grass_sample.gd',Path(__file__).resolve(),ROOT/'configs/grass/sample-v1.json']}})
    for scope in ['tufts','repeat']:
        job=out/(scope+'-job.json');write(job,{'output':str(out/scope),'seeds':c['seeds'],'geometry':geometry,'texture':c['texture']})
        run([os.environ.get('BLENDER_BIN',BLENDER),'--background','--factory-startup','--python-exit-code','1','--python',ROOT/'blender/generate_grass_sample.py','--',job],out/(scope+'-blender.log'),120)
    checks={};cases={}
    for seed in c['seeds']:
        folder=out/'tufts'/str(seed);repeat=out/'repeat'/str(seed);m=read(folder/'manifest.json')
        doc,rows,_,images=channels(folder/'tree.glb');mat=doc['materials'][0]
        validate_wood_faces(rows['Painted_Foliage'],[(p,0,p['uv']) for p in geometry[str(seed)]['panels']])
        checks[str(seed)+'-repeat']=sha(folder/'tree.glb')==sha(repeat/'tree.glb')==m['glb_sha256']
        checks[str(seed)+'-geometry']=len(rows['Painted_Foliage'])==12 and raw_channels(folder/'tree.glb')==raw_channels(repeat/'tree.glb')
        checks[str(seed)+'-material']=(len(doc['materials'])==1 and mat['name']=='Painted_Foliage' and mat.get('doubleSided') is True and mat.get('alphaMode')=='MASK' and mat.get('alphaCutoff',.5)==.5)
        checks[str(seed)+'-texture']=set(images)=={sha(texture)}
        checks[str(seed)+'-grounded']=min(v[2] for p in geometry[str(seed)]['panels'] for v in p['vertices'])==0
        cases[str(seed)]={'triangles':12,'materials':1,'glb_sha256':m['glb_sha256'],'height_m':m['metrics']['bounds_blender'][1][2]}
    write(out/'verification.json',{'version':'grass-sample-audit-0.1.0','passed':all(checks.values()),'checks':checks,'cases':cases,'artistic_acceptance':'pending-user','no_performance_tests':True})
    assert all(checks.values()),checks
    print('G0:',len(checks),'checks; cuatro matas12 tris/un material y repetición exacta.',flush=True)

def review(out):
    source=read(out/'source.json');c=source['config']
    assert all(sha(ROOT/p)==h for p,h in source['sources_sha256'].items())
    project=out/'godot';project.mkdir();captures=out/'captures';captures.mkdir()
    shutil.copy2(ROOT/'godot/project.godot',project/'project.godot');shutil.copy2(ROOT/'godot/review_grass_sample.gd',project/'review_grass_sample.gd')
    for seed in c['seeds']:shutil.copy2(out/'tufts'/str(seed)/'tree.glb',project/f'grass-{seed}.glb')
    tree=ROOT/c['tree'];assert sha(tree)==read(ROOT/'docs/evidence/roble-central/familia-01/user-acceptance.json')['approved_glbs_sha256']['maduro-3100'];shutil.copy2(tree,project/'oak.glb')
    rng=random.Random(c['patch_seed']);placements=[]
    for i in range(c['patch_count']):
        angle=rng.uniform(0,math.tau);radius=math.sqrt(rng.uniform(.75**2,c['patch_radius_m']**2))
        placements.append({'seed':c['seeds'][i%4],'x':radius*math.cos(angle),'z':radius*math.sin(angle),'yaw':rng.uniform(0,math.tau),'scale':rng.uniform(.8,1.15)})
    if source.get("spread"):placements=spaced(c)
    config={'output':str(captures),'report':str(out/'godot-report.json'),'seeds':c['seeds'],'placements':placements,
        'tree_sha256':sha(tree),'patch_seed':c['patch_seed'],'resolution':[900,900],'msaa':'4x','alpha_cutoff':.5,'grass_triangles':12*c['patch_count'],'scope':'suelo plano y distribución fija de diagnóstico; sin simulación de mundo ni benchmark'}
    write(out/'review-protocol.json',config)
    run([os.environ.get('GODOT_BIN',GODOT),'--headless','--path',project,'--editor','--import'],out/'godot-import.log',180)
    run([os.environ.get('GODOT_BIN',GODOT),'--path',project,'--audio-driver','Dummy','--script','res://review_grass_sample.gd','--',out/'review-protocol.json'],out/'godot-review.log',180)
    report=read(out/'godot-report.json');assert report['passed'] and len(report['captures'])==28
    p=project/'project.godot';p.write_text(p.read_text().replace('[application]','[application]\nrun/main_scene="res://sample.tscn"').replace('Árboles — prueba F0','Pasto G0 — muestra'))
    log=out/'scene-load.log'
    run([os.environ.get('GODOT_BIN',GODOT),'--headless','--path',project,'--quit-after','5'],log,180)
    if any(term in log.read_text() for term in ('ERROR:', 'leaked', 'still in use')):
        raise RuntimeError('La escena no cerró limpiamente. Consultar scene-load.log')
    sheet(out,out/'tufts.jpg',4,[[(f'captures/{s}-{view}.png',str(s)+' | '+view) for s in c['seeds']] for view in ['front','side','perspective','top','far','dark']])
    sheet(out,out/'context.jpg',3,[[(f'captures/{view}.png',label) for view,label in [('patch-close','Detalle bajo el roble'),('patch-top','Composición desde arriba'),('oak-context','Escala con roble12 m')]]])
    v=read(out/'verification.json');v.update(godot_passed=True,captures_sha256={p.name:sha(p) for p in captures.glob('*.png')},review_protocol_sha256=sha(out/'review-protocol.json'));write(out/'verification.json',v)
    (out/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Pasto G0</title><style>body{font:18px sans-serif;background:#eee9df;margin:24px}img{max-width:100%}</style><h1>Pasto pintado · muestra</h1><p>Cuatro semillas ·12 tris/mata ·un material ·96 matas/1152 tris en la composición. Sin benchmark; arte pendiente.</p><h2>Matas</h2><img src="captures/variants.png"><h2>Contexto</h2><img src="context.jpg"><h2>Ángulos y distancias</h2><img src="tufts.jpg">')
    print('G0 Godot:28 capturas y escena de muestra guardadas.',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--stage',choices=['generate','review'],required=True);p.add_argument('--spread',action='store_true');a=p.parse_args()
    if a.stage=='generate':generate(a.output.resolve(),a.spread)
    else:review(a.output.resolve())
if __name__=='__main__':main()

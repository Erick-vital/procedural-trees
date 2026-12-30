"""Revisar los tres robles completos con la corteza elegida en Godot."""
import argparse
import json
from collections import Counter
import os
from pathlib import Path
import shutil
from review_bark import ROOT, GODOT, camera, read, run, sha, sheet, write

AGES = {'joven': 'B', 'maduro': 'B', 'centenario': 'C'}


def check_ground(triangles, width):
    """Comprobar el cierre de la base exportada en coordenadas glTF, con Y vertical."""
    base = set()
    edges = Counter()
    for tri in triangles:
        for j, vertex in enumerate(tri):
            if vertex[1] < 0:
                raise ValueError('Madera bajo el suelo')
            if vertex[1] == 0:
                base.add(vertex[:3])
            if vertex[1] == 0 or tri[j-1][1] == 0:
                edges[tuple(sorted((vertex[:3],tri[j-1][:3])))] += 1
    if len(base) != width+1 or any(count != 2 for count in edges.values()):
        raise ValueError('Contorno de raíces abierto o elevado')
    return dict(ground_vertices=len(base), incident_edges=len(edges))


def root_sheet(out):
    sheet(out,out/'raices.jpg',3,[[(f'captures/{age}--{view}.png',age.title())
          for age in AGES] for view in ('ground','above')])


def review(out, reference=None, roots=False, report_only=False):
    if roots and not reference:
        raise ValueError('Las raíces requieren las referencias de uniones')
    family = "raices" if roots else "uniones" if reference else "corteza"
    project = out/'godot'
    captures = out/'captures'
    assets, shots, summary = [], [], {}
    for age, variant in AGES.items():
        folder = out/age
        manifest = read(folder/'manifest.json')
        resolved = manifest['resolved_blueprint']
        metrics = manifest['metrics']
        expected = read(ROOT/f'presets/blueprints/{family}/{age}.json')
        validation = manifest['export_validation']
        if (resolved['instance_request'] != expected or not all(validation['checks'].values())
                or sha(folder/'tree.glb') != manifest['glb_sha256']
                or resolved['resources']['bark']['path'] != f'assets/corteza-roble/v0.1.0/{variant.lower()}.png'):
            raise ValueError(f'Exportación incorrecta para {age}')
        summary[age] = dict(instance=expected, bark=variant, sha256=manifest['glb_sha256'],
                            triangles=metrics['triangles_by_material'], checks=validation['checks'],
                            contact_error_m=validation['maximum_contact_error_m'])
        assets.append(dict(id=age,resource=f'res://{age}.glb',metrics=metrics))
        low, high = metrics['bounds_blender']
        center = [(x+y)/2 for x,y in zip(low,high)]
        span = max(y-x for x,y in zip(low,high))
        h = resolved['parameters']['base']['height_m']
        for name, target, direction, size, light in [
            ('full',center,[.22,-1,.08],span*1.16,[-35,-25,0]),
            ('base',[0,0,.14*h],[.36,-1,.05],.30*h,[-35,-25,0]),
            ('fork',[0,0,.28*h],[-.5,1,.04],.41*h,[-42,155,0]),
            ('shadow',center,[1,-.3,.38],span*1.55,[-50,45,0])]:
            shots.append(dict(id=name,only=age,camera=camera(target,span,direction,size),
                              background='#E7E4DB',light=light,receiver=name=='shadow'))
        if reference:
            original = read(reference/age/'manifest.json')
            baseline = original['resolved_blueprint']['instance_request']
            if roots:
                from treegen.oak_roots import VERSIONS
            else:
                from treegen.oak_collars import VERSIONS
            if (dict(expected, blueprint_version=VERSIONS[expected['blueprint_version']]) != baseline
                    or original['glb_sha256'] != sha(reference/age/'tree.glb')
                    or original['resources'] != manifest['resources']
                    or original['metrics']['bounds_blender'] != metrics['bounds_blender']):
                raise ValueError('Referencia distinta para '+age)
            budget = manifest['budget']
            added = budget['root_triangles' if roots else 'collar_triangles']
            if not added or metrics['triangles'] != original['metrics']['triangles'] + added:
                raise ValueError('Recuento de triángulos incorrecto')
            from treegen.oak_crossed_evaluation import channels
            _, previous, previous_normals, _ = channels(reference/age/'tree.glb')
            _, current, current_normals, _ = channels(folder/'tree.glb')
            if (previous['Painted_Foliage'] != current['Painted_Foliage']
                    or previous_normals['Painted_Foliage'] != current_normals['Painted_Foliage']):
                raise ValueError('El GLB cambió la geometría, UV o normales de la copa')
            summary[age].update(reference=original['glb_sha256'],added=added,branches=budget['collar_branches'])
            before = age+'-antes'
            assets.append(dict(id=before,resource=f'res://{before}.glb',metrics=original['metrics']))
            tree = read(folder/'prepared-canopy.json')
            if roots:
                radius = tree['structure']['branches'][0]['radii'][0]
                summary[age]['roots'] = budget['root_count']
                check_ground(current['Painted_Bark'],tree['wood'][0]['roots']['width'])
                for name,direction,light in [('ground',[.38,-1,.22],[-36,-25,0]),
                                             ('above',[-.71,-.6,.52],[-40,-48,0]),
                                             ('side',[1,.2,.10],[-32,58,0])]:
                    shots.append(dict(id=name,only=age,camera=camera([0,0,.74*radius],span,direction,6.45*radius),
                                      background='#E7E4DB',light=light,receiver=True))
            branches = [] if roots else zip(tree['structure']['branches'],tree['wood'])
            for branch, mesh in branches:
                if branch['id'] not in ('p:0','p:1') or 'collar' not in mesh:
                    continue
                a, b = branch['points'][:2]
                t = mesh['collar']['exit']
                target = [x+t*(y-x) for x,y in zip(a,b)]
                dx,dy = b[0]-a[0], b[1]-a[1]
                direction = [dy+.4*dx,-dx+.4*dy,.08*max(abs(dx),abs(dy))]
                view = 'join'+branch['id'][-1]
                shots.append(dict(id=view,only=age,camera=camera(target,span,direction,8*branch['radii'][0]),
                                  background='#E7E4DB',light=[-38, -25 if view=='join0' else 150, 0]))
            shots.extend([dict(shot,only=before) for shot in shots if shot['only']==age])
    if report_only:
        config = read(out/'review.json')
        if config['shots'] != json.loads(json.dumps(shots)) or config['assets'] != assets:
            raise ValueError('Las cámaras o modelos no coinciden con la revisión')
        for asset in assets:
            age = asset['id']
            path = reference/age[:-6] if age.endswith('-antes') else out/age
            if sha(project/(age+'.glb')) != sha(path/'tree.glb'):
                raise ValueError('Cambió el GLB de la revisión')
    else:
        render(out,reference,roots,assets,shots)
    report = out/'godot.json'
    results = read(report)
    expected_files = {shot['only']+'--'+shot['id']+'.png' for shot in shots}
    if (not results['passed'] or len(results['captures']) != len(shots)
            or {p.name for p in captures.glob('*.png')} != expected_files):
        raise ValueError('Revisión incompleta')
    for filename, views in [('edades',['full','base']),('ramas',['fork','shadow'])]:
        sheet(out,out/(filename+'.jpg'),3,[[(f'captures/{age}--{view}.png',f'{age.title()}  /  {letter}')
              for age,letter in AGES.items()] for view in views])
    if roots:
        root_sheet(out)
        shutil.copyfile(ROOT/"scripts/oak_roots_gallery.html",out/"index.html")
    if reference:
        for view in (('ground','above','side') if roots else ('join0','join1','fork')):
            sheet(out,out/(view+'.jpg'),2,[
                [(f'captures/{age}{suffix}--{view}.png',f'{age.title()}  /  {label}')
                 for suffix,label in [('-antes','Antes'),('','Con raíces' if roots else 'Con ensanchamiento')]]
                for age in AGES])
    write(out/'edades.json',dict(trees=summary,godot=results['godot'],renderer=results['renderer'],
                                 captures={p.name:sha(p) for p in sorted(captures.glob('*.png'))}))


def render(out,reference,roots,assets,shots,*,tones=False,models=None,floor_z=0):
    project = out/'godot'
    captures = out/'captures'
    project.mkdir()
    captures.mkdir()
    explicit_draw = models is not None
    if models is None:
        models = {age:out/age/'tree.glb' for age in AGES}
        if reference:
            models.update({age+'-antes':reference/age/'tree.glb' for age in AGES})
    for name,path in models.items():
        shutil.copy2(path,project/(name+'.glb'))
    for name in ['project.godot','verify_oak.gd','oak_bark_import.gd']:
        shutil.copy2(ROOT/'godot'/name,project)
    source = (ROOT/'godot/review_painted_pine.gd').read_text()
    source = source.replace('im.get_width()==1254 and im.get_height()==1254',
                            'im.get_size()==(Vector2i.ONE * int(expected.get("foliage_size",2000)) if foliage else Vector2i(1254,1254))')
    source = source.replace('check(mat.albedo_texture != null,',
                            'check(foliage or (mat.vertex_color_use_as_albedo and arrays[Mesh.ARRAY_COLOR] != null), "Falta pigmento")\n\t\t\t\tcheck(mat.albedo_texture != null,')
    if roots:
        source = source.replace('float(config.original_low[2])-.15','float(config.original_low[2])-.001')
        source = source.replace('Color(.65,.65,.65)','Color(.43,.395,.324)')
    if tones:
        source = source.replace('material_rows.append(row)', """if foliage:
				var colors = arrays[Mesh.ARRAY_COLOR]
				check(colors != null, "Falta el canal de color")
				var tinted: bool = colors[0] != Color.WHITE
				row["tinted"] = tinted
				if tinted:
					check(mat.vertex_color_use_as_albedo and not mat.vertex_color_is_srgb, "Pigmento incorrecto")
					check(mat.albedo_color.r > 1.0 and mat.albedo_color.a == 1.0, "Ganancia incorrecta")
			material_rows.append(row)""")
    (project/'review.gd').write_text(source)
    config, report = out/'review.json', out/'godot.json'
    write(config,dict(assets=assets,shots=shots,output=str(captures),report=str(report),
                      center=[0,0,0],original_low=[0,0,floor_z],span=20,explicit_draw=explicit_draw))
    godot = os.environ.get('GODOT_BIN',GODOT)
    env = dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CONFIG_HOME=str(out/'config'),XDG_CACHE_HOME=str(out/'cache'))
    run([godot,'--headless','--path',project,'--editor','--import'],out/'import.log',env)
    for asset in assets:
        age = asset['id']
        settings = project/f'{age}.glb.import'
        original = settings.read_text()
        key = 'import_script/path=""'
        if original.count(key) != 1:
            raise ValueError('Cambió el formato de importación de Godot')
        settings.write_text(original.replace(key,'import_script/path="res://oak_bark_import.gd"'))
        (project/f'{age}.glb').touch()
    run([godot,'--headless','--path',project,'--editor','--import'],out/'pigment.log',env)
    flags = ['--fixed-fps','60','--disable-render-loop'] if explicit_draw else []
    run([godot,*flags,'--path',project,'--audio-driver','Dummy','--script','res://review.gd',
         '--',config,'--visual'],out/'review.log',env)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',type=Path,help='Lote de referencia anterior')
    parser.add_argument('--roots',action='store_true',help='Comparar raíces con las uniones')
    parser.add_argument('--report-only',action='store_true',help='Terminar el informe de una revisión ya capturada')
    args = parser.parse_args()
    review(args.output.resolve(),args.reference,args.roots,args.report_only)

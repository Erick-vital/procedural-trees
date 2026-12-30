"""Revisar las uniones del abedul a cámara común frente al control A2."""
import argparse
from pathlib import Path
import shutil

from PIL import Image, ImageDraw
from birch_distribution_evidence import font
from review_pine_painted import read, sha, write


def pairs(shots, path, rows, width):
    height = round(width*800/1280)
    step = height+52
    plate = Image.new('RGB',(2*width+24,step*len(rows)+8),'#faf9f6')
    draw = ImageDraw.Draw(plate)
    for row,(seed,view,label) in enumerate(rows):
        for i,key in enumerate(('a2','a3')):
            x,y = 8+i*(width+8),8+row*step
            draw.rectangle((x,y,x+width-1,y+43),fill='#293936' if not i else '#214a38')
            draw.text((x+15,y+22),['A2   /   Antes','A3   /   Uniones'][i],font=font(21),anchor='lm',fill='#faf9f0')
            draw.text((x+width-16,y+22),str(seed)+'  ·  '+label,font=font(17),anchor='rm',fill='#d5e8c6')
            with Image.open(shots/f'{seed}-{key}-{view}.png') as frame:
                plate.paste(frame.resize((width,height),Image.Resampling.LANCZOS),(x,y+44))
    plate.save(path,quality=94,subsampling=0)


def evidence(out,dest):
    shots = out/'shots'
    info = read(out/'verification.json')
    if len(info['captures']) != 121 or any(sha(shots/p) != h for p,h in info['captures'].items()):
        raise ValueError('Capturas incompletas o alteradas')
    restored = 'a4' in info['cases']['6100']
    if restored:
        for seed,case in info['cases'].items():
            case['identical_root_views'] = [
                angle for angle in ('pie','bajo','lateral','dorso','arriba')
                if info['captures'][f'{seed}-a2-{angle}.png'] == info['captures'][f'{seed}-a4-{angle}.png']
            ]
            if len(case['identical_root_views']) != 5:
                raise ValueError('La base de '+seed+' no reproduce las vistas de A2')
    dest.mkdir(parents=True)
    info['sources']['scripts/birch_joint_evidence.py'] = sha(Path(__file__))
    write(dest/'verification.json',info)
    if restored:
        for name in ('6100-a4-pie.png','6102-a4-rama2.png'):
            shutil.copyfile(shots/name,dest/name)
        return
    pairs(shots,dest/'raices.jpg',[(6100,'pie','Pie del tronco'),(6102,'lateral','Perfil')],720)
    pairs(shots,dest/'ramas.jpg',[(6100,'rama2','Segunda rama'),(6101,'rama1','Primera rama'),
                                  (6103,'horquilla2','Horquilla')],620)
    pairs(shots,dest/'controles.jpg',[(6101,'arriba','Vista alta'),(6102,'dorso','Dorso'),
                                      (6103,'bajo','Desde el suelo'),(6100,'entero','Árbol completo')],525)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('dest',type=Path)
    args = parser.parse_args()
    evidence(args.output,args.dest)

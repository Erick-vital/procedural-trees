"""Seleccionar las capturas comparables de A2 y resumir los claros centrales."""
import argparse
from pathlib import Path
import shutil

from PIL import Image, ImageDraw
from birch_distribution_evidence import font
from review_pine_painted import read, sha, write


def evidence(out, dest):
    info = read(out/'verification.json')
    shots = out/'shots'
    if len(info['captures']) != 165 or any(sha(shots/p) != digest for p,digest in info['captures'].items()):
        raise ValueError('Capturas ausentes o distintas de la verificación')
    if info['video'] and sha(out/'viento.mp4') != info['video']:
        raise ValueError('El vídeo no coincide con la revisión')
    results = []
    for seed,case in info['cases'].items():
        pairs = list(zip(case['actual']['central_gaps_px'],case['racimos']['central_gaps_px'],strict=True))
        if len(pairs) != 8:
            raise ValueError('Faltan vistas de medición')
        results.extend(pairs)
    if len(results) != 32:
        raise ValueError('Faltan semillas')
    info['center'] = dict(region_px=[140,280], views=len(results), less_background=sum(a>b for a,b in results),
                          equal=sum(a==b for a,b in results), background_pct=[
                              round(100*sum(row)/(140*280*len(results)),2) for row in zip(*results)])
    print(info['center'])
    dest.mkdir(parents=True)
    info['sources']['scripts/birch_clusters_evidence.py'] = sha(Path(__file__))
    write(dest/'verification.json',info)
    shutil.copyfile(shots/'6100-ambos.png',dest/'comparacion.png')
    # Misma escala para los dos modelos. Recortar margen lateral de suelo.
    plate = Image.new('RGB',(4*395,2*570),'#f8f7ef')
    draw = ImageDraw.Draw(plate)
    for col,(seed,view) in enumerate([('6100','perfil'),('6101','frente'),('6102','oblicua'),('6103','dorso')]):
        for row,name in enumerate(('actual','racimos')):
            with Image.open(shots/f'{seed}-{name}-{view}.png') as im:
                panel = im.crop((340,0,940,800)).resize((390,520),Image.Resampling.LANCZOS)
            x,y = 395*col,570*row
            plate.paste(panel,(x,y+44))
            draw.rectangle((x,y,x+389,y+43),fill='#203c32')
            draw.text((x+12,y+22),['1.0.0','A2 · Racimos'][row],font=font(19),anchor='lm',fill='#faf9f0')
            draw.text((x+375,y+22),seed+'  /  '+view,font=font(17),anchor='rm',fill='#d3e5c0')
    plate.save(dest/'controles.jpg',quality=93,subsampling=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('dest',type=Path)
    args = parser.parse_args()
    evidence(args.output,args.dest)

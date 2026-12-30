"""P2. Comparar la proyección de los pisos de acículas y guardar vistas de Godot."""
import argparse
from pathlib import Path
import shutil

from PIL import Image, ImageChops, ImageDraw
from birch_distribution_evidence import font
from review_pine_painted import read,sha,write

VARIANTS = ('actual','estratificada')
BANDS = ((2,5),(5,8),(8,11),(5,9))


def gaps(shots,cases):
    # La proyección de máscara tiene 13,4 m de alto y mira a 6 m del suelo.
    values = {band:[] for band in BANDS}
    for seed in cases:
        for angle in range(8):
            masks = []
            for key in VARIANTS:
                with Image.open(shots/f'{seed}-{key}-mascara-{angle}.png') as frame:
                    r,g,b = frame.convert('RGB').split()
                    masks.append(ImageChops.subtract(ImageChops.darker(r,b),g))
            for low,high in BANDS:
                y = round(400+(6-high)*800/13.4)
                end = round(400+(6-low)*800/13.4)
                pixels = [sum(m.crop((580,y,700,end)).histogram()[128:]) for m in masks]
                values[low,high].append([100*n/(120*(end-y)) for n in pixels])
    return [dict(height_m=band,views=len(pairs),less_background=sum(a>b for a,b in pairs),
                 background_pct=[round(sum(row)/len(row),2) for row in zip(*pairs,strict=True)])
            for band,pairs in values.items()]


def evidence(out,dest):
    info = read(out/'verification.json')
    shots = out/'shots'
    if len(info['cases']) != 4 or len(info['captures']) != 165 or any(
            sha(shots/file) != digest for file,digest in info['captures'].items()):
        raise ValueError('Faltan capturas o cambiaron')
    if info['video'] and sha(out/'viento.mp4') != info['video']:
        raise ValueError('Vídeo alterado')
    info['bands'] = gaps(shots,info['cases'])
    info['sources']['scripts/pine_layers_evidence.py'] = sha(Path(__file__))
    print(info['bands'])
    dest.mkdir(parents=True)
    write(dest/'verification.json',info)
    shutil.copyfile(shots/'5100-ambos.png',dest/'comparacion.png')
    sheet = Image.new('RGB',(4*396,2*568),'#f8f7ef')
    draw = ImageDraw.Draw(sheet)
    for col,(seed,view) in enumerate([('5100','perfil'),('5101','frente'),('5102','oblicua'),('5103','dorso')]):
        for row,key in enumerate(VARIANTS):
            with Image.open(shots/f'{seed}-{key}-{view}.png') as frame:
                panel = frame.crop((340,0,940,800)).resize((390,520),Image.Resampling.LANCZOS)
            x,y = col*396,row*568
            sheet.paste(panel,(x,y+42))
            draw.rectangle((x,y,x+389,y+41),fill='#203c32')
            draw.text((x+12,y+21),['2.3.0','P2 · Estratificada'][row],font=font(19),anchor='lm',fill='#faf9f0')
            draw.text((x+375,y+21),seed+'  /  '+view,font=font(17),anchor='rm',fill='#d3e5c0')
    sheet.save(dest/'controles.jpg',quality=93,subsampling=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('dest',type=Path)
    args = parser.parse_args()
    evidence(args.output,args.dest)

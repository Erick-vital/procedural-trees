"""A1. Resumir los encuadres comunes de Godot y medir la silueta de la rama."""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont
from review_pine_painted import read, write, sha

NAMES = {'actual':'Actual · 1.0.0', 'abanico':'A · Abanico', 'pendula':'B · Péndula', 'racimos':'C · Racimos'}
VIEWS = ('frente', 'oblicua', 'punta', 'arriba', 'abajo', 'dorso')


def measure(image):
    if image.size != (900, 900):
        raise ValueError('Resolución incorrecta')
    background = Image.new('RGB', image.size, image.getpixel((0,0)))
    r,g,b = ImageChops.difference(image, background).split()
    mask = ImageChops.lighter(ImageChops.lighter(r,g), b).point(lambda x: 255 if x > 12 else 0)
    box = mask.getbbox()
    if not box or min(box[:2]) == 0 or max(box[2:]) == 900:
        raise ValueError('Rama vacía o cortada')
    columns = mask.transpose(Image.Transpose.TRANSPOSE).tobytes()
    span = sum(len(columns[i:i+900].strip(b'\0')) for i in range(0,len(columns),900))
    solid = mask.histogram()[255]
    return dict(pixels=solid, gaps=span-solid, height=box[3]-box[1])


def load(folder, seed, key, view):
    with Image.open(folder/seed/'shots'/f'{key}--{view}.png') as im:
        return im.convert('RGB')


def font(size):
    try:
        return ImageFont.truetype('Lato-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def plate(folder, output, rows, columns, width, crop, names=NAMES):
    height = round(width*(900-2*crop)/900)
    pad, bar = 12, 48
    canvas = Image.new('RGB', ((width+pad)*columns+pad, (height+bar+pad)*(len(rows)*4//columns)+pad), '#faf9f6')
    draw = ImageDraw.Draw(canvas)
    for i,(seed,view) in enumerate(rows):
        for j,(key,name) in enumerate(names.items()):
            row, col = divmod(i*4+j, columns)
            x,y = pad+col*(width+pad), pad+row*(height+bar+pad)
            draw.rectangle((x,y,x+width-1,y+bar), '#203c32')
            draw.text((x+16,y+bar/2), name, font=font(23), anchor='lm', fill='#fcf8eb')
            draw.text((x+width-16,y+bar/2), seed+'  /  '+view, font=font(16), anchor='rm', fill='#d5e5c4')
            im = load(folder,seed,key,view)
            if crop:
                im = im.crop((0,crop,900,900-crop))
            canvas.paste(im.resize((width,height),Image.Resampling.LANCZOS), (x,y+bar))
    canvas.save(output,quality=93,subsampling=0)


def evaluate(folder, dest):
    info = read(folder/'verification.json')
    if len(info['cases']) != 4:
        raise ValueError('Faltan controles')
    pine = info['version'].startswith('pine-distribution-')
    names = {'actual':'Actual · 2.3.0', 'abanico':'A · Abanico', 'cascada':'B · Cascada',
             'estratificada':'C · Estratificada'} if pine else NAMES
    totals = {key:dict(pixels=0,gaps=0,views=0,more_open=0) for key in names}
    for seed,case in info['cases'].items():
        shots = folder/seed/'shots'
        if len(case['captures']) != 40 or any(sha(shots/file) != h for file,h in case['captures'].items()):
            raise ValueError('Faltan capturas o fueron modificadas')
        for key in names:
            scores = {v:measure(load(folder,seed,key,v)) for v in VIEWS}
            case['variants'][key]['silhouette'] = scores
            control = case['variants']['actual']['silhouette']
            for view,m in scores.items():
                t = totals[key]
                t['pixels'] += m['pixels']
                t['gaps'] += m['gaps']
                t['views'] += 1
                ref = control[view]
                t['more_open'] += int(m['gaps']*ref['pixels'] > ref['gaps']*m['pixels'])
    for key,t in totals.items():
        t['gap_pct'] = round(100*t['gaps']/(t['pixels']+t['gaps']),2)
        t['area_delta_pct'] = round(100*(t['pixels']/totals['actual']['pixels']-1),2)
        print(key,t)
    info['summary'] = totals
    info['sources']['scripts/birch_distribution_evidence.py'] = sha(Path(__file__))
    dest.mkdir(parents=True, exist_ok=False)
    write(dest/'verification.json', info)
    if pine:
        plate(folder,dest/'comparacion.jpg',[('5100','frente')],2,690,135,names)
        plate(folder,dest/'oblicua.jpg',[('5100','oblicua')],2,660,55,names)
        plate(folder,dest/'controles.jpg',[('5100','arriba'),('5101','oblicua'),
              ('5102','punta'),('5103','abajo')],4,385,0,names)
        return
    plate(folder,dest/'comparacion.jpg',[('6100','frente')],2,690,140)
    plate(folder,dest/'controles.jpg',[('6100','arriba'),('6101','oblicua'),('6102','punta'),('6103','abajo')],4,385,0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('dest',type=Path)
    args = parser.parse_args()
    evaluate(args.folder, args.dest)

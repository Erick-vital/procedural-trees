"""Métricas sobre vistas ortográficas comunes sin suelo ni viento."""
from PIL import Image, ImageChops, ImageStat


def silhouette(path):
    with Image.open(path) as image:
        if image.size != (1280, 800):
            raise ValueError('Resolución de comparación incorrecta')
        rgb = image.convert('RGB')
    bg = Image.new('RGB', rgb.size, rgb.getpixel((0,0)))
    r, g, b = ImageChops.difference(rgb, bg).split()
    mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v > 16 else 0)
    bounds = mask.getbbox()
    if not bounds or min(bounds[:2]) == 0 or bounds[2] == rgb.width or bounds[3] == rgb.height:
        raise ValueError(f'Vista vacía o recortada {path}')
    return mask, ImageStat.Stat(rgb, mask).mean


def compare(shots):
    rows = []
    for angle in range(4):
        reference, color = silhouette(shots/f'vista{angle}_0.png')
        base = reference.histogram()[255]
        for level in range(1, 5):
            mask, current = silhouette(shots/f'vista{angle}_{level}.png')
            area = mask.histogram()[255]
            common = ImageChops.darker(reference, mask).histogram()[255]
            rows.append(dict(angle=45*angle, level=level, area_ratio=area/base,
                             iou=common/(area+base-common), rgb_delta=[b-a for a,b in zip(color,current)]))
    return rows

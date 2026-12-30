"""Medir proyecciones de los materiales del sauce en doce vistas de Godot."""
from PIL import Image, ImageChops


def visibility(image):
    if image.size != (1280,800):
        raise ValueError('Tamaño de máscara incorrecto')
    red,green,blue = image.convert('RGB').split()

    def pixels(channel, a, b):
        # Excluir suelo y fondo y resolver bordes MSAA por mayoría de color.
        dominance = ImageChops.subtract(channel,ImageChops.lighter(a,b))
        return sum(dominance.histogram()[128:])

    return pixels(red,green,blue),pixels(green,red,blue)


def measure(shots, key):
    wood,leaves = [],[]
    for i in range(12):
        with Image.open(shots/f'{key}-mask-{i:02d}.png') as image:
            red,green = visibility(image)
        if green < 10000:
            raise ValueError('Falta follaje en el pase de medida '+key)
        wood.append(red)
        leaves.append(green)
    if not sum(wood):
        raise ValueError('Falta madera en el pase de medida '+key)
    return dict(low_wood_px=wood,foliage_px=leaves)


def compare(before, after):
    def change(metric):
        a,b = before[metric],after[metric]
        return dict(delta_pct=100*(sum(b)/sum(a)-1),
                    more=sum(y>x for x,y in zip(a,b,strict=True)),
                    same=sum(y==x for x,y in zip(a,b,strict=True)))
    return dict(low_wood=change('low_wood_px'),foliage=change('foliage_px'))

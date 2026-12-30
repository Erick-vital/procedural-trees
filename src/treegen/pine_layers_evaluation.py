"""Auditar el anclaje de cada plano en los canales exportados de P2."""
import math

from .oak_foliage_evaluation import barycentric_uv
from .oak_wind import at, mix, xyz
from .oak_wind_evaluation import read_channels
from .pine_distribution import STEM_U
from .pine_painted_sample import ROW_CENTERS


def audit(path,model,rows,image):
    wood,leaves = read_channels(path)
    for material,table in [('Painted_Bark',wood),('Painted_Foliage',leaves)]:
        if set(table) != {v[:3] for face in rows[material] for v in face}:
            raise ValueError('Canales incompletos')
    axes = {}
    for b,m in zip(model['branches'],model['wood'],strict=True):
        n = b['sides']
        values = [wood[xyz(v)][:7] for v in m['vertices'][::n]]
        if any(wood[xyz(v)][:7] != values[i//n] for i,v in enumerate(m['vertices'])):
            raise ValueError('Flexión distinta en un mismo anillo')
        if not b['parent_id']:
            if any(any(w) for w in values[:2]):
                raise ValueError('La base se mueve')
        else:
            parent = axes[b['parent_id']]
            if math.dist(values[0],at(parent[0],parent[2],b['points_m'][0][2]/12)) > 1e-6:
                raise ValueError('Rama desprendida')
        axes[b['id']] = b['knots'],b['points_m'],values
    errors, motion = [], []
    faces = {tuple(sorted(p[:3] for p in f)):f for f in rows['Painted_Foliage']}
    for group in model['foliage']:
        knots,points,values = axes[group['support_id']]
        target = xyz(at(knots,points,group['anchor_t']))
        expected = at(knots,values,group['anchor_t'])
        uv = STEM_U, 1-ROW_CENTERS[group['atlas_variant']]
        if image.getpixel((int(uv[0]*image.width),int(uv[1]*image.height)))[3] < 128:
            raise ValueError('Tallo transparente')
        count = len(group['polygons'])//2
        for start in (0,count):
            for indices in group['polygons'][start:start+count]:
                tri = faces[tuple(sorted(xyz(group['vertices'][i]) for i in indices))]
                weights = barycentric_uv(uv,tri)
                if weights is None:
                    continue
                errors.append(math.dist(mix([v[:3] for v in tri],weights),target))
                coeff = mix([leaves[v[:3]] for v in tri],weights)
                motion.append(math.dist(coeff[:7]+coeff[8:],expected+(0.,)*4))
                break
            else:
                raise ValueError('El tallo no está en la cruzada')
    if len(errors)!=1158 or max(errors+motion)>2e-6:
        raise ValueError('Desajuste de anclajes en el pino')
    return dict(stems=len(errors),max_axis_error_m=max(errors),max_motion_error=max(motion),
                fixed_rings=2,attached_branches=48)

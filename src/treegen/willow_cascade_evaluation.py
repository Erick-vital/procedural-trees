"""Separación vertical entre estaciones de la misma hebra antes del viento."""
from collections import defaultdict


def intervals(model, candidate):
    # Extensión de las láminas incluyendo sus márgenes transparentes. Una
    # intersección vertical no asegura contacto entre los píxeles pintados.
    lows = defaultdict(lambda: float('inf'))
    if candidate:
        for card in model['foliage']:
            key = card['source_support_id']
            lows[key] = min(lows[key], min(v[2] for v in card['vertices']))
    spans = defaultdict(list)
    for g in model['groups' if candidate else 'reference']:
        if candidate:
            if g['role'] == 'curtain':
                spans[g['parent_branch_id']].append((g['anchor_m'][2], lows[g['id']]))
        elif g['foliage_role'] == 'curtain':
            spans[g['support_id']].append((g['origin_m'][2], min(v[2] for v in g['vertices'])))
    if len(spans) != 7 or any(len(values) != 5 for values in spans.values()):
        raise ValueError('Cortina incompleta')
    gaps = []
    for values in spans.values():
        values.sort(reverse=True)
        gaps.extend(max(0., a[1]-b[0]) for a,b in zip(values,values[1:]))
    return dict(pairs=len(gaps), separated=sum(x>0 for x in gaps), max_gap_m=max(gaps))

"""C4: centro alto sostenido y vigor correlacionado por brazos del centenario."""
import copy
import math
from collections import Counter
from .oak_centenarian_canopy import validate_canopy as validate_previous
from .oak_centenarian_crown import extend,ADDED_TRIANGLES
from .oak_foliage_layout import allocate,surface_point
from .oak_foliage_cards import rooted_panels
from .oak_foliage_top import balanced_basis
from .oak_growth import sample,unit
from .branch_structure import sub,length
from .seeds import derive_seed
VERSION='oak-centenarian-canopy-0.2.0'
CENTRAL_GROUPS=54
BASE_WOOD_MAX=5415-ADDED_TRIANGLES


def validate_canopy(spec):
    if not isinstance(spec,dict) or spec.get('version')!=VERSION:raise ValueError('Contrato de fatiga C4 inválido')
    validate_previous({**spec,'version':'oak-centenarian-canopy-0.1.0'})
    return copy.deepcopy(spec)


def sectors(structure):
    arms=[b for b in structure['branches'] if b['order']==1]
    seed=structure['seed'];count=1+derive_seed(seed,'c4:fatigue-count')%2
    weak=[min(arms,key=lambda b:(derive_seed(seed,'c4:fatigue:'+b['id']),b['id']))]
    def angle(a):return math.atan2(a['points'][-1][1],a['points'][-1][0])
    def separation(a,b):return abs(math.atan2(math.sin(angle(a)-angle(b)),math.cos(angle(a)-angle(b))))
    if count==2:weak.append(min((b for b in arms if b not in weak),key=lambda b:(separation(b,weak[0]),b['id'])))
    active=sorted((b for b in arms if b not in weak),key=lambda b:(-min(separation(b,w) for w in weak),b['id']))[:2]
    return {b['id']:{'state':'fatigued' if b in weak else 'active' if b in active else 'normal',
                     'vigor_factor':.10 if b in weak else 1.8 if b in active else .85,
                     'size_factor':.62 if b in weak else 1.14 if b in active else 1.02}
            for b in arms}


def capped(total,weights,cap=12):
    counts={k:0 for k in weights};remaining=total
    while remaining:
        active={k:w for k,w in weights.items() if counts[k]<cap}
        if not active:raise ValueError('Capacidad de candidatos C4 insuficiente')
        proposal=allocate(remaining,active);placed=0
        for k,n in proposal.items():
            take=min(n,cap-counts[k]);counts[k]+=take;placed+=take
        if not placed:raise ValueError('Reparto C4 sin progreso')
        remaining-=placed
    return counts


def build(structure,spec,templates,*,prepared=None):
    p=validate_canopy(spec)
    if structure.get('version')!='oak-growth-0.5.0' or structure['preset']['stage']!='centenario' or structure['preset']['height_m']!=15 or structure['seed']!=p['seed']:
        raise ValueError('C4 requiere bare centenario15 m O5 y misma semilla')
    if not prepared:raise ValueError('C4 requiere raíces pintadas opacas preparadas')
    h=structure['preset']['height_m'];branches=structure['branches']
    wood_tris=sum((len(b['points'])-1)*2*b['sides']+b['sides']-2+(b['sides']-2 if b['order']==0 else 0) for b in branches)
    if wood_tris>BASE_WOOD_MAX:raise ValueError('Madera bare supera5178 tris; no cabe centro C4 sin exceder6999')
    mood=sectors(structure);weak=[bid for bid,m in mood.items() if m['state']=='fatigued']
    extended=extend(structure,weak)
    lengths={b['id']:sum(length(sub(c,a)) for a,c in zip(b['points'],b['points'][1:])) for b in branches}
    weights={bid:sum(lengths[b['id']]**.7*max(.1,b['vigor'])**.5 for b in branches if b['id']==bid or b['id'].startswith(bid+'/'))*m['vigor_factor'] for bid,m in mood.items()}
    arm_quotas=allocate(264-CENTRAL_GROUPS,weights)
    groups=[];foliage=[];axis_counts={};trials=0
    def rnd(identity,stream):return derive_seed(p['layout_seed'],'c4:'+identity+':'+stream)/2147483647
    def place(b,n,sector,state,size_factor,central=False):
        nonlocal trials
        if not n:return
        low,high=(.64,.95) if central else (.30,.68) if state=='fatigued' else (.40,.96)
        candidates=[low+(high-low)*(j+.5)/32 for j in range(32)];used=set()
        for i in range(n):
            target=(.92 if central else .91) if i==0 and state!='fatigued' else low+(high-low)*(i+.5)/n
            t=min((v for v in candidates if v not in used),key=lambda v:(abs(v-target),v));used.add(t)
            _,tangent=sample(b['points'],t);identity=b['id']+f':c4:{i:02d}'
            index=derive_seed(p['paint_seed'],identity)%len(prepared);g=prepared[index]
            span=h*(.185 if central else p['span_over_height'])*size_factor*(.9+.2*rnd(identity,'size'))
            size=[span*g['aspect'][a]*[1.02,1.15,.95][a] for a in range(3)]
            yaw=math.atan2(tangent[1],tangent[0])+(rnd(identity,'yaw')-.5)*math.pi
            anchor=surface_point(b,t,unit((math.cos(yaw+.9),math.sin(yaw+.9),.7)))
            chosen=None
            for trial in range(12 if central else 1):
                trials+=1;basis=balanced_basis(yaw+trial*math.pi/6,(rnd(identity,'tilt')-.5)*.28)
                center=[anchor[k]-sum(g['root_normalized'][a]*size[a]*basis[a][k] for a in range(3)) for k in range(3)]
                group={'id':identity,'parent_branch_id':b['id'],'parent_t':t,'center_m':center,'axes':basis,
                    'size_m':size,'root_normalized':g['root_normalized'],'anchor_m':anchor,'template_index':index,
                    'role':'central-upper' if central else 'fatigued-interior' if state=='fatigued' else 'axis_tip' if i==0 else 'axis_fill',
                    'sector_id':sector,'vigor_state':state}
                cards=rooted_panels(group,index);z=[v[2] for c in cards for v in c['vertices']]
                if min(z)<(h*.45 if central else 0) or max(z)>h*1.18:continue
                chosen=(group,cards);break
            if chosen is None:raise ValueError('C4 no puede colocar grupo respetando suelo/altura/protección central: '+identity)
            groups.append(chosen[0]);foliage.extend(chosen[1])
        axis_counts[b['id']]=n
    for bid,m in mood.items():
        candidates=[b for b in branches if b['id']==bid or b['id'].startswith(bid+'/')]
        if m['state']=='fatigued':candidates=[b for b in candidates if b['order']<=3]
        axis_weights={b['id']:lengths[b['id']]**.6*max(.1,b['vigor'])**.5*({1:.7,2:1.,3:1.1,4:1.3}[b['order']]) for b in candidates}
        quota=arm_quotas[bid]
        # Priorizar ejes activos reales sin garantizar follaje uniforme en cada punta.
        initial={k:0 for k in axis_weights}
        if m['state']!='fatigued':
            for k in sorted(axis_weights,key=lambda k:(-axis_weights[k],k))[:min(quota,len(axis_weights))]:initial[k]=1
        extra=capped(quota-sum(initial.values()),axis_weights,11)
        for b in candidates:place(b,initial[b['id']]+extra[b['id']],bid,m['state'],m['size_factor'])
        mood[bid]['groups']=quota
    added=[b for b in extended['branches'] if b['id'] in extended['central_extension']['branch_ids']]
    for b in added:place(b,6,'central-upper','rejuvenated',1.,True)
    if len(groups)!=264 or len(foliage)!=792:raise ValueError('Cupo C4 incompleto')
    ledger={'total_groups':264,'group_triangles':6,'foliage_triangles':1584,'base_wood_triangles':wood_tris,
        'added_central_wood_triangles':ADDED_TRIANGLES,'tree_wood_triangles':wood_tris+ADDED_TRIANGLES,
        'tree_projected_triangles':wood_tris+ADDED_TRIANGLES+1584,'family_wood_upper_bound':5415,
        'family_complete_upper_bound':6999,'base_wood_upper_bound':BASE_WOOD_MAX,
        'central_groups':CENTRAL_GROUPS,'primary_quotas':arm_quotas,'axis_quotas':axis_counts}
    if ledger['tree_projected_triangles']>6999:raise ValueError('C4 excede presupuesto completo')
    return {'version':VERSION,'spec':p,'structure':extended,'wood':copy.deepcopy(extended['branches']),
       'groups':groups,'foliage':foliage,'ledger':ledger,'masses_by_primary':{},'axis_quotas':axis_counts,
       'diagnostics':{'sectors':mood,'fatigued_arms':weak,'active_arms':[k for k,m in mood.items() if m['state']=='active'],
           'central_extension':extended['central_extension'],'central_protection_floor_m':h*.45,'placement_trials':trials,
           'central_anchor_count':sum(math.hypot(*g['anchor_m'][:2])<h*.30 and g['anchor_m'][2]>h*.52 for g in groups)}}

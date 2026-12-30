"""G0: mata de tres láminas dobladas, con atlas congelado y semilla explícita."""
import math
from .seeds import derive_seed
VERSION='grass-sample-0.1.0'

def validate_config(config):
    keys={'version','seeds','height_m','texture','patch_seed','patch_count','patch_radius_m','tree'}
    if not isinstance(config,dict) or set(config)!=keys or config['version']!=VERSION:raise ValueError('Contrato G0 inválido')
    seeds=config['seeds']
    if not isinstance(seeds,list) or len(seeds)!=4 or any(type(s) is not int or not 0<=s<=2147483647 for s in seeds) or len(set(seeds))!=4:raise ValueError('Se requieren cuatro semillas distintas')
    if type(config['patch_count']) is not int or not 1<=config['patch_count']<=128:raise ValueError('Composición limitada a128 matas')
    if type(config['patch_seed']) is not int or not 0<=config['patch_seed']<=2147483647:raise ValueError('Semilla de composición inválida')
    for key,low,high in [('height_m',.15,.65),('patch_radius_m',1,5)]:
        v=config[key]
        if type(v) not in (int,float) or not math.isfinite(v) or not low<=v<=high:raise ValueError('Medida G0 inválida: '+key)
    if config['texture']!='assets/pasto-pintado/v0.1.0/foliage.png' or config['tree']!='artifacts/roble-central/familia-01/trees/maduro-3100/tree.glb':raise ValueError('Recursos fuera de la muestra G0')
    return config

def atlas_regions(path):
    from PIL import Image
    image=Image.open(path).convert('RGBA');w,h=image.size
    if max(w,h)>2048 or min(w,h)<512:raise ValueError('Atlas fuera de512–2048 px')
    full=image.getchannel('A').point(lambda a:255 if a>=128 else 0)
    def gutter(axis,size):
        runs=[];start=None
        for i in range(int(size*.4),int(size*.6)):
            strip=full.crop((i,0,i+1,h) if axis==0 else (0,i,w,i+1))
            empty=strip.getbbox() is None
            if empty and start is None:start=i
            if not empty and start is not None:runs.append((start,i));start=None
        if start is not None:runs.append((start,int(size*.6)))
        if not runs:raise ValueError('Falta separación transparente entre matas')
        a,b=max(runs,key=lambda r:r[1]-r[0]);return (a+b)//2
    xs=[0,gutter(0,w),w];ys=[0,gutter(1,h),h]
    result=[]
    for index in range(4):
        col,row=index%2,index//2;x,y=xs[col],ys[row]
        alpha=image.getchannel('A').crop((x,y,xs[col+1],ys[row+1]))
        mask=alpha.point(lambda a:255 if a>=128 else 0);box=mask.getbbox()
        if box is None:raise ValueError('Cuadrante vacío')
        l,t,r,b=box
        if min(l,t)<4 or r>=alpha.width-4 or b>=alpha.height-4:raise ValueError('La pintura debe conservar margen transparente')
        # Centro de los píxeles opacos más bajos: raíz pintada de la mata.
        roots=[xx for yy in range(max(t,b-3),b) for xx in range(l,r) if alpha.getpixel((xx,yy))>=128]
        root=sum(roots)/len(roots)+.5
        result.append({'bounds_px':[x+l,y+t,x+r,y+b],'root_x':(root-l)/(r-l),
                       'aspect':(r-l)/(b-t),'uv':[ (x+l)/w,1-(y+b)/h,(x+r)/w,1-(y+t)/h]})
    return result

def build(seed,regions,height_m=.42,*,spread=False):
    if type(seed) is not int or not 0<=seed<=2147483647:raise ValueError('Semilla inválida')
    if type(height_m) not in (int,float) or not math.isfinite(height_m) or not .15<=height_m<=.65:raise ValueError('Altura fuera de.15–.65 m')
    if not isinstance(regions,list) or len(regions)!=4:raise ValueError('Se requieren cuatro regiones')
    panels=[]
    for index in range(3):
        variant=(seed+index)%4;region=regions[variant]
        u0,v0,u1,v1=region['uv'];root=region['root_x'];aspect=region['aspect']
        if not (0<=u0<u1<=1 and 0<=v0<v1<=1 and 0<root<1 and 0<aspect<4):raise ValueError('Región de atlas inválida')
        r=derive_seed(seed,'g0:'+str(index))/2147483647
        angle=2*math.pi*index/3+(r-.5)*.30
        h=height_m*(.88+.12*r);width=h*aspect
        if spread:
            width*=.83+.35*derive_seed(seed,'width:'+str(index))/2147483647
            angle+=(index-1)*.14
        axis=(math.cos(angle),math.sin(angle));normal=(-axis[1],axis[0])
        vertices=[];uv=[]
        for row,z in enumerate((0,.52,1)):
            bend=(0,.015,.12)[row]*h
            if spread:
                bend=(0,.10,.35+.32*r)[row]*h
            for side,u in ((-root,u0),(1-root,u1)):
                vertices.append([axis[0]*width*side+normal[0]*bend,axis[1]*width*side+normal[1]*bend,h*z])
                uv.append([u,v0+(v1-v0)*z])
        panels.append({'vertices':vertices,'uv':uv,'polygons':[[0,1,3,2],[2,3,5,4]],'variant':variant})
    return {'version':'grass-sample-0.2.0' if spread else VERSION,'seed':seed,'height_m':height_m,'panels':panels,'triangles':12,'materials':1}


def placements(config):
    """Separación mínima entre raíces con un máximo fijo de candidatos."""
    import random
    validate_config(config)
    rng = random.Random(config['patch_seed'])
    result = []
    radius = config['patch_radius_m']
    for index in range(config['patch_count']):
        for _ in range(128):
            angle = rng.uniform(0, math.tau)
            distance = math.sqrt(rng.uniform(.75**2, radius**2))
            x, z = distance*math.cos(angle), distance*math.sin(angle)
            if all(math.hypot(x-p['x'], z-p['z']) >= .32 for p in result):
                break
        else:
            raise ValueError('Densidad incompatible con la separación mínima de 32 cm')
        result.append(dict(seed=config['seeds'][index % 4], x=x, z=z,
                           yaw=rng.uniform(0, math.tau), scale=rng.uniform(.72, 1.16)))
    return result

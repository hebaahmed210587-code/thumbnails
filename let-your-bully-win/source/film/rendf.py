import shots as X,sys,json,os,time,traceback
from core import *
import core
SHD={s['id']:s for s in X.SH}
def build(id,w=1920,h=1080,th=1):
    s=SHD[id];reset(w,h,4);core.ACT.clear();core.G.update(MONO=None,**ARG);random.seed(id);s['fn']();p,to,l,r=s['cam'];c=camera(p,to,l,r);bpy.context.view_layer.update();finish_outlines();bake()
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.get('lay'): o['lay']='f'
    S=bpy.context.scene;S.render.threads_mode='FIXED';S.render.threads=th;S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG';S.render.image_settings.compression=15;return s,S
def go(t,u):
    for a in core.ACT: a(t,u)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='pv':
        os.makedirs('pv',exist_ok=True)
        for a in sys.argv[2:]:
            id,_,us=a.partition(':');t0=time.time()
            try:
                s,S=build(id)
                go(1.6*.3,.3);framepass(S,'b',f'pv/{id}',25,2)
                for u in [float(x) for x in (us or '.3,.9').split(',')]: go(1.6*u,u);framepass(S,'f',f'pv/{id}_{int(u*100):02d}',40,2)
                print(id,round(time.time()-t0,1),flush=True)
            except Exception as e: print('ERR',id,repr(e)[:200],traceback.format_exc()[-300:],flush=True)
    else:
        plan={p['id']:p for p in json.load(open('plan.json'))};os.makedirs('fr',exist_ok=True)
        for id in sys.argv[2:]:
            t0=time.time();N=plan[id]['n'];st=SHD[id]['st'];need=[i for i in range(0,N,st) if not os.path.exists(f'fr/{id}_{i:03d}_f.png')]
            if not need and os.path.exists(f'fr/{id}_b.png'): continue
            try:
                s,S=build(id)
                go(N/48,.5);framepass(S,'b',f'fr/{id}',60,3)
                for i in need: go(i/24,i/max(1,N-1));framepass(S,'f',f'fr/{id}_{i:03d}',75,4)
                print(id,N,len(need),round(time.time()-t0,1),flush=True)
            except Exception as e: print('ERR',id,repr(e)[:200],flush=True)

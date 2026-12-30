import sys,time; sys.path=[p for p in sys.path if p not in('','/home/claude/work/char')]+['/home/claude/work/char']
import bpy,json,struct,math,random,os
import numpy as np
FULL='full' in sys.argv
for f in('ayu_kit','char_body','char_paint','char_wear','char_export','char_wear_jp','char_wear_eu','char_wear_ay','char_wear_th','char_wear_du'): exec(compile(open(f'/mnt/user-data/outputs/{f}.py',encoding='utf-8').read(),f,'exec'),globals())
from cam import *
setup('/home/claude/work/proj'); new_asset('eu')
BASE_='/mnt/user-data/uploads/AyutthayaGame/base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
setup_render(samples=10,res=(520,900))
COL={'a':(.10,.06,.04),'t':(.60,.38,.10),'p':(.20,.03,.05),'w':(.30,.05,.05),'u':(.16,.02,.04),'h':(.012,.01,.01),'f':(.10,.05,.03),'s':(.12,.10,.09),'x':(1,1,1)}
def M(n):
    s,k=n.split('-')[1:3]; k=k.split('.')[0]; key='jm_'+s+k; m=bpy.data.materials.get(key)
    if not m:
        m=bpy.data.materials.new(key); m.use_nodes=True; b=bsdf(m); mt=k in('metal','gold'); b.inputs['Roughness'].default_value=.4 if mt else .85; b.inputs['Metallic'].default_value=.6 if mt else 0
        v=m.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name='Col'; x=m.node_tree.nodes.new('ShaderNodeMixRGB'); x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[2].default_value=(*COL.get(s,(.6,.5,.3)),1); m.node_tree.links.new(v.outputs[0],x.inputs[1])
        if k=='kimono':
            im=m.node_tree.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load('/home/claude/work/game/assets/tx_kimono.webp'); m.node_tree.links.new(im.outputs[0],x.inputs[2])
        m.node_tree.links.new(x.outputs[0],b.inputs['Base Color'])
    return m
coll('WEAR'); coll('LOD'); meshes=[]; WS={}; bones=[b for b,_ in BONES]+['capeF','capeB']; R={}
for sex,h in(('male',1.70),('female',1.58)):
    if len(sys.argv)>1 and sys.argv[1] in('male','female') and sys.argv[1]!=sex: continue
    t=time.time(); D=R[sex]=prep(sex,BASE_,height=h,level=2 if FULL else 1); P=get_np(D['low'].data); q=P[P[:,2]>D['nose'][2]+.05]; D['headc']=tuple((q.min(0)+q.max(0))/2)
    T=(tailor_male_eu if sex=='male' else tailor_female_eu)(D)
    if sex=='male': armour_ay(T,D); special_th(T,D); dutch_male(T,D)
    else: dutch_female(T,D)
    W_=T.finish()
    D['wear']=W_
    D['high'].hide_render=True
    for o in W_: o.data.materials.append(M(o.name.split('.')[0]))
    print(sex,round(time.time()-t,1),{o.name:len(o.data.polygons)*2 for o in W_},flush=True)
    if FULL:
        for lod in(0,1):
            for o in W_:
                n=o.name.split('.')[0]; tr=len(o.data.polygons)*2; r=1 if lod==0 else .36
                if lod==0 and tr>7000: r=7000/tr
                c=decimated(o,r)
                if n.split('-')[0] in ('qrobe','qrobet','qslv','qfjac','qfjact','qfslv','qfskirt','qfbt') and n.split('-')[1]!='u' or n in ('ytunB-u-brocade','ychong-p-brocade') or n.startswith(('kkrui-r','kkruit-r','ktun-a','ktunt-a','ktuns-a','kchong-p','ksash-w')):      # ผ้าไหมลายในเนื้อ
                    uv=c.data.uv_layers[0].data; q=np.empty(len(uv)*2,np.float32); uv.foreach_get('uv',q); q[1::2]+=16 if n.startswith(('kkrui','ktun')) else 24 if n.startswith(('kchong','ksash')) else 8; uv.foreach_set('uv',q)
                if n.endswith('-tiger') and n[0]=='h':     # ลายพาดกลอนขวาง
                    uv=c.data.uv_layers[0].data; q=np.empty(len(uv)*2,np.float32); uv.foreach_get('uv',q); q=q.reshape(-1,2)*1.7; q=q[:,::-1] if n[1]=='t' else q; uv.foreach_set('uv',q.ravel().copy())
                m=pack_mesh(c,bones)
                meshes.append((f'{sex}/{lod}/{n}',m)); bpy.data.objects.remove(c)
if FULL:
    n=write_bin('/home/claude/work/proj/glb/euwear.bin',{'bones':bones},meshes); print('MB',n/1e6,sum(len(m['i'])//3 for k,m in meshes if '/0/' in k))
def show(sex,names,f):
    for q in R:
        for o in(R[q]['low'],*R[q]['eyes']): o.hide_render=q!=sex
        for o in R[q]['wear']: o.hide_render=not(q==sex and o.name.split('-')[0] in names.split())
    for k,d in(('a',(.45,-1,.12)),('b',(-.7,1,.12))): shot(f'/home/claude/work/char/eu_{f}{k}.png',(0,0,.90),d,6,2.05)
S={
'dm':('male','mcoat mcoatt mcoatb mcoats mlace mbag edoub edoubt edoubb ecol ebelt ebreech etie estock eshoe ehat ehatb ehairs',{}),
'db':('male','eshirt evest evestt ebreech etie estock eshoe mbaret ehairs',{}),
'dg':('female','gbod ebodt elace gcol gtie eskirt efapr eshoe efhair ecoif',{}),
'he':('male','hrobe hskirt htig hrope htail hpouch hbead hrope2 hcap hhair hbeard ychongC ychongt',{}),
'ko':('male','ktun ktunt ktuns kkrui kkruit ksash ybelt kchain khat khhair ktash kshoe kchong ychongt',{}),
'ph':('male','yhelM yheld ytunB yplM yfil ysang ygor yshG ybraM ybrag ysash ybelt ybeltT ychong ychongt pleat ytasM yfront yquilt yboot ygreM ygreg',{}),
'pn':('male','yhelL ytunC yplL yshL ybraL ysash ychongC yboot ygreL',{}),

'voc':('male','edoub edoubt edoubs edoubb ecuff ecol ebelt ebal ebreech etie estock eshoe ehat ehatb ehatf ehair emus',{}),
'sol':('male','ebuff ebufft ebuffs ebuffb ebuffc ecols ebal2 ebando esash ebelt ebreech etie estock eshoe emor ehatf2 ehairs emus2',{}),
'dock':('male','eshirt evest evestt eapr ebelt ebreech etie estock eshoe ecap ehairs',{}),
'qm':('male','qrobe qcol qcolw qrobet qhem qsash qslv qslb qslw qpant qsock qshoe qcap qhair qbraid qmus',{}),
'qc':('male','qtun qtunt qrope qtowel qqueue qpant',{}),
'ew':('female','ebod ebodt elace efcol eskirt efapr ekeys eshoe efhair ecoif',{}),
'qw':('female','qfjac qfjact qfhem qfcol qfcolw qfslv qfslb qfslw qfskirt qfbu qfbt qfsash qjade qfhair qfpin qshoe',{})}
import os
for k,(s,n,_) in S.items():
    if s in R and (not os.environ.get('ONLY') or k in os.environ['ONLY'].split(',')): show(s,n,k)
if os.environ.get('NS'): raise SystemExit
bpy.ops.wm.save_as_mainfile(filepath='/mnt/user-data/outputs/dutch_chinese_wear_v001.blend',compress=True)

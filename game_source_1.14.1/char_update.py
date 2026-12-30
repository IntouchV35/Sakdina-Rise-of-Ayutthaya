# ร่างกายละเอียดขึ้น ใบหน้าใหม่ และผิวใหม่ เสียบแทนใน characters.bin (ชุดเกราะเดิม)
import sys,os; sys.path=[p for p in sys.path if p not in('','/home/claude/work/char')]
import bpy,json,struct,math
import numpy as np
for f in('ayu_kit','char_body','char_paint','char_wear','char_export','char_build','char_hands'): exec(compile(open(f'/mnt/user-data/outputs/{f}.py',encoding='utf-8').read(),f,'exec'),globals())
setup('/home/claude/work/proj'); FAST=len(sys.argv)>1
BASE_='/mnt/user-data/uploads/AyutthayaGame/base/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
SRC='/home/claude/work/proj/glb/characters_v1.bin'; OUT='/home/claude/work/proj/glb/characters.bin'; TEX='/home/claude/work/game/assets/'
blob=open(SRC,'rb').read(); nn=struct.unpack_from('<I',blob,4)[0]; hd=json.loads(blob[8:8+nn]); oo=8+nn
DT=dict(p=('<i2',3),n=('i1',3),u=('<f4',2),c=('u1',3),j=('u1',4),w=('u1',4)); meshes=[]
for q in hd.pop('meshes'):
    if '/body_' in q['n'] or '/eyes-' in q['n']: continue
    m={k_:np.frombuffer(blob,d_,q['v']*c_,oo+q['o'][k_]).reshape(-1,c_) for k_,(d_,c_) in DT.items()}
    m['i']=np.frombuffer(blob,'<u4' if q['i4'] else '<u2',q['t']*3,oo+q['o']['i']); meshes.append((q['n'],m))
bones=hd['bones']
class Mode: m='fist'; e=None; n=0
def grip(P,W,wrist,tip,side=1,amount=1.0):
    if len(P)!=Mode.n:                                      # ร่างละเอียด: พาไปตามร่างเกมด้วยจุดใกล้สุด
        lo0,lo1=Mode.pair[side]; H=np.where(W>.02)[0]; kd=KDTree(len(lo0))
        for i,v in enumerate(lo0): kd.insert(v,i)
        kd.balance(); P=P.copy()
        for i in H:
            c=kd.find_n(P[i],5); w=np.array([1/(x[2]+1e-5)**2 for x in c]); P[i]+=((lo1-lo0)[[x[1] for x in c]]*w[:,None]).sum(0)/w.sum()
        return P,np.array(wrist),None
    Q,(r,gg),B3=hand_pose(P,W,wrist,tip,side,Mode.e,Mode.m); Mode.pair[side]=(P.copy(),Q.copy()); return Q,np.array(wrist)+gg@B3,None
jt=lambda v:[round(float(v[0]),4),round(float(v[2]),4),round(float(-v[1]),4)]
for sex,ht in(('male',1.70),('female',1.58)):
    zz=np.load(f'/home/claude/work/char/hand_{sex}.npz'); Mode.e=zz['E']; Mode.n=len(zz['P'])
    for mode in('fist','relax'):
        Mode.m=mode; Mode.pair={}; D=prep(sex,BASE_,height=ht,level=2); ob=D['low']; J=D['J']
        if mode=='fist': hd[sex]['gripL'],hd[sex]['gripR']=jt(J['gripL']),jt(J['gripR'])
        for lod in(0,1):
            c=ob if lod==0 else decimated(ob,.34); w=np.zeros(len(c.data.vertices)); gi={x.name:x.index for x in c.vertex_groups}
            for v in c.data.vertices:
                for gg in v.groups:
                    if gg.group in(gi['handL'],gi['handR']): w[v.index]+=gg.weight
            f=np.array([np.mean([w[i] for i in p.vertices])>.22 for p in c.data.polygons]); meshes.append((f'{sex}/{lod}/body_{"fist" if mode=="fist" else "open"}-s-skin',pack_mesh(c,bones,faces=f)))
            if mode=='relax':
                for seg,m in body_parts(c,bones).items():
                    if seg!='hand': meshes.append((f'{sex}/{lod}/body_{seg}-s-skin',pack_mesh(c,bones,faces=m))); print(sex,lod,seg,m.sum())
    for q,e in zip('LR',D['eyes']):
        P=get_np(e.data); D['eye'+q]=(tuple((P.min(0)+P.max(0))/2),float((P.max(0)-P.min(0))[0]/2))
    P=get_np(ob.data); q=P[P[:,2]>D['nose'][2]+.05]; D['headc']=tuple((q.min(0)+q.max(0))/2)
    e=eye_mesh(D,bones); meshes+= [(f'{sex}/{lod}/eyes-e-eye',e) for lod in(0,1)]
    ts=(2048 if sex=='male' else 1536); P3,mk=pos_map(ob,ts)
    for n_,o_ in({'male':dict(hair='crop'),'male_tattoo':dict(hair='crop',tattoo=True,beard=True),'male_bald':dict(hair='bald'),'male_old':dict(hair='bald',age=True)} if sex=='male' else {'female':dict(hair='full'),'female_old':dict(hair='full',age=True)}).items():
        img,_=paint_skin(P3,mk,D,sex,**o_); save_webp(img,TEX+f'skin_{n_}.webp',86); print(n_,os.path.getsize(TEX+f'skin_{n_}.webp'),flush=True)
    if not FAST: nm=bake_normal(D['high'],ob,2048 if sex=='male' else 1536); save_webp(nm,TEX+f'skin_{sex}_n.webp',90,True); print('n',os.path.getsize(TEX+f'skin_{sex}_n.webp'))
print('MB',write_bin(OUT,hd,meshes)/1e6)

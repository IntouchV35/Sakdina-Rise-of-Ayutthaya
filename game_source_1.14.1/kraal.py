import sys
sys.path=[p for p in sys.path if p not in ('','/home/claude/work/beast')]
import bpy,time
for f in ('beast_kit','build_weapons','build_yaksha','build_town','build_royal','build_beasts','build_wild','build_life','build_nature','build_duel','build_port','build_final','build_grand','build_japan','build_harbor','build_trade','build_sage','build_dutch','build_siege','build_kraal'): exec(compile(open('/mnt/user-data/outputs/'+f+'.py',encoding='utf-8').read(),f,'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
T=time.time(); items=[]; R={}; X0=0
for f in ([g for g in KRAAL if not sys.argv[1:] or getattr(g,'__name__','') in sys.argv[1:]]):
    s=f(); fp=[x for x in s.parts if x.get('fine')]; s.parts=[x for x in s.parts if not x.get('fine')]
    if fp:
        s2=Grand(s.name+'_d'); s2.parts=fp; s2.old=s.old; qd=s2.done(); kd=min(12000,int(32000/np.abs(qd['P']).max())); items.append((s2.name,qd,kd,{})); print(s2.name,len(qd['F']))
    q=s.done(); m=np.abs(q['P']).max(); k=min(12000,int(32000/m))
    items.append((s.name,q,k,{'pts':s.pts} if hasattr(s,'pts') else {})); print(s.name,len(q['F']),round(float(m),1),round(time.time()-T,1),flush=True)
    c=s.to_blend(); w=float(np.ptp(q['P'][:,0]))
    for o in list(c.objects):
        if o.type=='ARMATURE': rig=o
        elif o.name.endswith('_body'): o.modifiers.clear(); o.parent=None; o.name=s.name; X0+=w/2+1.5; o.location.x=X0; X0+=w/2+1.5; R[s.name]=(o,w,float(q['P'][:,1].max()))
    bpy.data.objects.remove(rig)
write_static('/home/claude/work/proj/glb/kraal.bin',items)
0
bpy.ops.wm.save_as_mainfile(filepath='/mnt/user-data/outputs/kraal_v001.blend',compress=True)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=10; s.cycles.use_denoising=True
s.world=bpy.data.worlds.new('w'); s.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.8
L=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); L.data.energy=3.0; L.rotation_euler=(.8,.15,.5); s.collection.objects.link(L)
C=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(C); s.camera=C; C.data.lens=50; C.data.clip_end=500
s.render.resolution_x,s.render.resolution_y=800,800
import os
AZ=[float(v) for v in os.environ.get('AZ','32').split(',')]; EL=float(os.environ.get('EL','24'))
if os.environ.get("NR"): R={}
for n,(o,w,h) in R.items():
    for m,(p,_,_) in R.items(): p.hide_render=m!=n
    B=np.array([v.co[:] for v in o.data.vertices]); lo,hi=B.min(0),B.max(0); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2
    for k,az in enumerate(AZ):
        a,e=math.radians(az),math.radians(EL); t=Vector((o.location.x+c[0],c[1],c[2])); d=r*2.5*float(os.environ.get('ZM','1'))
        p=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d
        C.location=p; C.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/home/claude/work/beast/g_{n}{k or ""}.png'; bpy.ops.render.render(write_still=True)

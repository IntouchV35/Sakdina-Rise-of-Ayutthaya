import numpy as np, glob, re
def qmul(a,b):
    w1,x1,y1,z1=np.moveaxis(a,-1,0); w2,x2,y2,z2=np.moveaxis(b,-1,0)
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2],-1)
qinv=lambda q:q*np.array([1,-1,-1,-1.])
def qrot(q,v):
    u=q[...,1:]; t=2*np.cross(u,np.broadcast_to(v,u.shape)); return v+q[...,:1]*t+np.cross(u,t)
def qax(ax,a):
    a=np.asarray(a,float); q=np.zeros(a.shape+(4,)); q[...,0]=np.cos(a/2); q[...,1+'xyz'.index(ax)]=np.sin(a/2); return q
def qbetween(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); q=np.r_[1+a@b,np.cross(a,b)]; return q/np.linalg.norm(q)
def load(name,fps=60):
    f=glob.glob(f'/home/claude/work/mocap/cmu/data/*/{name}.bvh')[0]; T=open(f).read(); h,m=T.split('MOTION')
    names=[];par=[];off=[];ch=[];st=[];cur=None;end=False
    for l in h.split('\n'):
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): names.append(w[1]);par.append(st[-1] if st else -1);off.append(None);ch.append([]);cur=len(names)-1
        elif w[0]=='End': cur=None
        elif w[0]=='{': st.append(cur if cur is not None else -9)
        elif w[0]=='}': st.pop()
        elif w[0]=='OFFSET' and st[-1]!=-9: off[st[-1]]=[float(x) for x in w[1:4]]
        elif w[0]=='CHANNELS': ch[st[-1]]=w[2:]
    L=m.strip().split('\n'); dt=float(L[1].split()[-1]); D=np.array([[float(x) for x in l.split()] for l in L[2:]])[1:]
    n=len(D); s=max(1,round(1/dt/fps)); D=D[::s]; F=1/dt/s
    Q={};P={};c=0;W=np.array(off)*1.0
    for i,nm in enumerate(names):
        q=np.tile([1.,0,0,0],(len(D),1)); p=np.tile(W[i],(len(D),1))
        for k in ch[i]:
            v=D[:,c];c+=1
            if k[1:]=='position': p=p.copy(); p[:,'XYZ'.index(k[0])]=v
            else: q=qmul(q,qax(k[0].lower(),np.radians(v)))
        a=par[i]
        if a<0: Q[nm],P[nm]=q,p
        else: Q[nm]=qmul(Q[names[a]],q); P[nm]=P[names[a]]+qrot(Q[names[a]],p)
    R={}
    for i,nm in enumerate(names): R[nm]=W[i]*(i>0)+(R[names[par[i]]] if par[i]>=0 else 0)
    return dict(Q=Q,P=P,R=R,names=names,par=par,fps=F,n=len(D))
def yaw(M,i=None):
    d=qrot(M['Q']['Hips'],np.array([0,0,1.])); return np.arctan2(d[:,0],d[:,2])
def sheet(items,out,cols=16,w=110,h=130):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(cols*w,len(items)*h),'white');d=ImageDraw.Draw(im)
    for r,it in enumerate(items):
        nm,a,b=(it+(None,None))[:3] if isinstance(it,tuple) else (it,None,None)
        M=load(nm);a=int((a or 0)*M['fps']);b=int(b*M['fps']) if b else M['n']-1
        y0=yaw(M)[a]; H=M['P']['Head'][:,1].max(); f0=min(M['P']['LeftToeBase'][:,1].min(),M['P']['RightToeBase'][:,1].min()); s=h*.78/28
        for c in range(cols):
            i=min(M['n']-1,int(a+(b-a)*c/(cols-1))); hp=M['P']['Hips'][i]; an=.7-y0
            def pj(p):
                x,z=p[0]-hp[0],p[2]-hp[2]; X=x*np.cos(an)+z*np.sin(an); return (c*w+w/2+X*s, r*h+h*.93-(p[1]-f0)*s)
            for k,j in enumerate(M['names']):
                q=M['par'][k]
                if q<0 or 'Thumb' in j or 'Index' in j: continue
                col='#d02020' if j.startswith('R') else '#2040d0' if j.startswith('L') and j!='LowerBack' else '#202020'
                d.line([pj(M['P'][M['names'][q]][i]),pj(M['P'][j][i])],fill=col,width=3)
            x,y=pj(M['P']['Head'][i]); d.ellipse([x-5,y-9,x+5,y+3],fill='#222')
            d.text((c*w+3,r*h+2),f"{nm+' ' if c==0 else ''}{i/M['fps']:.1f}",fill='#080')
    im.save(out)

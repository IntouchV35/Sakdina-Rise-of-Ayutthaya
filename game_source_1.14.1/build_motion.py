# build_motion.py : ถ่ายท่าจากคลังจับการเคลื่อนไหวของ CMU (mocap.cs.cmu.edu, ใช้ในเกมได้ฟรี) ลงโครงกระดูกตัวละคร
import sys, json, struct, gzip
sys.path.insert(0, '/home/claude/work/mocap')
from mo import *
B = ['hips','spine','chest','head','armL','foreL','handL','armR','foreR','handR','thighL','shinL','footL','thighR','shinR','footR']
PA = {'hips':None,'spine':'hips','chest':'spine','head':'chest','armL':'chest','foreL':'armL','handL':'foreL','armR':'chest','foreR':'armR','handR':'foreR','thighL':'hips','shinL':'thighL','footL':'shinL','thighR':'hips','shinR':'thighR','footR':'shinR'}
SRC = dict(hips='Hips',spine='Spine',chest='Spine1',head='Head',armL='LeftArm',foreL='LeftForeArm',handL='LeftHand',armR='RightArm',foreR='RightForeArm',handR='RightHand',thighL='LeftUpLeg',shinL='LeftLeg',footL='LeftFoot',thighR='RightUpLeg',shinR='RightLeg',footR='RightFoot')
J = json.loads((lambda d: d[8:8+struct.unpack('<I', d[4:8])[0]])(gzip.open('/home/claude/work/game/assets/characters.bin.gz').read()))['male']['J']
J = {k: np.array(v) for k, v in J.items()}
LIMB = {'armL':('foreL','LeftForeArm'),'foreL':('handL','LeftHand'),'armR':('foreR','RightForeArm'),'foreR':('handR','RightHand'),'thighL':('shinL','LeftLeg'),'shinL':('footL','LeftFoot'),'thighR':('shinR','RightLeg'),'shinR':('footR','RightFoot')}
def retarget(M):
    A = {}
    for b in B: A[b] = np.array([1., 0, 0, 0])
    for b, (c, sc) in LIMB.items(): A[b] = qbetween(J[c]-J[b], M['R'][sc]-M['R'][SRC[b]])
    A['handL'], A['handR'] = A['foreL'], A['foreR']
    G = {b: qmul(M['Q'][SRC[b]], np.tile(A[b], (M['n'], 1))) for b in B}
    leg = lambda R, a, b, c: np.linalg.norm(R[a]-R[b])+np.linalg.norm(R[b]-R[c])
    k = leg(J,'thighL','shinL','footL')/leg(M['R'],'LeftUpLeg','LeftLeg','LeftFoot')
    return G, M['P']['Hips']*k, k
def fk(G, h):
    P = {'hips': h}
    for b in B[1:]: P[b] = P[PA[b]]+qrot(G[PA[b]], J[b]-J[PA[b]])
    return P
def low(G, P):   # จุดต่ำสุดของเท้าแต่ละข้าง
    o = []
    for s in 'LR':
        o.append(np.min([P['foot'+s][:,1]+qrot(G['foot'+s], np.array(v))[:,1] for v in ((0,-.0975,-.045),(0,-.0975,.15))], axis=0))
    return np.array(o)
def slerp(a, b, t):
    d = (a*b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); t = np.asarray(t).reshape(-1, 1) if np.ndim(t) else t
    w = np.arccos(d); s = np.sin(w); e = s < 1e-4; s = np.where(e, 1, s)
    r = np.where(e, a*(1-t)+b*t, a*np.sin((1-t)*w)/s+b*np.sin(t*w)/s); return r/np.linalg.norm(r, axis=-1, keepdims=True)
def samp(x, t, q=1):
    i = np.clip(np.floor(t).astype(int), 0, len(x)-2); f = t-i; return slerp(x[i], x[i+1], f) if q else x[i]*(1-f)[:,None]+x[i+1]*f[:,None]
def smooth(x, n=5):
    k = np.hanning(n+2)[1:-1]; k /= k.sum(); y = np.pad(x, ((n//2, n//2),)+((0, 0),)*(x.ndim-1), 'edge'); r = np.stack([np.convolve(y[:, c], k, 'valid') for c in range(x.shape[1])], 1); return r
def clip(name, a=0, b=None, kind='shot', n=None, fps=30, fwd=None, mirror=False, foot='L', nth=0, travel=False, ground=True, spd=None):
    M = load(name); G, h, k = retarget(M); F = M['fps']; b = b or M['n']/F-.05
    for q in G: G[q] = smooth(np.where(np.cumsum(np.r_[0, (np.sum(G[q][1:]*G[q][:-1], -1) < 0)])[:, None] % 2, -G[q], G[q])); G[q] /= np.linalg.norm(G[q], axis=-1, keepdims=True)
    h = smooth(h); P = fk(G, h); i0, i1 = int(a*F), min(M['n']-1, int(b*F)); info = {}
    if kind == 'cycle':
        d = h[i1]-h[i0]; yw = np.arctan2(d[0], d[2]); u = np.array([np.sin(yw), 0, np.cos(yw)])
        w = int((.42 if name in ('137_33', '104_41') else .16)*F)
        for foot in 'LR':
            z = ((P['foot'+foot]-h)@u); pk = [i for i in range(max(i0, 2), min(i1, len(z)-2)) if z[i] == z[max(0, i-w):i+w+1].max() and z[i] > .1]
            if len(pk) > nth+1: break
        i0, i1 = pk[nth], pk[nth+1]; d = h[i1]-h[i0]; yw = np.arctan2(d[0], d[2]); L = float(np.hypot(d[0], d[2])); info = {'len': L, 'sp': L/((i1-i0)/F)}
    elif fwd is not None: yw = fwd
    else: f = qrot(G['hips'][i0:i1+1], np.array([0, 0, 1.])).mean(0); yw = np.arctan2(f[0], f[2])
    n = n or max(2, round((i1-i0)/F*fps)); loop = kind != 'shot'; t = i0+np.arange(n)/(n if loop else n-1)*(i1-i0)
    G = {q: samp(G[q], t) if not loop else slerp(samp(G[q], t), samp(G[q], t), 0) for q in G}
    if loop:                                                  # ปิดรอยต่อหัวท้าย
        M2, _, _ = None, None, None; Gs = retarget(M)[0]
        for q in B:
            e = Gs[q][i1]; s = Gs[q][i0]; D = qmul(s, qinv(e)); D = D if D[0] > 0 else -D; w = np.arange(n)/n
            G[q] = qmul(slerp(np.tile([1., 0, 0, 0], (n, 1)), np.tile(D, (n, 1)), w), G[q])
    H = samp(h, t, 0); Y = qax('y', np.full(n, -yw)); G = {q: qmul(Y, G[q]) for q in G}; H = qrot(Y, H)
    if loop: w = (np.arange(n)/n)[:, None]; e = qrot(Y[0], h[i1]-h[i0]); H = H-w*e; H[:, [0, 2]] -= H[:, [0, 2]].mean(0)
    elif travel: H[:, [0, 2]] -= H[0, [0, 2]]
    P = fk(G, H); lo = low(G, P)
    if not loop and not travel: c = (P['footL']+P['footR'])[:, [0, 2]]/2; H[:, [0, 2]] -= c-(c-c.mean(0))*0; H[:, [0, 2]] *= .8
    if ground: H[:, 1] -= (lo.min(0) if kind != 'cycle' else np.full(n, np.sort(lo.min(0))[max(0, n//12)]))
    H = H-[0, J['hips'][1], 0]
    L = {b: G[b] if PA[b] is None else qmul(qinv(G[PA[b]]), G[b]) for b in B}
    if mirror:
        sw = lambda b: b[:-1]+('R' if b[-1] == 'L' else 'L') if b[-1] in 'LR' else b
        L = {b: L[sw(b)]*np.array([1, 1, -1, -1.]) for b in B}; H = H*[-1, 1, 1]
    Q = np.stack([L[b]/np.linalg.norm(L[b], axis=-1, keepdims=True) for b in B], 1)
    for i in range(1, n): Q[i] = np.where((Q[i]*Q[i-1]).sum(-1, keepdims=True) < 0, -Q[i], Q[i])
    if kind == 'cycle' and foot == 'R': Q, H = np.roll(Q, n//2, 0), np.roll(H, n//2, 0)
    return dict(q=Q, h=H, loop=loop, dur=(i1-i0)/F, **info)
def yaw_of(name, a, b, side='R'):  # ทิศที่มือเหวี่ยงไปข้างหน้ามากสุดเทียบสะโพก
    M = load(name); i, j = int(a*M['fps']), int(b*M['fps']); d = (M['P'][('Right' if side == 'R' else 'Left')+'Hand']-M['P']['Hips'])[i:j]; r = np.hypot(d[:, 0], d[:, 2]); v = d[r.argmax()]; return float(np.arctan2(v[0], v[2]))
C = {}
C['walk'] = clip('137_29', 2.5, 8.5, 'cycle', 28, nth=1)
C['jog'] = clip('16_35', 0, None, 'cycle', 24)
C['run'] = clip('16_45', 0, None, 'cycle', 24)
C['fwalk'] = clip('113_25', 1, 4.8, 'cycle', 28)
C['owalk'] = clip('137_33', 3, 10, 'cycle', 32, nth=1)
C['zwalk'] = clip('104_41', 3, 11, 'cycle', 32, nth=1)
C['idle'] = clip('77_02', 1, 6.8, 'loop', fps=8)
C['fidle'] = clip('113_21', 2, 9.5, 'loop', fps=8)
C['idle2'] = clip('111_28', 6.2, 12.4, 'loop', fps=8)
C['oidle'] = clip('137_32', 16, 24, 'loop', fps=8)
f8 = yaw_of('02_08', 1.8, 2.1)
C['slashA'] = clip('02_08', 1.15, 2.35, fwd=f8-.15); C['slashB'] = clip('02_08', 1.15, 2.35, fwd=f8-.15, mirror=True)
C['back'] = clip('02_08', 2.55, 3.65, fwd=f8-.15); C['low'] = clip('02_08', 6.2, 7.3, fwd=f8-.15)
C['chop'] = clip('79_01', 2.1, 3.3); C['heavy'] = clip('80_71', 5.5, 6.75)
C['thrust'] = clip('02_05', 6.4, 7.7, fwd=yaw_of('02_05', 7, 7.4)); C['bow'] = clip('79_86', 1.95, 3.7); C['gun'] = clip('80_03', 2.6, 4.2)
C['cast'] = clip('111_33', 12.9, 14.3); C['row'] = clip('79_95', 1.4, 5.4, fps=15)
C['fall'] = clip('90_18', .36, 1.75, travel=True, ground=False); C['fallB'] = clip('90_18', .36, 1.75, travel=True, ground=False, mirror=True)
if __name__ == '__main__':
    blob = b''; hd = []
    for k, c in C.items():
        n = len(c['q'])
        if k.startswith('fall'):
            g = c['h'][0, 1]; c['h'][:, 1] -= g        # เท้าติดพื้นที่เฟรมแรก
        hd.append({'n': k, 'f': n, 'o': len(blob)//2, 'd': round(c['dur'], 3), 'l': int(c['loop']), **{a: round(c[a], 3) for a in ('len', 'sp') if a in c}})
        blob += np.concatenate([np.round(c['q'].reshape(n, -1)*32767), np.round(c['h']*8192)], 1).astype('<i2').tobytes()
        print(f"{k:8s} f{n:3d} {c['dur']:.2f}s", {a: round(c[a], 2) for a in ('len', 'sp') if a in c}, 'hipY', np.round([c['h'][:, 1].min(), c['h'][:, 1].max()], 3))
    j = json.dumps({'bones': B, 'clips': hd}, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    d = b'AYUM'+struct.pack('<I', len(j))+j+blob; gzip.open('/home/claude/work/game/assets/motion.bin.gz', 'wb', 9).write(d); print(len(d), len(gzip.compress(d, 9)))

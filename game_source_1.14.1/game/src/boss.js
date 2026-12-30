// บอสสองตนตามภาพแบบ: พญานาค (ลำตัวผืนเดียว ผิวตามกระดูก 28 ข้อ) และยักษ์กรุงศรีอยุธยา
import * as T from 'three';
import { arm, rawArm, gear, rig } from './humans.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), S = Math.sin, cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// รวมชิ้นเป็นเมชเดียว: parts = [ชื่อ, กลับด้านไหม, (x,y,z,ใส่น้ำหนัก) ]
function skin(parts, nb) {
  const L = parts.map(([n, f, w]) => [rawArm(n), f, w]), nv = L.reduce((a, q) => a + q[0].v, 0), ni = L.reduce((a, q) => a + q[0].t * 3, 0);
  const p = new Float32Array(nv * 3), n = new Int8Array(nv * 3), u = new Float32Array(nv * 2), c = new Float32Array(nv * 3), kd = new Uint8Array(nv), j = new Uint8Array(nv * 4), w = new Uint8Array(nv * 4), ix = new Uint32Array(ni), acc = new Float32Array(nb); let v = 0, i = 0;
  for (const [m, f, wf] of L) {
    for (let a = 0; a < m.v; a++) { const o = v + a, x = m.p[a * 3] * m.s * (f ? -1 : 1), y = m.p[a * 3 + 1] * m.s, z = m.p[a * 3 + 2] * m.s; p[o * 3] = x; p[o * 3 + 1] = y; p[o * 3 + 2] = z; n[o * 3] = f ? -m.n[a * 3] : m.n[a * 3]; n[o * 3 + 1] = m.n[a * 3 + 1]; n[o * 3 + 2] = m.n[a * 3 + 2]; for (let b = 0; b < 3; b++) c[o * 3 + b] = (m.c[a * 3 + b] / 255) ** 2; u[o * 2] = m.u[a * 2]; u[o * 2 + 1] = m.u[a * 2 + 1]; kd[o] = m.k[a];
      acc.fill(0); wf(x, y, z, (b, q) => { acc[b] += q; }); const T4 = []; for (let b = 0; b < nb; b++) if (acc[b] > .004) T4.push([acc[b], b]); T4.sort((a, b) => b[0] - a[0]); T4.length = Math.min(4, T4.length); const t = T4.reduce((a, q) => a + q[0], 0) || 1; let left = 255; for (let b = T4.length - 1; b >= 0; b--) { const q = b ? Math.round(T4[b][0] / t * 255) : left; left -= q; j[o * 4 + b] = T4[b][1]; w[o * 4 + b] = q; } }
    for (let a = 0; a < m.t * 3; a += 3) { ix[i + a] = m.i[a] + v; ix[i + a + 1] = m.i[a + (f ? 2 : 1)] + v; ix[i + a + 2] = m.i[a + (f ? 1 : 2)] + v; } v += m.v; i += m.t * 3;
  }
  const g = new T.BufferGeometry(), A = (k, x, s, nm) => g.setAttribute(k, new T.BufferAttribute(x, s, nm)); A('position', p, 3); A('normal', n, 3, true); A('uv', u, 2); A('color', c, 3); A('kind', kd, 1); A('skinIndex', j, 4); A('skinWeight', w, 4, true); g.setIndex(new T.BufferAttribute(ix, 1)); return g;
}
// ---------- ยักษ์ ----------
const YJ = { spine: [0, 1.0438, -.005], hips: [0, .9435, 0], chest: [0, 1.2042, -.01], head: [0, 1.4499, -.012], arm: [.232, 1.372, -.006], fore: [.302, 1.075, -.004], hand: [.350, .820, .020], thigh: [.108, .900, 0], shin: [.128, .4857, 0], foot: [.140, .1005, -.0137] };
let YG = null;
export function yaksha() {
  const { bones: BN, parent, J } = rig(), ix = Object.fromEntries(BN.map((b, i) => [b, i])), at = b => { const s = b.slice(-1), q = YJ[b.slice(0, -1)]; return YJ[b] || (q && (s === 'L' || s === 'R') ? [q[0] * (s === 'L' ? 1 : -1), q[1], q[2]] : [J[b][0], J[b][1], J[b][2] * 1.25]); };
  if (!YG) {
    const side = s => { const A = ix['arm' + s], F = ix['fore' + s], H = ix['hand' + s], Th = ix['thigh' + s], Sh = ix['shin' + s], Fo = ix['foot' + s]; return [
      ['ykarm', s === 'R', (x, y, z, w) => { const a = ss(1.025, 1.125, y), h = 1 - ss(.800, .845, y); w(A, a); w(F, (1 - a) * (1 - h)); w(H, (1 - a) * h); }],
      ['ykshoulder', s === 'R', (x, y, z, w) => { const a = .12 + .55 * ss(.17, .33, Math.abs(x)); w(A, a); w(ix.chest, 1 - a); }],
      ['ykleg', s === 'R', (x, y, z, w) => { const a = ss(.43, .545, y), h = 1 - ss(.075, .125, y); w(Th, a); w(Sh, (1 - a) * (1 - h)); w(Fo, (1 - a) * h); }]]; };
    const cape = n => (x, y, z, w) => { const a = ss(.945, .84, y); w(ix[n], a); w(ix.hips, 1 - a); };
    YG = skin([['ykbody', 0, (x, y, z, w) => { const a = ss(.98, 1.08, y), b = ss(1.09, 1.22, y), h = ss(1.455, 1.53, y) * .8; w(ix.hips, 1 - a); w(ix.spine, a * (1 - b)); w(ix.chest, a * b * (1 - h)); w(ix.head, h); }],
      ['ykskirt', 0, (x, y, z, w) => { const t = ss(.90, .52, y) * .82, l = ss(-.09, .09, x); w(ix.hips, 1 - t); w(ix.thighL, t * l); w(ix.thighR, t * (1 - l)); }], ['ykfront', 0, cape('capeF')], ['ykback', 0, cape('capeB')], ...side('L'), ...side('R')], BN.length);
    YG.boundingSphere = new T.Sphere(V(0, 1, 0), 1.9);
  }
  const B = BN.map(b => { const q = new T.Bone(); q.name = b; return q; }), root = new T.Group(); BN.forEach((b, a) => { const pr = parent[a], x = at(b), y = pr ? at(pr) : [0, 0, 0]; B[a].position.set(x[0] - y[0], x[1] - y[1], x[2] - y[2]); B[a].userData.p = B[a].position.clone(); pr ? B[ix[pr]].add(B[a]) : root.add(B[a]); });
  root.updateMatrixWorld(true); const m = new T.SkinnedMesh(YG, gear()); m.castShadow = m.receiveShadow = true; root.add(m); m.bind(new T.Skeleton(B)); const h = arm('ykhead'); h.material = gear(); h.scale.setScalar(1.2); h.position.set(0, -.012, .012); h.castShadow = true; B[ix.head].add(h);
  root.userData = { b: Object.fromEntries(B.map(b => [b.name, b])), mesh: m, grip: { handL: [.002, -.090, .010], handR: [-.002, -.090, .010] }, post: stand, up: 0, rest: 0 }; return root;
}
// ยืดอก เงยหน้าตรง และยืนค้ำกระบองลงพื้นตอนไม่ได้สู้
const w0 = new T.Quaternion(), w1 = new T.Quaternion(), w2 = new T.Quaternion(), D0 = V(), Y = V(0, 1, 0), W0 = V();
function stand(r, st, dt) {
  const u = r.userData, b = u.b, k = Math.min(1, dt * 7), calm = st.dead ? 0 : 1; u.up += (calm - u.up) * k; u.rest += ((calm && st.atk < 0 && (st.mv || 0) < .25 ? 1 : 0) - u.rest) * k;
  b.spine.quaternion.slerp(w0.identity(), .45 * u.up); b.chest.quaternion.slerp(w0.identity(), .55 * u.up);
  w0.copy(b.hips.quaternion).multiply(b.spine.quaternion).multiply(b.chest.quaternion); w1.copy(w0).multiply(b.head.quaternion); D0.set(0, 0, 1).applyQuaternion(w1); w2.setFromAxisAngle(Y, Math.atan2(D0.x, D0.z)); w1.slerp(w2, .88 * u.up); b.head.quaternion.copy(w0.invert().multiply(w1));
  const g = u.w?.[0]; if (!g) return; g.scale.setScalar(.86); g.quaternion.setFromAxisAngle(D0.set(1, 0, 0), Math.PI / 2); if (u.rest < .01) return;
  b.handR.updateWorldMatrix(true, false); const s = r.scale.y, h = (W0.setFromMatrixPosition(b.handR.matrixWorld).y - r.position.y) / s - .10, c = cl(h / 1.02, .4, .985), q = Math.sqrt(1 - c * c); D0.set(-.62 * q, -c, .78 * q); w0.setFromUnitVectors(Y, D0); b.handR.getWorldQuaternion(w1); r.getWorldQuaternion(w2); g.quaternion.slerp(w1.invert().multiply(w2).multiply(w0), u.rest * u.rest * (3 - 2 * u.rest));
}
// ---------- พญานาค ----------
const NB = 28, NL = 13.2, HS = 3.7, NS = .92; let NG = null; // จำนวนข้อ ความยาวลำตัว ขนาดเศียร ขนาดรวม
const X = V(), F = V(), U = V(), Q = V(), M = new T.Matrix4(), up = V(0, 1, 0), E = new T.Euler(), q1 = new T.Quaternion();
export function naga() {
  if (!NG) { NG = skin([['nagabody', 0, (x, y, z, w) => { const f = cl(-z / NL, 0, 1) * (NB - 1), a = Math.min(NB - 2, Math.floor(f)), k = f - a; w(a, 1 - k); w(a + 1, k); }]], NB); }
  const r = new T.Group(), B = Array.from({ length: NB }, (_, i) => { const b = new T.Bone(); b.position.z = -i * NL / (NB - 1); r.add(b); return b; }); r.updateMatrixWorld(true);
  const m = new T.SkinnedMesh(NG, gear()); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; r.add(m); m.bind(new T.Skeleton(B)); const head = new T.Group(), h = arm('nagahead'); h.material = gear(); h.scale.setScalar(HS * NS); h.position.set(0, -.072 * HS * NS, .052 * HS * NS); h.castShadow = h.receiveShadow = true; h.frustumCulled = false; head.add(h); r.add(head);
  r.userData = { kind: 'snake', mesh: m, head, B, trail: null, d: 0, pt: [] }; return r;
}
const K = Array.from({ length: 7 }, () => V()), cr = (o, a, b, c, d, t) => { const t2 = t * t, t3 = t2 * t; for (const k of ['x', 'y', 'z']) o[k] = .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t2 + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t3); return o; };
export function nagaAnim(r, st, dt) {
  const u = r.userData, t = st.t, y = r.rotation.y, px = r.position.x, pz = r.position.z, cy = Math.cos(y), sy = S(y); let L = u.trail;
  if (!L || Math.hypot(L[0][0] - px, L[0][1] - pz) > 4) { L = u.trail = []; for (let i = 0; i < 150; i++) { const a = y - Math.PI / 2 - Math.max(0, i - 9) * .088, q = 1.55 + i * .020, o = Math.min(i, 9) * .15; L.push([px + cy * 1.55 + S(a) * q - S(y) * o, pz - S(y) * 1.55 + Math.cos(a) * q - cy * o]); } }
  if (Math.hypot(L[0][0] - px, L[0][1] - pz) > .14) { L.unshift([px, pz]); L.length = Math.min(L.length, 170); }
  if (st.hit) { u.hk = 1; st.hit = 0; } u.hk = Math.max(0, (u.hk || 0) - dt * 3.5);
  const k = st.atk >= 0 ? st.atk : -1, wind = k < 0 ? 0 : cl(k / .36) * (1 - cl((k - .36) / .10)), lun = k < 0 ? 0 : S(cl((k - .34) / .62) * Math.PI) ** .7; u.d = st.dead ? Math.min(1, u.d + dt * .9) : 0; const D = u.d * u.d * (3 - 2 * u.d), mv = Math.min(1, st.mv), A = 1 - D;
  // คอชู: เศียร ท้ายทอย แม่เบี้ย อก แล้วทอดลงพื้น
  const hy = (2.95 - .35 * mv - lun * 1.75 + wind * .30 + S(t * 1.5) * .06) * A + .34 * D, hz = .50 - wind * .75 + lun * 2.2 - u.hk * .45 + D * 2.1, sw = S(t * 1.05) * .24 * (1 - lun) * A + D * .9, mx = (a, b, f) => a + (b - a) * f;
  K[1].set(sw, hy, hz); K[2].set(sw * .85, mx(hy + .02 - lun * .05, .36, D), hz - .62); K[3].set(sw * .45, mx(mx(2.05, 1.25, lun) + wind * .2, .38, D), mx(-.52 - wind * .35, 1.25, lun) * A + D * .7); K[4].set(sw * .1, mx(1.12 - lun * .25, .42, D), mx(.16, .75, lun) * A); K[5].set(0, .50, -.10 * A - .5 * D); K[6].set(0, .48, -.95); K[0].copy(K[1]).multiplyScalar(2).sub(K[2]);
  const P = u.pt; let n = 0; const put = (x, y2, z) => { (P[n] ||= V()).set(x, y2, z); n++; }; for (let i = 1; i < 6; i++) for (let j = 0; j < 7; j++) { cr(Q, K[i - 1], K[i], K[i + 1], K[Math.min(6, i + 2)], j / 7); put(Q.x, Q.y, Q.z); }
  let len = 0; for (let i = 1; i < n; i++) len += P[i].distanceTo(P[i - 1]);
  // ลำตัวตามรอยเดิม ปลายหางชูขึ้น
  let lx = px, lz = pz, j = 0, h = .48, first = 1; const NN = NL * NS, st2 = .26; len += .12; while (len < NN + .5 && n < 110) { const f = len / NN, tp = ss(.74, .93, f) * 1.22 * A, R = .52 * NS * (1 - .72 * ss(.55, 1, f)); let want = first ? .95 + st2 * .5 : st2 * Math.cos(tp), acc = 0; first = 0; while (j < L.length - 1) { const dx = L[j][0] - lx, dz = L[j][1] - lz, e = Math.hypot(dx, dz); if (acc + e >= want) { const g = (want - acc) / (e || 1); lx += dx * g; lz += dz * g; break; } acc += e; lx = L[j][0]; lz = L[j][1]; j++; }
    h = tp > .01 ? h + st2 * S(tp) : mx(h, R * .94, .3); const q = L[Math.min(L.length - 1, j + 1)], a = Math.atan2(q[0] - lx, q[1] - lz), w = S(t * (1.1 + mv * 3) - len * 1.15) * (.05 + .15 * mv) * cl((len - 4) / 3) * A, wx = lx + Math.cos(a) * w - px, wz = lz - S(a) * w - pz; put(wx * cy - wz * sy + S(t * .9) * .20 * ss(.85, 1, f) * A, h, wx * sy + wz * cy); len += st2; }
  // วางกระดูกตามระยะโค้งจริง แล้วหมุนกรอบต่อเนื่องไม่ให้บิด
  let i = 0, base = 0, seg = P[1].distanceTo(P[0]); X.set(1, 0, 0); for (let b = 0; b < NB; b++) { const s = b * NL * NS / (NB - 1); while (base + seg < s && i < n - 2) { base += seg; i++; seg = P[i + 1].distanceTo(P[i]); } const f = cl((s - base) / (seg || 1)), o = u.B[b]; o.position.lerpVectors(P[i], P[i + 1], f);
    F.subVectors(P[Math.max(0, i - 1)], P[Math.min(n - 1, i + 2)]).normalize(); X.addScaledVector(F, -X.dot(F)).normalize(); if (b > 6) { Q.crossVectors(up, F); const l = Q.length(); if (l > .25) X.lerp(Q.multiplyScalar(1 / l), .55 * l).addScaledVector(F, -X.dot(F)).normalize(); } if (D && b < 8) X.applyAxisAngle(F, 0); U.crossVectors(F, X); M.makeBasis(X, U, F); o.quaternion.setFromRotationMatrix(M); o.scale.setScalar(NS); }
  u.head.position.copy(P[0]); u.head.rotation.set(lun * .30 - wind * .38 - u.hk * .25 + D * .10 + S(t * 1.5 + .6) * .04 * A, sw * -.5 + S(t * .7) * .14 * A, D * .9, 'YXZ');
}

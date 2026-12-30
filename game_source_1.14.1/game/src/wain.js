// เกวียนรับจ้างเทียมวัวคู่: จอดรอตามเมือง เรียกแล้วเลือกปลายทาง วัวหาทางเองและพาข้ามเมืองได้
import * as T from 'three';
import { arm, beastReady } from './humans.js';
import { human, beast } from './actors.js';
import { gripAt } from './motion.js';
import { collide } from './world.js';
import { ZONES } from './data.js';
import * as Job from './jobs.js';
import * as S from './state.js';
// จุดจอด [x, z, หันไปทาง]
const STAND = { village: [-45, -24, 2.2], city: [7, 52, 3.14], grand: [8, 84, 3.14], japan: [25, 64, 3.14], dutch: [18.6, 66, 3.14], port: [-60, 10, 1.57], front: [9, 66, 3.14], kraal: [11, 72, 3.14] };
const L = 3.3, OX = 3.05, V = 4.7, R = .80, NEAR = 20, FAR = 45; let C, K = null, ride = null, G = null, trip = null; export const init = c => { C = c; };
export const on = () => !!ride, state = () => ({ K, ride, G });
const H = (x, z) => C.W.height(x, z), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), nf = v => Math.floor(v).toLocaleString('th-TH');
// ---------- ทางเดินรถ: ตารางช่องละ 1 ม. ----------
function grid() {
  if (G?.W === C.W) return G; const W = C.W, s = Math.ceil(W.Z.size) + 1, n = s * 2 + 1, b = new Uint8Array(n * n), p = { x: 0, z: 0 }, solids = W.solids.filter(q => q !== K?.sol && (q.r === undefined || q.r > .01));
  const mark = (r, v) => { for (const q of solids) { const m = (q.r !== undefined ? q.r : q.R) + r; for (let z = Math.max(-s, Math.floor(q.z - m)); z <= Math.min(s, Math.ceil(q.z + m)); z++) for (let x = Math.max(-s, Math.floor(q.x - m)); x <= Math.min(s, Math.ceil(q.x + m)); x++) { const i = (z + s) * n + x + s; if (b[i] >= v) continue; const dx = x - q.x, dz = z - q.z; if (q.r !== undefined ? dx * dx + dz * dz < m * m : Math.abs(dx * q.c - dz * q.s) < q.w + r && Math.abs(dx * q.s + dz * q.c) < q.d + r) b[i] = v; } } };
  mark(2.3, 1); mark(1.55, 2); mark(1.1, 3); for (let z = -s; z <= s; z++) for (let x = -s; x <= s; x++) { const i = (z + s) * n + x + s; if (b[i] === 3) continue; if (Math.hypot(x, z) > W.Z.size - 1 || W.water(x, z) || W.water(x + .9, z) || W.water(x - .9, z) || W.water(x, z + .9) || W.water(x, z - .9)) b[i] = 3; }
  { const w = []; for (let i = 0; i < n * n; i++) if (b[i] === 3 && W.water(i % n - s, (i / n | 0) - s)) w.push(i); for (const i of w) { const x = i % n, z = i / n | 0; for (let e = -3; e <= 3; e++) for (let a = -3; a <= 3; a++) { const X = x + a, Z = z + e; if (X < 0 || Z < 0 || X >= n || Z >= n) continue; const j = Z * n + X, v = a * a + e * e < 5 ? 2 : 1; if (b[j] < v) b[j] = v; } } }
  const h = new Float32Array(n * n); for (let i = 0; i < n * n; i++) if (b[i] < 3) h[i] = H(i % n - s, (i / n | 0) - s); return G = { W, s, n, b, h };
}
// หาทางไปทุกช่องจากจุดเริ่ม แล้วเลือกช่องที่ใกล้ปลายทางที่สุด
export function route(ax, az, bx, bz) {
  const { s, n, b, h } = grid(), N = n * n, ix = (x, z) => (Math.round(z) + s) * n + Math.round(x) + s, D = new Float32Array(N).fill(1e9), P = new Int32Array(N).fill(-1), done = new Uint8Array(N); let i0 = ix(ax, az);
  if (b[i0] === 3) { let m = 1e9, k = -1; for (let z = -5; z <= 5; z++) for (let x = -5; x <= 5; x++) { const j = i0 + z * n + x, d = x * x + z * z; if (j >= 0 && j < N && b[j] < 3 && d < m) { m = d; k = j; } } if (k < 0) return null; i0 = k; }
  const q = []; let ptr = 0; const put = (i, d) => { (q[d * 2 | 0] ||= []).push(i); }; D[i0] = 0; put(i0, 0); const nb = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
  for (; ptr < q.length; ptr++) { const B = q[ptr]; if (!B) continue; for (let a = 0; a < B.length; a++) { const i = B[a]; if (done[i]) continue; done[i] = 1; const x = i % n, z = i / n | 0; for (const [dx, dz] of nb) { const X = x + dx, Z = z + dz; if (X < 0 || Z < 0 || X >= n || Z >= n) continue; const j = Z * n + X; if (b[j] === 3 || done[j] || Math.abs(h[j] - h[i]) > .55 || dx && dz && (b[z * n + X] === 3 || b[Z * n + x] === 3)) continue; const d = D[i] + (dx && dz ? 1.414 : 1) * [1, 2.2, 7][b[j]]; if (d < D[j]) { D[j] = d; P[j] = i; put(j, d); } } } }
  let m = 1e9, e = -1; for (let i = 0; i < N; i++) if (done[i] && b[i] < 3) { const d = Math.hypot(i % n - s - bx, (i / n | 0) - s - bz) + b[i] * .4; if (d < m) { m = d; e = i; } } if (e < 0) return null;
  const I = []; for (let i = e; i >= 0; i = P[i]) I.push(i); I.reverse(); const clear = (i, j) => { const x0 = i % n, z0 = i / n | 0, x1 = j % n, z1 = j / n | 0, k = Math.ceil(Math.hypot(x1 - x0, z1 - z0) * 2), w = Math.max(b[i], b[j]); let py = h[i]; for (let a = 1; a < k; a++) { const q = Math.round(z0 + (z1 - z0) * a / k) * n + Math.round(x0 + (x1 - x0) * a / k); if (b[q] > w || b[q] === 3 || Math.abs(h[q] - py) > .5) return false; py = h[q]; } return true; };
  const O = [I[0]]; for (let a = 0; a < I.length - 1;) { let c = Math.min(I.length - 1, a + 26); while (c > a + 1 && !clear(I[a], I[c])) c--; O.push(I[c]); a = c; }
  let pts = O.map(i => [i % n - s, (i / n | 0) - s]); for (let k = 0; k < 3; k++) { const q = [pts[0]]; for (let a = 0; a < pts.length - 1; a++) { const [x0, z0] = pts[a], [x1, z1] = pts[a + 1], l = Math.hypot(x1 - x0, z1 - z0), t = Math.min(.25, 1.6 / Math.max(l, .01)); if (a) q.push([x0 + (x1 - x0) * t, z0 + (z1 - z0) * t]); if (a < pts.length - 2) q.push([x1 - (x1 - x0) * t, z1 - (z1 - z0) * t]); } q.push(pts.at(-1)); pts = q; }
  const l = [0]; for (let a = 1; a < pts.length; a++) l.push(l[a - 1] + Math.hypot(pts[a][0] - pts[a - 1][0], pts[a][1] - pts[a - 1][1])); return { pts, l, len: l.at(-1), miss: m };
}
const on_ = (r, s) => { let a = 1; while (a < r.l.length - 1 && r.l[a] < s) a++; if (r.l.length < 2) return r.pts[0]; const k = Math.min(1, Math.max(0, (s - r.l[a - 1]) / Math.max(1e-4, r.l[a] - r.l[a - 1]))); return [r.pts[a - 1][0] + (r.pts[a][0] - r.pts[a - 1][0]) * k, r.pts[a - 1][1] + (r.pts[a][1] - r.pts[a - 1][1]) * k]; };
// ---------- ตัวรถ ----------
export function zone(id) {
  G = null; K = null; ride = null; const s = STAND[id]; if (!s || !arm('wagon') || !beastReady('ox') || !C.ps) return; const o = new T.Group(), body = arm('wagon'); body.receiveShadow = true; o.add(body); const dt = arm('wagon_d'); if (dt) { body.add(dt); } const wh = [-1, 1].map(k => { const w = arm('wagw'); w.position.set(k * .83, R, 0); if (k < 0) w.rotation.y = Math.PI; w.rotation.order = 'YXZ'; o.add(w); return w; });
  const m = human({ look: 'carter', seed: .31 }), st = { t: 1, mv: 0, ph: 0, atk: -1, wep: '', act: 'fare', grip: true }, ox = [-1, 1].map(k => ({ o: beast('ox'), k, st: { t: 2 + k * 1.7, mv: 0, ph: k * .9, atk: -1 } })); K = { o, body, wh, m, st, ox, x: 0, z: 0, yaw: 0, v: 0, roll: 0, idle: 0, sol: { x: 1e5, z: 0, r: 1.25 }, sm: { x: 1e5, z: 0, r: 1.1 } }; C.scene.add(o, m, ...ox.map(q => q.o)); C.W.solids.push(K.sol, K.sm); const q = spot(...s); park(...q); K.home = q;
}
export function drop() { if (!K) return; for (const o of [K.o, K.m, ...K.ox.map(q => q.o)]) o.removeFromParent(); for (const e of [K.m, ...K.ox.map(q => q.o)]) e.traverse(q => { if (q.isSkinnedMesh) { q.geometry.dispose(); q.skeleton?.dispose?.(); } }); K = null; ride = null; }
function spot(x, z, a) { const q = spot1(x, z, a, 1); return q[3] ? q : spot1(x, z, a, 0); }
function spot1(x, z, a, wide) { const { s, n, b } = grid(), ok = (x, z) => { const i = (Math.round(z) + s) * n + Math.round(x) + s; return b[i] < 2; }; for (let r = 0; r < (wide ? 26 : 14); r += 1) for (let k = 0; k < Math.max(1, r * 6); k++) { const t = k / Math.max(1, r * 6) * 6.283, X = x + Math.cos(t) * r, Z = z + Math.sin(t) * r; for (const da of [0, .5, -.5, 1.2, -1.2]) { const y = a + da; if (ok(X, Z) && (!wide || [...Array(16)].every((_, i) => ok(X + Math.cos(i * .3927) * 3.9, Z + Math.sin(i * .3927) * 3.9) && ok(X + Math.cos(i * .3927) * 2, Z + Math.sin(i * .3927) * 2))) && ok(X + Math.sin(y) * 1.2, Z + Math.cos(y) * 1.2) && ok(X + Math.sin(y) * 2.6, Z + Math.cos(y) * 2.6) && ok(X + Math.sin(y) * 4, Z + Math.cos(y) * 4) && !C.npcs.some(e => Math.hypot(e.x - X, e.z - Z) < 2.6 || Math.hypot(e.x - X - Math.sin(y) * 3, e.z - Z - Math.cos(y) * 3) < 2.2)) return [X, Z, y, 1]; } } return [x, z, a]; }
function park(x, z, a) { K.x = x; K.z = z; K.yaw = a; K.v = 0; K.idle = 0; solid(); place(); }
function solid() { K.sol.x = K.x - Math.sin(K.yaw) * .1; K.sol.z = K.z - Math.cos(K.yaw) * .1; K.sm.x = K.x + Math.sin(K.yaw) * OX; K.sm.z = K.z + Math.cos(K.yaw) * OX; }
function lift() { K.sol.x = K.sm.x = 1e5; }
function place() { const y = H(K.x, K.z), hx = K.x + Math.sin(K.yaw) * L, hz = K.z + Math.cos(K.yaw) * L, p = Math.atan2(H(hx, hz) - y, L); K.pit = (K.pit ?? 0) + ((Math.abs(p) < .4 ? p : 0) - (K.pit ?? 0)) * .2; K.y = (K.y === undefined || Math.abs(K.y - y) > 1) ? y : K.y + (y - K.y) * .35; K.o.position.set(K.x, K.y, K.z); K.o.rotation.set(0, K.yaw, 0); const a = -K.pit + Math.sin(K.roll * 3.1) * .005 * Math.min(1, K.v); K.body.rotation.set(a, 0, Math.sin(K.roll * 2.3) * .008 * Math.min(1, K.v)); K.body.position.set(0, R - R * Math.cos(a), -R * Math.sin(a)); K.wh.forEach((w, i) => { w.rotation.x = i ? K.roll : -K.roll; }); K.ang = a; }
const A = new T.Vector3(), B = new T.Vector3();
const sit = (o, y, z) => { K.body.updateWorldMatrix(true, false); K.body.localToWorld(A.set(0, y - .944, z)); o.position.copy(A); o.rotation.set(K.ang, K.yaw, K.body.rotation.z, 'YXZ'); };
function reins() { const r = K.m, u = r.userData; if (!u.grip) return; r.updateWorldMatrix(true, false); for (const s of 'LR') { const e = s === 'L' ? 1 : -1; r.worldToLocal(K.body.localToWorld(A.set(e * .13, 1.545, 1.40))); r.worldToLocal(K.body.localToWorld(B.set(e * .18, 1.50, 1.70))); B.sub(A); gripAt(u, s, A, B, 1); } }
// ที่นั่งผู้โดยสาร
export function seat(me) { if (ride && ride.on >= 1 && K) sit(me, 1.50, -.40); }
// ---------- เรียกรถ ----------
export function near(bd) { if (!K || C.dead) return null; if (ride) return ride.on >= 1 && ride.ph !== 'end' ? { job: { k: 'wain', off: 1 }, hint: 'ลงจากเกวียน', d: 0 } : null; const d = Math.min(Math.hypot(K.x - C.pos.x, K.z - C.pos.z), Math.hypot(K.sm.x - C.pos.x, K.sm.z - C.pos.z)); return d < Math.min(bd, 2.8) ? { job: { k: 'wain' }, hint: 'เรียกเกวียน', d } : null; }
export function use(j) { if (j.off) return stop(); menu(); }
const ok = () => C.haul ? 'วางหีบสินค้าก่อนขึ้นเกวียน' : C.foes.some(f => !f.dead && f.s === 'chase' && Math.hypot(f.x - C.pos.x, f.z - C.pos.z) < 22) ? 'มีศัตรูอยู่ใกล้ วัวตื่นแล้ว ออกเดินทางไม่ได้' : '';
export function menu() {
  const ps = C.ps, me = C.W.id, W = C.W, no = ok(), li = (a, b, fee, d) => `<div class="li"><div><b>${a}</b><small>${b}</small></div><button class="go" ${no || fee > ps.coin ? 'disabled' : ''} data-go="${d}">${nf(fee)} เบี้ย</button></div>`; let h = C.head('เกวียนรับจ้าง', `ลุงทองคำ คนขับเกวียน มีเงิน ${nf(ps.coin)} เบี้ย`) + `<p>“${no || 'ขึ้นมาเถอะพ่อ จะไปไหนก็บอก วัวคู่นี้รู้ทางดีกว่าลุงเสียอีก”'}${no ? '”' : ''}</p>`;
  const g = C.goalP; const near_ = W.Z.npcs.filter(n => n.at[0] < 560).map(n => [n.name, n.role, n.at[0], n.at[1]]); if (me === 'port') near_.push(['ร้านฮกเฮง', 'ผ้าไหม ลายคราม และยาจีน', -7, 17], ['โกดังท่าเรือ', 'สินค้ารอลงเรือ', -10.5, -14], ['สถานีการค้าฮอลันดา', 'ห้องนายสถานี', -6.4, -34]);
  dest = []; const add = (a, b, fee, d) => { dest.push({ ...d, fee, name: a }); return li(a, b, fee, dest.length - 1); }; h += '<h3>ไปเมืองอื่น</h3>' + Object.keys(STAND).filter(z => z !== me).map(z => { const p = Job.path(me, z), Z = ZONES[z], bad = p.some(q => ps.sakdina < ZONES[q].min); if (!p.length) return ''; if (bad) return `<div class="li"><div><b>${Z.name}</b><small>ต้องมีศักดินา ${nf(Math.max(...p.map(q => ZONES[q].min)))}</small></div><button disabled>ไปไม่ได้</button></div>`; return add(Z.name, Z.sub, FAR * (p.length - 1), { z, p }); }).join('');
  h += '<h3>ในเมืองนี้</h3>'; if (g && g.x < 560) h += add('จุดหมายที่กำลังนำทาง', `ห่างไป ${nf(Math.hypot(g.x - K.x, g.z - K.z))} ม.`, NEAR, { x: g.x, z: g.z }); h += near_.filter(n => Math.hypot(n[2] - K.x, n[3] - K.z) > 9).map(n => add(n[0], n[1], NEAR, { x: n[2], z_: n[3] })).join(''); C.open(h); C.onq('[data-go]', d => { C.closeP(); go(dest[+d.go]); });
}
let dest = [];
export function go(d) {
  const no = ok(); if (no) return C.log(no); if (!K || C.ps.coin < d.fee) return; const c = d.p ? gate(d.p[1]) : [d.x, d.z_ ?? d.z], r = route(K.x, K.z, ...c); if (!r || r.len < 7) return C.log(r ? 'ที่นั่นอยู่ใกล้แค่นี้ เดินไปเร็วกว่าเกวียน' : 'เกวียนเข้าไปไม่ถึง'); C.ps.coin -= d.fee; C.Snd.sfx('coin'); if (C.ps.mount) C.setMount(null); trip = d.p ? { p: d.p, i: 1, name: d.name } : { name: d.name }; begin(r); if (r.miss > 6) C.log('เกวียนเข้าไปได้ใกล้ที่สุดเท่านี้ ที่เหลือต้องเดินต่อ'); C.log('กด Space เพื่อข้ามไปถึงเลย กด E เพื่อลงกลางทาง'); C.banner('ออกเกวียน', `ไป${d.name}`); S.save(C.ps); C.hud();
}
const gate = z => { const g = C.W.gates.find(q => q.to === z), d = Math.hypot(g.x, g.z); return [g.x * (1 - 4 / d), g.z * (1 - 4 / d)]; };
function begin(r, quick) { lift(); C.stow(true); ride = { r, s: 0, ph: quick ? 'turn' : 'board', t: 0, on: quick ? 1 : 0, from: [C.pos.x, C.pos.z], cy: C.cs.yaw }; const p = on_(r, L + .4); ride.to = Math.atan2(p[0] - K.x, p[1] - K.z); if (quick) { K.yaw = ride.to; } }
function finish(msg = 1) { if (!ride) return; ride = null; C.stow(false); C.pose(null); const s = -1, p = { x: K.x + Math.cos(K.yaw) * 2.1 * s, z: K.z - Math.sin(K.yaw) * 2.1 * s }; collide(C.W, p, .45); if (C.W.water(p.x, p.z)) { p.x = K.x - Math.sin(K.yaw) * 2.6; p.z = K.z - Math.cos(K.yaw) * 2.6; } C.pos.set(p.x, H(p.x, p.z), p.z); C.me.rotation.set(0, K.yaw, 0, 'XYZ'); C.face(K.yaw, 1); K.v = 0; solid(); K.idle = 0; C.Snd.sfx('step'); if (msg && trip) C.banner(trip.name, 'ถึงแล้วพ่อ'); trip = null; S.save(C.ps); }
function stop() { if (!ride) return; C.log('ลงจากเกวียนกลางทาง'); finish(0); }
export function skip() { if (!ride || ride.on < 1 || ride.sk) return; ride.sk = 1; if (trip?.p) return cross(true); C.fade(() => { if (!ride) return; end(); }); }
function end() { const r = ride.r, a = on_(r, Math.max(0, r.len - L)), b = r.pts.at(-1); K.x = a[0]; K.z = a[1]; K.yaw = Math.atan2(b[0] - a[0], b[1] - a[1]); K.y = undefined; place(); finish(); }
// ข้ามเมือง: ผ่านด่านทีละเมือง วิ่งต่อจากประตูไปจุดจอด
function cross(q) { const p = trip.p, last = p.length - 1; if (ride) ride.ph = 'end'; const tr = { name: trip.name }; C.travel(p[last], p[last - 1], () => { trip = tr; if (!K) { trip = null; return; } C.stow(false); const r = !q && route(C.pos.x, C.pos.z, K.home[0], K.home[1]); K.x = C.pos.x; K.z = C.pos.z; if (r && r.len > 8) { begin(r, 1); C.face(K.yaw); K.y = undefined; place(); } else { park(...K.home); ride = { on: 1 }; finish(); C.face(K.yaw); C.banner(tr.name, 'ถึงแล้วพ่อ'); } }); }
// ---------- ทุกเฟรม ----------
export function tick(dt, animate) {
  if (!K) return; const k = K, st = k.st, r = ride; st.t += dt; let w = 0;
  if (r && r.ph !== 'end') {
    r.t += dt; C.guard(.4); const c = Math.cos(k.yaw), n = Math.sin(k.yaw); if (r.ph === 'board') { const u = Math.min(1, r.t / .9), e = Math.sign((C.pos.x - k.x) * c - (C.pos.z - k.z) * n) || 1, X = k.x + n * .5 + c * 1.3 * (r.e ??= e), Z = k.z + c * .5 - n * 1.3 * r.e; C.pos.x = r.from[0] + (X - r.from[0]) * u; C.pos.z = r.from[1] + (Z - r.from[1]) * u; C.pos.y = H(C.pos.x, C.pos.z) + Math.max(0, u - .6) * 1.6; if (u >= 1) { r.on = 1; r.ph = 'turn'; r.t = 0; C.Snd.sfx('step'); } }
    else if (r.ph === 'turn') { const d = wrap(r.to - k.yaw); w = Math.sign(d) * Math.min(Math.abs(d), dt * .95); k.yaw += w; if (Math.abs(d) < .04) { r.ph = 'go'; r.s = Math.min(L, r.r.len - .5); r.h = [k.x + Math.sin(k.yaw) * L, k.z + Math.cos(k.yaw) * L]; } }
    else { const left = r.r.len - r.s, a = on_(r.r, r.s + .2), b = on_(r.r, r.s + 3.4), bend = Math.abs(wrap(Math.atan2(b[0] - a[0], b[1] - a[1]) - k.yaw)), tv = V * Math.max(.38, 1 - bend * .7) * Math.min(1, left / 3.2 + .22); k.v += (tv - k.v) * Math.min(1, dt * 1.4); r.s += k.v * dt; const p = on_(r.r, r.s), m = Math.min(1, dt * 7); r.h[0] += (p[0] - r.h[0]) * m; r.h[1] += (p[1] - r.h[1]) * m; let dx = r.h[0] - k.x, dz = r.h[1] - k.z, d = Math.hypot(dx, dz); if (d > L) { k.yaw += wrap(Math.atan2(dx, dz) - k.yaw) * Math.min(1, dt * 14); k.x = r.h[0] - dx / d * L; k.z = r.h[1] - dz / d * L; } else k.yaw += wrap(Math.atan2(dx, dz) - k.yaw) * Math.min(1, dt * 3) * (d > .8 ? 1 : 0);
      if ((r.fs = (r.fs || 0) + k.v * dt) > .85) { r.fs = 0; C.Snd.sfx('hoof', k.x, k.z, .55); } if (r.s >= r.r.len - .15) { if (trip?.p) { cross(); } else finish(); } }
    if (ride && r.on >= 1) { C.pos.set(k.x, H(k.x, k.z), k.z); C.yaw = k.yaw; if (C.drag) r.fr = 2.5; else if ((r.fr = (r.fr || 0) - dt) < 0 && r.ph === 'go') C.cs.yaw += wrap(k.yaw + Math.PI + .75 - C.cs.yaw) * Math.min(1, dt * .8); C.pose('fare'); } else if (ride) C.pose(null, .4, dt);
  } else { k.v = 0; if ((k.idle += dt) > 6 && k.home && Math.hypot(C.pos.x - k.x, C.pos.z - k.z) > 42 && Math.hypot(C.pos.x - k.home[0], C.pos.z - k.home[1]) > 42 && Math.hypot(k.x - k.home[0], k.z - k.home[1]) > 2) park(...k.home); }
  if (K !== k) return; k.roll += k.v * dt / R; place(); const D = Math.hypot(k.x - C.pos.x, k.z - C.pos.z), see = D < 80, c = Math.cos(k.yaw), n = Math.sin(k.yaw), ov = Math.max(k.v, Math.abs(w) / Math.max(dt, 1e-4) * OX); k.o.visible = k.m.visible = see;
  for (const q of k.ox) { const x = k.x + n * OX + c * .62 * q.k, z = k.z + c * OX - n * .62 * q.k, s = q.st; q.o.visible = see; q.o.position.set(x, H(x, z), z); q.o.rotation.y = k.yaw; s.t += dt; s.mv = ov < .3 ? 0 : ov / 5.5; s.ph += dt * ov * 1.35; s.v = ov < .3 ? 0 : ov; s.yaw = k.yaw; if (see) animate(q.o, s, dt); }
  if (see) { sit(k.m, 1.385, .97); animate(k.m, st, dt); reins(); }
}

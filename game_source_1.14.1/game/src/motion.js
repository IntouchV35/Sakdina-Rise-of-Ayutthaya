// ท่าเคลื่อนไหวจากคนจริง: อ่านคลิปที่ถ่ายลงโครงกระดูกแล้ว ผสมเดินวิ่ง ซ้อนท่าโจมตี ให้มือจับอาวุธสองมือ
import * as T from 'three';
const N = 16, W = N * 4 + 3, Q4 = N * 4, BN = [], IX = {}, CL = {}; let ok = false; export const motionReady = () => ok;
const UP = ['spine', 'chest', 'head', 'armL', 'foreL', 'handL', 'armR', 'foreR', 'handR'], LO = ['hips', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR']; let up, lo;
export function loadMotion(buf) {
  const n = new DataView(buf).getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n))), D = new Int16Array(buf.slice(8 + n)); H.bones.forEach((b, i) => { BN[i] = b; IX[b] = i; }); up = UP.map(b => IX[b]); lo = LO.map(b => IX[b]);
  for (const c of H.clips) { const a = new Float32Array(c.f * W); for (let i = 0; i < a.length; i++) a[i] = D[c.o + i] / (i % W < Q4 ? 32767 : 8192); CL[c.n] = { ...c, a }; } ok = true;
}
export const clips = () => Object.keys(CL);
// อ่านท่าที่เฟสใด ๆ (0..1) ลง o
function get(o, c, k) { const n = c.f, t = c.l ? (k - Math.floor(k)) * n : Math.min(.9999, Math.max(0, k)) * (n - 1), i = t | 0, f = t - i, A = c.a, p = i * W, q = ((i + 1) % n) * W; for (let j = 0; j < W; j++) o[j] = A[p + j]; if (f > 0) mix(o, A, q, f, null); return o; }
// ผสมควอเทอร์เนียนแบบเร็ว o = o*(1-w) + b*w เฉพาะกระดูกที่ระบุ
function mix(o, b, off, w, set) { const one = i => { const p = i * 4, q = off + p; let d = o[p] * b[q] + o[p + 1] * b[q + 1] + o[p + 2] * b[q + 2] + o[p + 3] * b[q + 3]; const s = d < 0 ? -w : w, u = 1 - w; let a = o[p] * u + b[q] * s, x = o[p + 1] * u + b[q + 1] * s, y = o[p + 2] * u + b[q + 2] * s, z = o[p + 3] * u + b[q + 3] * s; d = 1 / Math.hypot(a, x, y, z); o[p] = a * d; o[p + 1] = x * d; o[p + 2] = y * d; o[p + 3] = z * d; }; if (set) for (const i of set) one(i); else for (let i = 0; i < N; i++) one(i); if (!set || set === lo) for (let j = Q4; j < W; j++) o[j] += (b[off + j] - o[j]) * w; }
const A = new Float32Array(W), B = new Float32Array(W), E = new T.Euler(), q0 = new T.Quaternion(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), v0 = new T.Vector3(), v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3(), v4 = new T.Vector3();
const eul = (n, x, y, z, w) => { q0.setFromEuler(E.set(x, y, z)); const b = [q0.w, q0.x, q0.y, q0.z], p = IX[n] * 4; let d = 0; for (let i = 0; i < 4; i++) d += A[p + i] * b[i]; const s = d < 0 ? -w : w; let l = 0; for (let i = 0; i < 4; i++) { A[p + i] = A[p + i] * (1 - w) + b[i] * s; l += A[p + i] ** 2; } l = 1 / Math.sqrt(l); for (let i = 0; i < 4; i++) A[p + i] *= l; };
const addR = (n, x, y, z) => { q0.setFromEuler(E.set(x, y, z)); const p = IX[n] * 4; q1.set(A[p + 1], A[p + 2], A[p + 3], A[p]).multiply(q0); A[p] = q1.w; A[p + 1] = q1.x; A[p + 2] = q1.y; A[p + 3] = q1.z; };
const ATK = { // คลิป, เวลาปะทะ, ก่อน, หลัง (วินาที)
  slashA: [.70, .44, .28], slashB: [.70, .44, .28], back: [.57, .34, .34], low: [.65, .38, .34], chop: [.84, .50, .30], heavy: [.63, .42, .34], thrust: [.80, .34, .36], bow: [1.22, .72, .40], gun: [.42, .30, .24], cast: [.72, .50, .50] };
const SET = { dual: ['slashA', 'slashB', 'low', 'slashB'], club: ['heavy', 'slashA'], none: ['heavy', 'slashA'], spear: ['thrust', 'thrust', 'thrust', 'low'], bow: ['bow'], musket: ['gun'], shaman: ['cast'] };
const HOLD = { // ท่าถืออาวุธยามยืนและวิ่ง: แขนขวา ศอกขวา แขนซ้าย ศอกซ้าย น้ำหนักยืน น้ำหนักวิ่ง
  dual: [[-.30, .1, -.18], -.80, [-.30, -.1, .18], -.80, .85, .55, .85, .55], spear: [[-.50, 0, -.24], -1.05, null, 0, .92, .72, 0, 0], bow: [[-.05, 0, -.1], -.35, [-.40, 0, .22], -.55, .4, .1, .85, .7], musket: [[-.42, .2, -.16], -1.25, [-.85, -.45, .1], -1.0, .95, .9, .95, .9], shaman: [[-.50, 0, -.24], -1.05, null, 0, .92, .72, 0, 0], club: [[-.25, 0, -.25], -.75, null, 0, .7, .35, 0, 0] };
const ease = x => x * x * (3 - 2 * x), S = Math.sin, cl = (x, a, b) => x < a ? a : x > b ? b : x;
export function move(r, st, dt) {
  const U = r.userData, b = U.b, u = U.mo ||= { ph: Math.random(), t: Math.random() * 30, v: 0, key: '', k: 1, kd: .2, last: -1, snap: new Float32Array(W), fs: 0, idle: 0, yaw: 0, ly: 0, hit: 0, d: 0, cf: 0, cb: 0, seed: Math.random() }, wp = st.wep || U.wep, sc = r.scale.x || 1, t = u.t += dt; dt = Math.min(dt, .1);
  const at0 = st.atk; const v = st.ride ? 0 : cl(st.mv * 3.45 / sc, 0, 8); u.v += (v - u.v) * Math.min(1, dt * 11); const V = u.v < .06 ? 0 : u.v, g = U.gait || 'm', wk = CL[g === 'f' || g === 'o' ? 'fwalk' : g === 'z' ? 'zwalk' : 'walk'], id = CL[g === 'f' ? 'fidle' : g === 'o' || g === 'z' ? 'oidle' : u.seed > .55 && !wp ? 'idle2' : 'idle']; let key;
  if (st.dead) { const yw = (r.parent?.userData.kind === 'mounted' ? r.parent.rotation.y : 0) + r.rotation.y; if (!u.d) { u.fall = Math.random() < .5 ? 'fall' : 'fallB'; const a = st.hit?.a ?? u.la, q = a === undefined ? 0 : a - yw - Math.PI; u.dy = Math.atan2(S(q), Math.cos(q)); } key = 'dead'; const c = CL[u.fall]; u.d += dt * 1.25; get(A, c, u.d / c.d);
    if (u.dy) { const y = u.dy * ease(cl(u.d / .55, 0, 1)), s = S(y), e = Math.cos(y), x = A[Q4], z = A[Q4 + 2]; q0.setFromEuler(E.set(0, y, 0)); q1.set(A[1], A[2], A[3], A[0]).premultiply(q0); A[0] = q1.w; A[1] = q1.x; A[2] = q1.y; A[3] = q1.z; A[Q4] = x * e + z * s; A[Q4 + 2] = z * e - x * s; } }
  else {
    u.d = 0; get(A, id, t / id.d * .9 + u.seed);
    const old = g === 'o'; if (V > 0) { const J = CL.jog, R = CL.run, fast = g === 'z' || g === 'o'; let len; const w0 = cl(V / (wk.sp * .75), 0, 1); if (V <= wk.sp || fast) { get(B, wk, u.ph); len = wk.len * (.55 + .45 * cl(V / wk.sp, 0, 1.6)); } else if (V < J.sp) { const k = (V - wk.sp) / (J.sp - wk.sp); get(B, wk, u.ph); get(TMP, J, u.ph); mix(B, TMP, 0, k, null); len = wk.len + (J.len - wk.len) * k; } else { const k = cl((V - J.sp) / (R.sp - J.sp), 0, 1); get(B, J, u.ph); get(TMP, R, u.ph); mix(B, TMP, 0, k, null); len = J.len + (R.len - J.len) * k; len *= 1 + Math.max(0, V - R.sp) * .13; } u.ph = (u.ph + dt * V / len) % 1; if (old) { get(TMP, CL.owalk, u.ph); mix(B, TMP, 0, .8, up); } mix(A, B, 0, w0, null); if (V > 4.2) for (const n of ['thighL', 'thighR']) { const p = IX[n] * 4, a = 2 * Math.atan2(A[p + 1], A[p]); addR(n, a * .16, 0, 0); } }
    // ท่าพร้อมรบ: ย่อเข่าวางเท้ากว้าง
    const fw = st.fight && !st.ride && V < .4 && st.atk < 0 ? 1 : 0; u.fs += (fw - u.fs) * Math.min(1, dt * 5); if (u.fs > .01 && g !== 'z') { get(B, CL.slashA, .02); mix(A, B, 0, u.fs * .8, lo); A[Q4 + 1] += S(t * 2.6) * .006 * u.fs; eul('spine', .12, -.18, 0, u.fs * .6); eul('head', 0, .12, 0, u.fs * .5); }
    const at = st.atk >= 0 ? cl(st.atk, 0, 1) : -1, H = HOLD[wp], P = U.pose, mk = cl(V / 2.4, 0, 1);
    if (H) { const wr = H[4] + (H[5] - H[4]) * mk, wl = H[6] + (H[7] - H[6]) * mk; eul('armR', ...H[0], wr); eul('foreR', H[1], 0, 0, wr); eul('handR', 0, 0, 0, wr); if (H[2]) { eul('armL', ...H[2], wl); eul('foreL', H[3], 0, 0, wl); eul('handL', 0, 0, 0, wl); } } else if (wp === 'none') { eul('armR', -1.05 + S(t * 2) * .1, 0, -.1, .7); eul('armL', -.95 + S(t * 2.2) * .1, 0, .1, .7); }
    if (P) for (const n in P) eul(n, ...P[n], .95); if (U.narrow && at < 0) { const w = .92 - .50 * mk; eul('hips', 0, 0, 0, w * .85); eul('spine', .03 + S(t * 1.6) * .008, 0, 0, w * .8); A[Q4] *= 1 - w; for (const [n, s] of [['L', 1], ['R', -1]]) { eul('thigh' + n, 0, 0, -s * .035, w); eul('shin' + n, .02, 0, 0, w); eul('foot' + n, 0, s * .05, 0, w); } } // กิโมโน: ก้าวสั้น เข่าชิด
    key = 'loco'; u.two = 1;
    if (at >= 0) {
      if (u.last < 0 || at < u.last - .3) { const L = SET[wp] || SET.dual, sk = st.sk; u.n = (u.n ?? -1) + 1; u.clip = sk === 'spin' ? 'low' : sk === 'hit' && wp === 'dual' ? 'chop' : sk === 'dash' ? 'thrust' : wp === 'dual' || wp === 'club' ? (st.alt ? L[0] : L[(u.n % 4) === 2 && L[2] ? 2 : 1]) : L[u.n % L.length]; u.an = (u.an || 0) + 1; }
      const [tc, p0, p1] = ATK[u.clip], c = CL[u.clip], hit = .44, s = at < hit ? tc - p0 * (1 - Math.pow(at / hit, 1.7)) : tc + p1 * (1 - Math.pow(1 - (at - hit) / (1 - hit), 1.8)); get(B, c, s / c.d); const wl = cl(1 - V / 1.3, 0, 1); mix(A, B, 0, 1, up); mix(A, B, 0, wl * .92, lo); key = 'atk' + u.an; if (u.clip[0] === 's' && wl > .5) { const y = 2 * Math.atan2(A[2], A[0]), y1 = Math.atan2(S(y), Math.cos(y)); q0.setFromEuler(E.set(0, -y1 * .42, 0)); q1.set(A[1], A[2], A[3], A[0]).premultiply(q0); A[0] = q1.w; A[1] = q1.x; A[2] = q1.y; A[3] = q1.z; }
      if (st.sk === 'spin') { const y = ease(cl(at / .9, 0, 1)) * Math.PI * 2, p = 0; q0.setFromEuler(E.set(0, y, 0)); q1.set(A[p + 1], A[p + 2], A[p + 3], A[p]).premultiply(q0); A[p] = q1.w; A[p + 1] = q1.x; A[p + 2] = q1.y; A[p + 3] = q1.z; }
      if (!st.ride && (wp === 'dual' || wp === 'club' || wp === 'spear' || wp === 'none')) { const wd = S(cl(at / hit, 0, 1) * Math.PI) * (at < hit ? 1 : 0), go = at >= hit ? S(cl((at - hit) / .42, 0, 1) * Math.PI) : 0; A[Q4 + 1] -= .030 * wd + .055 * go; A[Q4 + 2] += -.035 * wd + .075 * go; const cp = u.clip === 'chop' ? -.9 : 1; addR('spine', -.07 * wd + .15 * go * cp, 0, 0); addR('chest', -.05 * wd + .07 * go * cp, 0, 0); if (wl > .3) for (const n of ['L', 'R']) { addR('thigh' + n, -.16 * go * wl, 0, 0); addR('shin' + n, .28 * go * wl, 0, 0); } }
      if (wp === 'musket') { const w = aimW(at); eul('spine', .03, -.34, 0, w); eul('chest', .05, -.34, 0, w); }
      if (wp === 'musket' && at > hit && at < .75) { const k = S((at - hit) / (.75 - hit) * Math.PI) ** .5; addR('chest', -.09 * k, 0, 0); }
    }
    u.last = at; if (st.ride) { const w = st.wide, z = w ? .88 : .60; A[0] = 1; A[1] = A[2] = A[3] = 0; A[Q4] = A[Q4 + 1] = A[Q4 + 2] = 0; for (const [n, s] of [['L', 1], ['R', -1]]) { eul('thigh' + n, w ? -1.0 : -.75, 0, s * z, 1); eul('shin' + n, w ? 1.15 : .85, 0, 0, 1); eul('foot' + n, -.1, 0, 0, 1); } if (at < 0) eul('spine', .05 + S(t * 1.7) * .02 + (st.rl || 0), 0, 0, .7); st.rein = !w && at < 0 && !U.shd && wp !== 'bow' && wp !== 'musket' && wp !== 'dual'; if (!w) { addR('head', -(st.rl || 0) * .7, 0, 0); if (st.rein) { eul('armL', -.52 - (st.rl || 0) * .5, .10, .10, .9); eul('foreL', -.95, -.25, 0, .9); } } }
    { const w = u.air = (u.air || 0) + ((st.air || 0) - (u.air || 0)) * Math.min(1, dt * 14), q = cl((st.vy || 0) / 5, -1, 1), up1 = Math.max(0, q), dn = Math.max(0, -q); // ลอยตัว: งอเข่าหน้า เหยียดขาหลัง แล้วเหยียดรับพื้น
      if (w > .01 && !st.ride) { const f = (u.ph % 1) < .5 ? 'L' : 'R', bk = f === 'L' ? 'R' : 'L'; eul('thigh' + f, -.95 + dn * .45, 0, 0, w * .9); eul('shin' + f, 1.25 - dn * .75, 0, 0, w * .9); eul('thigh' + bk, .28 - dn * .55, 0, 0, w * .9); eul('shin' + bk, .95 - up1 * .35 - dn * .45, 0, 0, w * .9); eul('foot' + f, .25, 0, 0, w * .8); eul('foot' + bk, .45, 0, 0, w * .8); if (at < 0) { eul('spine', .14 - dn * .05, 0, 0, w * .7); eul('armL', -.35 - up1 * .5, 0, .55, w * .55); if (!HOLD[wp]) eul('armR', -.35 - up1 * .3, 0, -.55, w * .55); } A[Q4 + 1] += .02 * w; }
      if (st.land > 0 && !st.ride) { const k = S(st.land * Math.PI) * .9; A[Q4 + 1] -= .11 * k; for (const n of ['L', 'R']) { addR('thigh' + n, -.42 * k, 0, 0); addR('shin' + n, .80 * k, 0, 0); addR('foot' + n, -.36 * k, 0, 0); } addR('spine', .14 * k, 0, 0); } }
    // เอนตัวตามการเลี้ยว
    let dy = r.rotation.y - u.yaw; dy = Math.atan2(S(dy), Math.cos(dy)); u.yaw = r.rotation.y; u.ly += (cl(dt > 0 ? dy / dt : 0, -4, 4) * cl(V / 4, 0, 1) * .055 - u.ly) * Math.min(1, dt * 6); if (Math.abs(u.ly) > .002) { q0.setFromEuler(E.set(0, 0, -u.ly)); q1.set(A[1], A[2], A[3], A[0]).premultiply(q0); A[0] = q1.w; A[1] = q1.x; A[2] = q1.y; A[3] = q1.z; }
  }
  // โดนตี: แรงผลักตามทิศจริง ลำตัวเป็นสปริง หัวสะบัดสวน เข่าย่อรับแรง
  const hv = u.hv ||= { x: 0, z: 0, vx: 0, vz: 0, t: 0, vt: 0 }; if (st.hit) { const H = st.hit, p = H.p || .8, yw = (r.parent?.userData.kind === 'mounted' ? r.parent.rotation.y : 0) + r.rotation.y, a = H.a === undefined ? Math.PI : H.a - yw; if (H.a !== undefined) u.la = H.a; hv.vx += S(a) * p * 10.5; hv.vz += Math.cos(a) * p * 10.5; hv.vt += (H.s || (Math.random() < .5 ? -1 : 1)) * p * 5; st.hit = 0; }
  if (Math.abs(hv.x) + Math.abs(hv.z) + Math.abs(hv.vx) + Math.abs(hv.vz) > .002) { for (let i = 0; i < 3; i++) { const h = dt / 3; hv.vx += (-hv.x * 72 - hv.vx * 9.5) * h; hv.vz += (-hv.z * 72 - hv.vz * 9.5) * h; hv.vt += (-hv.t * 120 - hv.vt * 12) * h; hv.x += hv.vx * h; hv.z += hv.vz * h; hv.t += hv.vt * h; } const x = cl(hv.x, -.95, .95), z = cl(hv.z, -.95, .95), m = Math.min(.95, Math.hypot(x, z));
    if (!st.dead) { addR('spine', z * .55, hv.t * .5, -x * .50); addR('chest', z * .42, hv.t * .5, -x * .32); addR('head', -z * .75 - hv.vz * .018, -hv.t * .6, x * .55); if (at0 < 0 || at0 === undefined) { addR('armL', -m * .55, 0, m * .95); addR('armR', -m * .4, 0, -m * .8); } if (!st.ride) { A[Q4] += x * .11; A[Q4 + 2] += z * .15; A[Q4 + 1] -= m * .075; for (const n of ['thighL', 'thighR']) addR(n, -m * .42 - z * .10, 0, 0); for (const n of ['shinL', 'shinR']) addR(n, m * .72, 0, 0); } } }
  // เปลี่ยนท่าแบบนุ่มจากท่าที่ค้างอยู่
  if (key !== u.key) { for (let i = 0; i < N; i++) { const q = b[BN[i]].quaternion; u.snap[i * 4] = q.w; u.snap[i * 4 + 1] = q.x; u.snap[i * 4 + 2] = q.y; u.snap[i * 4 + 3] = q.z; } const h = b.hips, k = .9435 / h.userData.p.y; u.snap[Q4] = (h.position.x - h.userData.p.x) * k; u.snap[Q4 + 1] = (h.position.y - h.userData.p.y) * k; u.snap[Q4 + 2] = (h.position.z - h.userData.p.z) * k; u.kd = !u.key ? .01 : key === 'dead' ? .12 : key === 'loco' ? .26 : .10; u.key = key; u.k = 0; }
  if (u.k < 1) { u.k = Math.min(1, u.k + dt / u.kd); mix(A, u.snap, 0, 1 - ease(u.k), null); }
  const h = b.hips, k = h.userData.p.y / .9435; h.position.set(h.userData.p.x + A[Q4] * k, h.userData.p.y + A[Q4 + 1] * k, h.userData.p.z + A[Q4 + 2] * k); for (let i = 0; i < N; i++) b[BN[i]].quaternion.set(A[i * 4 + 1], A[i * 4 + 2], A[i * 4 + 3], A[i * 4]);
  if (!st.dead) level(b, g === 'z' ? 0 : g === 'o' ? .55 : 1, at0 >= 0 ? .55 : 1);
  if (!st.dead && g !== 'z') { clear(U, b, 'L', 1); clear(U, b, 'R', -1); }
  if (!st.dead && wp && U.grip && !U.pose && U.w?.[0] && U.w[0].visible !== false) { const g = U.w[0], aw = wp === 'musket' && st.atk >= 0 ? aimW(cl(st.atk, 0, 1)) : 0; if (g.userData.aim) { g.position.set(...U.grip.handR); g.rotation.set(Math.PI / 2, 0, 0); g.userData.aim = 0; } if (wp !== 'musket' || aw < 1) { twoHand(U, aw > 0 ? { ...st, atk: -1 } : st, wp, V, u); if (wp === 'spear' && st.ride && st.wide) carry(U.b, u, st); } if (aw > 0) shoulder(U, g, cl(st.atk, 0, 1), aw); }
  // ชายผ้าตามต้นขา
  if (b.capeF) { const pt = n => { const p = IX[n] * 4; return 2 * Math.atan2(A[p + 1], A[p]) * (A[p] < 0 ? 1 : 1); }, w = x => Math.atan2(S(x), Math.cos(x)), a = w(pt('thighL')), c = w(pt('thighR')), f = Math.min(1, dt * 18); u.cf += (cl(Math.min(a, c) * 1.06 - .03, -1.6, 0) - u.cf) * f; u.cb += (cl(Math.max(a, c) * .95 + V * .02, 0, 1.2) - u.cb) * f; b.capeF.rotation.set(u.cf, 0, 0); b.capeB.rotation.set(u.cb, 0, 0); }
}
const TMP = new Float32Array(W), lq = new T.Quaternion(), lh = new T.Quaternion(), ly = new T.Quaternion(), I0 = new T.Quaternion(), YY = new T.Vector3(0, 1, 0);
// กันมือจมเข้าไปในชายเสื้อ: กางแขนออกจนพ้นวงรีรอบสะโพก
function clear(U, b, s, k) {
  world(b, 'hand' + s, q1, v0); v1.set(0, -.085, 0).applyQuaternion(q1).add(v0); const y = v1.y, rx = .352 * ease(cl((1.12 - y) / .22, 0, 1)), rz = .27; if (rx < .02 || Math.abs(v1.z) > rz) return;
  const need = rx * Math.sqrt(1 - (v1.z / rz) ** 2), x = v1.x * k; if (x >= need) return; const a = Math.min(.55, (need - x) / .60); q2.copy(b.hips.quaternion).multiply(b.spine.quaternion).multiply(b.chest.quaternion); v2.set(0, 0, 1).applyQuaternion(q2.invert()); b['arm' + s].quaternion.premultiply(q0.setFromAxisAngle(v2, a * k)); b['fore' + s].quaternion.multiply(q0.setFromAxisAngle(ZF, -a * k * .45));
}
const ZF = new T.Vector3(0, 0, 1);
// ยืดหลังเล็กน้อยและเงยหน้าให้มองตรงไปข้างหน้า (คลิปต้นฉบับก้มมองพื้น)
function level(b, k, a) {
  if (!k) return; if (a === 1) { b.spine.quaternion.slerp(I0, .22 * k); b.chest.quaternion.slerp(I0, .30 * k); }
  lq.copy(b.hips.quaternion).multiply(b.spine.quaternion).multiply(b.chest.quaternion); lh.copy(lq).multiply(b.head.quaternion); v0.set(0, 0, 1).applyQuaternion(lh); ly.setFromAxisAngle(YY, Math.atan2(v0.x, v0.z)); lh.slerp(ly, .90 * k * a); b.head.quaternion.copy(lq.invert().multiply(lh));
}
// ---------- อาวุธสองมือ: หันด้ามไปทิศที่ควร แล้วพามือซ้ายไปจับ ----------
const chain = { chest: ['hips', 'spine', 'chest'], handR: ['hips', 'spine', 'chest', 'armR', 'foreR', 'handR'], handL: ['hips', 'spine', 'chest', 'armL', 'foreL', 'handL'] };
function world(b, to, q, p) { q.identity(); p.set(0, 0, 0); for (const n of chain[to[0] === 'h' ? to : to]) { const e = b[n]; p.add(v4.copy(e.position).applyQuaternion(q)); q.multiply(e.quaternion); } }
function aim(b, hand, dir, w) { // หมุนข้อมือให้ด้าม (แกน z ของมือ) ชี้ dir
  world(b, hand, q1, v0); v1.set(0, 0, 1).applyQuaternion(q1); q2.setFromUnitVectors(v1, v2.copy(dir).normalize()); if (w < 1) q2.slerp(q0.identity(), 1 - w); const e = b[hand]; q0.copy(q1).multiply(q0b.copy(e.quaternion).invert()); e.quaternion.copy(q0.clone().invert().multiply(q2).multiply(q1)); }
const q0b = new T.Quaternion(), D = new T.Vector3(), G = new T.Vector3(), X = new T.Vector3();
// ต่อท่าแขนระหว่างจับง้าวเฉยๆ กับตอนฟันให้ลื่น ไม่กระโดด
const CB = ['armR', 'foreR', 'handR', 'armL', 'foreL', 'handL'];
function carry(b, u, st) {
  const at = st.atk >= 0, t = st.t || 0, d = cl(t - (u.ct ?? t), 0, .1); u.ct = t; if (at !== u.ca) { u.ca = at; u.cw = 1; } u.cw = Math.max(0, (u.cw || 0) - d / (at ? .14 : .34));
  const q = u.cq ||= CB.map(n => b[n].quaternion.clone()); CB.forEach((n, i) => { const e = b[n].quaternion; if (u.cw > 0) { q[i].slerp(e, 1 - Math.pow(u.cw, .6) * .93); e.copy(q[i]); } else q[i].copy(e); });
}
// ถือโล่แขนซ้าย: p = จุดจับ N = ทิศหน้าโล่ (ในกรอบราก)
const SP = new T.Vector3(), SN = new T.Vector3();
export function shieldAt(U, p, N, w) {
  const b = U.b; world(b, 'chest', cqq, cpp); gx.copy(N).normalize(); gz.set(0, 1, 0).addScaledVector(gx, -gx.y).normalize(); gy.crossVectors(gz, gx); hq.setFromRotationMatrix(GB.makeBasis(gx, gy, gz)); hp.copy(p).sub(P1.set(...U.grip.handL).applyQuaternion(hq)); reachTo(b, 'L', cqq, cpp, hp, hq, w); U.lh = 1;
}
function guardL(U, st, V, u) { // เดิน: โล่ข้างตัว  พร้อมรบ: ยกบังหน้าอก  แทง: เปิดโล่ออกซ้าย
  const b = U.b, dy = b.hips.position.y - b.hips.userData.p.y, at = st.atk >= 0 ? S(cl(st.atk / .85, 0, 1) * Math.PI) ** .5 : 0, m = cl(V / 3, 0, 1), f = st.ride ? .35 : Math.max(u.fs * (1 - m), m * .25), sw = S((u.ph || 0) * Math.PI * 2) * .035 * m;
  SP.set(.27 - .13 * f + .05 * at, 1.00 + .13 * f + .08 * at + dy + Math.abs(sw) * .3, .20 + .13 * f + .03 * at + sw); SN.set(.70 - .40 * f, .02, .74 + .23 * f); if (at) SN.lerp(v3.set(.55, .05, .85), at); if (st.ride) SP.x += .05; shieldAt(U, SP, SN, st.sk === 'spin' && at ? .55 : .96);
}
function twoHand(U, st, wp, V, u) {
  const b = U.b, at = st.atk >= 0, m = cl(V / 3, 0, 1); let hand = 'handR', reach = 0, w = 1;
  if (wp === 'spear' && !at && st.ride && st.wide) { // บนคอช้าง: สองมือจับง้าวพาดหน้าตัว ปลายชี้ไปข้างหน้า
    const y = b.hips.position.y - b.hips.userData.p.y, s = S((st.t || 0) * 1.6) * .012; D.set(.33, .17 + s, 1).normalize(); v3.set(-.175, 1.11 + y + s, .235); gripAt(U, 'R', kp.copy(v3), D, 1); gripAt(U, 'L', kp.copy(v3).addScaledVector(D, .36), D, 1); return; }
  if (wp === 'spear' && U.shd) { const f = at ? 0 : u.fs * (1 - m); if (at) { if (u.clip === 'low') { D.set(.35, -.10, 1); w = .55; } else D.set(.02, -.04, 1); } else D.set(-.05, 1, .10 + m * .55); aim(b, 'handR', D, w * (u.k < 1 ? .3 + .7 * u.k : 1)); if (f > .02) { D.set(.10, .30, 1); gripAt(U, 'R', kp.set(-.27, 1.06 + b.hips.position.y - b.hips.userData.p.y, .10), D, ease(cl(f, 0, 1))); } guardL(U, st, V, u); return; }
  if (wp === 'spear') { if (at) { if (u.clip === 'low') { D.set(.35, -.10, 1); w = .55; reach = .42; } else { D.set(0, -.05, 1); reach = .46; } } else D.set(-.05, 1, .10 + m * .55 + u.fs * .75), reach = u.fs > .5 && !m ? .40 : 0; } else if (wp === 'shaman') { if (at) D.set(0, .9, .55); else D.set(-.04, 1, .08 + m * .35); } else if (wp === 'musket') { if (at) { D.set(0, .02, 1); reach = .46; } else { D.set(.62, .75, .30); reach = .36; } } else if (wp === 'dual' || wp === 'club') { if (!at) return; const a = st.atk, f = S(cl((a - .16) / .62, 0, 1) * Math.PI) ** .6; if (f <= 0) return; const go = h => { world(b, h, q1, v0); v1.set(0, 0, 1).applyQuaternion(q1); v3.copy(b[h].position).applyQuaternion(q2.copy(q1).multiply(q0b.copy(b[h].quaternion).invert())).normalize(); D.copy(v1).multiplyScalar(1 - .72 * f).addScaledVector(v3, .95 * f); aim(b, h, D, 1); }; if (u.clip !== 'slashB') go('handR'); if (wp === 'dual' && (u.clip === 'slashB' || u.clip === 'chop')) go('handL'); return; } else if (wp === 'bow') { hand = 'handL'; if (at) D.set(.06, 1, .02); else D.set(0, .55, .85), w = .5; } else return;
  if (wp === 'spear' && !at && u.fs > .02 && !(st.ride && st.wide)) { const f = u.fs * (1 - m); D.set(.34, .66, .67); v3.set(-.15, 1.02 + b.hips.position.y - b.hips.userData.p.y, .24); if (f > .5) { gripAt(U, 'R', kp.copy(v3), D, ease(cl(f * 1.0, 0, 1))); gripAt(U, 'L', kp.addScaledVector(D.normalize(), .30), D, ease(cl(f, 0, 1))); return; } D.set(-.05, 1, .10 + m * .55 + u.fs * .75); reach = 0; }
  aim(b, hand, D, w * (u.k < 1 ? .3 + .7 * u.k : 1)); if (!reach) return; U.lh = 1;
  world(b, 'handR', q1, v0); G.set(...U.grip.handR); X.copy(G).add(v3.set(0, 0, reach)).applyQuaternion(q1).add(v0); ik(b, X, U.grip.handL, u.k < 1 ? u.k : 1); }
// ---------- ปืนประทับบ่า: ยึดพานท้ายไว้ที่ร่องไหล่ขวา แนบแก้มกับพานท้าย แล้วพาสองมือไปจับปืน ----------
const aimW = a => ease(cl(a / .20, 0, 1)) * (1 - ease(cl((a - .80) / .20, 0, 1)));
const gq = new T.Quaternion(), gp = new T.Vector3(), hq = new T.Quaternion(), hp = new T.Vector3(), kq = new T.Quaternion(), kp = new T.Vector3(), sp_ = new T.Vector3(), P1 = new T.Vector3(), P2 = new T.Vector3(), GB = new T.Matrix4(), AX = new T.Vector3(), ZZ = new T.Vector3(0, 0, 1), POLE = { R: new T.Vector3(-1, -.42, -.10), L: new T.Vector3(.38, -1, .05) };
const gunAt = (o, y, z) => o.set(0, y, z).applyQuaternion(gq).add(gp);
function shoulder(U, g, at, w) {
  const b = U.b, rc = at > .44 && at < .74 ? S((at - .44) / .30 * Math.PI) ** .6 * (1 - (at - .44) / .30) : 0;
  // ศีรษะหันหน้าตรง เอียงลงแนบพานท้าย
  qa.identity(); pA.set(0, 0, 0); for (const n of ['hips', 'spine', 'chest']) { pA.add(t0.copy(b[n].position).applyQuaternion(qa)); qa.multiply(b[n].quaternion); } const cq = qc.copy(qa).clone(), cp = pA.clone();
  hq.setFromEuler(E.set(.13 - rc * .10, -.04, .24)); b.head.quaternion.slerp(q0.copy(cq).invert().multiply(hq), w);
  // แนวปืน: ลำกล้อง +z ของตัว สันบน +y พานท้ายชิดไหล่
  sp_.copy(b.armR.position).applyQuaternion(cq).add(cp); gq.setFromRotationMatrix(GB.makeBasis(P1.set(-1, 0, 0), P2.set(0, 0, 1), AX.set(0, 1, 0))); q1.setFromEuler(E.set(-rc * .07, .02, 0)); gq.premultiply(q1);
  gp.set(sp_.x + .040, sp_.y + .012, sp_.z + .070 - rc * .055); gp.sub(P1.set(0, BUTT[0], BUTT[1]).applyQuaternion(gq));
  for (const [s, y, z, a] of [['R', -.075, -.034, 1.45], ['L', .265, -.012, -1.30]]) { const h = 'hand' + s, gr = U.grip[h]; hq.setFromAxisAngle(ZZ, a); hq.premultiply(q1); gunAt(hp, y, z); hp.sub(P1.set(...gr).applyQuaternion(hq)); reachTo(b, s, cq, cp, hp, hq, w); }
  if (w > .5) U.lh = 1; world(b, 'handR', kq, kp); kq.invert(); const u = g.userData; P1.copy(gp).sub(kp).applyQuaternion(kq); q0.copy(kq).multiply(gq); q2.setFromEuler(E.set(Math.PI / 2, 0, 0)); g.quaternion.copy(q2.slerp(q0, w)); g.position.set(...U.grip.handR).lerp(P1, w); u.aim = 1;
}
// พามือข้าง s ไปกำด้ามที่จุด p ด้ามชี้ d (กรอบราก) นิ้วทอดตามแนวแขน
const gz = new T.Vector3(), gy = new T.Vector3(), gx = new T.Vector3(), gt = new T.Vector3(), cqq = new T.Quaternion(), cpp = new T.Vector3();
export function gripAt(U, s, p, d, w, pole) {
  const b = U.b; world(b, 'chest', cqq, cpp); gt.copy(b['arm' + s].position).applyQuaternion(cqq).add(cpp); gz.copy(d).normalize(); gy.copy(gt).sub(p); gy.y += .10; gy.addScaledVector(gz, -gy.dot(gz)).normalize(); gx.crossVectors(gy, gz); hq.setFromRotationMatrix(GB.makeBasis(gx, gy, gz)); hp.copy(p).sub(P1.set(...U.grip['hand' + s]).applyQuaternion(hq)); reachTo(b, s, cqq, cpp, hp, hq, w, pole); if (s === 'L' && w > .5) U.lh = 1;
}
const BUTT = [-.385, -.095], qd = new T.Quaternion(), qe = new T.Quaternion(), qf = new T.Quaternion();
function reachTo(b, s, cq, cp, X, hr, w, pole) { // ไหล่ ศอก ข้อมือ ของข้าง s ไปให้ถึง X พร้อมทิศมือ hr (ในกรอบราก)
  const A1 = b['arm' + s], F1 = b['fore' + s], H1 = b['hand' + s]; pB.copy(A1.position).applyQuaternion(cq).add(cp); const l1 = F1.position.length(), l2 = H1.position.length(); tg.copy(X).sub(pB); const d = cl(tg.length(), Math.abs(l1 - l2) + .02, (l1 + l2) * .998); tg.normalize();
  const ca = cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1); ax.crossVectors(tg, pole || POLE[s]).normalize(); pC.copy(tg).applyAxisAngle(ax, Math.acos(ca)); qd.setFromUnitVectors(t0.copy(F1.position).normalize(), t1.copy(pC).applyQuaternion(qe.copy(cq).invert())); qd.premultiply(cq); // แขนท่อนบนในกรอบราก
  t1.copy(tg).multiplyScalar(d).addScaledVector(pC, -l1).normalize(); qe.copy(qd).invert(); qf.setFromUnitVectors(t0.copy(H1.position).normalize(), t1.applyQuaternion(qe)); A1.quaternion.slerp(q0.copy(cq).invert().multiply(qd), w); F1.quaternion.slerp(qf, w); qd.multiply(qf); H1.quaternion.slerp(q0.copy(qd).invert().multiply(hr), w);
}
const qa = new T.Quaternion(), qb = new T.Quaternion(), qc = new T.Quaternion(), pA = new T.Vector3(), pB = new T.Vector3(), pC = new T.Vector3(), tg = new T.Vector3(), ax = new T.Vector3(), t0 = new T.Vector3(), t1 = new T.Vector3();
function ik(b, X, grip, w) { // สองข้อ: ไหล่ซ้าย ศอกซ้าย ให้ฝ่ามือถึง X
  qa.identity(); pA.set(0, 0, 0); for (const n of ['hips', 'spine', 'chest']) { pA.add(t0.copy(b[n].position).applyQuaternion(qa)); qa.multiply(b[n].quaternion); } const qp = qc.copy(qa).clone(); pA.add(t0.copy(b.armL.position).applyQuaternion(qa)); const l1 = b.foreL.position.length(), l2 = b.handL.position.length() + .055; tg.copy(X).sub(pA); const d = cl(tg.length(), Math.abs(l1 - l2) + .02, (l1 + l2) * .995); tg.normalize();
  const ca = cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), pole = t1.set(.35, -1, -.25).normalize(); ax.crossVectors(tg, pole).normalize(); const a = Math.acos(ca); pB.copy(tg).applyAxisAngle(ax, a); // ทิศต้นแขน
  const rest1 = t0.copy(b.foreL.position).normalize(); const Q1 = new T.Quaternion().setFromUnitVectors(rest1, pB); const e1 = qp.clone().invert().multiply(Q1.multiply(new T.Quaternion())); // หมุนในกรอบราก
  const elb = pB.clone().multiplyScalar(l1), dir2 = tg.clone().multiplyScalar(d).sub(elb).normalize(); const Q2 = new T.Quaternion().setFromUnitVectors(t0.copy(b.handL.position).normalize(), dir2); const e2 = Q1.clone().invert().multiply(Q2);
  b.armL.quaternion.slerp(e1, w); b.foreL.quaternion.slerp(e2, w); b.handL.quaternion.slerp(q0.setFromEuler(E.set(-.9, 0, 0)), w * .8); }

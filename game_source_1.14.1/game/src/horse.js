// ท่าม้า: เดิน เหยาะ วิ่งเรียบ ควบ จังหวะกีบต่างกันตามจริง กีบที่เหยียบอยู่ตรึงกับพื้น (IK) พร้อมท่ายืนพัก
const S = Math.sin, C = Math.cos, PI = Math.PI, TAU = PI * 2, cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, fr = x => x - Math.floor(x);
const LEG = ['FL', 'FR', 'BL', 'BR'];
// off = จังหวะที่กีบแตะพื้น [หน้าซ้าย หน้าขวา หลังซ้าย หลังขวา], duty = สัดส่วนเวลาที่เหยียบ, lift = ยกกีบ, bob/pit = ตัวขึ้นลงและก้มเงย
const G = [
  { off: [.25, .75, 0, .5], duty: .60, lift: .095, bob: .010, pit: .010, drop: .018, neck: .10, head: -.02, nod: .075 },
  { off: [.5, 1, 0, .5], duty: .41, lift: .185, bob: .032, pit: .008, drop: .030, neck: -.05, head: .10, nod: .014 },
  { off: [.5, .78, .2, .5], duty: .34, lift: .225, bob: .052, pit: .075, drop: .040, neck: .08, head: -.02, nod: .085 },
  { off: [.64, .78, .2, .32], duty: .235, lift: .30, bob: .050, pit: .088, drop: .062, neck: .30, head: -.24, nod: .10 }];
const stride = (g, v) => g === 0 ? 1.18 + .24 * v : g === 1 ? 1.55 + .27 * v : g === 2 ? 1.75 + .32 * v : 2.25 + .30 * v;

// กระดูกเพิ่ม: หางสามท่อน หูสองข้าง แผงคอ แบ่งน้ำหนักผิวใหม่ตอนโหลด
export function horseRig(H) {
  if (!H || H.bones.includes('tail2')) return; const B = H.bones, base = B.length, ti = B.indexOf('tail'), hi = B.indexOf('head'), ne = B.indexOf('neck');
  for (const [n, p, j] of [['tail2', 'tail', [0, 1.02, -.80]], ['tail3', 'tail2', [0, .68, -.84]], ['earL', 'head', [.07, 1.80, 1.04]], ['earR', 'head', [-.07, 1.80, 1.04]], ['mane', 'neck', [0, 1.62, .70]]]) { B.push(n); H.parent.push(p); H.J[n] = j; }
  const s = H.scale; for (const n in H.m) { if (!n.startsWith('horse/')) continue; const m = H.m[n], part = n.split('/')[2]; let crest = null;
    if (part === 'mane') { crest = new Float32Array(24).fill(-9); for (let a = 0; a < m.v; a++) { const q = cl(Math.floor((m.p[a * 3 + 2] * s - .4) * 28), 0, 23); crest[q] = Math.max(crest[q], m.p[a * 3 + 1] * s); } }
    for (let a = 0; a < m.v; a++) { const y = m.p[a * 3 + 1] * s, x = m.p[a * 3] * s, z = m.p[a * 3 + 2] * s; for (let k = 0; k < 4; k++) { const w = m.w[a * 4 + k], j = m.j[a * 4 + k]; if (!w) continue; let to = -1, f = 0, from = j;
        if (j === ti) { const u = ss(1.12, .92, y), v = ss(.78, .58, y); if (v > 0) { from = base; to = base + 1; f = v; } else { to = base; f = u; } }
        else if (part === 'skin' && j === hi && y > 1.80 && Math.abs(x) > .04 && z > .94 && z < 1.12) { to = base + (x > 0 ? 2 : 3); f = ss(1.80, 1.835, y); }
        else if (crest && j === ne) { to = base + 4; f = ss(.01, .13, crest[cl(Math.floor((z - .4) * 28), 0, 23)] - y); }
        if (to < 0 || f <= 0) { m.j[a * 4 + k] = from; continue; } let e = -1; for (let q = 0; q < 4; q++) if (q !== k && !m.w[a * 4 + q]) { e = q; break; } const mv = Math.round(w * f); if (e < 0) { m.j[a * 4 + k] = f > .5 ? to : from; break; } m.j[a * 4 + k] = from; m.w[a * 4 + k] = w - mv; m.j[a * 4 + e] = to; m.w[a * 4 + e] = mv; break; } } }
}

const rot = (y, z, a) => { const s = S(a), c = C(a); return [y * c - z * s, y * s + z * c]; };
// พับขาให้ปลายข้อกีบถึงเป้า: หาองศาพับ s แล้วหมุนทั้งขา
function reach(L, ty, tz, out) {
  const T = Math.hypot(ty, tz), at = s => { let y = L.a[0][0], z = L.a[0][1], p = 0; for (let i = 1; i < L.a.length; i++) { p += L.k[i] * s; const q = rot(L.a[i][0], L.a[i][1], p); y += q[0]; z += q[1]; } return [y, z]; };
  let lo = L.lo, hi = L.hi; for (let i = 0; i < 13; i++) { const m = (lo + hi) / 2, d = at(m); if (Math.hypot(d[0], d[1]) > T) lo = m; else hi = m; } const s = (lo + hi) / 2, d = at(s); out.s = s; out.a = Math.atan2(tz, -ty) - Math.atan2(d[1], -d[0]); out.a = -out.a; return out;
}
function setup(u) {
  const J = u.J, v = (a, b) => [J[b][1] - J[a][1], J[b][2] - J[a][2]], L = {};
  for (const n of LEG) L[n] = n[0] === 'F' ? { b: ['leg' + n, 'low' + n], a: [v('leg' + n, 'low' + n), v('low' + n, 'foot' + n)], k: [0, 1], lo: -.04, hi: 2.2 } : { b: ['leg' + n, 'mid' + n, 'low' + n], a: [v('leg' + n, 'mid' + n), v('mid' + n, 'low' + n), v('low' + n, 'foot' + n)], k: [0, 1, -1.08], lo: -.62, hi: 1.25 };
  return { L, ph: Math.random(), v: 0, m: 0, g: [1, 0, 0, 0], yaw: null, turn: 0, acc: 0, tx: 0, tvx: 0, tz: 0, tvz: 0, my: 0, mvy: 0, idle: 2 + Math.random() * 4, act: '', at: 0, ad: 1, side: 1, falls: 0, up: [0, 0, 0, 0], ear: [0, 0], et: 1, sw: 0, seat: [0, 0, 0, 0, 0], o: { s: 0, a: 0 } };
}

// ==================== ช้าง ====================
// ช้างไม่เหยาะไม่ควบ: ก้าวข้างเดียวกันไล่หลังไปหน้าเสมอ ยิ่งเร็วยิ่งถี่และยาว ไม่มีจังหวะลอยตัว
export function elephantRig(H) {
  if (!H || H.bones.includes('footFL')) return; const B = H.bones, s = H.scale, ti = B.indexOf('tail'), t3 = B.indexOf('t3'), base = B.length;
  for (const n of LEG) { const j = H.J['low' + n]; B.push('foot' + n); H.parent.push('low' + n); H.J['foot' + n] = [j[0], .26, j[2] + (n[0] === 'F' ? .02 : -.06)]; } B.push('tail2'); H.parent.push('tail'); H.J.tail2 = [0, 1.45, -2.24]; B.push('t4'); H.parent.push('t3'); H.J.t4 = [0, .56, 2.40];
  const low = LEG.map(n => B.indexOf('low' + n)); for (const n in H.m) { if (!n.startsWith('elephant/')) continue; const m = H.m[n]; for (let a = 0; a < m.v; a++) { const y = m.p[a * 3 + 1] * s; for (let k = 0; k < 4; k++) { const w = m.w[a * 4 + k], j = m.j[a * 4 + k]; if (!w) continue; const li = low.indexOf(j); let to = -1, f = 0; if (li >= 0 && y < .42) { to = base + li; f = 1 - ss(.18, .38, y); } else if (j === ti && y < 1.7) { to = base + 4; f = 1 - ss(1.25, 1.65, y); } else if (j === t3 && y < .78) { to = base + 5; f = 1 - ss(.38, .74, y); } if (to < 0 || f <= 0) continue; let e = -1; for (let q = 0; q < 4; q++) if (q !== k && !m.w[a * 4 + q]) { e = q; break; } if (e < 0) { if (f > .5) m.j[a * 4 + k] = to; continue; } const mv = Math.round(w * f); m.w[a * 4 + k] = w - mv; m.j[a * 4 + e] = to; m.w[a * 4 + e] = mv; break; } } }
}
const EACT = { feed: 5, sniff: 6, lift: 3.2, flap: 3.5, rock: 9, dust: 4.2 };
export function elephantAnim(r, st, dt) {
  const u = r.userData, b = u.b, J = u.J, t = st.t; dt = cl(dt, 0, .1); if (!dt) return; const set = (n, x = 0, y = 0, z = 0) => b[n]?.rotation.set(x, y, z);
  const h = u.hz ||= (() => { const v = (a, c) => [J[c][1] - J[a][1], J[c][2] - J[a][2]], L = {}; for (const n of LEG) L[n] = { b: ['leg' + n, 'low' + n], a: [v('leg' + n, 'low' + n), v('low' + n, 'foot' + n)], k: [0, 1], lo: -.10, hi: 1.7 }; return { L, ph: Math.random(), v: 0, m: 0, yaw: null, turn: 0, acc: 0, idle: 1 + Math.random() * 3, act: '', at: 0, ad: 1, side: 1, falls: 0, up: [0, 0, 0, 0], seat: [0, 0, 0, 0], o: { s: 0, a: 0 }, T: [0, 0, 0, 0].map(() => [0, 0, 0, 0]), tz: 0, tvz: 0, ek: 0, eo: 0, sw: 0 }; })();
  if (st.dead) { // คุกเข่าหน้าก่อน แล้วค่อยล้มตะแคง
    const d = u.d = Math.min(1, (u.d || 0) + dt * .62), k = ss(0, .42, d), e = ss(.34, 1, d), hd = ss(.2, .6, d); b.body.rotation.set(.22 * k * (1 - e), 0, 1.45 * e); b.body.position.y = J.body[1] + (.86 - J.body[1]) * (k * .38 + e * .62); const q = (n, x, z = 0) => { const o = b[n]?.rotation; if (!o) return; o.x += (x - o.x) * cl(dt * 6); o.y *= .92; o.z += (z - o.z) * cl(dt * 6); }; LEG.forEach(n => { const F = n[0] === 'F', w = F ? k : hd; q('leg' + n, (F ? -.75 : -.45) * w); q('low' + n, (F ? 1.55 : 1.0) * w); q('foot' + n, .3 * w); }); q('neck', .10 * k); q('head', .18 * k); q('t1', -.25 * k); q('t2', -.2); q('t3', .3 * k); q('t4', .4 * k); q('tail', 0); q('tail2', 0); return; } u.d = 0;
  const V = st.v ?? st.mv * 5, v0 = h.v; h.v += (V - h.v) * cl(dt * 7); const v = h.v, av = Math.abs(v); h.acc += ((av - Math.abs(v0)) / dt - h.acc) * cl(dt * 5); h.m += ((av > .2 ? 1 : 0) - h.m) * cl(dt * (av > .2 ? 7 : 4)); const m = h.m, fast = ss(1.6, 6.5, av);
  if (h.yaw === null) h.yaw = st.yaw ?? 0; { const y = st.yaw ?? (r.parent?.userData.kind === 'mounted' ? r.parent : r).rotation.y; let d = y - h.yaw; d = Math.atan2(S(d), C(d)); h.yaw = y; h.turn += (cl(d / dt, -3, 3) - h.turn) * cl(dt * 5); }
  const lk = (h.lv = (h.lv || 0) + ((st.lev || 0) - (h.lv || 0)) * cl(dt * (st.lev ? 5 : 3.2))), R = Math.max(0, lk), Y = Math.max(0, -lk), hv = Math.sin(t * 3.4) * .5 + Math.sin(t * 7.3) * .3, tm = m < .5 ? cl(Math.abs(h.turn) * .5 - .1, 0, .6) : 0, mm = Math.max(m, tm), len = 1.75 + .42 * Math.min(av, 9), duty = .68 - .27 * fast, half = duty * len / 2 * (m > tm ? 1 : .25), lift = .16 + .20 * fast; h.ph = fr(h.ph + (m > tm ? v / len : .55) * dt + 1); const p = h.ph * TAU, a = (st.atk >= 0 ? S(cl(st.atk * 1.4) * PI) : 0) * (1 - Math.min(1, Math.abs(lk) * 2));
  // อิริยาบถ
  h.idle -= dt; if (m > .2 || a || st.fight) { h.act = ''; h.idle = Math.min(h.idle, 2) < .4 ? 1 : h.idle; } else if (!h.act && h.idle < 0) { const L = ['feed', 'sniff', 'sniff', 'flap', 'rock', 'lift', 'dust']; h.act = L[Math.random() * L.length | 0]; h.at = 0; h.side = Math.random() < .5 ? 1 : -1; h.ad = EACT[h.act] * (.8 + Math.random() * .5); }
  const ul = st.ul >= 0 ? st.ul : -1, rear = ul >= 0 ? ss(0, .40, ul) * ss(.60, .46, ul) : 0, sq = ul >= 0 ? ss(.54, .60, ul) * ss(.85, .66, ul) : 0, ram = ul >= 0 ? ss(.85, 1.05, ul) * ss(2.1, 1.9, ul) : 0, gore = ul >= 0 ? ss(1.85, 2.15, ul) * ss(2.6, 2.3, ul) : 0; // ท่าไม้ตาย: ยกตัว กระทืบ พุ่ง งัดงา
  if (ul >= 0 || st.lev) h.act = ''; let e = 0; if (h.act) { h.at += dt; e = ss(0, .9, h.at) * ss(h.ad, h.ad - .9, h.at); if (h.at > h.ad) { h.act = ''; h.idle = 1.5 + Math.random() * 4; } } const is = n => h.act === n ? e : 0, sd = h.side, br = S(t * 1.1), rock = is('rock') * S(t * 1.15);
  const dy = -mm * (.025 + .055 * fast) + mm * (.022 + .030 * fast) * C(2 * p - 1.0) + br * .006 + rear * .20 - sq * .20 + R * (.50 + hv * .035) - Y * .13, pit = rear * -.34 - R * (.52 + hv * .045) + Y * (.10 + hv * .02) + sq * .07 + gore * -.08 + mm * (.012 + .022 * fast) * S(2 * p + .4) - cl(h.acc * .008, -.05, .04) + a * -.07 + is('lift') * -.02, roll = mm * (.030 + .012 * fast) * S(p + .5) + rock * .038 - cl(h.turn * av * .004, -.06, .06), by = J.body[1], bz = J.body[2];
  b.body.position.z = J.body[2] - R * .16 + Y * .20; b.body.position.y = by + dy; b.body.position.x = mm * .035 * S(p + .5) * -1 - rock * .05; b.body.rotation.set(pit, mm * .022 * S(p + 1.3), roll); const bx = b.body.position.x;
  LEG.forEach((n, i) => {
    const L = h.L[n], F = i < 2, hip = J[L.b[0]], ft = J['foot' + n], q = fr(h.ph - [.22, .72, 0, .5][i] + 2); let x, y = 0, hf = 0;
    if (q < duty) { const k = q / duty; x = half * (1 - 2 * k); const o = ss(.70, 1, k); y = o * o * .075; hf = o * .42 - ss(.15, 0, k) * .10; if (h.up[i]) { h.up[i] = 0; if (m > .5) { h.falls++; h.fall = i; } } }
    else { const k = (q - duty) / (1 - duty); h.up[i] = 1; x = -half * C(PI * (k * .8 + .2 * k * k * (3 - 2 * k))); y = .075 * (1 - k) ** 2 + lift * (F ? 1 : .8) * S(PI * k ** .85); hf = .42 * (1 - k) ** 2 + S(PI * k ** .8) * (F ? .75 : .55) - .16 * ss(.75, .97, k) + .06 * ss(.95, 1, k); }
    x *= mm; y *= mm; hf *= mm; if (F && rear) { y += rear * (i ? .92 : .78); x += rear * .34; hf += rear * .75; } if (F && R > .01) { const k = ss(0, .35, R), w_ = S(t * 5.2 + i * 2.4); y = y * (1 - k) + R * (i ? 1.60 : 1.16) + k * R * w_ * .10; x = x * (1 - k) + R * (i ? 1.02 : .62) + R * .10 * C(t * 5.2 + i * 2.4); hf = hf * (1 - k) + R * (.85 + w_ * .15); } if (Y > .01) x += Y * (F ? (i ? .30 : -.12) : (i === 2 ? -.34 : -.06)); if (F && (i === 0) === (sd > 0)) { const k = is('dust') * Math.max(0, S(h.at * 3.2)); y += k * .13; x += k * .10 * C(h.at * 3.2); hf += k * .5; }
    const sz = x * (F ? .16 : .08), W = rot(ft[1] + y - by - dy, ft[2] + x - b.body.position.z, -pit), H0 = b[L.b[0]].position, hy = hip[1] - by, hz = hip[2] - bz + sz; H0.y = hy; H0.z = hz; reach(L, W[0] - hy, W[1] - hz, h.o); const zr = -roll * .95 - bx * .5;
    set(L.b[0], h.o.a, 0, zr); set(L.b[1], h.o.s); set('foot' + n, cl(hf - h.o.a - h.o.s - pit, -.6, 1.1));
  });
  // หัว: พยักสวนกับลำตัว โยกตามก้าว
  const kf = cl(dt * 9), tn = cl(h.turn * .14, -.30, .30), N = b.neck.rotation, Hd = b.head.rotation, nod = mm * (.030 + .035 * fast) * S(2 * p + 1.9), go = (o, x, y, z, k) => { o.x += (x - o.x) * k; o.y += (y - o.y) * k; o.z += (z - o.z) * k; };
  go(N, nod - pit * .6 + a * .16 - R * .22 + Y * (.10 + hv * .06) - rear * .30 + sq * .12 + ram * .26 - gore * .34 - fast * m * .05 + is('sniff') * .10 - is('lift') * .10, tn * .5 + rock * .05 + (1 - mm) * S(t * .33) * .03, -roll * .5, kf); go(Hd, nod * .6 + a * .26 - R * .30 - Y * (.62 - hv * .10) - rear * .34 + ram * .22 - gore * .42 - fast * m * .10 + is('sniff') * .10 - is('lift') * .18, tn * .6 + gore * S(ul * 9) * .35 + rock * .09 + mm * S(p + .9) * .035 + (1 - mm) * S(t * .47) * .05, -roll * .3, kf);
  // งวง: สปริงไล่กันสี่ท่อน
  const cyc = fr(h.at * .36), curl = is('feed') * ss(.25, .55, cyc) * ss(1, .8, cyc), dn = is('feed') * (1 - ss(.2, .5, cyc)) + is('sniff'), up = Math.max(is('lift'), rear * 1.15, gore * .8, Math.min(1.25, R * 1.8), Y * 1.0), th = is('dust') * ss(.4, .7, fr(h.at * .5)), sway = mm * (.10 + .05 * fast), X = [
    -.02 - a * .95 - up * 1.05 - curl * .20 + dn * .04 - th * .75 + S(t * .9) * .03 - fast * m * .22, -.03 - a * .75 - up * .55 + curl * .55 - dn * .02 - th * .55 + S(t * .9 - .7) * .05 - fast * m * .18, -.14 + a * .35 + up * .30 + curl * 1.15 - dn * .20 + th * -.35 + S(t * .9 - 1.4) * .08 - fast * m * .16, -.32 + a * .7 + up * .75 + curl * 1.25 - dn * .55 - th * .6 + S(t * 1.1 - 2.1) * .12 + is('sniff') * S(t * 5) * .10], Zs = [S(p + .2) * sway + S(t * .6) * .05 + is('sniff') * S(t * .8) * .16, S(p - .4) * sway + S(t * .6 - .6) * .06 + is('sniff') * S(t * .8 - .5) * .12, S(p - 1) * sway * 1.1 + S(t * .6 - 1.2) * .07, S(p - 1.6) * sway * 1.2 + S(t * .6 - 1.8) * .08];
  ['t1', 't2', 't3', 't4'].forEach((n, i) => { const q = h.T[i], kk = 70 - i * 8, c = 11 - i * 1.2; q[1] += ((X[i] - q[0]) * kk - q[1] * c) * dt; q[0] += q[1] * dt; q[3] += ((Zs[i] - tn * .25 - q[2]) * kk - q[3] * c * .8) * dt; q[2] += q[3] * dt; set(n, cl(q[0], -1.6, 1.7), 0, cl(q[2], -.7, .7)); });
  // หู: โบกระบายร้อน กางตอนโกรธหรือพุ่ง
  h.eo += ((st.fight || a || st.lev || ul >= 0 || v > 5.5 ? 1 : 0) - h.eo) * cl(dt * 4); h.ek += (((is('flap') ? 3.4 : 1.5 + fast * 1.6) - h.ek)) * cl(dt * 3); h.ep = (h.ep ?? Math.random() * 6) + h.ek * dt; const amp = (.16 + .14 * (h.act === 'flap' ? e : 0)) * (1 - h.eo * .55), fl = i => { const q = S(h.ep * 1.0 + i * .5); return q * Math.abs(q) ** .35 * amp + S(h.ep * 2 + i) * .03; };
  set('earL', nod * -.8, .10 + h.eo * .62 + fl(0), mm * S(2 * p) * .05); set('earR', nod * -.8, -.10 - h.eo * .62 - fl(1), mm * S(2 * p) * -.05);
  if ((h.sw -= dt) < -1.2) h.sw = 2 + Math.random() * 5; const sw = h.sw < 0 ? S(-h.sw * PI / 1.2) * S(-h.sw * 8) * 5 : 0; h.tvz += ((mm * S(p) * .14 - h.tz) * 26 - h.tvz * 3.4 + sw) * dt; h.tz = cl(h.tz + h.tvz * dt, -.7, .7); set('tail', .05 + fast * m * .30, 0, h.tz); set('tail2', fast * m * .15, 0, h.tz * .5 - h.tvz * .08);
  h.seat[3] = roll; h.pit = pit;
}
// หางยาวของเสือกับวัว แบ่งเป็นสามท่อน
export function tailRig(M, kind) {
  if (!M || M.bones.includes('tail2')) return; const B = M.bones, s = M.scale, ti = B.indexOf('tail'), base = B.length, T = kind === 'tiger' ? { a: 2, j: [[0, .64, -.86], [0, .55, -1.10]], f: (y, z) => [ss(-.78, -.94, z), ss(-1.02, -1.18, z)] } : { a: 1, j: [[0, .86, -.76], [0, .62, -.77]], f: y => [ss(.94, .78, y), ss(.70, .54, y)] };
  B.push('tail2', 'tail3'); M.parent.push('tail', 'tail2'); M.J.tail2 = T.j[0]; M.J.tail3 = T.j[1];
  for (const n in M.m) { if (!n.startsWith(kind + '/')) continue; const m = M.m[n]; for (let a = 0; a < m.v; a++) for (let k = 0; k < 4; k++) { const w = m.w[a * 4 + k]; if (!w || m.j[a * 4 + k] !== ti) continue; const [u, v] = T.f(m.p[a * 3 + 1] * s, m.p[a * 3 + 2] * s), from = v > 0 ? base : ti, to = v > 0 ? base + 1 : base, f = v > 0 ? v : u; if (f <= 0) continue; let e = -1; for (let q = 0; q < 4; q++) if (q !== k && !m.w[a * 4 + q]) { e = q; break; } if (e < 0) { m.j[a * 4 + k] = f > .5 ? to : from; break; } const mv = Math.round(w * f); m.j[a * 4 + k] = from; m.w[a * 4 + k] = w - mv; m.j[a * 4 + e] = to; m.w[a * 4 + e] = mv; break; } }
}
const ACT = { chew: 7, sniff: 5, root: 6, look: 3.2, toss: 1.5, paw: 2.6, rest: 9, shake: 1.3, graze: 11 };

// k = ย่อส่วนจากม้า, vs = เข้าจังหวะเร็วไวแค่ไหน, conv = st.mv เป็นเมตรต่อวินาที, paw = ข้อเท้านุ่ม (อุ้งเท้า), acts = อิริยาบถ
const KD = {
  horse: { k: 1, vs: 1, conv: 5.5, paw: 1, neck: 0, nk: 1, sway: 1 },
  ox: { k: .80, vs: .72, conv: 4.2, paw: .8, neck: .06, nk: .75, sway: 1.7, acts: ['graze', 'graze', 'look', 'rest', 'chew', 'chew'], gz: [.92, .30] },
  tiger: { k: .60, vs: 1.22, conv: 3.4, paw: .55, neck: .16, nk: .7, sway: 1.5, acts: ['look', 'sniff', 'look', 'shake', 'sniff'], gz: [.55, .10] },
  boar: { k: .43, vs: 1.0, conv: 3.4, paw: .9, neck: .04, nk: .55, sway: .8, acts: ['root', 'root', 'look', 'shake', 'root'], gz: [.50, .16] },
};
export function horseAnim(r, st, dt) {
  const Q = KD[r.userData.kind] || KD.horse, K = Q.k, sk = Math.sqrt(K);
  const u = r.userData, b = u.b, J = u.J, h = u.hz ||= setup(u), t = st.t; dt = cl(dt, 0, .1); if (!dt) return; const set = (n, x = 0, y = 0, z = 0) => b[n]?.rotation.set(x, y, z);
  if (st.dead) { const d = u.d = Math.min(1, (u.d || 0) + dt * 1.15), e = d * d * (3 - 2 * d), k = cl(d * 1.6); b.body.rotation.set(-.10 * S(d * PI), 0, 1.5 * e); b.body.position.y = J.body[1] + (.30 * K - J.body[1]) * e; const q = (n, x) => { const o = b[n]?.rotation; if (!o) return; o.x += (x - o.x) * cl(dt * 7); o.y *= .9; o.z *= .9; }; q('neck', .55 * k); q('head', -.10); LEG.forEach((n, i) => { const f = n[0] === 'F', w = (i % 2 ? .75 : 1) * k; q('leg' + n, f ? -.55 * w : -.35 * w); if (!f) q('mid' + n, .55 * w); q('low' + n, f ? 1.15 * w : -.65 * w); q('foot' + n, .5 * w); }); q('tail', .25); q('tail2', 0); q('tail3', 0); return; } u.d = 0;
  // ความเร็ว จังหวะ
  const V = st.v ?? st.mv * Q.conv, v0 = h.v; h.v += (V - h.v) * cl(dt * 9); const v = h.v; h.acc += ((v - v0) / dt - h.acc) * cl(dt * 6); h.m += ((v > .22 ? 1 : 0) - h.m) * cl(dt * (v > .22 ? 9 : 5)); const m = h.m;
  if (h.yaw === null) h.yaw = st.yaw ?? 0; { const y = st.yaw ?? (r.parent?.userData.kind === 'mounted' ? r.parent : r).rotation.y; let d = y - h.yaw; d = Math.atan2(S(d), C(d)); h.yaw = y; h.turn += (cl(d / dt, -4, 4) - h.turn) * cl(dt * 6); }
  const vq = v / sk * Q.vs, a = ss(1.75, 2.45, vq), c = ss(4.1, 4.9, vq), g = ss(7.2, 8.3, vq), want = [1 - a, a * (1 - c), c * (1 - g), g]; let sm = 0; for (let i = 0; i < 4; i++) sm += h.g[i] += (want[i] - h.g[i]) * cl(dt * 6.5); const w = h.g.map(x => x / sm), mx = f => { let q = 0; for (let i = 0; i < 4; i++) q += w[i] * f(G[i], i); return q; };
  const len = K * mx((_, i) => stride(i, v / sk)), duty = mx(q => q.duty), lift = K * mx(q => q.lift), half = duty * len / 2; h.ph = fr(h.ph + v * dt / len); const p = h.ph * TAU;
  // ท่าพัก
  h.idle -= dt; if (m > .15) { h.act = ''; h.idle = 1.5 + Math.random() * 4; } else if (!h.act && h.idle < 0) { const L = Q.acts ? Q.acts : st.graze ? ['graze', 'graze', 'look', 'rest', 'shake'] : st.fight ? ['paw', 'toss', 'paw'] : ['look', 'look', 'toss', 'paw', 'rest', 'shake']; h.act = L[Math.random() * L.length | 0]; h.at = 0; h.side = Math.random() < .5 ? 1 : -1; h.ad = (ACT[h.act] || 3) * (.8 + Math.random() * .5); }
  let e = 0; if (h.act) { h.at += dt; e = ss(0, h.act === 'graze' ? 1.6 : .5, h.at) * ss(h.ad, h.ad - (h.act === 'graze' ? 1.5 : .5), h.at); if (h.at > h.ad) { h.act = ''; h.idle = (st.graze ? 1.5 : 3) + Math.random() * 6; } } const is = n => h.act === n ? e : 0, sd = h.side;
  // ลำตัว
  const br = S(t * 1.9), trot = w[1], gal = w[2] + w[3], bob = K * m * (w[0] * G[0].bob * C(2 * p - 1.2) + trot * G[1].bob * C(2 * (p - .45 * TAU)) + w[2] * G[2].bob * C(p - .12 * TAU) + w[3] * G[3].bob * C(p - .10 * TAU)), dy = bob - K * m * mx(q => q.drop) + K * br * .0025 * (1 - m) - is('rest') * .012 * K - (r.userData.kind === 'tiger' ? .035 * (st.fight ? 1 : .35) : 0),
    pit = m * (w[0] * .010 * S(2 * p) - (w[2] * G[2].pit + w[3] * G[3].pit) * C(p - .22 * TAU)) - cl(h.acc * .010, -.07, .05) , roll = cl(-h.turn * v * .0095, -.16, .16) + is('rest') * .022 * sd + m * w[0] * .016 * Q.sway * S(p) + is('shake') * S(t * 34) * .022, by = J.body[1], bz = J.body[2];
  b.body.position.y = by + dy; b.body.rotation.set(pit, m * w[0] * .012 * Q.sway * S(p + 1), roll);
  const big = r.userData.kind === 'horse' || r.userData.kind === 'ox', cat = r.userData.kind === 'tiger', pig = r.userData.kind === 'boar', act0 = st.atk >= 0 ? S(cl(st.atk * 1.5) * PI) ** 1.0 : 0; if (cat && act0) { b.body.rotation.x -= act0 * .16; }
  // โดนตี: ลำตัวถูกผลักตามทิศ ขายังยันพื้น
  const hk = h.hk ||= { x: 0, z: 0, vx: 0, vz: 0 }; if (st.hit) { const a = st.hit.a === undefined ? PI : st.hit.a - (st.yaw ?? (r.parent?.userData.kind === 'mounted' ? r.parent : r).rotation.y), pw = (st.hit.p || .8) * (big ? .5 : 1); hk.vx += S(a) * pw * 6; hk.vz += C(a) * pw * 6; st.hit = 0; } for (let i = 0; i < 2; i++) { const d = dt / 2; hk.vx += (-hk.x * 110 - hk.vx * 11) * d; hk.vz += (-hk.z * 110 - hk.vz * 11) * d; hk.x = cl(hk.x + hk.vx * d, -.7, .7); hk.z = cl(hk.z + hk.vz * d, -.7, .7); } const hd = hk.z * .16 * K, hm = Math.hypot(hk.x, hk.z); b.body.position.z = bz + hd; b.body.position.y -= hm * .07 * K; b.body.rotation.z -= hk.x * .30; b.body.rotation.x += hk.z * .16;
  // ขา
  LEG.forEach((n, i) => {
    const L = h.L[n], F = i < 2, hip = J[L.b[0]], ft = J['foot' + n], q = fr(h.ph - mx(z => z.off[i]) + 2); let x, y = 0, hf = 0;
    if (q < duty) { const k = q / duty; x = half * (1 - 2 * k); const o = ss(.62, 1, k), i0 = ss(.16, 0, k); hf = o * .62 - i0 * .10; y = K * (o * o * .070 + i0 * .012); if (h.up[i]) { h.up[i] = 0; if (m > .5) { h.falls++; h.fall = i; } } }
    else { const k = (q - duty) / (1 - duty); h.up[i] = 1; x = -half * C(PI * (k * .86 + .14 * k * k * (3 - 2 * k))) * (1 + .10 * S(k * PI)); y = K * .070 * (1 - k) ** 2 + lift * (F ? 1 : .80) * S(PI * k ** .82) ** 1.15 + K * .012 * k; hf = .62 * (1 - k) ** 2 + S(PI * k ** .75) * (F ? 1.05 : .85) - .26 * ss(.72, .97, k) + .16 * ss(.95, 1, k); }
    x += K * (F ? -.02 : .05) * gal; x *= m; y *= m; hf *= m * Q.paw; if (F && cat && (i === 0) === (sd > 0)) { y += act0 * .34; x += act0 * .30; hf += act0 * .3; }
    if (!F && (i === 2) === (sd > 0)) { const k = is('rest'); y += .055 * k * K; x += .13 * k * K; hf += .55 * k; }
    if (F && (i === 0) === (sd > 0)) { const k = is('paw'), z = fr(h.at * 1.15), on = z < .62; x += K * k * (on ? .26 * S(z / .62 * PI) : -.16 * S((z - .62) / .38 * PI)); y += K * k * (on ? .20 * S(z / .62 * PI) : .004); hf += k * (on ? .8 * S(z / .62 * PI) : .35 * S((z - .62) / .38 * PI)); }
    if (F) x += K * (is('graze') + is('root') * .6) * (i ? -.10 : .12);
    if (y < 0) y = 0; // เป้าหมายในกรอบลำตัวที่เอียงอยู่ สะบักเลื่อนตามขา
    const sz = F ? x * .24 : x * .05, sy = F ? -Math.abs(x) * .05 : 0, W = rot(ft[1] + y - b.body.position.y, ft[2] + x - bz - hd, -(b.body.rotation.x)), H0 = b[L.b[0]].position, hy = hip[1] - by + sy, hz = hip[2] - bz + sz; H0.y = hy; H0.z = hz; reach(L, W[0] - hy, W[1] - hz, h.o); const fx = h.o.s; let sum = h.o.a;
    set(L.b[0], h.o.a, 0, -roll * .9); for (let k = 1; k < L.b.length; k++) { const z = L.k[k] * fx; sum += z; set(L.b[k], z); } set('foot' + n, cl(hf - sum - b.body.rotation.x, -.75, 1.9));
  });
  // คอ หัว: เดินพยักสองครั้งต่อก้าว ควบยืดคอตามแรงส่ง
  const nod = m * (w[0] * G[0].nod * S(2 * p + .5) + trot * G[1].nod * S(2 * p) + (w[2] * G[2].nod + w[3] * G[3].nod) * C(p - .30 * TAU)), look = S(h.at * 1.7) * .5 + .5, act = st.atk >= 0 ? S(cl(st.atk * 1.4) * PI) : 0, tn = cl(h.turn * .11, -.32, .32);
  let nx = -hm * .55 + Q.neck + m * mx(q => q.neck) * Q.nk + nod * Q.nk - pit * .55 + br * .012 * (1 - m) - cl(-h.acc * .022, 0, .22) - act * (pig ? 0 : cat ? .05 : .2) + (pig && st.atk >= 0 ? S(cl(st.atk * 2.2) * PI) * .34 - S(cl((st.atk - .38) * 2.2) * PI) * .55 : 0) + (cat && st.fight && !act ? .10 : 0), hx = -Q.neck * .7 + m * mx(q => q.head) * Q.nk - nod * .55 + S(t * .7) * .02 * (1 - m) + cl(-h.acc * .03, 0, .25), ny = tn * .6 + (1 - m) * S(t * .31 + h.idle * 0) * .04, hy = tn * .7, hr = 0;
  if (e) { const T1 = is('toss'), gz = is('graze'), sn = is('sniff'), rt = is('root'); nx += sn * Q.gz?.[0] || 0; hx += sn * (.05 + .05 * S(t * 7)) + is('chew') * .035 * S(t * 5.2); hy += sn * S(t * .9) * .22 + is('chew') * .05 * S(t * 2.6 + 1); nx += rt * ((Q.gz?.[0] || .5) + .07 * S(t * 6.2)); hx += rt * ((Q.gz?.[1] || .1) + .16 * S(t * 6.2 + 1.1)); ny += rt * S(t * 1.4) * .12; nx += T1 * S(h.at * 9) * .15 - T1 * .10 + gz * (Q.gz?.[0] || .86) + is('rest') * .20 + is('paw') * .16 + is('shake') * .12; hx += T1 * S(h.at * 9 - .9) * .30 + gz * ((Q.gz?.[1] || .34) + .045 * S(t * 6.5) * (fr(t * .23) < .7 ? 1 : 0)) + is('paw') * .22 + is('rest') * .06; ny += is('look') * sd * .42 * look + gz * S(t * .55) * .12; hy += is('look') * sd * .38 * look + is('shake') * S(t * 30) * .16; hr = is('shake') * S(t * 30 + 1) * .24; }
  const N = b.neck.rotation, Hd = b.head.rotation, kf = cl(dt * 14); N.x += (nx - N.x) * kf; N.y += (ny - N.y) * kf; N.z += (-roll * .5 + hr * .3 - N.z) * kf; Hd.x += (hx - Hd.x) * kf; Hd.y += (hy - Hd.y) * kf; Hd.z += (hr - Hd.z) * cl(dt * 26);
  // หาง: สปริงสามท่อน สะบัดไล่แมลง
  if ((h.sw -= dt) < -1) h.sw = 2.5 + Math.random() * 6; const sw = h.sw < 0 ? S(-h.sw * PI) * S(-h.sw * 13) * 5.5 * (1 - m * .8) : 0, tx = .06 + m * (.05 + .10 * trot + .30 * w[2] + .62 * w[3]) + is('rest') * -.03; h.tvx += ((tx - h.tx) * 60 - h.tvx * 7 - (bob - (h.pb ?? bob)) / dt * 9) * dt; h.tx += h.tvx * dt; h.pb = bob; h.tvz += ((m * w[0] * .10 * S(p) + tn * .5 - h.tz) * 42 - h.tvz * 5 + sw * 9) * dt; h.tz = cl(h.tz + h.tvz * dt, -.8, .8); h.tx = cl(h.tx, -.15, 1.25);
  if (cat) { const s1 = S(t * 1.5 + S(t * .37) * 2), on = 1 - m * .45, up = m * (w[2] + w[3]) * .5 + (st.fight ? .25 : 0); set('tail', .30 - up * .7 - h.tx * .1, s1 * .20 * on + h.tz * .6, 0); set('tail2', -.10 - up * .3 + S(t * 1.1) * .08, S(t * 1.5 - 1 + S(t * .37) * 2) * .34 * on - h.tvz * .03, 0); set('tail3', -.42 - S(t * 1.1 - .8) * .16, S(t * 1.5 - 2 + S(t * .37) * 2) * .46 * on - h.tvz * .05, 0); } else set('tail', h.tx * .75, 0, h.tz * .45); if (!cat) set('tail2', -h.tx * .10 + h.tvx * -.045 + m * gal * .10 * S(p * 1 - 1.2), 0, h.tz * .35 - h.tvz * .030); if (!cat) set('tail3', -h.tx * .28 - h.tvx * .06 + m * gal * .16 * S(p - 2.2), 0, h.tz * .3 - h.tvz * .055);
  // แผงคอกระพือ หูกระดิก
  if (b.mane) { h.mvy += (-h.my * 150 - h.mvy * 11 - (bob - (h.pm ?? bob)) / dt * 14) * dt; h.pm = bob; h.my = cl(h.my + h.mvy * dt, -.05, .06); const o = b.mane.position, q = b.mane.userData.p; o.y = q.y + h.my; o.x = q.x + S(t * 1.3) * .004 + h.turn * -.006 + is('shake') * S(t * 30) * .05; o.z = q.z - m * .018 * w[3] - Math.abs(h.my) * .3; }
  if ((h.et -= dt) < 0) { h.et = .5 + Math.random() * 2.6; h.ear = [Math.random(), Math.random()].map(x => x < .35 ? (x - .1) * 2 : 0); } const bk = m * w[3] * -.5; ['earL', 'earR'].forEach((n, i) => { const o = b[n]?.rotation; if (!o) return; const s = i ? -1 : 1; o.x += (bk - h.ear[i] * .3 - o.x) * cl(dt * 18); o.y += (s * h.ear[i] * .9 - o.y) * cl(dt * 18); });
  // ที่นั่งคนขี่: ตามหลังม้า เหยาะลุกนั่ง ควบโน้มตัว
  if (Q !== KD.horse) { h.seat[3] = 0; return; } const s0 = [.42, .14], sp = rot(s0[0], s0[1], pit); h.seat = [dy + sp[0] - s0[0] + m * trot * .030 * (1 + S(p)) + m * w[3] * .035, sp[1] - s0[1], m * (.05 * trot + .10 * w[2] + .30 * w[3]) + pit * .45 + cl(h.acc * .012, -.12, .10) - bob * .8, roll];
}

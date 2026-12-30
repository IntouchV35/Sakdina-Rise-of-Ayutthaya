// เพนียดคล้องช้าง: ต้อนโขลงเข้าคอก ปิดประตูซุง เหวี่ยงบ่วงให้ตรงจังหวะ ดึงเชือกจนช้างสงบ แล้วผูกเข้าเสาตะลุง
import * as T from 'three';
import * as S from './state.js';
import { human, beast, animate, neckSeat, lodAt } from './actors.js';
import { arm } from './humans.js';
import { collide, KRT } from './world.js';
let C, R = null, herd = [], aid = [], root = null, leaf = [], posts = [], ring = null, rope = null, loop = null, pole = null, el = null, bar = null, clk = 0, quitT = -9;
export const init = c => { C = c; };
const P = Math.PI, hyp = Math.hypot, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), rnd = (a, b) => a + Math.random() * (b - a), cl = (v, a, b) => Math.max(a, Math.min(b, v)), pick = L => L[Math.random() * L.length | 0];
const HORN = [-7, 51.5], GZ = -18, WANT = 3, DRIVE = 120, CATCH = 300;
export const on = () => !!R && R.ph !== 'end', here = () => C.W.id === 'kraal', state = () => R && { ph: R.ph, t: Math.round(R.t), inn: herd.filter(e => e.inn).length, got: R.got.length, ten: Math.round(R.ten), st: R.rp ? Math.round(R.rp.stam) : null };
const TR = [{ n: 'ใจเย็น', w: 1.15, s: .85, f: .85 }, { n: 'ตื่นง่าย', w: .82, s: .9, f: 1.25 }, { n: 'ดุ', w: .95, s: 1.25, f: 1, mad: 1 }, { n: 'เจ้าเล่ห์', w: .74, s: 1.1, f: 1.1 }];
const near = (x, z) => hyp(C.pos.x - x, C.pos.z - z), say = (e, t) => C.log(`${e.name}: ${t}`);
const X_ = o => { o.traverse(q => { if (q.isSkinnedMesh) { q.geometry.dispose(); q.skeleton?.dispose?.(); } }); o.removeFromParent(); };

// ---------- โขลงช้าง ----------
function pale(o) { const a = o.userData.mesh.geometry.attributes.color; for (let i = 0; i < a.count; i++) { const r = a.getX(i), g = a.getY(i), b = a.getZ(i), l = (r + g + b) / 3; if (l < .012 || l > .55) continue; const k = .34 + l * 1.25; a.setXYZ(i, k * 1.0, k * .84, k * .73); } a.needsUpdate = true; }
function add(kind, x, z) {
  const sc = kind === 'calf' ? rnd(.46, .56) : kind === 'bull' ? 1.07 : rnd(.88, .98), o = beast('elephant', { bare: true, wild: true, crew: false, lod: kind === 'calf' ? 1 : 0 }), tr = kind === 'bull' ? TR[2] : kind === 'white' ? TR[3] : pick(TR); if (kind === 'white') pale(o); o.scale.setScalar(sc); C.scene.add(o);
  const e = { o, kind, sc, tr, x, z, yaw: rnd(0, 6.3), v: 0, st: { t: rnd(0, 9), mv: 0, ph: 0, atk: -1, v: 0 }, name: { calf: 'ลูกช้าง', bull: 'พลายจ่าโขลง', white: 'ช้างเผือก' }[kind] || 'ช้างพัง', w: rnd(1, 5), tx: x, tz: z, stam: 100, cd: rnd(5, 9), scare: 0, inn: 0, y: 0 }; o.position.set(x, C.W.height(x, z), z); herd.push(e); return e;
}
function spawnHerd() { for (const e of herd) X_(e.o); herd = []; const w = Math.random() < .16, L = ['cow', 'cow', w ? 'white' : 'cow', 'bull', 'cow', 'calf', 'calf']; L.forEach((k, i) => { const a = i * 2.4, r = 2 + i * .8, g = i % 2 ? [19, -54] : [-15, -62]; add(k, g[0] + Math.cos(a) * r, g[1] + Math.sin(a) * r * .7); }); const c = herd.filter(e => e.kind === 'cow'); herd.filter(e => e.kind === 'calf').forEach((e, i) => { e.mom = c[i]; }); return w; }
export function zone(id) {
  for (const e of herd) X_(e.o); for (const a of aid) X_(a.o); herd = []; aid = []; root?.removeFromParent(); root = null; R = null; drop(); posts = []; leaf = []; bars(); hud(); if (id !== 'kraal') return;
  root = new T.Group(); C.scene.add(root); leaf = [-1, 1].map(s => { const o = arm('kleaf') || new T.Group(); o.position.set(s * 4.3, 0, GZ); o.receiveShadow = true; root.add(o); return { s, o, k: 0 }; }); posts = KRT.map(([x, z]) => ({ x, z, e: null })); doors(0, 1); spawnHerd();
  for (const s of [-1, 1]) { const o = beast('elephant', { crew: false, lod: 1 }), h = human({ look: s > 0 ? 'mahout' : 'signal', seed: .4 }); o.add(h); C.scene.add(o); aid.push({ o, h, s, x: s * 22, z: -76, yaw: 0, v: 0, st: { t: s, mv: 0, ph: 0, atk: -1, v: 0 }, hs: { t: s * 2, mv: 0, ph: 0, atk: -1, ride: true, wide: 1, wep: '' } }); }
}
function doors(k, now) { if (R) R.dk = k; for (const l of leaf) { l.to = k; if (now) l.k = k; } for (const s of C.W.solids) if (s.gate) s.off = !k; }

// ---------- เริ่มและจบรอบ ----------
function begin() {
  C.Snd.sfx('elephant'); C.fade(() => { for (const p of posts) p.e = null; const w = spawnHerd(); doors(0, 1); if (C.ps.mount !== 'elephant') C.setMount('elephant'); aid.forEach(a => { a.x = a.s * 21; a.z = -78; }); C.to(0, -80, [0, -60]); R = { ph: 'drive', t: DRIVE, got: [], aim: null, rp: null, ten: 0, tg: null, w, cd: 0 }; hold(1); C.banner('ต้อนโขลงเข้าเพนียด', 'ไสช้างอยู่ด้านหลังโขลง ช้างป่าจะหนีไปทางตรงข้าม'); if (w) C.after(4, () => R && C.banner('มีช้างเผือกอยู่ในโขลง', 'ครูช้างบอกว่าสามปีจะเจอสักครั้ง')); C.regoal(); });
}
function hold(k) { C.stow(k); pole?.removeFromParent(); pole = null; if (!k) return; const U = C.me.userData, g = arm('kpole'); if (!g || !U.grip) return; g.position.set(...U.grip.handR); g.rotation.set(P / 2, 0, 0); U.b.handR.add(g); pole = g; }
const score = () => R.got.reduce((s, e) => s + (e.kind === 'white' ? 3 : e.kind === 'bull' ? 1.6 : 1), 0);
function finish(quit) {
  const k = score(), n = R.got.length; drop(); R.ph = 'end'; R.t = 11; hold(0); doors(0); bars(); C.Snd.sfx('elephant', 0, -10); for (const e of herd) if (!R.got.includes(e)) { e.free = 1; e.calm = 0; }
  const s = C.ps.kraal ||= { best: 0, all: 0, white: 0 }, again = s.all > 0; if (!n) { C.banner(quit ? 'เลิกคล้องช้าง' : 'โขลงกลับเข้าป่า', 'ไม่มีช้างถูกคล้อง โอกาสหน้ายังมี'); S.save(C.ps); return hud(); }
  s.best = Math.max(s.best, n); s.all += n; if (R.got.some(e => e.kind === 'white')) s.white++; C.award((11 + C.ps.sakdina * .008) * k * (again ? .7 : 1), Math.round((70 + C.ps.sakdina * .07) * k * (again ? .75 : 1)), `คล้องช้างได้ ${n} เชือก`); C.after(3, () => C.log('ที่เหลือปล่อยคืนป่าทั้งโขลง ลูกช้างได้อยู่กับแม่')); C.deed.kraal?.(n); hud(); S.save(C.ps);
}
function reset() { R = null; if (C.ps.mount && !C.ps.mounts.includes(C.ps.mount)) C.setMount(null); for (const p of posts) p.e = null; spawnHerd(); aid.forEach(a => { a.x = a.s * 22; a.z = -76; }); hud(); bars(); C.regoal(); C.hud(); }
function drop() { if (R) { R.rp = null; R.aim = null; R.ten = 0; } rope?.removeFromParent(); rope?.geometry.dispose(); rope = null; loop?.removeFromParent(); loop = null; }

// ---------- เดินช้าง ----------
function walk(e, ax, az, sp, dt, turn = 1.7) { // เลี้ยวแบบช้าง ไม่หมุนอยู่กับที่
  const l = hyp(ax, az), sc = e.sc || 1; let v = 0; if (l > .01 && sp > .05) { const d = wrap(Math.atan2(ax, az) - e.yaw); e.yaw += cl(d, -turn * dt, turn * dt); v = sp * cl(1.15 - Math.abs(d) * .55, .25, 1); } e.v += (v - e.v) * Math.min(1, dt * 2.6);
  const p = { x: e.x + Math.sin(e.yaw) * e.v * dt, z: e.z + Math.cos(e.yaw) * e.v * dt }, bx = p.x, bz = p.z; collide(C.W, p, 1.35 * sc); e.hitw = hyp(p.x - bx, p.z - bz) > .004; e.x = p.x; e.z = p.z;
}
function pose(e, dt) { const y = C.W.height(e.x, e.z); e.y += (y - e.y) * Math.min(1, dt * 8); e.o.position.set(e.x, e.y, e.z); e.o.rotation.y = e.yaw; const q = e.st, sc = e.sc || 1; q.t += dt; q.v = e.v / sc; q.yaw = e.yaw; q.mv = Math.abs(e.v) / 5; const D = near(e.x, e.z); e.o.visible = D < 110; if (e.o.userData.mesh) e.o.userData.mesh.castShadow = D < 34; animate(e.o, q, dt); const h = e.o.userData.hz; if (h && h.falls !== e.fl) { e.fl = h.falls; if (D < 26 && h.v > 1.4) C.Snd.sfx('stomp', e.x, e.z, .4 * sc); } }
function wild(e, dt) {
  if (e.tied) { const p = e.tied; walk(e, p.x + e.px - e.x, p.z + e.pz - e.z, hyp(p.x + e.px - e.x, p.z + e.pz - e.z) > .5 ? 1.1 : 0, dt); return; }
  let ax = 0, az = 0, sp = 0; const T0 = [], act = on() || R;
  if (e.free) { ax = -e.x * (e.z > GZ - 3 ? 1.4 : .2) + 0; az = e.z > GZ ? (Math.abs(e.x) < 3 ? -20 : (GZ + 5 - e.z)) : -20; sp = 4.6; if (e.z < -74) e.o.visible = false; walk(e, ax, az, sp, dt, 2.4); return; }
  if (R?.rp?.e === e) return pull(e, dt);
  if (e.calm) { const d = near(e.x, e.z); if (d > 5.2) { ax = C.pos.x - e.x; az = C.pos.z - e.z; sp = Math.min(3.4, (d - 4.6) * 1.2); } walk(e, ax, az, sp, dt); return; }
  if (e.ch) return charge(e, dt);
  T0.push([C.pos.x, C.pos.z, C.ps.mount ? 17 : 8, C.ps.mount ? 1 : .6]); if (R?.ph === 'drive' || R?.ph === 'close') for (const a of aid) T0.push([a.x, a.z, 12, .7]); let fear = 0;
  if (R?.ph === 'catch') T0[0][2] = 7.5 * e.tr.f; if (!R && !C.ps.mount) T0[0][2] = 6;
  for (const [x, z, r, k] of T0) { const dx = e.x - x, dz = e.z - z, d = hyp(dx, dz); if (d < r) { const f = (1 - d / r) * k * e.tr.f; ax += dx / (d + .1) * f; az += dz / (d + .1) * f; fear += f; } }
  e.scare = Math.max(e.scare - dt * .5, Math.min(1.4, fear * 1.5));
  if (e.scare > .12) { sp = cl(1.4 + e.scare * 3.6, 0, 4.9) * (e.kind === 'calf' ? .92 : 1); let n = 0, cx = 0, cz = 0; for (const o of herd) if (o !== e && !o.tied) { const dx = o.x - e.x, dz = o.z - e.z, d = hyp(dx, dz), m = 3.1 * (o.sc + e.sc) / 2 + .8; if (d < 22) { cx += o.x; cz += o.z; n++; } if (d < m && d > .01) { ax -= dx / d * (1 - d / m) * 1.6; az -= dz / d * (1 - d / m) * 1.6; } } if (n) { ax += (cx / n - e.x) * .022; az += (cz / n - e.z) * .022; }
    if (R?.ph === 'drive' && !e.inn && e.z < GZ + 1) { const gx = -e.x, gz = GZ + 4 - e.z, l = hyp(gx, gz); const k = .16 + (e.z > -44 ? .30 : 0); if (az > -.1) { ax += gx / l * k; az += gz / l * k; } } }
  else { e.w -= dt; if (e.w < 0) { e.w = rnd(4, 9); const c = e.mom || herd[0]; e.tx = (act ? e.x : c.x * .5) + rnd(-6, 6); e.tz = (act ? e.z : (c.z - 60) * .5) + rnd(-5, 5); if (e.mom) { e.tx = e.mom.x + rnd(-2, 2); e.tz = e.mom.z + rnd(-2, 2); } } const dx = e.tx - e.x, dz = e.tz - e.z; if (hyp(dx, dz) > 1.2) { ax = dx; az = dz; sp = 1.1; } for (const o of herd) if (o !== e) { const qx = o.x - e.x, qz = o.z - e.z, d = hyp(qx, qz), m = 2.7 * (o.sc + e.sc) / 2; if (d < m && d > .01) { ax -= qx / d * 3; az -= qz / d * 3; sp = Math.max(sp, .8); } } }
  if (e.mom && !e.mom.free && hyp(e.mom.x - e.x, e.mom.z - e.z) > 5) { ax += (e.mom.x - e.x) * .05; az += (e.mom.z - e.z) * .05; sp = Math.max(sp, 2.2); }
  if (!e.inn) { if (Math.abs(e.x) > 42) ax -= Math.sign(e.x) * 1.4; if (e.z < -86) az += 1.6; if (e.z > GZ && !R) az -= 2; }
  if (e.hitw && sp > 1) { e.sl = (e.sl || (Math.random() < .5 ? 1 : -1)); const q = ax; ax += az * .9 * e.sl; az -= q * .9 * e.sl; } else e.sl = 0;
  if (R?.ph === 'drive' && !e.inn && e.z > -28 && Math.abs(e.x) < 10) { ax = -e.x * .8; az = -9 - e.z; sp = 3.7; } // ถึงปากประตูแล้วเดินเรียงเข้าไปเอง
  if (e.rush > 0) { e.rush -= dt; ax = e.tx - e.x; az = e.tz - e.z; sp = hyp(ax, az) > 2 ? 3.7 : .6; }
  walk(e, ax, az, sp, dt, 1.5 + e.scare); if (R && e.z > GZ + 2.4 && Math.abs(e.x) < 21.5 && !e.inn) { e.inn = 1; e.rush = 5.5; e.tx = pick([-1, 1]) * rnd(8, 17); e.tz = rnd(4, 20); e.w = 6; if (R.ph === 'drive') { C.Snd.sfx('elephant', e.x, e.z); const n = herd.filter(e => e.inn).length; C.log(`${e.name}เข้าคอกแล้ว ${n}/${herd.length}`); } }
  if (e.inn && !e.free) { e.z = Math.max(e.z, GZ + 2.2); }
  if (R?.ph === 'catch' && e.tr.mad && !R.rp && (e.cd -= dt) < 0) { e.cd = rnd(8, 12); if (near(e.x, e.z) < 15 && near(e.x, e.z) > 4) { e.ch = { t: 0, a: Math.atan2(C.pos.x - e.x, C.pos.z - e.z) }; C.Snd.sfx('elephant', e.x, e.z); say(e, 'หันมาสู้แล้ว หลบออกจากทาง!'); lane(e); } }
}
const lane = e => { const m = new T.Mesh(new T.PlaneGeometry(3.4, 15).rotateX(-P / 2).translate(0, 0, 7.5), new T.MeshBasicMaterial({ color: '#ff3a1a', transparent: true, opacity: .2, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide })); m.position.set(e.x, C.W.height(e.x, e.z) + .2, e.z); m.rotation.y = e.ch.a; C.effect(m, 1.1, (k, o) => { o.material.opacity = .14 + .36 * k; }); };
function charge(e, dt) { const c = e.ch; c.t += dt; e.st.fight = 1; if (c.t < 1.1) { walk(e, Math.sin(c.a), Math.cos(c.a), .3, dt, 4); return; } walk(e, Math.sin(c.a), Math.cos(c.a), 9, dt, .5); if (!c.hit && near(e.x, e.z) < 3.3) { c.hit = 1; const s = S.stats(C.ps); C.hurt(s.maxHp * .08 * (60 + s.def) / 60); C.shake(.3); C.Snd.sfx('stomp'); R.aim = null; bars(); C.puff(e.x, 1, e.z); } if (c.t > 2.5 || c.t > 1.4 && e.hitw) { e.ch = null; e.st.fight = 0; } }

// ---------- บ่วงและเชือก ----------
const FT = new T.Vector3(), HD = new T.Vector3(), foot = e => { const b = e.o.userData.b; (b.footBL || b.lowBL).getWorldPosition(FT); return FT; }, hand = () => { if (pole) { pole.updateWorldMatrix(true, false); return pole.localToWorld(HD.set(0, 2.6, 0)); } return HD.set(C.pos.x, C.pos.y + 4, C.pos.z); };
let rM = null; function string(a, b, sag) { const N = 18, V = []; for (let i = 0; i <= N; i++) { const k = i / N; V.push(new T.Vector3(a.x + (b.x - a.x) * k, Math.max(C.W.height(a.x + (b.x - a.x) * k, a.z + (b.z - a.z) * k) + .05, a.y + (b.y - a.y) * k - 4 * sag * k * (1 - k)), a.z + (b.z - a.z) * k)); } const g = new T.TubeGeometry(new T.CatmullRomCurve3(V), 26, .035, 5); rM ||= new T.MeshStandardMaterial({ color: '#a4845a', roughness: .95 }); if (!rope) { rope = new T.Mesh(g, rM); rope.castShadow = true; rope.frustumCulled = false; C.scene.add(rope); } else { rope.geometry.dispose(); rope.geometry = g; } }
function target() { let b = null, bs = 99; for (const e of herd) if (e.inn && !e.tied && !e.calm && e.kind !== 'calf' && !e.ch) { const d = near(e.x, e.z), a = Math.abs(wrap(Math.atan2(e.x - C.pos.x, e.z - C.pos.z) - C.yaw)), s = d + a * 3 - (e === R.tg ? 2 : 0); if (d < 11 && s < bs) { bs = s; b = e; } } return b; }
const REACH = 8.8, side = e => { const a = Math.abs(wrap(Math.atan2(C.pos.x - e.x, C.pos.z - e.z) - e.yaw)); return a > 2.1 ? 1.3 : a > 1.1 ? 1 : .55; }; // อยู่ด้านหลังช้างจังหวะกว้างขึ้น
export function hit() { // กดโจมตีระหว่างรอบ
  if (!R || R.ph !== 'catch' || R.cd > 0) return; const m = C.me.userData.st;
  if (R.rp) { if (R.rp.fly > 0) return; R.ten = Math.max(0, R.ten - 30); R.rp.stam = Math.min(100, R.rp.stam + 2.5); R.cd = .9; C.Snd.sfx('swing'); return; }
  if (herd.some(e => e.calm && !e.tied)) return C.log('พาช้างที่สงบแล้วไปผูกเสาก่อน'); const e = R.tg; if (!e) return C.log('เข้าไปใกล้ช้างอีกหน่อย'); const d = near(e.x, e.z); if (d > REACH) return C.log('ไกลเกินไป ต้องอยู่ในวงสีเขียว');
  if (!R.aim) { R.aim = { e, t: 0, c: rnd(.32, .68), w: .22 * e.tr.w * side(e) }; C.Snd.sfx('spin'); bars(); return; }
  const k = mark(R.aim.t), ok = Math.abs(k - R.aim.c) < R.aim.w / 2; R.aim = null; R.cd = 1; if (m) m.kt = .7; C.Snd.sfx('swing'); toss(e, ok); bars();
}
const mark = t => .5 - .5 * Math.cos(t * 2.7);
function toss(e, ok) {
  loop?.removeFromParent(); loop = arm('knoose') || new T.Group(); C.scene.add(loop); const f = hand().clone(), sec = .5; R.rp = ok ? { e, stam: 100, fly: sec, m: 0, pt: 1.5 } : null; const L = loop; let g = foot(e).clone(); if (!ok) g.set(e.x + Math.cos(e.yaw) * 2.6 * pick([-1, 1]), C.W.height(e.x, e.z) + .1, e.z - Math.sin(e.yaw) * 2.6);
  const o = new T.Object3D(); C.effect(o, sec, k => { if (ok) g = foot(e); L.position.set(f.x + (g.x - f.x) * k, f.y + (g.y - f.y) * k + 1.6 * 4 * k * (1 - k) * .5, f.z + (g.z - f.z) * k); L.rotation.y = k * 9; string(hand(), L.position, .4); });
  C.after(sec + .02, () => { if (loop !== L) return; if (ok && R?.rp) { R.ten = 40; C.Snd.sfx('elephant', e.x, e.z); C.shake(.12); say(e, `ติดบ่วงแล้ว (${e.tr.n}) อย่าให้เชือกตึงเกินไป`); } else { C.Snd.sfx('deny'); e.scare = 1.3; C.log('พลาด บ่วงตกพื้น'); C.after(.8, () => { if (loop === L && !R?.rp) drop(); }); } });
}
function pull(e, dt) { // ช้างลากเชือก สลับออกแรงกับพัก
  const r = R.rp; if (r.fly > 0) { r.fly -= dt; walk(e, Math.sin(e.yaw), Math.cos(e.yaw), 1, dt); return; } const dx = e.x - C.pos.x, dz = e.z - C.pos.z, d = hyp(dx, dz); r.pt -= dt; if (r.pt < 0) { r.m = !r.m; r.pt = r.m ? rnd(1.8, 3.0) : rnd(1.5, 2.6); r.a = Math.atan2(dx, dz) + rnd(-.9, .9); if (r.m && Math.random() < .5) C.Snd.sfx('elephant', e.x, e.z); }
  e.st.fight = r.m ? 1 : 0; const k = .55 + .45 * r.stam / 100; walk(e, Math.sin(r.a ?? e.yaw), Math.cos(r.a ?? e.yaw), (r.m ? 5.0 : 1.0) * k, dt, 2.2);
  R.ten += (d > 7.5 ? (d - 7.5) * 13 * (r.m ? 1.25 : .7) : d < 6 ? -24 : (r.m ? 13 : -9)) * dt; R.ten = cl(R.ten, 0, 110); if (d > 8.4) { const q = Math.min(3.8, (d - 8.4) * 1.6) * dt, p = { x: C.pos.x + dx / d * q, z: C.pos.z + dz / d * q }; collide(C.W, p, 1.1); C.pos.x = p.x; C.pos.z = p.z; }
  if (R.ten > 18) r.stam -= (2.5 + R.ten * .05) / e.tr.s * dt; else r.stam = Math.min(100, r.stam + 3 * dt); if (R.ten >= 100) { C.Snd.sfx('thunk'); C.shake(.25); say(e, 'เชือกขาด! ผ่อนเชือกให้ไวกว่านี้'); e.scare = 1.4; e.st.fight = 0; drop(); R.cd = 1.4; return bars(); }
  if (r.stam <= 0) { e.calm = 1; e.st.fight = 0; R.ten = 12; C.Snd.sfx('quest'); C.banner(`${e.name}สงบแล้ว`, 'พาไปที่เสาตะลุงที่มีผ้าแดง แล้วกด E ผูก'); C.regoal(); R.rp = null; R.lead = e; bars(); }
}
const freePost = () => posts.filter(p => !p.e).sort((a, b) => near(a.x, a.z) - near(b.x, b.z))[0];
function tie(p) { const e = R.lead; if (!e) return; p.e = e; e.tied = p; const a = Math.atan2(-p.x, 4 - p.z); e.px = Math.sin(a) * 3.1; e.pz = Math.cos(a) * 3.1; R.lead = null; drop(); R.got.push(e); C.Snd.sfx('rank'); C.sparks(p.x, 2.4, p.z, '#ffd870', 26, 5); const n = R.got.length; if (n >= WANT) C.after(.8, () => on() && finish()); else C.banner(`ผูกได้ ${n} เชือก`, `เหลืออีก ${WANT - n} เชือกก็ครบ`); const g = new T.Group(); root.add(g); p.r = g; hud(); C.regoal(); }

// ---------- คนช่วยต้อน ----------
function helpers(dt) {
  for (const a of aid) { let ax = 0, az = 0, sp = 0; if (R?.ph === 'drive') { const L = herd.filter(e => !e.inn), F = L.length ? L.reduce((b, e) => (e.x * a.s > b.x * a.s ? e : b)) : null, mz = L.length ? Math.min(...L.map(e => e.z)) : -40, tx = F ? cl(F.x + a.s * 9.5, -46, 46) : a.s * 14, tz = Math.min(-26, mz - 1.5); ax = tx - a.x; az = tz - a.z; const d = hyp(ax, az); sp = d > 1.5 ? Math.min(5.4, d * .9) : 0; } else { ax = a.s * 24 - a.x; az = -40 - a.z; const d = hyp(ax, az); if (!R) { ax = a.s * 22 - a.x; az = -76 - a.z; } sp = hyp(ax, az) > 2 ? 2.4 : 0; }
    a.sc = 1; walk(a, ax, az, sp, dt, 2); pose(a, dt); a.hs.t += dt; neckSeat(a.o, a.h.position, a.o); if (near(a.x, a.z) < 60) animate(a.h, a.hs, dt); }
}
// ---------- ปุ่ม E ลูกศร และแผนที่ ----------
export function near_() {
  if (!here() || !root) return null; const p = C.pos; if (R?.ph === 'catch' && R.lead) { const q = freePost(); if (q && near(q.x, q.z) < 7.5) return { job: { k: 'kraal', t: 'tie', p: q }, hint: `ผูก${R.lead.name}เข้าเสาตะลุง` }; }
  if (hyp(p.x - HORN[0], p.z - HORN[1]) < 2.6) return { job: { k: 'kraal', t: 'horn' }, hint: R ? (on() ? 'เป่าเขาเลิกรอบนี้' : 'รอโขลงกลับเข้าป่า') : 'เป่าเขา เริ่มคล้องช้าง' }; if (on() && C.ps.mount !== 'elephant') return { job: { k: 'kraal', t: 'up' }, hint: 'ขึ้นช้างต่อ' }; return null;
}
export function use(j) { if (j.t === 'tie') return tie(j.p); if (j.t === 'up') { C.setMount('elephant'); return hold(1); } if (R) return quit(); begin(); }
export function quit() { if (!on()) return; if (C.now - quitT > 5) { quitT = C.now; return C.log('กดอีกครั้งเพื่อเลิกคล้องช้างรอบนี้'); } finish(1); }
export const block = () => on() && (C.log('ยังคล้องช้างไม่เสร็จ กด G สองครั้งเพื่อเลิก'), true);
export function goal() { if (!on()) return null; if (R.ph === 'drive') { const L = herd.filter(e => !e.inn); if (!L.length) return { x: 0, z: GZ }; const e = L.reduce((b, e) => e.z < b.z ? e : b); return { x: e.x, z: e.z }; } if (R.ph === 'close') return { x: 0, z: 0 }; if (R.lead) { const p = freePost(); return p && { x: p.x, z: p.z }; } if (R.rp) return { x: R.rp.e.x, z: R.rp.e.z }; const L = herd.filter(e => e.inn && !e.tied && e.kind !== 'calf').sort((a, b) => near(a.x, a.z) - near(b.x, b.z))[0]; return L ? { x: L.x, z: L.z } : null; }
export const pins = () => !here() ? [] : herd.filter(e => e.o.visible).map(e => [e.x, e.z, e.kind === 'calf' ? 5 : 8, e.tied ? '#7fae3e' : e.kind === 'white' ? '#fff6de' : '#a8713c']).concat(R?.lead ? posts.filter(p => !p.e).map(p => [p.x, p.z, 6, '#d8382a']) : []);
export function revive() { const s = S.stats(C.ps); C.ps.hp = s.maxHp; if (R && R.ph !== 'end') finish(1); C.to(-9, 50, [0, 33]); C.guard(3); C.refresh(); }

// ---------- แถบบนจอ ----------
let last = ''; function hud() { el ||= document.querySelector('#kr'); if (!el) return; const show = on(); el.hidden = !show; if (!show) { last = ''; return; } const m = Math.max(0, Math.ceil(R.t)), n = herd.filter(e => e.inn).length, t = `${m / 60 | 0}:${String(m % 60).padStart(2, '0')}`, a = R.ph === 'drive' ? ['ต้อนโขลงเข้าเพนียด', `เข้าคอก ${n}/${herd.length}`] : R.ph === 'close' ? ['ปิดประตูซุง', 'ไสช้างตามเข้าไป'] : ['คล้องช้าง', `ผูกแล้ว ${R.got.length}/${WANT}`], k = a.join() + t; if (k === last) return; last = k; el.innerHTML = `<div class="t"><b>${a[0]}</b><span>${a[1]}</span><em${m < 20 ? ' class="lo"' : ''}>${R.ph === 'close' ? '' : t}</em></div>`; }
function bars() { bar ||= document.querySelector('#krb'); if (!bar) return; const a = R?.aim, r = R?.rp; bar.hidden = !(on() && (a || r)); if (bar.hidden) { bar.dataset.m = ''; return; } const m = a ? 'a' : 'r'; if (bar.dataset.m !== m + (a?.c || '')) { bar.dataset.m = m + (a?.c || ''); bar.innerHTML = a ? `<b>กดอีกครั้งเมื่อเข็มอยู่ในช่องทอง</b><div class="k"><i class="z" style="left:${(a.c - a.w / 2) * 100}%;width:${a.w * 100}%"></i><i class="n"></i></div>` : '<b>รักษาเชือกให้ตึงพอดี กดโจมตีเพื่อผ่อนเชือก</b><div class="k ten"><i class="f"></i></div><div class="k stm"><i class="f"></i></div>'; }
  if (a) bar.querySelector('.n').style.left = mark(a.t) * 100 + '%'; else { const f = bar.querySelectorAll('.f'); f[0].style.transform = `scaleX(${Math.min(1, R.ten / 100)})`; f[0].style.background = R.ten > 78 ? '#e0483a' : R.ten > 18 ? '#e8b845' : '#6f8fae'; f[1].style.transform = `scaleX(${Math.max(0, r.stam) / 100})`; } }

// ---------- วงรอบ ----------
export function tick(dt) {
  if (!here() || !root) return; clk += dt; for (const l of leaf) { l.k += cl(l.to - l.k, -dt * .7, dt * .7); const s = l.k * l.k * (3 - 2 * l.k); l.o.rotation.y = l.s < 0 ? P / 2 * (1 - s) : P / 2 + P / 2 * s; }
  for (const e of herd) { wild(e, dt); pose(e, dt); } helpers(dt); if (R) { R.cd -= dt; if (R.ph !== 'end' && C.ps.mount !== 'elephant' && !C.dead) hold(0); }
  const st = C.me?.userData.st; if (st && on() && pole) { st.wep = 'spear'; if (st.kt > 0) { st.kt -= dt; st.atk = Math.min(1, 1 - st.kt / .7); } else st.atk = -1; if (R.aim) st.sk = undefined; }
  if (!R) { if (ring) ring.visible = false; return; }
  if (R.ph === 'end') { R.t -= dt; if (R.t <= 0) reset(); if (ring) ring.visible = false; return; }
  if (R.ph === 'drive') { R.t -= dt; const n = herd.filter(e => e.inn).length, g = herd.filter(e => e.inn && e.kind !== 'calf').length; if (n === herd.length || R.t <= 0) { if (g < 1) { finish(); return; } R.ph = 'close'; C.Snd.sfx('rank'); C.banner(n === herd.length ? 'เข้าคอกครบทั้งโขลง' : `เข้าคอก ${n} เชือก`, 'ไสช้างตามเข้าไป แล้วประตูซุงจะปิด'); C.regoal(); } }
  else if (R.ph === 'close') { if (C.pos.z > GZ + 5 && Math.abs(C.pos.x) < 20 && C.pos.z < 24) { doors(1); R.ph = 'catch'; R.t = CATCH; C.Snd.sfx('door', 0, GZ); C.Snd.sfx('stomp', 0, GZ); C.banner('ประตูซุงปิดแล้ว', `คล้องให้ได้ ${WANT} เชือก เข้าทางด้านหลังช้างจะง่ายกว่า`); if (!C.ps.krTip) { C.ps.krTip = 1; C.after(4, () => C.log('คลิกหรือกด J หนึ่งครั้งเพื่อแกว่งบ่วง กดอีกครั้งเมื่อเข็มอยู่ในช่องทอง')); } } }
  else { if (!R.lead) R.t -= dt; if (!R.rp && !R.aim) R.tg = R.lead ? null : target(); if (R.aim) { R.aim.t += dt; if (near(R.aim.e.x, R.aim.e.z) > 11.5 || R.aim.t > 9) { R.aim = null; C.log('ช้างหนีพ้นระยะแล้ว'); } } if (R.rp && R.rp.fly <= 0 && loop) { const f = foot(R.rp.e); loop.position.copy(f); loop.position.y += .25; loop.scale.setScalar(.8); string(hand(), loop.position, Math.max(.05, 1.1 - R.ten * .012)); } if (R.lead) { const f = foot(R.lead); if (loop) { loop.position.copy(f); loop.position.y += .25; } string(hand(), f, 1.0); if (!C.ps.mount) R.lead.calm = 1; }
    if (!herd.some(e => e.inn && !e.tied && e.kind !== 'calf')) { finish(); return; } if (R.t <= 0) { finish(); return; } bars(); }
  for (const p of posts) if (p.e && p.r) { if (p.e.v < .15 && !p.done) { p.done = p.e; const f = foot(p.e).clone(), V = []; for (let i = 0; i <= 10; i++) { const k = i / 10; V.push(new T.Vector3(p.x + (f.x - p.x) * k, .75 * (1 - k) + .3 * k - .5 * k * (1 - k), p.z + (f.z - p.z) * k)); } p.r.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(V), 14, .04, 5), rM)); } }
  if (!ring) { ring = new T.Mesh(new T.RingGeometry(2.3, 2.55, 48).rotateX(-P / 2), new T.MeshBasicMaterial({ transparent: true, opacity: .75, depthWrite: false, fog: false })); } if (ring.parent !== C.scene) C.scene.add(ring); const e = R.ph === 'catch' && (R.aim?.e || R.tg); ring.visible = !!e && !R.rp; if (ring.visible) { ring.position.set(e.x, C.W.height(e.x, e.z) + .14, e.z); ring.scale.setScalar(e.sc); ring.material.color.set(near(e.x, e.z) < REACH ? '#8fe06a' : '#ffd24a'); }
  hud();
}
export const _dbg = () => ({ R, herd, aid, posts, begin, finish, hold });

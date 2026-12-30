// ในอาคารท่าเรือ: ร้านจีน โกดัง สถานีฮอลันดา ห้องอยู่ในฉากเดียวกันแต่วางไกลออกไป เข้าออกแล้วไม่ต้องโหลดใหม่
import * as T from 'three';
import { arm, hasArm, roomU } from './humans.js';
import { QUESTS } from './data.js';
import { NIGHT } from './env.js';
import * as S from './state.js';
let C, W = null, marks = {}, raid = null, veil = null, busy = 0; export const init = c => { C = c; };
// x, z = กลางห้อง  L กว้าง D ลึก H สูง  out = จุดยืนหน้าประตูข้างนอก  yaw = หันหน้าออก
export const ROOMS = [
  { k: 'shop', arm: 'rshop', name: 'ร้านฮกเฮง', sub: 'ผ้าไหม ลายคราม และยาจีน', x: 620, z: 0, L: 14, D: 10.5, H: 4.5, out: [-7.0, 17], win: [[1, -2.4, 1.5, 1.3, 1.5], [1, 2.4, 1.5, 1.3, 1.5], [2, -4.6, 1.4, 1.5, 1.5], [2, 4.6, 1.4, 1.5, 1.5]], door: [1.9, 2.7],
    lamps: [[-2.6, 3.3, 1, 1.1], [2.6, 3.3, 1, 1.1], [0, 3.3, -1.9, 1.2], [-4.6, 3.3, -1.6, .8], [4.6, 3.3, -1.6, .8]],
    box: [[0, -5.1, 14, .9], [0, -2.75, 5.6, .95], [-4.6, .2, 2.7, 1.2], [-4.6, 2.3, 2.7, 1.2], [6.2, -2, 1, 1.9], [-6.2, -3, .8, 2.2], [-6.9, .5, .5, 4.6]], pole: [[-2.33, -1.2, .3], [2.33, -1.2, .3], [4.5, 1.4, .7], [6.1, 4.2, .75], [-5.8, 4.4, .9], [2, 4.5, .4], [-2, 4.5, .4], [5.4, 1.9, .24], [4, 2.3, .24], [3.6, .9, .24], [5, .5, .24]] },
  { k: 'ware', arm: 'rware', name: 'โกดังท่าเรือ', sub: 'สินค้ารอลงเรือ', x: 690, z: 0, L: 20, D: 13, H: 5.4, out: [-10.5, -14], win: [[0, -7, 3.5, 1.4, .95], [0, -2.4, 3.5, 1.4, .95], [0, 2.4, 3.5, 1.4, .95], [0, 7, 3.5, 1.4, .95], [1, -3, 3.5, 1.4, .95], [1, 3, 3.5, 1.4, .95], [2, -7, 3.5, 1.4, .95], [2, 7, 3.5, 1.4, .95], [3, -3, 3.5, 1.4, .95], [3, 3, 3.5, 1.4, .95]], door: [2.6, 3],
    lamps: [[-5, 3.2, 0, 1.3], [5, 3.2, 0, 1.3], [0, 3.2, -4.4, 1.2], [0, 3.2, 4.6, 1.2]],
    box: [[-7.4, -6, 4.6, 1], [7.4, -6, 4.6, 1], [9.5, -2.2, 1, 7], [-9.5, 2.2, 1, 7], [-3.85, -.5, 4.5, 2.3], [4.8, 1.9, 4, 2.4], [0, -4.6, 2.3, 1], [-4.5, 5.5, 3.6, 1.3], [8.2, 5, 3, 1.9]], pole: [...[-7.5, -2.5, 2.5, 7.5].flatMap(x => [[x, -3, .3], [x, 3, .3]]), [4, -1.6, .6], [5.2, -1.4, .6], [4.6, -2.5, .6], [-8.4, 4.2, .95]] },
  { k: 'voc', arm: 'rvoc', name: 'สถานีการค้าฮอลันดา', sub: 'ห้องนายสถานี', x: 760, z: 0, L: 15, D: 11, H: 4.6, out: [-6.4, -34], win: [[0, -4.8, 1.3, 1.3, 2], [0, 4.8, 1.3, 1.3, 2], [1, -2.8, 1.3, 1.3, 2], [1, 2.8, 1.3, 1.3, 2], [2, -4.9, 1.3, 1.3, 2], [2, 4.9, 1.3, 1.3, 2]], door: [2, 2.9],
    lamps: [[-2.4, 3.1, .6, 1.5], [2.4, 3.1, .6, 1.5], [0, 1.3, -3.7, .5]],
    box: [[0, -3.3, 3.1, 1.45], [-7.2, -3.2, .9, 3.6], [-7.1, 3.2, 1.1, 3.6], [4.6, .8, 1.5, 3.7], [6.6, -4.4, 1.3, .9]], pole: [[-6.2, -3.6, .5], [-.9, -2.05, .3], [.9, -2.05, .3], [6.6, 3.5, .8], [5.7, 4.4, .55], [3.45, -.4, .3], [3.45, .8, .3], [3.45, 2, .3], [5.75, -.4, .3], [5.75, .8, .3], [5.75, 2, .3]] }];
const at = (x, z) => x < 560 ? null : ROOMS.find(r => Math.abs(x - r.x) < 24) || null;
export const inside = () => W && C?.W === W ? at(C.pos.x, C.pos.z) : null;
export const dim = () => inside() ? .40 : 1;
const D = (x, z) => Math.hypot(x - C.pos.x, z - C.pos.z), Q = id => QUESTS.find(q => q.id === id), on = id => C.ps?.quests[id] && !S.ready(C.ps, Q(id)), dark = () => { const h = C.ps.tod ?? 8; return h >= 19 || h < 4.5; };
let sky = null; const shell = new T.MeshBasicMaterial({ color: '#0a0705', side: T.BackSide, fog: false });
export function build(w) { // เรียกทันทีหลังสร้างฉาก ก่อนวางคน
  W = w; sky = null; if (w.id !== 'port' || !hasArm('rshop')) return; const h0 = w.height, w0 = w.water; w.height = (x, z) => x > 560 ? 0 : h0(x, z); w.water = (x, z) => x > 560 ? false : w0(x, z); sky = new T.MeshBasicMaterial({ color: '#dfe9ee', fog: false });
  for (const r of ROOMS) {
    const o = arm(r.arm); o.position.set(r.x, 0, r.z); o.receiveShadow = true; w.g.add(o); if (hasArm(r.arm + '_d')) { const q = arm(r.arm + '_d'); q.position.copy(o.position); q.castShadow = false; q.receiveShadow = true; w.g.add(q); }
    const b = new T.Mesh(new T.BoxGeometry(48, 40, 44), shell); b.position.set(r.x, 6, r.z); b.castShadow = false; w.g.add(b);
    for (const [s, u, y, a, h] of [...r.win, [2, 0, 0, ...r.door]]) { const m = new T.Mesh(new T.PlaneGeometry(a + .5, h + .5), sky), ry = [0, -Math.PI / 2, Math.PI, Math.PI / 2][s], half = s % 2 ? r.L / 2 : r.D / 2, n = -half - .55, c = Math.cos(ry), e = Math.sin(ry); m.position.set(r.x + u * c + n * e, y + h / 2, r.z - u * e + n * c); m.rotation.y = ry; m.castShadow = false; w.g.add(m); }
    const S_ = (x, z, a, d) => w.solids.push({ x: r.x + x, z: r.z + z, w: a / 2, d: d / 2, c: 1, s: 0, R: Math.hypot(a, d) / 2 }); S_(0, -r.D / 2 - .5, r.L + 2, 1); S_(0, r.D / 2 + .5, r.L + 2, 1); S_(-r.L / 2 - .5, 0, 1, r.D + 2); S_(r.L / 2 + .5, 0, 1, r.D + 2); for (const [x, z, a, d] of r.box) S_(x, z, a, d); for (const [x, z, q] of r.pole) w.solids.push({ x: r.x + x, z: r.z + z, r: q });
    for (const [x, y, z, s] of r.lamps) w.lamps.push([r.x + x, y - .7, r.z + z, s]);
  }
}
const CLUE = [[-3.85, .95, 'หนังกวางปลอม', 'ผืนบนเป็นหนังกวางแท้ ข้างใต้เป็นฟางห่อผ้า น้ำหนักจึงพอดีกับบัญชี'], [0, -3.8, 'บัญชีสองเล่ม', 'เล่มหนึ่งลงไว้หกมัด อีกเล่มลงแปดมัด ลายมือเดียวกันทั้งสองเล่ม'], [-6.4, 4.4, 'รอยเท้าเปียก', 'รอยยังชื้น มีเศษสาหร่ายติดอยู่ คนพวกนี้ขึ้นมาจากเรือ ไม่ได้มาทางถนน']], WX = 690;
const mark = (x, z, up, col = '#ffd24a') => { const m = new T.Mesh(new T.OctahedronGeometry(.17).scale(1, 1.5, 1), new T.MeshBasicMaterial({ color: col, transparent: true, opacity: .92, fog: false })); m.position.set(x, W.height(x, z) + up, z); m.userData.y = m.position.y; W.g.add(m); return m; };
export function zone(id) { marks = {}; raid = null; busy = 0; if (id !== 'port' || !sky) return; ROOMS.forEach(r => { marks[r.k] = mark(...r.out, 3.0, '#8fd8ff'); }); CLUE.forEach(([x, z], i) => { marks['c' + i] = mark(WX + x, z, 1.5); }); marks.raid = mark(WX, 2.6, 2.4, '#ff7a4a'); }
const door = r => [r.x, r.z + r.D / 2 - 1.0];
// ลูกศรนำทาง: อยู่คนละห้องกับเป้าหมาย ให้ชี้ไปที่ประตูก่อน
export function via(p) { if (!p || !sky || C.W !== W || W.id !== 'port') return p; const a = inside(), b = at(p.x, p.z); if (a === b) return p; const [x, z] = a ? door(a) : b.out; return { ...p, x, z }; }
export function near(bd) {
  if (!sky || busy > 0 || C.W !== W || W.id !== 'port' || raid) return null; const r = inside(), J = (a, x, z, hint, m = 2.2) => { const d = D(x, z); return d < Math.min(bd, m) ? { job: { k: 'room', a }, hint, d } : null; };
  if (!r) { for (const q of ROOMS) { const h = J(q, ...q.out, `เข้า${q.name}`, 1.9); if (h) return h; } return null; }
  if (r.k === 'ware') { if (on('q61')) for (const [i, c] of CLUE.entries()) if (!(C.ps.quests.q61.f || []).includes(i)) { const h = J(i, WX + c[0], c[1], 'ตรวจดู'); if (h) return h; } if (on('q62')) { const h = J('raid', WX, 2.6, dark() ? 'ปิดประตู ดักจับสลัด' : 'ซุ่มรอถึงค่ำแล้วดักจับ', 2.6); if (h) return h; } }
  return J('out', ...door(r), 'ออกไปข้างนอก', 1.8);
}
export function fade(f) { veil ||= Object.assign(document.createElement('div'), { style: 'position:fixed;inset:0;background:#080503;opacity:0;transition:opacity .28s;pointer-events:none;z-index:30' }); document.body.append(veil); void veil.offsetWidth; veil.style.opacity = 1; busy = .9; C.guard(1.2); const w = W; C.after(.32, () => { if (C.W === w) { f(); C.sky(); } veil.style.opacity = 0; }); }
function step1(id, what) { S.progress(C.ps, 'gather', what); if (S.ready(C.ps, Q(id))) C.finish(Q(id)); S.save(C.ps); C.hud(); }
export function use(j) {
  const a = j.a; if (C.haul) return C.log('วางหีบสินค้าก่อน'); if (a.k) { if (C.ps.mount) C.setMount(null); C.Snd.sfx('door'); return fade(() => { const [x, z] = door(a); C.pos.set(x, 0, z - .9); C.face(Math.PI); C.banner(a.name, a.sub); }); }
  if (a === 'out') { const r = inside(); C.Snd.sfx('step'); return fade(() => { C.pos.set(r.out[0], W.height(...r.out), r.out[1]); C.face(Math.PI / 2); }); }
  if (a === 'raid') return dark() ? startRaid() : fade(() => { C.ps.tod = 20.5; startRaid(); });
  const p = C.ps.quests.q61, c = CLUE[a]; (p.f ||= []).push(a); C.sparks(WX + c[0], 1, c[1], '#ffe08a', 16, 3); C.Snd.sfx('coin'); C.banner(c[2], c[3]); C.log(c[3]); const last = p.c + 1 >= 3; if (last) C.after(2.6, () => step1('q61', 'พิรุธในคลัง')); else step1('q61', 'พิรุธในคลัง');
}
export const goal = q => { if (q.id === 'q61') { const f = C.ps.quests.q61.f || [], L = CLUE.map((c, i) => [WX + c[0], c[1], i]).filter(c => !f.includes(c[2])).sort((a, b) => D(a[0], a[1]) - D(b[0], b[1])); return L[0] ? { x: L[0][0], z: L[0][1] } : { x: WX, z: 0 }; } const f = raid?.L.find(e => !e.dead); return f ? { x: f.x, z: f.z } : { x: WX, z: 2.6 }; };
function startRaid() { raid = { L: [], w: 1 }; wave([[-1.4, 5.2], [1.4, 5.2], [0, 5.6]], 6); C.Snd.sfx('rank'); C.banner('ดักจับในโกดัง', 'สลัดสามคนย่องเข้ามา ประตูถูกปิดตามหลัง'); }
function wave(P, hits, lord) { P.forEach(([x, z], i) => { const f = C.foe(lord && !i ? 'nightbow' : 'nightblade', [WX + x, z], .15, lord && !i ? hits * 2 : hits, .034, lord && !i ? 'นายท้ายเรือสลัด' : 'สลัดย่องเบา'); f.court = 1; f.stun = .7 + i * .25; C.puff(f.x, .7, f.z); raid.L.push(f); }); }
export function tick(dt) {
  busy -= dt; if (!sky || W.id !== 'port') return; const t = C.now, r = inside(), f = C.ps.quests.q61?.f || [], a = on('q61'), spin = (m, v) => { if (!m) return; m.visible = !!v; if (v) { m.position.y = m.userData.y + Math.sin(t * 2.4) * .12; m.rotation.y = t * 1.6; } };
  for (const q of ROOMS) spin(marks[q.k], !r && D(...q.out) < 34); CLUE.forEach((_, i) => spin(marks['c' + i], a && r?.k === 'ware' && !f.includes(i))); spin(marks.raid, on('q62') && r?.k === 'ware' && !raid); sky.color.set('#141c30').lerp(DAYC, 1 - NIGHT.k);
  if (raid) { if (C.dead || !on('q62') || r?.k !== 'ware') { for (const e of raid.L) if (!e.dead) { e.dead = 1; e.re = 1e9; C.gone(e, 0); } raid = null; return; } if (raid.L.every(e => e.dead)) { if (raid.w === 1) { raid.w = 2; C.banner('ยังไม่หมด', 'นายท้ายเรือถือธนูเข้ามาเอง'); wave([[0, 5.4], [-2.2, 5.2], [2.2, 5.2]], 7, 1); } else { raid = null; C.Snd.sfx('crit'); C.after(1.2, () => { if (on('q62')) step1('q62', 'สลัดในโกดัง'); }); } } }
}
const DAYC = new T.Color('#e8eef0');
// กล้องในห้อง: ถอยเลยผนังได้เล็กน้อย เพราะผนังเห็นจากด้านในด้านเดียว
export function clampCam(c) { const r = inside(), u = roomU.value; if (!r) { u.w = -1e9; return; } const m = 3.4, a = r.L / 2, b = r.D / 2, dx = c.x - r.x, dz = c.z - r.z, e = .92; c.x = r.x + Math.max(-a - m, Math.min(a + m, dx)); c.z = r.z + Math.max(-b - m, Math.min(b + m, dz)); c.y = Math.min(r.H - .75, c.y); // กล้องอยู่นอกผนังด้านไหน ตัดของที่ชิดผนังด้านนั้นออกไม่ให้บัง
  u.set(dx < -a + .2 ? r.x - a + e : -1e8, dx > a - .2 ? r.x + a - e : 1e8, dz < -b + .2 ? r.z - b + e : -1e8, dz > b - .2 ? r.z + b - 1.5 : 1e8); }
export const state = () => ({ raid });
export const off = () => { roomU.value.w = -1e9; };

// พิธีพระราชทานเครื่องยศ และขบวนเสด็จในเขตพระราชฐาน
import * as T from 'three';
import { arm } from './humans.js';
import { human, beast, neckSeat } from './actors.js';
import { gripAt } from './motion.js';
import { QUESTS, RANKS } from './data.js';
import * as S from './state.js';
let C, cast = [], cine = null, pro = null, marks = {}, capE = null; export const init = c => { C = c; };
const Q = id => QUESTS.find(q => q.id === id), on = id => C.ps?.quests[id] && !S.ready(C.ps, Q(id)), D = (x, z) => Math.hypot(x - C.pos.x, z - C.pos.z), nf = v => Math.floor(v).toLocaleString('th-TH');
const SPOT = [0, -4.5], START = [0, 50]; export const pending = () => { const r = S.stats(C.ps).rank; return r >= 2 && r > (C.ps.rite || 1) ? r : 0; };
export const busy = () => !!cine, filming = () => !!cine;
const mark = (x, z, up, col = '#ffd24a') => { const m = new T.Mesh(new T.OctahedronGeometry(.2).scale(1, 1.5, 1), new T.MeshBasicMaterial({ color: col, transparent: true, opacity: .92, fog: false })); m.position.set(x, C.W.height(x, z) + up, z); m.userData.y = m.position.y; m.visible = false; C.W.g.add(m); return m; };
export function zone(id) { cast = []; cine = null; pro = null; marks = {}; caption(); if (id !== 'palace') return; marks.rite = mark(...SPOT, 2.4); marks.pro = mark(...START, 2.4, '#8fb8ff'); for (const [n, x, z, a] of [['rthrone', 0, -15.6, 0], ['rcarpet', 0, -6, 0], ['rcarpet', 0, -12, 0]]) { const o = arm(n); if (!o) continue; o.position.set(x, C.W.height(x, z) + .01, z); o.receiveShadow = true; C.W.g.add(o); } C.W.solids.push({ x: 0, z: -15.8, w: 1.9, d: 1.6, c: 1, s: 0, R: 2.5 }); }
export const goal = () => pro ? { x: pro.x, z: pro.z } : { x: START[0], z: START[1] };
export function near(bd) { if (C.W?.id !== 'palace' || cine || pro) return null; const J = (a, p, hint) => { const d = D(...p); return d < Math.min(bd, 2.6) ? { job: { k: 'rite', a }, hint, d } : null; }; return pending() && J('rite', SPOT, `เข้าพิธีรับเครื่องยศ${RANKS[pending()].name}`) || on('q70') && J('pro', START, 'เข้าประจำขบวน'); }
export function use(j) { if (C.ps.mount) C.setMount(null); if (j.a === 'rite') startRite(); else startPro(); }
// ---------- คนประกอบฉาก ----------
function add(look, x, z, o = {}) { const h = o.obj || human({ look, wep: o.wep || '', wt: o.wt ?? 3, seed: o.seed ?? .11 + cast.length * .083 }), n = { o: h, x, z, deco: 1, rite: 1, st: { act: o.act, t: cast.length * 1.3, mv: 0, ph: cast.length, atk: -1, wep: o.wep || '' }, ...o.n }; h.position.set(x, C.W.height(x, z) + (o.y || 0), z); h.rotation.y = o.a ?? 0; C.scene.add(h); C.npcs.push(n); cast.push(n); if (o.hold) { const q = arm(o.hold); if (q) { n.pole = q; q.position.set(...(o.at || [.02, 1.15, .36])); h.add(q); n.hk = o.hold; if (o.hold !== 'rdrum') { for (const w of h.userData.w || []) w.visible = false; } } } return n; }
function clear() { for (const n of cast) { const i = C.npcs.indexOf(n); if (i >= 0) C.npcs.splice(i, 1); n.o.removeFromParent(); n.o.traverse(q => { if (q.isSkinnedMesh) { q.geometry.dispose(); q.skeleton?.dispose?.(); } }); } cast = []; }
const A = new T.Vector3(), B = new T.Vector3(), UP = new T.Vector3(0, 1, 0);
// จับด้ามร่ม ธง และตีกลอง: ทำหลังท่าเดินทุกเฟรม
export function late() { for (const n of cast) { if (!n.pole || !n.o.visible) continue; const u = n.o.userData; if (!u.grip) continue; if (n.hk === 'rdrum') { const t = C.now * (n.fast ? 5.2 : 3.1) + n.x, a = Math.max(0, Math.sin(t)), b = Math.max(0, Math.sin(t + 2.1)); gripAt(u, 'R', A.set(n.pole.position.x - .33 - a * .16, n.pole.position.y + .03 + a * .10, n.pole.position.z + .02), B.set(0, -.3, 1).normalize(), .9); gripAt(u, 'L', A.set(n.pole.position.x + .33 + b * .16, n.pole.position.y + .03 + b * .10, n.pole.position.z + .02), B.set(0, -.3, 1).normalize(), .9); continue; } n.pole.rotation.z = Math.sin(C.now * 1.7 + n.x * 3) * .025; const p = n.pole.position; gripAt(u, 'R', A.set(p.x, p.y + .16, p.z), UP, 1); gripAt(u, 'L', A.set(p.x, p.y - .12, p.z), UP, 1); } }
// ---------- พิธี ----------
function caption(a = '', b = '') { if (!capE) { capE = document.createElement('div'); capE.id = 'cine'; capE.innerHTML = '<i></i><div><b></b><p></p><small>กด Space หรือแตะเพื่อข้าม</small></div><i></i>'; const s = document.createElement('style'); s.textContent = '#cine{position:fixed;inset:0;z-index:25;display:flex;flex-direction:column;justify-content:space-between}#cine[hidden]{display:none}#cine>i{height:9vh;background:#050302;animation:cb .7s both}#cine>i:last-child{height:4vh}#cine>div{margin-top:auto;padding:0 6vw 3.6vh;text-align:center;color:#ffeed0;text-shadow:0 2px 10px #000,0 0 3px #000}#cine b{display:block;font-size:clamp(20px,2.6vw,34px);color:#ffd88a}#cine p{margin:.3em auto;max-width:46em;font-size:clamp(15px,1.5vw,20px);line-height:1.6}#cine small{opacity:.7}@keyframes cb{from{opacity:0}}body.cine #hud{opacity:0;pointer-events:none}'; document.head.append(s); document.body.append(capE); capE.onclick = () => skip(); } const show = !!(a || b); capE.hidden = !show; document.body.classList.toggle('cine', show); if (!show) return; capE.querySelector('b').textContent = a; capE.querySelector('p').textContent = b; }
function startRite() {
  const r = pending(), nm = C.ps.name, X = [-1, 1]; clear(); for (const s of X) { for (let i = 0; i < 5; i++) add(['court', 'phra', 'lady', 'court', 'lady2'][(i + (s > 0 ? 1 : 0)) % 5], s * (2.5 + .15 * (i % 2)), -4.2 - i * 1.55, { act: 'krab', a: -s * Math.PI / 2, y: 0 }); add('guard', s * 3.6, -1.6, { wep: 'spear', wt: 5, a: -s * Math.PI / 2 }); add('guard', s * 3.6, -12.6, { wep: 'spear', wt: 5, a: -s * .5 }); add('rear', s * 4.2, -10.4, { hold: 'rdrum', at: [0, .98, .30], a: -s * 1.1 }); add('signal', s * 1.7, -13.6, { hold: 'rparasol', at: [.05, 1.12, .34], a: 0 }); }
  const oy = C.npcs.find(n => n.id === 'chamberlain'); cine = { r, t: 0, s: -1, oy, oh: oy && [oy.x, oy.z, oy.o.rotation.y, oy.st.act], tray: arm('rtray'), fly: 0 }; if (oy) { oy.x = 0; oy.z = -11.2; oy.deco = 1; oy.o.position.set(0, C.W.height(0, -11.2), -11.2); oy.o.rotation.y = 0; oy.st.act = 'offer'; }
  if (cine.tray) { cine.tray.scale.setScalar(1.1); C.scene.add(cine.tray); } C.stow(true); C.pos.set(0, C.W.height(0, 1.5), 1.5); C.face(Math.PI); C.Snd.sfx('rank');
  cine.shot = [[4.4, 'พระราชพิธีพระราชทานเครื่องยศ', 'ขุนนางนั่งเรียงสองข้างพรมแดง กลองชนะตีรับเป็นจังหวะเดียว'], [4.6, 'ใบบอกความชอบ', `ออกญาวังอ่านชื่อ “${nm}” ช้าและชัด เสียงก้องถึงประตูวัง`], [4.4, `เครื่องยศชั้น${RANKS[r].name}`, 'พานทองถูกยกลงมาจากแท่น หนักกว่าที่คิด'], [5.0, `${RANKS[r].name}${nm}`, `ศักดินา ${nf(C.ps.sakdina)} นับแต่วันนี้ ขุนนางทั้งลานรู้จักชื่อนี้`]];
}
const tick0 = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
function endRite() {
  const c = cine; if (!c) return; cine = null; caption(); clear(); c.tray?.removeFromParent(); C.stow(false); C.pose(null); if (c.oy) { c.oy.deco = 0; [c.oy.x, c.oy.z] = c.oh; c.oy.o.position.set(c.oh[0], C.W.height(c.oh[0], c.oh[1]), c.oh[1]); c.oy.o.rotation.y = c.oh[2]; c.oy.st.act = c.oh[3]; } C.pos.set(0, C.W.height(0, -7), -7); C.face(0);
  const r = c.r, coin = [0, 0, 300, 700, 1200, 2000, 4000, 8000][r], n = r - (C.ps.rite || 1); C.ps.rite = r; C.ps.coin += coin; S.addItem(C.ps, 'potion', 3); C.refresh(); C.ps.hp = S.stats(C.ps).maxHp; S.save(C.ps); C.hud(); C.Snd.sfx('quest'); C.ring(0, C.pos.y, -7, 6, '#ffcf60', 1.1); C.sparks(0, C.pos.y + 1, -7, '#ffd870', 40, 8); C.banner(`ได้รับเครื่องยศ${RANKS[r].name}`, `เลือดเพิ่ม ${n * 2}% โจมตีเพิ่ม ${(n * 1.5).toFixed(1).replace('.0', '')}% ถาวร และเงิน ${nf(coin)} เบี้ย`);
}
export function skip() { if (cine && cine.t > .8) { cine.t = 99; } }
const cp = new T.Vector3(), cl = new T.Vector3();
export function cam(c, dt) {
  const s = cine, t = s.t, y0 = C.W.height(0, -8), k = s.s, L = (a, b, e) => cp.set(...a).lerp(cl.set(...b), e), P = C.pos; let F;
  if (k <= 0) { L([7.5, 7.4, 9], [2.6, 3.0, 5.6], tick0(t, 0, 4.4)); F = [0, 1.5, -7]; } else if (k === 1) { L([-3.4, 1.9, -8.2], [-2.2, 1.75, -7.4], tick0(t, 4.4, 9)); F = [.3, 1.35, -11.2]; } else if (k === 2) { L([1.5, 1.5, -6.6], [.95, 1.45, -7.1], tick0(t, 9, 13.4)); F = [-.05, 1.05, -9.2]; } else { L([-1.6, 1.4, -12.2], [-4.6, 5.6, -14.2], tick0(t, 13.6, 18.4)); F = [0, 1.1, -7.6]; }
  c.position.copy(cp); c.position.y += y0; c.lookAt(F[0], F[1] + y0, F[2]);
}
function rite(dt) {
  const s = cine; s.t += dt; let a = 0, k = 0; for (; k < s.shot.length && s.t >= a + s.shot[k][0]; k++) a += s.shot[k][0]; if (k >= s.shot.length) return endRite(); if (k !== s.s) { s.s = k; caption(s.shot[k][1], s.shot[k][2]); C.Snd.sfx(k === 3 ? 'crit' : 'stomp'); }
  const z = 1.5 - 9.9 * Math.min(1, s.t / 7.4), w = s.t < 7.4; C.pos.set(0, C.W.height(0, z), z); C.pose(w ? null : 'krab', w ? .37 : 0, dt); C.face(Math.PI, 1);
  if ((s.b = (s.b || 0) - dt) < 0) { s.b = 1.0; C.Snd.sfx('stomp', undefined, undefined, .4); }
  if (s.tray) { const y = C.W.height(0, -10), u = tick0(s.t, 10.2, 12.4); s.tray.position.set(0, y + 1.16 - .40 * u, -10.78 + 1.72 * u); s.tray.rotation.y = .4; if (s.oy) s.oy.st.act = u > .3 ? 'krabwai' : 'offer'; if (s.t > 12.4 && !s.fly) { s.fly = 1; C.sparks(0, y + 1.2, -9, '#ffe08a', 34, 5); C.Snd.sfx('coin'); } }
}
// ---------- ขบวนเสด็จ ----------
const FORM = [[-1.5, 13], [1.5, 13], [-1.5, 10.8, 'd'], [1.5, 10.8, 'd'], [-1.5, 8.9, 'd'], [1.5, 8.9, 'd'], [-1.7, 6.8, 'g'], [1.7, 6.8, 'g'], [-1.7, 5, 'g'], [1.7, 5, 'g'], [-1.85, .9, 'p'], [1.85, .9, 'p'], [-1.85, -1.3, 'p'], [1.85, -1.3, 'p'], [-1.0, -5, 'c'], [1.0, -5, 'c'], [-1.0, -6.8, 'l'], [1.0, -6.8, 'l'], [-1.6, -8.6, 'g'], [1.6, -8.6, 'g']];
const HALT = [[33, 3, 6, 0], [19, 4, 6, 1]], V = 1.25, Z0 = 44, Z1 = 9;
function startPro() {
  clear(); pro = { x: 0, z: Z0, v: 0, ph: 'go', n: 0, far: 0, L: [], beat: 0 }; const el = beast('elephant', { royal: true }), md = human({ look: 'mahout' }); pro.el = add('', 0, Z0, { obj: el, a: Math.PI, n: { el: 1 } }); pro.md = md; pro.mst = { t: 0, mv: 0, ph: 0, atk: -1, ride: true, wide: true, wep: '' }; C.scene.add(md);
  for (const [x, d, k] of FORM) { const o = k === 'd' ? { hold: 'rdrum', at: [0, .98, .30] } : k === 'p' ? { hold: 'rparasol', at: [-Math.sign(x) * .1, 1.18, .34] } : k === 'g' ? { wep: 'spear', wt: 5 } : k ? {} : { hold: 'rbanner', at: [.04, 1.15, .36] }; add({ d: 'rear', p: 'signal', g: 'guard', c: 'court', l: 'lady' }[k] || 'guard', x, Z0 - d, { ...o, a: Math.PI, n: { fx: x, fd: d } }); }
  ['villagerM', 'granny', 'villagerF', 'crafter', 'seller2', 'farmer2', 'villagerF', 'villagerM', 'boy', 'granny'].forEach((k, i) => { const s = i % 2 ? 1 : -1, z = [45, 35, 21, 16, 7][i >> 1]; add(k, s * 6.4, z, { a: -s * Math.PI / 2, act: 'krab', n: { crowd: 1 } }); });
  C.Snd.sfx('rank'); C.Snd.sfx('elephant'); C.banner('ขบวนเสด็จเคลื่อนแล้ว', 'เดินข้างช้างพระที่นั่ง อย่าให้ห่างเกิน 14 เมตร');
}
function endPro() { if (!pro) return; for (const f of pro.L) if (!f.dead) { f.dead = 1; f.re = 1e9; C.gone(f, 0); } pro.md?.removeFromParent(); pro = null; C.bar(false); clear(); }
function ambush([z, n, hits, lord]) { pro.ph = 'fight'; pro.L = []; C.banner(lord ? 'มันมากันอีก' : 'มีคนบุกขบวน', lord ? 'หัวหน้ากระโดดออกจากพุ่มไม้ มุ่งมาที่ช้าง' : 'คนชุดดำพุ่งออกจากหลังพุ่มไม้สองข้างทาง'); C.Snd.sfx('dash'); for (let i = 0; i < n; i++) { const s = i % 2 ? 1 : -1, f = C.foe(lord && !i ? 'spylord' : 'nightblade', [s * (8.4 + (i >> 1)), pro.z - 5 + i * 2.2], .2, lord && !i ? 16 : hits, .032, lord && !i ? 'หัวหน้าคนชุดดำ' : 'คนชุดดำ'); f.court = 1; f.stun = .5 + i * .2; C.puff(f.x, C.W.height(f.x, f.z) + .7, f.z); pro.L.push(f); } }
function march(dt) {
  const p = pro; if (!on('q70')) return endPro(); if (C.dead) { C.bar(false); return endPro(); } const d = D(p.x, p.z), h = HALT[p.n];
  if (p.ph === 'go' && h && p.z <= h[0]) ambush(h); if (p.ph === 'fight' && p.L.every(f => f.dead)) { p.ph = 'go'; p.n++; C.banner('ปลอดภัยแล้ว', 'ขบวนเคลื่อนต่อ กลับเข้าประจำที่ข้างช้าง'); C.Snd.sfx('elephant'); }
  const go = p.ph === 'go' && d < 16; p.v += ((go ? V : 0) - p.v) * Math.min(1, dt * 1.6); p.z -= p.v * dt; p.far = d > 14 && p.ph === 'go' ? p.far + dt : Math.max(0, p.far - dt * 2); C.bar(true, p.far / 8, p.ph === 'fight' ? 'คุ้มกันช้างพระที่นั่ง' : d > 14 ? 'ห่างเกินไป กลับมาข้างช้าง' : `ถึงหน้าท้องพระโรงอีก ${Math.max(0, Math.round(p.z - Z1))} ม.`);
  if ((p.beat -= dt) < 0) { p.beat = p.v > .5 ? .98 : 1.9; C.Snd.sfx('stomp', p.x, p.z - 9, .8); }
  for (const n of cast) { const q = n.st; if (n.el) { n.x = p.x; n.z = p.z; q.mv = p.v / 5; q.ph += dt * p.v * .95; q.v = p.v; q.yaw = Math.PI; n.o.position.set(p.x, C.W.height(p.x, p.z), p.z); n.o.rotation.y = Math.PI; } else if (n.fd !== undefined) { n.x = n.fx; n.z = p.z - n.fd; q.mv = p.v < .1 ? 0 : p.v / 3.6; q.ph += dt * p.v * 2.05; q.fight = p.ph === 'fight' && q.wep; n.o.position.set(n.x, C.W.height(n.x, n.z), n.z); n.fast = p.ph === 'fight'; } }
  if (p.far > 8) { endPro(); C.Snd.sfx('deny'); return C.banner('ตกขบวน', 'กลับไปที่หน้าประตูวังแล้วเริ่มใหม่ได้'); } if (p.z <= Z1) { p.ph = 'end'; endPro(); C.Story.tell([['ช้างหยุดหน้าท้องพระโรง', 'เสียงกลองเงียบลงพร้อมกัน ชาวบ้านสองข้างทางยังไม่มีใครเงยหน้า'], ['คำที่ฝากมา', 'ออกญาวังเดินมาหาเจ้าแล้วพูดเบาๆ ว่า “ในม่านทรงถามชื่อเจ้า ข้าทูลไปแล้ว”']], () => { S.progress(C.ps, 'gather', 'ขบวนเสด็จ'); C.finish(Q('q70')); S.save(C.ps); C.hud(); }); }
}
const NS = new T.Vector3(); export function tick(dt) {
  if (C.W?.id !== 'palace') return; const t = C.now, spin = (m, v) => { if (!m) return; m.visible = !!v; if (v) { m.position.y = m.userData.y + Math.sin(t * 2.4) * .12; m.rotation.y = t * 1.6; } }; spin(marks.rite, pending() && !cine && !pro); spin(marks.pro, on('q70') && !pro && !cine); if (cine) rite(dt); if (pro) march(dt);
}
export function riders(dt, animate) { if (!pro?.md) return; const s = pro.mst; s.t += dt; animate(pro.md, s, dt); neckSeat(pro.el.o, NS); pro.md.position.copy(NS); pro.md.rotation.y = Math.PI; }
export const state = () => ({ cine, pro, cast });

// ทุ่งยุทธหัตถี: ทหารฝ่ายเรารบกับข้าศึก และศึกชนช้างกับแม่ทัพ
import * as T from 'three';
import { human, animate } from './actors.js';
import { collide } from './world.js';
let C, allies = [], ds = null, cd = 5, bar = null; export const init = c => { C = c; };
export const clash = () => ds?.k === 'clash' || ds?.k === 'toss', locked = () => clash(), state = () => ds && { k: ds.k, v: ds.v, t: ds.t, lv: ds.lv }, lev = () => clash() ? -(ds.lv || 0) : 0; // บวก = โดนงัด ลบ = เป็นฝ่ายงัด
const face = (b, dx, dz) => { const a = Math.atan2(dx, dz); b.yaw = a; C.yaw = a + Math.PI; return a; };
const gap = (b, a, D, want, s, dt) => { const n = (want - D) * Math.min(1, dt * 14), P = C.pos; b.x -= Math.sin(a) * (n * .5 + s); b.z -= Math.cos(a) * (n * .5 + s); P.x += Math.sin(a) * (n * .5 - s); P.z += Math.cos(a) * (n * .5 - s); };
const view = (a, dt) => { if (ds.vt > 1.3) return; ds.vt = (ds.vt || 0) + dt; const c = C.cs; if (!c) return; ds.sd ||= Math.sin(c.yaw - a) >= 0 ? 1 : -1; let d = a + ds.sd * 1.12 - c.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); c.yaw += d * Math.min(1, dt * 3.2); c.pitch += (.13 - c.pitch) * Math.min(1, dt * 3); }; // หันกล้องไปด้านข้างให้เห็นช้างทั้งสองเชือก
let HOME = 30, AI = 0;
export function zone(id) { // ทหารฝ่ายเราเรียงแถวหน้าค่าย
  for (const a of allies) { a.o.removeFromParent(); a.o.traverse(q => { if (q.isSkinnedMesh) { q.geometry.dispose(); q.skeleton.dispose(); } }); } allies = []; end(); cd = 5; if (id !== 'duel' && id !== 'warcamp') return; HOME = id === 'duel' ? 30 : 52;
  for (let i = 0; i < 11; i++) { const w = i % 3 === 2 ? 'dual' : 'spear', o = human({ look: 'guard', wep: w, wt: id === 'duel' ? 3 : 5, seed: .11 + i * .083 }), x = (i - 5) * 6.2, z = HOME - (i % 2) * 3; o.position.set(x, C.W.height(x, z), z); C.scene.add(o); allies.push({ o, x, z, hx: x, hz: z, hp: 6, yaw: Math.PI, st: { t: i, mv: 0, ph: 0, atk: -1, wep: w }, cd: Math.random() * 2, dead: 0, hit: 0 }); }
}
export function hurtAlly(a) { a.hp--; C.sparks(a.x, a.o.position.y + 1.2, a.z, '#ffb080', 5, 2.5); if (a.hp <= 0) { a.dead = 9 + Math.random() * 5; a.st.dead = 1; if (a.f) a.f.tg = null; a.f = null; } }
export function tick(dt) {
  for (const a of allies) {
    const q = a.st; q.t += dt; const D = Math.hypot(a.x - C.pos.x, a.z - C.pos.z); a.o.visible = D < 75 && !(a.dead && a.dead < 5); if (a.o.userData.mesh) a.o.userData.mesh.castShadow = D < 26;
    if (a.dead) { a.dead -= dt; if (a.dead <= 0) { a.dead = 0; a.hp = 6; q.dead = 0; a.o.userData.d = 0; a.x = a.hx; a.z = HOME + 14; a.o.traverse(e => { if (e.isBone && e.userData.p) { e.position.copy(e.userData.p); e.rotation.set(0, 0, 0); } }); } else { if (D < 50) animate(a.o, q, dt); continue; } }
    a.cd -= dt; let f = a.f; if (f && (f.dead || f.pl > 0 || Math.hypot(f.x - a.hx, f.z - a.hz) > 34)) { if (f.tg === a) f.tg = null; f = a.f = null; }
    if (!f && (a.look = (a.look || 0) - dt) < 0) { a.look = .6; let bd = 24; for (const e of C.foes) if (!e.dead && !e.d.boss && !(e.pl > 0) && (!e.tg || e.tg === a)) { const d = Math.hypot(e.x - a.x, e.z - a.z); if (d < bd && Math.hypot(e.x - a.hx, e.z - a.hz) < 32) { bd = d; f = e; } } if (f) { a.f = f; if (Math.hypot(f.x - C.pos.x, f.z - C.pos.z) > 5) f.tg = a; } }
    let tx = a.hx, tz = a.hz, stop = .8; if (f) { tx = f.x; tz = f.z; stop = f.d.r + 1.35; } const dx = tx - a.x, dz = tz - a.z, d = Math.hypot(dx, dz); let ty = f || d > stop ? Math.atan2(dx, dz) : Math.PI, v = 0;
    if (d > stop) { v = f ? 3.7 : Math.min(3, d); const e = { x: a.x + Math.sin(a.yaw) * v * dt, z: a.z + Math.cos(a.yaw) * v * dt }; for (const o of allies) if (o !== a && !o.dead) { const ax = e.x - o.x, az = e.z - o.z, l = Math.hypot(ax, az); if (l < 1 && l > .01) { e.x += ax / l * (1 - l) * .5; e.z += az / l * (1 - l) * .5; } } const bx = e.x, bz = e.z; collide(C.W, e, .4); if (Math.hypot(e.x - bx, e.z - bz) > .01) a.yaw += dt * 3; a.x = e.x; a.z = e.z; }
    else if (f && a.cd < 0 && q.atk < 0) { q.atk = 0; a.hit = 0; a.cd = 1.3 + Math.random(); }
    if (q.atk >= 0) { q.atk += dt / .75; if (!a.hit && q.atk > .5) { a.hit = 1; if (f && !f.dead) { f.hp = Math.max(f.d.hp * .12, f.hp - f.d.hp * .035); C.sparks(f.x, f.o.position.y + 1.2, f.z, '#ffe6b0', 5, 2.5); C.Snd.sfx('hit', f.x, f.z, .5); if (f.s === 'idle') { f.s = 'chase'; f.ag = 8; } } } if (q.atk >= 1) { q.atk = -1; q.alt = !q.alt; } }
    let dy = ty - a.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); a.yaw += dy * Math.min(1, dt * 8); q.mv = v / 3.4; q.ph += dt * v * 2.1; if (D < 60) animate(a.o, q, dt); a.o.position.set(a.x, C.W.height(a.x, a.z), a.z); a.o.rotation.y = a.yaw;
  }
  duel(dt);
}
// ---------- ชนช้าง ----------
const lane = (b, a, L) => { const m = new T.Mesh(new T.PlaneGeometry(4.2, L).rotateX(-Math.PI / 2).translate(0, 0, L / 2), new T.MeshBasicMaterial({ color: '#ff3a1a', transparent: true, opacity: .2, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide })); m.position.set(b.x, C.W.height(b.x, b.z) + .25, b.z); m.rotation.y = a; C.effect(m, 1.15, (k, o) => { o.material.opacity = .15 + .4 * k; }); };
function ui(on) { bar ||= document.querySelector('#clash'); if (bar) bar.hidden = !on; }
function end() { if (ds?.b) { ds.b.hold = 0; ds.b.st.v = undefined; ds.b.st.lev = 0; } ds = null; ui(false); }
export const push = () => { if (ds?.k === 'clash') { ds.v += 5.2; C.shake(.10); C.sparks((ds.b.x + C.pos.x) / 2, C.pos.y + 2.6, (ds.b.z + C.pos.z) / 2, '#ffe0a0', 6, 4); if (Math.random() < .3) C.Snd.sfx('hit'); } };
function duel(dt) {
  const b = C.foes.find(f => f.d.duel); if (!b || b.dead || C.dead) { if (ds) end(); return; } if (b.weak > 0) b.weak -= dt; cd -= dt; const P = C.pos, dx = P.x - b.x, dz = P.z - b.z, D = Math.hypot(dx, dz), put = () => { b.o.position.set(b.x, C.W.height(b.x, b.z), b.z); b.o.rotation.y = b.yaw; };
  if (!ds) { if (b.s === 'chase' && cd < 0 && D <= 9 && !b.at && !(b.stun > 0)) { ds = { k: 'back', b, t: 0 }; b.hold = 1; b.st.atk = -1; return; } if (b.s === 'chase' && cd < 0 && D > 7 && D < 26 && !b.at && !(b.stun > 0)) { ds = { k: 'warn', b, t: 0, a: Math.atan2(dx, dz) }; b.hold = 1; b.at = null; b.st.atk = -1; lane(b, ds.a, 24); C.Snd.sfx('elephant', b.x, b.z); C.log(C.ps.mount === 'elephant' ? 'แม่ทัพจะพุ่งชน ไสช้างเข้ารับ!' : 'แม่ทัพจะพุ่งชน หลบออกจากทาง!'); } return; }
  ds.t += dt; const q = b.st; q.v = { back: -4.2, warn: 0, run: 9, clash: 1.2 * (1 - Math.abs(ds.lv || 0)), toss: 0 }[ds.k];
  if (ds.k === 'back') { // ถอยตั้งหลักก่อนพุ่ง
    const a = Math.atan2(dx, dz); b.yaw += Math.atan2(Math.sin(a - b.yaw), Math.cos(a - b.yaw)) * Math.min(1, dt * 5); q.mv = .8; q.ph -= dt * 7; const e = { x: b.x - Math.sin(a) * 5 * dt, z: b.z - Math.cos(a) * 5 * dt }; collide(C.W, e, 1.6); b.x = e.x; b.z = e.z;
    if (D > 12 || ds.t > 2.2) { ds = { k: 'warn', b, t: 0, a }; lane(b, a, 24); C.Snd.sfx('elephant', b.x, b.z); C.log(C.ps.mount === 'elephant' ? 'แม่ทัพจะพุ่งชน ไสช้างเข้ารับ!' : 'แม่ทัพจะพุ่งชน หลบออกจากทาง!'); } }
  else if (ds.k === 'warn') { q.mv = 0; b.yaw += Math.atan2(Math.sin(ds.a - b.yaw), Math.cos(ds.a - b.yaw)) * Math.min(1, dt * 6); if (ds.t > 1.1) { ds.k = 'run'; ds.t = 0; C.Snd.sfx('elephant', b.x, b.z); } }
  else if (ds.k === 'run') { b.yaw = ds.a; q.mv = 1.2; q.ph += dt * 13; const e = { x: b.x + Math.sin(ds.a) * 17 * dt, z: b.z + Math.cos(ds.a) * 17 * dt }; collide(C.W, e, 1.6); b.x = e.x; b.z = e.z; if ((ds.p = (ds.p || 0) - dt) < 0) { ds.p = .12; C.puff(b.x, C.W.height(b.x, b.z) + .4, b.z); C.Snd.sfx('stomp', b.x, b.z); }
    if (D < (C.ps.mount === 'elephant' ? 4.8 : 2.9)) { C.shake(.7); if (C.ps.mount === 'elephant') { ds.k = 'clash'; ds.t = 0; ds.v = 50; C.Snd.sfx('block'); C.Snd.sfx('stomp'); C.Snd.sfx('elephant'); C.banner('ชนช้าง!', 'กดโจมตีรัว ๆ ดันช้างข้าศึก'); ui(true); C.ring(b.x, P.y, b.z, 7, '#ffd070'); } else { C.hurt(b.d.atk * 2.1, b); C.knock(Math.sin(ds.a) * 14, Math.cos(ds.a) * 14); end(); cd = 9; } return; }
    if (ds.t > 1.35) { b.stun = 1.6; end(); cd = 8; } }
  else if (ds.k === 'clash') { // ฝ่ายเสียเปรียบโดนงัดจนขาหน้าลอย
    ds.v -= (12 + ds.t * 2.2) * dt; const adv = (ds.v - 50) / 50, w = Math.min(1, Math.max(0, (Math.abs(adv) - .08) / .72)); ds.lv = Math.sign(adv) * w * .86; q.lev = ds.lv || .001; q.mv = .3 * (1 - w); q.ph += dt * 5; q.atk = w > .05 ? -1 : .35 + Math.sin(ds.t * 9) * .12;
    const a = face(b, dx, dz), s = (ds.v - 50) * .022 * dt; gap(b, a, D, 5.4 - w * .55, s, dt); C.shake(.05); if (w > .5 && !ds.cry) { ds.cry = 1; C.Snd.sfx('elephant', b.x, b.z); } if (w < .3) ds.cry = 0; if ((ds.p = (ds.p || 0) - dt) < 0) { ds.p = .3; const o = adv > 0 ? P : b, sg = adv > 0 ? -1 : 1; C.puff(o.x + Math.sin(a) * sg * -1.2, C.W.height(o.x, o.z) + .3, o.z + Math.cos(a) * sg * -1.2); }
    if (bar) bar.querySelector('i').style.transform = `scaleX(${Math.max(0, Math.min(1, ds.v / 100))})`; view(a, dt);
    const win = ds.v >= 100 || ds.t > 9 && ds.v > 50; if (win || ds.v <= 0 || ds.t > 9) { ds.k = 'toss'; ds.t = 0; ds.win = win; ui(false); C.Snd.sfx('elephant', b.x, b.z); C.Snd.sfx('block'); C.shake(.5); C.banner(win ? 'งัดลอย!' : 'โดนงัด!', win ? 'ช้างข้าศึกขาหน้าลอยเสียหลัก' : 'ช้างเสียหลัก จับให้มั่น'); C.sparks((b.x + P.x) / 2, P.y + 3, (b.z + P.z) / 2, '#ffd870', 30, 8); } }
  else if (ds.k === 'toss') { // งัดสุดตัว แล้วขาหน้ากระแทกพื้น
    const a = face(b, dx, dz), g = ds.win ? 1 : -1, UP = .85, DN = 1.2; q.atk = -1; q.mv = 0; q.lev = ds.lv = ds.t < UP ? g * (.86 + .24 * Math.sin(Math.min(1, ds.t / UP) * Math.PI / 2)) : 0; gap(b, a, D, ds.t < UP ? 4.9 : 5.6, g * dt * (ds.t < UP ? 1.1 : 2.2), dt); view(a, dt);
    if (ds.t > DN) { const o = ds.win ? b : P, fx = o.x + Math.sin(a) * g * 1.7, fz = o.z + Math.cos(a) * g * 1.7, y = C.W.height(fx, fz); C.Snd.sfx('stomp'); C.ring(fx, y + .1, fz, 6, '#e8c890'); for (let i = 0; i < 7; i++) C.puff(fx + Math.random() * 3 - 1.5, y + .3, fz + Math.random() * 3 - 1.5); C.shake(.8);
      if (ds.win) { b.stun = 5; b.weak = 5; C.banner('ชนชนะ!', 'ช้างข้าศึกเสียหลัก ฟันได้เต็มแรง 5 วินาที'); C.Snd.sfx('quest'); C.hitRaw(b, b.d.hp * .10); C.sparks(b.x, P.y + 3, b.z, '#ffd870', 50, 10); b.x -= Math.sin(a) * 1.5; b.z -= Math.cos(a) * 1.5; put(); end(); cd = 11; }
      else { C.hurt(b.d.atk * 2.0, b); C.banner('เสียหลัก!', 'ตั้งช้างใหม่แล้วเข้ารับอีกครั้ง'); C.knock(Math.sin(a) * 13, Math.cos(a) * 13); end(); cd = 9; } return; } }
  animate(b.o, q, dt); put();
}

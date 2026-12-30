// ท่าเรือสำเภา: เรือพายของผู้เล่น เรือสัญจร โคมกลางคืน
import * as T from 'three';
import { arm } from './humans.js';
import { collide } from './world.js';
import { NIGHT } from './env.js';
import { gripAt } from './motion.js';
let C, B = null, riding = false, pad = null, glow = null, near_ = 0; export const init = c => { C = c; };
export const riding_ = () => riding;
const wet = (x, z, r = .95) => { const w = C.W.water; return w(x, z) && w(x + r, z) && w(x - r, z) && w(x, z + r) && w(x, z - r); };
const hide = h => { const u = C.me?.userData; if (u) for (const w of [...u.w || [], ...u.prop || []]) w.visible = !h; };
export function zone(id) {
  if (riding) off(); riding = false; for (const o of [B?.o, pad]) o?.removeFromParent(); B = pad = null; lights(); if (id !== 'port') return; const o = arm('rowboat') || new T.Group(), d = C.W.docks[0]; B = { o, x: d.x, z: d.z, yaw: d.a, v: 0, ph: 0, cd: 0 }; C.scene.add(o); dry(o, 'rowboat'); pad = arm('p_paddle'); if (pad) { o.add(pad); pad.position.set(.35, .1, 0); pad.rotation.z = Math.PI / 2; }
  }
export function lights() {
  glow?.removeFromParent(); glow?.geometry.dispose(); glow = null; const L = C.W.glows || []; if (!L.length) return; const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(L.flatMap(p => p.slice(0, 3)), 3)); if (!dot) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), q = x.createRadialGradient(32, 32, 1, 32, 32, 32); q.addColorStop(0, '#ffffffcc'); q.addColorStop(.3, '#ffffff4a'); q.addColorStop(1, '#fff0'); x.fillStyle = q; x.fillRect(0, 0, 64, 64); dot = new T.CanvasTexture(c); }
  const cave = C.W.id === 'cave'; glow = new T.Points(g, new T.PointsMaterial({ map: dot, size: cave ? 3.4 : 1.5, color: cave ? '#3fb6e0' : '#ff5a1e', transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false })); glow.frustumCulled = false; C.scene.add(glow);
}
let dot = null;
export const glowTick = () => { if (glow) glow.material.opacity = C.W.id === 'cave' ? .30 + Math.sin(C.now * 1.7) * .06 : NIGHT.k * .8; };
function on() { riding = true; C.ps.mount && C.setMount(null); C.pos.set(B.x, -.3, B.z); C.yaw = B.yaw; hide(true); C.Snd.sfx('splash'); C.log('พายด้วยปุ่มเดิน กด Space เร่งฝีพาย กด E ริมฝั่งเพื่อขึ้นบก'); }
function off() { riding = false; const s = C.me?.userData.st; if (s) s.act = null; hide(false); if (pad) { pad.position.set(.35, .1, 0); pad.rotation.set(0, 0, Math.PI / 2); } }
function shore() { // จุดขึ้นฝั่งที่ใกล้ที่สุด
  for (let r = 1.7; r < 3.7; r += .4) for (let i = 0; i < 16; i++) { const a = B.yaw + Math.PI / 2 + i * Math.PI / 8 * (i % 2 ? 1 : -1), x = B.x + Math.sin(a) * r, z = B.z + Math.cos(a) * r; if (C.W.water(x, z)) continue; const p = { x, z }; collide(C.W, p, .4); if (Math.hypot(p.x - x, p.z - z) < .05) return p; } return null;
}
const dock = () => C.W.docks?.find(d => Math.hypot(d.lx - C.pos.x, d.lz - C.pos.z) < 3.2);
export function near() { if (!B || C.dead) return null; if (riding) { const s = shore(); return s && B.v < 5 ? { job: { k: 'boat', s }, hint: 'ขึ้นฝั่ง', d: 0 } : null; } const d = Math.hypot(B.x - C.pos.x, B.z - C.pos.z); if (d < 3.3) return { job: { k: 'boat' }, hint: 'ลงเรือพาย', d }; const q = dock(); return q ? { job: { k: 'boat', q }, hint: 'เรียกเรือพาย', d: 3 } : null; }
export function use(j) { if (j.s) { off(); C.pos.set(j.s.x, C.W.height(j.s.x, j.s.z), j.s.z); C.Snd.sfx('step'); return; } if (j.q) { B.x = j.q.x; B.z = j.q.z; B.yaw = j.q.a; B.v = 0; C.Snd.sfx('ui'); return; } if (C.haul) return C.log('วางหีบสินค้าก่อนลงเรือ'); on(); }
export function stroke() { if (B.cd > 0) return; B.cd = 1.6; B.v = Math.min(11, B.v + 4.5); C.Snd.sfx('dash'); C.sparks(B.x, -.4, B.z, '#dff4ff', 14, 4); }
export function row(dt, m) { // คืนตำแหน่งใหม่ของเรือ
  B.cd -= dt; if (m) { let d = Math.atan2(m[0], m[1]) - B.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); B.yaw += d * Math.min(1, dt * 2.1); const go = 6.4 * Math.max(.15, Math.cos(d)); B.v += (go - B.v) * Math.min(1, dt * (B.v > go ? .8 : 1.5)); } else B.v *= Math.exp(-dt * .9);
  const p = { x: B.x + Math.sin(B.yaw) * B.v * dt, z: B.z + Math.cos(B.yaw) * B.v * dt }; collide(C.W, p, .95); if (!wet(p.x, p.z)) { if (wet(p.x, B.z)) p.z = B.z; else if (wet(B.x, p.z)) p.x = B.x; else { p.x = B.x; p.z = B.z; } B.v *= Math.exp(-dt * 4); } B.x = p.x; B.z = p.z; C.yaw = B.yaw; return { x: p.x, z: p.z };
}
// สองมือกำด้ามพายจริง: มือขวาล่าง มือซ้ายบน
const HA = new T.Vector3(), HB = new T.Vector3(), HD = new T.Vector3();
export function hands() { if (!riding || !pad || !C.me?.userData.grip) return; const me = C.me; me.updateWorldMatrix(true, false); pad.updateWorldMatrix(true, false); me.worldToLocal(pad.localToWorld(HA.set(0, -.08, 0))); me.worldToLocal(pad.localToWorld(HB.set(0, .40, 0))); HD.copy(HB).sub(HA); gripAt(me.userData, 'R', HA, HD, 1); gripAt(me.userData, 'L', HB, HD, 1); }
// ฝากันน้ำล่องหน: ปิดผิวน้ำเฉพาะในท้องเรือ
const HULL = { boat1: [6.2, 1.45, .55, .62, .50, 2.4, -.24], boat2: [5.2, 1.45, .55, .62, .50, 2.4, -.24], warboat: [11.5, 1.9, .75, 1.55, .85, 3, -.32], rowboat: [4.8, 1.45, .52, .60, .44, 2.4, -.24], vboat1: [4.9, 1.55, .55, .55, .42, 2.4, -.24] }; HULL.vboat2 = HULL.vboat3 = HULL.vboat1; let capM = null; const caps = {};
export function dry(o, nm) {
  const h = HULL[nm]; if (!h) return; if (!caps[nm]) { const [L, W, D, sh, rk, p, y0] = h, Y = .10, ins = .022, v = [], ix = []; let n = 0; for (let i = 0; i <= 40; i++) { const u = -1 + i / 20, au = Math.abs(u), w = W / 2 * Math.max(.02, 1 - au ** p) ** .62, k = rk * au ** 2.6, g = D + sh * au ** 2.3, c = (Y - y0 - k - ins) / (g - k - ins); if (c <= 0 || c >= 1) continue; const cs = 1 - c ** (1 / .85), x = (w - ins) * Math.sqrt(1 - cs * cs) ** .82, z = u * L / 2 * (1 - .02 * (1 - cs)); v.push(-x, Y, z, x, Y, z); if (n) { const a = n * 2; ix.push(a - 2, a, a - 1, a - 1, a, a + 1); } n++; } const g = caps[nm] = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setIndex(ix); }
  capM ||= new T.MeshBasicMaterial({ colorWrite: false, depthWrite: true, transparent: true, side: T.DoubleSide }); const m = new T.Mesh(caps[nm], capM); m.renderOrder = .5; m.name = 'dry'; o.add(m);
}
export function tick(dt, m) {
  if (!B) return; const t = C.now; B.o.position.set(B.x, -.5 + Math.sin(t * 1.3) * .03, B.z); B.o.rotation.set(0, B.yaw, Math.sin(t * 1.1) * .03 + (riding ? Math.sin(B.ph) * .03 : 0));
  if (riding) { const s = C.me.userData.st; if (s) { s.act = 'row'; s.row = B.ph; } hide(true); B.ph += dt * (m ? 3.1 + B.v * .22 : .5); const k = Math.sin(B.ph), c = Math.cos(B.ph); if (pad) { pad.position.set(-.50, .82 + c * .04, -1.20 + k * .10); pad.rotation.set(-k * .40, 0, -(m ? .46 + c * .08 : .66)); } if (m && c > 0 && B.last <= 0) { C.Snd.sfx('row'); C.sparks(B.x - Math.cos(B.yaw) * .9, -.45, B.z + Math.sin(B.yaw) * .9, '#dff4ff', 5, 1.8); } B.last = c; if (B.v > 1.2 && (near_ -= dt) < 0) { near_ = .22; C.wake(B.x - Math.sin(B.yaw) * 2.1, B.z - Math.cos(B.yaw) * 2.1); } }
  for (const q of C.W.traffic) { q.z += q.v * dt; if (Math.abs(q.z) > 74) { q.z = -Math.sign(q.v) * 74; } const near = Math.hypot(q.x - B.x, q.z - B.z) < 4 && riding; const x = q.x + Math.sin(q.z * .05 + q.x) * (q.k ?? 1.1); if (near) q.z -= q.v * dt * .9; q.o.position.x = x; q.o.position.z = q.z; q.o.rotation.y = q.v > 0 ? 0 : Math.PI; q.s.x = x; q.s.z = q.z; const n = C.npcs.find(e => e.o.parent === q.o); if (n) { n.x = x; n.z = q.z; } }
}
// เป้าหมายอยู่คนละฝั่งน้ำ: ชี้ไปที่เรือก่อน
export function via(pt) { if (!B || riding || !pt) return pt; const side = x => x > 46 ? 1 : 0; if (pt.raft || side(pt.x) !== side(C.pos.x)) { const l = [{ x: B.x, z: B.z }, ...C.W.docks.map(d => ({ x: d.lx, z: d.lz }))].filter(e => side(e.x) === side(C.pos.x)).sort((a, b) => Math.hypot(a.x - C.pos.x, a.z - C.pos.z) - Math.hypot(b.x - C.pos.x, b.z - C.pos.z)); return l[0] || pt; } return pt; }
export const state = () => B;

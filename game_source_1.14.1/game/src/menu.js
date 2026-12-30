// ฉากหลังหน้าเมนู: ชายหนุ่มบนสะพานไม้ มองข้ามแม่น้ำไปยังปรางค์อยุธยายามอาทิตย์อัสดง
import * as T from 'three';
import { arm } from './humans.js';
import { TX } from './mesher.js';
let C, g = null, hid = [], boat = null, cam3 = { x: 0, y: 0, z: 0, k: 0 }, fly = null; export const M = { tod: 17.8, front: 0, shot: 0 };
export const init = c => { C = c; };
export const HERO = [44.4, .42, 32.3];
export function build() {
  drop(); const W = C.W; g = new T.Group(); C.scene.add(g); const put = (n, x, y, z, a, s) => { const o = arm(n); if (!o) return null; o.position.set(x, y, z); o.rotation.y = a; o.scale.setScalar(s); g.add(o); return o; };
  W.g.traverse(o => { if (o.isMesh && o.visible && (/^(kwall|kgate|kfort|kprasat|kchedi|kwihan|prang$|chedi$|pjunk|warboat|moor|deck4_)/.test(o.userData.arm || '') && (o.isInstancedMesh ? !/moor/.test(o.userData.arm) : o.position.x > 58))) { o.visible = false; hid.push(o); } }); for (const n of C.npcs) { if (n.o.visible) { n.o.visible = false; hid.push(n.o); } }
  W.g.traverse(o => { if (o.isMesh && o.visible && /boat/.test(o.userData.arm || '')) { o.visible = false; hid.push(o); } });
  const E = Math.PI / 2; put('prangr', 132, .1, 22, -E, 1.7); put('prangr', 114, .1, -1, -E, .8); put('prangr', 115, .1, 44, -E, .8); put('prangr', 150, .1, -8, -E, 1.0); put('prangr', 152, .1, 62, -E, .95); put('chedir', 124, .1, 72, -E, 1.9); put('chedir', 140, .1, -34, -E, 1.9); put('viharn', 121, .1, 56, .2, .9); put('viharn', 118, .1, -20, -.1, .9); put('sala', 106, .1, 20, -E, .85);
  if (TX.brick) { const t = new T.Texture(TX.brick); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(46, 1); t.colorSpace = T.SRGBColorSpace; t.needsUpdate = true; const m = new T.MeshStandardMaterial({ map: t, color: '#c9a08c', roughness: .95 }), w = (x, y, z, a, b, c) => { const q = new T.Mesh(new T.BoxGeometry(a, b, c), m); q.position.set(x, y, z); q.receiveShadow = q.castShadow = true; g.add(q); }; w(103, 1.0, 24, .9, 2.4, 170); w(103, 2.28, 24, 1.25, .22, 170); for (let z = -55; z < 108; z += 9.5) w(103, 1.35, z, 1.5, 2.9, 1.5); }
  for (const [x, z, a, s, n] of [[91, -6, -E, 1, 'house'], [92, 8, -E - .2, .95, 'house'], [90.5, 17, -E, .9, 'hut'], [92, 58, -E, 1, 'house'], [91, 70, -E + .15, 1, 'hut'], [66, 58, -E - .7, 1.05, 'house'], [74, 66, -E - .5, 1, 'hut'], [70, 2, -E + .5, 1, 'house'], [79, -5, -E + .3, .95, 'hut']]) put(n, x, -.62, z, a + Math.PI, s);
  for (const [n, x, z, a] of [['vboat1', 74, 14, .5], ['boat1', 70, 47, 1.9], ['vboat2', 82, 34, .3], ['boat1', 60, 9, .9], ['boat2', 50.6, 37.4, .5]]) put(n, x, -.5, z, a, 1);
  boat = put('boat1', 64, -.5, 24, .55, 1.12);
}
export function drop() { if (!g) return; C.scene.remove(g); g = null; for (const o of hid) o.visible = true; hid = []; }
// กล้อง: เมนูเห็นหลังตัวละคร เลือกอาวุธเห็นด้านหน้า
export function camera(cam, dt, t) {
  const [hx, hy, hz] = HERO, k = M.front, wide = cam.aspect > 1.2; cam3.k += (k - cam3.k) * Math.min(1, dt * 3.2); const e = cam3.k, s = e * e * (3 - 2 * e), a = innerWidth, sway = Math.sin(t * .22) * .05;
  const A = [hx - 5.9, hy + 1.62 + sway * .3, hz - (wide ? .6 : .15) + sway], L = [hx + 20, hy + 2.35, hz - (wide ? 6.2 : 1.0)], B = [hx + (wide ? 4.3 : 5.4), hy + 1.35, hz + (wide ? 1.1 : .2) + sway], Q = [hx, hy + (wide ? .95 : .45), hz + (wide ? 1.05 : 0)], mx = (p, q) => p.map((v, i) => v + (q[i] - v) * s);
  if (M.shot) { cam.position.set(40, 3.4, 31); cam.fov = 40; cam.updateProjectionMatrix(); cam.lookAt(104, 9.4, 16); return; } const p = mx(A, B); if (s > .02 && s < .98) p[2] -= Math.sin(s * Math.PI) * 3.2; cam.position.set(...p); cam.lookAt(...mx(L, Q)); const f = 36 - 2 * s; if (cam.fov !== f) { cam.fov = f; cam.updateProjectionMatrix(); }
}
export const heroYaw = t => Math.PI / 2 + Math.sin(t * .3) * .05 - .15 + (M.front ? .0 : 0);
export function tick(t) { if (boat) { boat.position.y = -.5 + Math.sin(t * .9) * .03; boat.rotation.z = Math.sin(t * .7) * .015; boat.position.z = 24 + Math.sin(t * .05) * 3; } }
export const group = () => g;

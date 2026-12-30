// ของที่อยู่ไกลใช้ลำดับสามเหลี่ยมชุดเบา (จุดชุดเดิม) สลับตามระยะจากกล้อง
import * as T from 'three';
import { lowOf } from './humans.js';
export const LOD = { on: true, n: 0 };
let list = [], made = new Map(), at = 0; const s = new T.Sphere();
const low = (o, k) => { const b = o.userData.g0, key = o.userData.arm + k; let g = made.get(key); if (!g) { g = new T.BufferGeometry(); for (const n in b.attributes) g.setAttribute(n, b.attributes[n]); g.setIndex(new T.BufferAttribute(lowOf(o.userData.arm)[k - 1], 1)); b.boundingSphere || b.computeBoundingSphere(); g.boundingSphere = b.boundingSphere; g.boundingBox = b.boundingBox; made.set(key, g); } return g; };
export function clear() { for (const o of list) o.geometry = o.userData.g0; for (const g of made.values()) g.dispose(); made.clear(); list = []; }
export function scan(root) { root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh && o.userData.arm && lowOf(o.userData.arm)) { o.userData.g0 = o.geometry; o.userData.lv = 0; list.push(o); } }); }
export function tick(cam, q, all) {
  if (!all && ++at % 12) return; const e = cam.position, f = Math.tan(cam.fov * Math.PI / 360) / .52 / q; LOD.n = 0;
  for (const o of list) { const u = o.userData; if (o.isInstancedMesh ? !o.boundingSphere : !u.g0.boundingSphere) o.isInstancedMesh ? o.computeBoundingSphere() : u.g0.computeBoundingSphere(); s.copy(o.isInstancedMesh ? o.boundingSphere : u.g0.boundingSphere).applyMatrix4(o.matrixWorld);
    const d = Math.max(0, s.center.distanceTo(e) - s.radius) * f, h = u.lv, lv = !LOD.on ? 0 : d > (h > 1 ? 88 : 95) ? 2 : d > (h > 0 ? 30 : 34) ? 1 : 0; if (lv) LOD.n++; if (lv !== h) { u.lv = lv; o.geometry = lv ? low(o, lv) : u.g0; } }
}

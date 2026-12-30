// ไม่วาดของที่กำแพงบังมิด หรือเล็กจนมองไม่เห็น ใช้กับฉากที่ประกาศแผ่นบัง (W.walls = [x0,z0,x1,z1,สูง])
import * as T from 'three';
export const CULL = { on: true, mirror: false, hid: 0 };
let walls = null, live = [], fr = 0, ex = 0, ey = 0, ez = 0, shadowF = null; const box = new T.Box3(), sph = new T.Sphere(), v = new T.Vector3();
export function setWalls(w, sun) { walls = w || null; shadowF = sun.shadow.getFrustum(); live = []; }
// เส้นตาถึงจุด ตัดแผ่นบังไหม และตัดต่ำกว่าสันกำแพงหรือเปล่า
const cut = (w, x, y, z) => { const ax = w[0], az = w[1], bx = w[2] - ax, bz = w[3] - az, dx = x - ex, dz = z - ez, d = dx * bz - dz * bx; if (Math.abs(d) < 1e-6) return false; const t = ((ax - ex) * bz - (az - ez) * bx) / d; if (t <= .001 || t >= .999) return false; const u = ((ax - ex) * dz - (az - ez) * dx) / d; return u >= 0 && u <= 1 && ey + (y - ey) * t < w[4]; };
export function eye(c, tx, ty, tz) { fr++; CULL.hid = 0; if (!walls) return; ex = c.position.x; ey = c.position.y; ez = c.position.z; live = walls.filter(w => !cut(w, tx, ty, tz)); } // แผ่นที่คั่นระหว่างกล้องกับตัวเรา ภาพจะเจาะช่องให้เห็น จึงไม่นับ
const hide = (x0, x1, y1, z0, z1) => { for (const w of live) if (cut(w, x0, y1, z0) && cut(w, x1, y1, z0) && cut(w, x0, y1, z1) && cut(w, x1, y1, z1)) return true; return false; };
function look(o) {
  const u = o.userData; let r, d;
  if (o.isInstancedMesh) { if (!u.cb) { o.computeBoundingBox(); u.cb = o.boundingBox.clone().applyMatrix4(o.matrixWorld); const g = o.geometry; g.boundingSphere || g.computeBoundingSphere(); let s = 0; const e = o.instanceMatrix.array; for (let i = 0; i < o.count; i++) s = Math.max(s, Math.hypot(e[i * 16], e[i * 16 + 1], e[i * 16 + 2]), Math.hypot(e[i * 16 + 4], e[i * 16 + 5], e[i * 16 + 6])); u.cr = g.boundingSphere.radius * s; } box.copy(u.cb); r = u.cr; d = box.distanceToPoint(v.set(ex, ey, ez)); }
  else { const s = o.boundingSphere || (o.geometry.boundingSphere || o.geometry.computeBoundingSphere(), o.geometry.boundingSphere); sph.copy(s).applyMatrix4(o.matrixWorld); r = sph.radius; const c = sph.center; box.min.set(c.x - r, c.y - r, c.z - r); box.max.set(c.x + r, c.y + r, c.z + r); d = Math.max(0, Math.hypot(c.x - ex, c.y - ey, c.z - ez) - r); }
  u.cs = d > .01 ? r / d : 9; return !hide(box.min.x, box.max.x, box.max.y, box.min.z, box.max.z);
}
export const seen = o => { const u = o.userData; if (u.cf !== fr) { u.cf = fr; u.cv = look(o); if (!u.cv) CULL.hid++; } return u.cv; };
const base = T.Frustum.prototype.intersectsObject;
T.Frustum.prototype.intersectsObject = function (o) {
  if (!base.call(this, o)) return false; if (!walls || !CULL.on || this === shadowF || !o.isMesh || o.layers.mask === 0) return true;
  if (!seen(o)) return false; const s = o.userData.cs; return CULL.mirror ? !o.userData.dry && !o.isSkinnedMesh && s > .06 : s > .0085;
};

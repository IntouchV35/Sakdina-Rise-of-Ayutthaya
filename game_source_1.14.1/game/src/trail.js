// รอยคมอาวุธ: แถบแสงลากตามโคนกับปลายใบจริงทุกเฟรม โผล่เฉพาะตอนใบเคลื่อนที่เร็ว
import * as T from 'three';
const SEG = 48, LIFE = .17, LEN = { dual: [.22, .82], spear: [.95, 1.45], club: [.55, 1.18], none: null }, all = new Map(), a = new T.Vector3(), b = new T.Vector3(); let mat = null;
function make(scene) {
  mat ||= new T.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide });
  const g = new T.BufferGeometry(), ix = []; g.setAttribute('position', new T.BufferAttribute(new Float32Array(SEG * 9), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('color', new T.BufferAttribute(new Float32Array(SEG * 9), 3).setUsage(T.DynamicDrawUsage)); for (let i = 0; i < SEG - 1; i++) { const p = i * 3; ix.push(p, p + 1, p + 3, p + 1, p + 4, p + 3, p + 1, p + 2, p + 4, p + 2, p + 5, p + 4); } g.setIndex(ix);
  const m = new T.Mesh(g, mat); m.frustumCulled = false; m.layers.set(1); m.renderOrder = 5; scene.add(m); return { m, p: [] };
}
const cr = (p0, p1, p2, p3, t, k) => { const x = p1[k], y = p2[k]; return .5 * (2 * x + (y - p0[k]) * t + (2 * p0[k] - 5 * x + 4 * y - p3[k]) * t * t + (3 * x - p0[k] - 3 * y + p3[k]) * t * t * t); };
export function trail(scene, o, wep, on, dt, col, k = 1) {
  const L = LEN[wep], W = o.userData.w; let E = all.get(o); if (!E) { if (!on || !L || !W) return; all.set(o, E = { t: [], idle: 0 }); }
  if (!L || !W) on = false; E.idle = on ? 0 : E.idle + dt;
  (W || []).forEach((w, i) => {
    const t = E.t[i] ||= make(scene); if (on && dt > 0) { w.updateWorldMatrix(true, false); a.set(0, L[0], 0).applyMatrix4(w.matrixWorld); b.set(0, L[1], 0).applyMatrix4(w.matrixWorld); const q = t.p[t.p.length - 1], sp = q ? Math.hypot(b.x - q[3], b.y - q[4], b.z - q[5]) / dt : 0; t.p.push([a.x, a.y, a.z, b.x, b.y, b.z, 0, sp > 60 ? 0 : Math.min(1, Math.max(0, (sp - 3.5) / 6))]); }
    for (const q of t.p) q[6] += dt; while (t.p.length && (t.p[0][6] > LIFE || t.p.length > 26)) t.p.shift();
    const P = t.p, n = P.length, pa = t.m.geometry.attributes.position, ca = t.m.geometry.attributes.color; t.m.visible = n > 2; if (n < 3) return;
    for (let s = 0; s < SEG; s++) { const f = s / (SEG - 1) * (n - 1), j = Math.min(n - 2, f | 0), u = f - j, p0 = P[Math.max(0, j - 1)], p1 = P[j], p2 = P[j + 1], p3 = P[Math.min(n - 1, j + 2)], v = k * (p1[7] + (p2[7] - p1[7]) * u) * Math.max(0, 1 - (p1[6] + (p2[6] - p1[6]) * u) / LIFE) ** 1.4 * Math.min(1, (SEG - 1 - s) / 3 + .25);
      for (let c = 0; c < 3; c++) { const x = cr(p0, p1, p2, p3, u, c), y = cr(p0, p1, p2, p3, u, c + 3), q = c === 0 ? col.r : c === 1 ? col.g : col.b; pa.array[s * 9 + c] = x; pa.array[s * 9 + 3 + c] = x + (y - x) * .72; pa.array[s * 9 + 6 + c] = y; ca.array[s * 9 + c] = 0; ca.array[s * 9 + 3 + c] = q * v * .34; ca.array[s * 9 + 6 + c] = q * v; } }
    pa.needsUpdate = ca.needsUpdate = true;
  });
  if (E.idle > .4) drop(o);
}
export function drop(o) { const E = all.get(o); if (!E) return; for (const t of E.t) if (t) { t.m.removeFromParent(); t.m.geometry.dispose(); } all.delete(o); }
export function clearTrails() { for (const o of [...all.keys()]) drop(o); }

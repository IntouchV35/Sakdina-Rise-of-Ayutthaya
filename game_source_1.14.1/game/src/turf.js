// ทุ่งหญ้าหนาแน่นรอบตัวผู้เล่น: กอหญ้าชุดเดียววนตามตัว เหยียบแล้วลู่ จางหายที่ขอบวง
import * as T from 'three';
import { GFX } from './env.js';
let C, I = null, F = null, N = 0, L = 54, B = null, cx, cz, at = 0, mask = null, mw = 0; const uP = { value: new T.Vector3() }, uR = { value: 27 }, m4 = new T.Matrix4(), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), p = new T.Vector3(), s = new T.Vector3(); export const init = c => { C = c; };
const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
function ok(x, z) { const i = Math.floor(x * 2) + mw / 2, j = Math.floor(z * 2) + mw / 2; if (i < 0 || j < 0 || i >= mw || j >= mw) return false; const k = j * mw + i; return (mask[k] ||= F.ok(x, z) ? 2 : 1) === 2; }
function put(i, force) {
  const x = B[i * 4] + L * Math.round((uP.value.x - B[i * 4]) / L), z = B[i * 4 + 1] + L * Math.round((uP.value.z - B[i * 4 + 1]) / L); if (!force && cx[i] === x && cz[i] === z) return false; cx[i] = x; cz[i] = z; const g = ok(x, z), k = g ? B[i * 4 + 2] : 0; p.set(x, g ? F.y(x, z) - .05 : -50, z); q.setFromAxisAngle(up, B[i * 4 + 3]); s.set(k, k * (.75 + rnd(i + 9e4) * .6), k); I.setMatrixAt(i, m4.compose(p, q, s)); return true;
}
export function zone() {
  I?.removeFromParent(); I?.dispose(); I?.material.dispose(); I = null; F = C.W.turf; N = F ? GFX.turf || 0 : 0; if (!N) return; mw = Math.ceil(C.W.Z.size * 2 + 40) * 2; mask = new Uint8Array(mw * mw); B = new Float32Array(N * 4); cx = new Float32Array(N).fill(1e9); cz = new Float32Array(N).fill(1e9);
  const mt = F.mat(), old = mt.onBeforeCompile; mt.onBeforeCompile = sh => { old(sh); sh.uniforms.uP = uP; sh.uniforms.uR = uR; sh.vertexShader = 'uniform vec3 uP;uniform float uR;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
{vec3 c=instanceMatrix[3].xyz;vec2 d=c.xz-uP.xz;float r=length(d);transformed*=smoothstep(uR,uR-7.,r);float b=smoothstep(1.1,.25,r)*step(abs(c.y-uP.y),1.2);transformed.y*=1.-b*.72;}`); }; mt.customProgramCacheKey = () => 'turf';
  I = new T.InstancedMesh(F.geo, mt, N); const c = new T.Color(); for (let i = 0; i < N; i++) { B[i * 4] = rnd(i) * L; B[i * 4 + 1] = rnd(i + 5e4) * L; B[i * 4 + 2] = .34 + rnd(i + 2e4) * .42; B[i * 4 + 3] = rnd(i + 7e4) * 6.28; const v = rnd(i + 3e4); I.setColorAt(i, v > .93 ? c.setHSL(.13, .35, .82) : c.setHSL(.20 + rnd(i + 6e4) * .07, .16, .70 + v * .28)); }
  I.frustumCulled = false; I.receiveShadow = true; I.layers.set(1); C.scene.add(I); at = -1; tick();
}
export function tick() {
  if (!I) return; uP.value.copy(C.pos); let n = 0; if (at < 0) { for (let i = 0; i < N; i++) put(i, 1); at = 0; n = 1; } else { const a0 = at, e = Math.min(N, at + Math.ceil(N / 8)); for (; at < e; at++) if (put(at)) n = 1; I.instanceMatrix.clearUpdateRanges(); if (n) I.instanceMatrix.addUpdateRange(a0 * 16, (e - a0) * 16); if (at >= N) at = 0; } if (n) I.instanceMatrix.needsUpdate = true;
}

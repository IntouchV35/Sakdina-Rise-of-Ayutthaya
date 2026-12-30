// น้ำสะท้อนเงา เปลวไฟ ประตูวาป หิ่งห้อย และเวลากลางวันกลางคืน
import * as T from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { TX, pic } from './mesher.js';
{ const k = 'lights_pars_begin', s = T.ShaderChunk[k], q = 'pow( lightDistance, decayExponent ), 0.01'; if (s.includes(q)) T.ShaderChunk[k] = s.replace(q, 'pow( lightDistance, decayExponent ), 1.7'); else console.warn('แสงใกล้'); } // แสงไฟไม่จ้าเกินจริงในระยะประชิด
// ลดงานต่อพิกเซล: ข้ามไฟที่ส่องไม่ถึง และผิวด้านอย่างใบไม้ (LEAFY) ไม่ต้องคิดแสงสะท้อนมันวาว
{ const C_ = T.ShaderChunk, sub = (k, a, b) => { if (C_[k].includes(a)) C_[k] = C_[k].replace(a, b); else console.warn('แพตช์แสง', k); };
  const s = C_.lights_fragment_begin, i = s.indexOf('getPointLightInfo( pointLight'), j = s.indexOf('RE_Direct( directLight', i); if (i > 0 && j > i) C_.lights_fragment_begin = s.slice(0, j) + 'if ( directLight.visible ) ' + s.slice(j); else console.warn('แพตช์แสง จุด');
  sub('lights_fragment_maps', '#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )', '#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular ) && ! defined( LEAFY )');
  sub('lights_physical_pars_fragment', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', '#ifndef LEAFY\n reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );\n#endif'); }
// เงานุ่ม: ลองอ่าน 5 จุดก่อน อยู่กลางแดดหรือกลางเงาทั้งหมดก็พอ ไม่ต้องอ่านครบ 16 และผิวที่หันหลังให้แสงไม่ต้องอ่านเลย
{ const C_ = T.ShaderChunk; let s = C_.shadowmap_pars_fragment; const i = s.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'), a = s.indexOf('shadow = (', i), e = s.indexOf('( 1.0 / 9.0 );', a); if (i > 0 && a > i && e > a) { const f = (x, y) => `texture2DCompare( shadowMap, uv + vec2( ${x}, ${y} ) * texelSize, shadowCoord.z )`; s = s.slice(0, a) + `float s5 = ${f('0.0', '0.0')} + ${f('-1.0', '-1.0')} + ${f('2.0', '-1.0')} + ${f('-1.0', '2.0')} + ${f('2.0', '2.0')};\n if ( s5 < 0.5 ) shadow = 0.0; else if ( s5 > 4.5 ) shadow = 1.0; else ` + s.slice(a); C_.shadowmap_pars_fragment = s; } else console.warn('แพตช์แสง เงา');
  const b = C_.lights_fragment_begin, k = b.indexOf('getDirectionalLightInfo( directionalLight'), q = 'directLight.visible && receiveShadow', j = b.indexOf(q, k); if (k > 0 && j > k) C_.lights_fragment_begin = b.slice(0, j) + q + ' && dot( geometryNormal, directLight.direction ) > 0.0' + b.slice(j + q.length); else console.warn('แพตช์แสง ทิศ'); }
import { CULL } from './cull.js';
export const PHASE = { shadow: false }; // เฟรมที่วาดเงาใหม่ จะไม่วาดภาพสะท้อนน้ำ สลับกันคนละเฟรม งานต่อเฟรมจะได้เท่ากัน
export const NIGHT = { k: 0 }, GFX = { refl: true, turf: 9000, ultra: 0 }; // k: 0 กลางวัน ถึง 1 กลางคืน
const C = h => new T.Color(h);
export const LIT = { top: C('#4a86c0'), hor: C('#f0cfa0'), sun: C('#fff'), d: new T.Vector3(0, 1, 0), lum: 1 }; // แสงปัจจุบัน ให้น้ำใช้ร่วม

// ---------- น้ำ ----------
// วงน้ำกระเพื่อม: เรือแล่น ปลาฮุบ
const RIP = [...Array(8)].map(() => new T.Vector4(0, 0, -99, 0)); let RT = 0, RN = 0;
export const ripple = (x, z, k = 1) => { RIP[RN].set(x, z, RT, k); RN = (RN + 1) % 8; };
export function makeWater(id, cx, len, ground, wind, w = 70) {
  if (!TX.water) return null; const sx = Math.round(w / 1.25 / (w > 100 ? 1.15 : 1)), sz = Math.round(len / 1.4), geo = new T.PlaneGeometry(w, len, sx, sz), p = geo.attributes.position, d = new Float32Array(p.count); for (let i = 0; i < p.count; i++) d[i] = -.52 - ground(p.getX(i) + cx, -p.getY(i)); geo.setAttribute('aD', new T.BufferAttribute(d, 1)); { const ix = geo.index.array, l = []; for (let i = 0; i < ix.length; i += 3) if (d[ix[i]] > 0 || d[ix[i + 1]] > 0 || d[ix[i + 2]] > 0) l.push(ix[i], ix[i + 1], ix[i + 2]); geo.setIndex(l); } // ผิวน้ำใต้ดินไม่ต้องวาด
  const m = new Reflector(geo, { textureWidth: 640, textureHeight: 360, multisample: 0, clipBias: .02, shader: { name: 'river', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, tW: { value: null }, t: { value: 0 }, top: { value: null }, hor: { value: null }, sun: { value: null }, sd: { value: null }, lum: { value: 1 }, uR: { value: 1 }, deep: { value: C(id === 'village' ? '#2f3a24' : id === 'japan' ? '#2c3a2c' : '#25382c') }, shal: { value: C(id === 'village' ? '#8a7f55' : '#6f7a56') }, fC: { value: C('#fff') }, fN: { value: 60 }, fF: { value: 300 } },
    vertexShader: 'uniform mat4 textureMatrix;attribute float aD;varying vec4 vU;varying vec3 vP;varying float vD,vZ;void main(){vD=aD;vU=textureMatrix*vec4(position,1.);vec4 q=modelMatrix*vec4(position,1.);vP=q.xyz;vec4 m=viewMatrix*q;vZ=-m.z;gl_Position=projectionMatrix*m;}',
    fragmentShader: `uniform sampler2D tDiffuse,tW;uniform vec4 rip[8];uniform float t,lum,uR,fN,fF;uniform vec3 top,hor,sun,sd,deep,shal,fC;varying vec4 vU;varying vec3 vP;varying float vD,vZ;
void main(){vec2 p=vP.xz;vec4 a=texture2D(tW,p*.105+t*vec2(.006,.026)),b=texture2D(tW,p.yx*.23+t*vec2(.041,-.017)),e=texture2D(tW,p*.037+t*vec2(-.004,.010));float far=1./(1.+vZ*.022),nr=smoothstep(34.,4.,vZ);vec4 g1=texture2D(tW,p*.61+t*vec2(-.05,.075)+a.rg*.05),g2=texture2D(tW,p.yx*1.13+t*vec2(.085,.04));vec2 s=((a.rg-.5)*.38+(b.rg-.5)*.42+(e.rg-.5)*.20+((g1.rg-.5)*.52+(g2.rg-.5)*.34)*nr)*far*.50;for(int i=0;i<8;i++){vec4 k=rip[i];if(k.w<=0.)continue;float ag=t-k.z;if(ag<0.||ag>3.2)continue;vec2 dv=p-k.xy;float d=length(dv)+1e-3,q=d-ag*.95;s+=dv/d*sin(q*17.)*exp(-q*q*9.)*exp(-ag*1.25)*k.w*.34;}
vec3 N=normalize(vec3(s.x,1.,-s.y)),V=normalize(cameraPosition-vP);float nv=max(dot(N,V),0.),f=.035+.965*pow(1.-nv,4.2);
vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 sky=mix(hor,top,pow(smoothstep(-.02,.75,R.y),.7));vec2 uv=vU.xy/vU.w+s*vec2(.16,.22);vec3 rf=mix(sky,texture2D(tDiffuse,clamp(uv,.002,.998)).rgb,uR);
float wv=(a.b+b.b)*.5,dp=max(vD,0.);vec3 body=mix(shal*.82,deep,smoothstep(.05,.95,dp))*lum*(.86+.28*wv);
vec3 H=normalize(V+sd);float sp=pow(max(dot(N,H),0.),420.)*2.6+pow(max(dot(N,H),0.),50.)*.09;
float sh=dp+(wv-.5)*.10+sin(t*.9+p.x*.6+p.y*.8)*.012,ed=smoothstep(.075,.045,sh)*smoothstep(.012,.035,sh)*smoothstep(.36,.60,g1.b);
vec3 c=mix(body,rf,clamp(f*1.05,0.,.94))+sun*sp+ed*.26*(hor*.6+sun*.25)*lum;
c=mix(c,fC,smoothstep(fN,fF,vZ));gl_FragColor=vec4(c,smoothstep(.0,.035,vD)*clamp(mix(.30,.95,smoothstep(.0,.62,dp))+f*.85,0.,1.));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` } });
  const u = m.material.uniforms; u.rip = { value: RIP }; u.tW.value = pic(TX.water); u.top.value = LIT.top; u.hor.value = LIT.hor; u.sun.value = LIT.sun; u.sd.value = LIT.d; m.material.transparent = true; m.material.depthWrite = false; m.rotation.x = -Math.PI / 2; m.position.set(cx, -.52, 0); m.frustumCulled = false; m.renderOrder = 1;
  // สะท้อนเฉพาะตอนมองเห็นผิวน้ำ ไกลมากก็อัปเดตห่างขึ้น ตัวละครในน้ำใช้โมเดลเบา (เลเยอร์ 2)
  m.camera?.layers.enable(2); const pts = []; for (let i = 0; i < p.count; i += 5) if (d[i] > .1) pts.push(new T.Vector3(p.getX(i) + cx, -.52, -p.getY(i))); const fr = new T.Frustum(), pm = new T.Matrix4(), sp = new T.Sphere(new T.Vector3(), 4.5), cp = new T.Vector3(), nearest = c => { fr.setFromProjectionMatrix(pm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); cp.setFromMatrixPosition(c.matrixWorld); let q = 1e9; for (const v of pts) { const l = v.distanceToSquared(cp); if (l < q) { sp.center.copy(v); if (fr.intersectsSphere(sp)) q = l; } } return Math.sqrt(q); };
  const rend = m.onBeforeRender; let n = 0, every = 1, last = 1e9; m.userData.stat = { n: 0 }; m.onBeforeRender = (r, s, c) => { u.t.value = RT = wind.value; u.lum.value = LIT.lum; if (s.fog) { u.fC.value.copy(s.fog.color); u.fN.value = s.fog.near; u.fF.value = s.fog.far; } u.uR.value = GFX.refl ? 1 : 0; if (GFX.refl && !PHASE.shadow && n++ % every === 0) { last = nearest(c); every = last > 38 && last < 1e6 ? 2 : 1; if (last > Math.min(1e6, s.fog ? s.fog.far * .9 : 1e6)) return; m.userData.stat.n++; const e = r.shadowMap.needsUpdate; r.shadowMap.needsUpdate = false; CULL.mirror = true; rend.call(m, r, s, c); CULL.mirror = false; r.shadowMap.needsUpdate = e; } };
  m.userData.free = () => { m.dispose(); u.tW.value.dispose(); }; return m;
}
// ---------- เปลวไฟ ----------
let fm = null; const fg = new T.PlaneGeometry(1, 1).translate(0, .5, 0);
export function makeFlame(x, y, z, s, time) {
  fm ||= new T.ShaderMaterial({ transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, depthWrite: false, side: T.DoubleSide, uniforms: { tF: { value: pic(TX.fire, 1) }, t: time },
    vertexShader: 'varying vec2 u;varying float o,nr;void main(){u=uv;vec4 w=modelMatrix*vec4(0.,0.,0.,1.);o=fract(sin(dot(w.xz,vec2(12.9,78.2)))*43758.5);vec3 c=cameraPosition-w.xyz;vec2 r=normalize(vec2(c.z,-c.x)+1e-5);float sx=length(modelMatrix[0].xyz),sy=length(modelMatrix[1].xyz);w.xz+=r*position.x*sx;w.y+=position.y*sy;nr=smoothstep(1.5,3.6,distance(cameraPosition,w.xyz));gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: `uniform float t;varying vec2 u;varying float o,nr;
float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float tongue(vec2 p,float T,float H,float W){float y=p.y/H;p.x+=(ns(vec2(p.y*2.6-T*2.1,W*31.))-.5)*p.y*1.05;vec2 q=vec2(ns(p*vec2(5.,3.4)+vec2(W*9.,-T*4.2)),ns(p*vec2(5.,3.4)+vec2(7.3,-T*5.1)))-.5;p+=q*(.07+.30*y);q=vec2(ns(p*vec2(13.,8.)+vec2(W*5.,-T*8.)),ns(p*vec2(13.,8.)+vec2(3.7,-T*9.)))-.5;p+=q*(.03+.085*y);float w=W*(.42+.9*smoothstep(0.,.22,y))*pow(max(1.-y,0.),.85);float b=ns(vec2(p.x*9.,p.y*4.6-T*5.2))*.5+ns(vec2(p.x*19.,p.y*9.-T*8.))*.32+ns(vec2(p.x*37.,p.y*17.-T*12.))*.18;return smoothstep(.02,1.05,(1.-abs(p.x)/max(w,.001))*1.15+(b-.52)*(.95+y*2.4))*smoothstep(1.04,.62,y);}
void main(){float T=t*1.05+o*40.;vec2 p=vec2((u.x-.5)*1.9,u.y-.015);float gst=.5+.5*sin(t*.55+o*6.);p.x-=p.y*p.y*(.10+.22*gst);float fl=.86+.14*ns(vec2(T*3.1,o*7.));
float a=tongue(p,T,.74*fl,.215),b=tongue(p+vec2(.105,0.),T*1.13+4.,.50*fl,.135),c=tongue(p-vec2(.10,0.),T*.94+9.,.56*fl,.14);float f=1.-(1.-a)*(1.-b*.85)*(1.-c*.85);f*=smoothstep(-.01,.07,p.y);
float core=f*f*smoothstep(.62,.04,p.y);vec3 col=vec3(1.,.17,.015)*f*.42+vec3(1.,.40,.05)*f*f*.50+vec3(1.,.66,.22)*core*core*.62;
vec2 g=vec2(p.x,(p.y-.22)*.85);col+=vec3(1.,.36,.08)*exp(-dot(g,g)*9.)*.035*fl;
for(int i=0;i<2;i++){float k=float(i);vec2 s=vec2(p.x*6.5+ns(vec2(p.y*3.-T,k))*1.6,p.y*5.-T*(1.5+k*.7)),id=floor(s),r=fract(s)-.5;float z=h1(id+k*17.);r+=(vec2(h1(id+3.1),h1(id+8.7))-.5)*.6;col+=vec3(1.,.50,.13)*step(.86,z)*exp(-dot(r,r)*620.)*1.5*smoothstep(1.,.35,p.y)*smoothstep(.42,.08,abs(p.x));}
float e=smoothstep(0.,.05,u.x)*smoothstep(1.,.95,u.x)*smoothstep(1.,.93,u.y);gl_FragColor=vec4(col*vec3(2.,1.45,1.)*e*nr,min(.95,f*1.9)*e*nr);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  fm.uniforms.t = time; // วัสดุใช้ร่วมทุกฉาก ต้องผูกนาฬิกาของฉากปัจจุบัน
  const f = new T.Mesh(fg, fm); f.scale.set(s * 3.4, s * 3.5, 1); f.position.set(x, y - s * 1.05, z); f.renderOrder = 3; f.userData.keep = 1; return f;
}
// ---------- ประตูวาป ----------
export function portalMat(time) {
  if (!TX.water) return null; return new T.ShaderMaterial({ transparent: true, side: T.DoubleSide, depthWrite: false, uniforms: { t: time, tW: { value: pic(TX.water) } }, vertexShader: 'varying vec2 u;varying vec3 e;void main(){u=uv;vec4 m=modelViewMatrix*vec4(position,1.);e=normalize(-m.xyz)*normalMatrix;gl_Position=projectionMatrix*m;}',
    fragmentShader: `varying vec2 u;varying vec3 e;uniform float t;uniform sampler2D tW;float L(vec2 p,float k,float s){float r=length(p)+.001,a=atan(p.y,p.x)+t*s+.55/r*.35;return texture2D(tW,vec2(cos(a),sin(a))*r*k+vec2(0.,t*.05*s)).b*.6+texture2D(tW,vec2(cos(a*1.),sin(a))*r*k*2.3-t*.03).b*.4;}
void main(){vec2 p=(u-vec2(.5,.47))*vec2(1.9,2.);vec2 q=p+e.xy*.35;float r=length(p*vec2(1.,.92));float a=L(p,.32,.55),b=L(q,.22,-.32),c=L(q*1.3,.5,.9);float v=smoothstep(.30,.78,a*.5+b*.35+c*.25);
vec3 deep=mix(vec3(.01,.05,.12),vec3(.03,.32,.46),v),col=mix(deep,vec3(.35,.95,1.),pow(v,3.)*.9);float rim=smoothstep(.55,1.,r+.10*(a-.5));col=mix(col,vec3(1.,.62,.18)*(.6+1.1*a),rim*.85);col+=vec3(.75,1.,1.)*exp(-r*r*9.)*(.45+.25*sin(t*2.));
float al=smoothstep(1.16,.86,r+.16*(c-.5))*(.80+.2*v);gl_FragColor=vec4(col*1.25,al);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
}
export function motes(n, box, col, size, time, night) { // ละอองแสงลอย: รอบประตูวาป หรือหิ่งห้อย
  const g = new T.BufferGeometry(), p = new Float32Array(n * 3), k = new Float32Array(n); for (let i = 0; i < n; i++) { const q = box(i); p.set(q, i * 3); k[i] = Math.random(); } g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('k', new T.BufferAttribute(k, 1));
  const m = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: time, c: { value: C(col) }, n: { value: 1 }, s: { value: size }, up: { value: night ? 0 : 1 } }, vertexShader: 'attribute float k;uniform float t,s,up;varying float a;void main(){vec3 p=position;float h=fract(k+t*(.10+k*.12));if(up>.5){p.y+=h*3.4;p.x+=sin(t*1.3+k*40.)*.18;a=sin(h*3.14);}else{p+=vec3(sin(t*.5+k*50.)*1.6,sin(t*.8+k*30.)*.5,cos(t*.43+k*70.)*1.6);a=pow(max(0.,sin(t*(1.1+k)+k*60.)),3.);}vec4 m=modelViewMatrix*vec4(p,1.);gl_PointSize=s*(.6+k)*260./-m.z;gl_Position=projectionMatrix*m;}', fragmentShader: 'uniform vec3 c;uniform float n;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*2.,a*n*(exp(-d*d*5.)-.007));}' })); m.frustumCulled = false; m.renderOrder = 4; m.layers.set(1); return m;
}
// ---------- เวลา ----------
const mix = (a, b, k, o) => o.copy(a).lerp(b, k), sm = (a, b, v) => { v = Math.max(0, Math.min(1, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
const N = { top: C('#070d22'), hor: C('#22345a'), gnd: C('#0c1220'), sun: C('#b3bfda'), fog: C('#1a2740') }, D = { top: C('#41507e'), hor: C('#f39a58'), gnd: C('#4a3430'), sun: C('#ff9448'), fog: C('#c98f6c') };
const CL = { fog: C('#c3d2dc'), hor: C('#cfe0ea'), top: C('#3b7fc4'), sun: C('#fff2dc') }; // กลางวันฟ้าใส
export function light(K, h, o) { // K = โทนของโซน h = ชั่วโมง 0-24 คืนค่าสีและแสง ณ เวลานั้น
  const el = Math.sin((h - 6) / 12 * Math.PI), day = sm(-.10, .16, el), dusk = Math.exp(-((el - .04) ** 2) / .035) * .85; NIGHT.k = 1 - sm(-.06, .24, el);
  for (const k of ['top', 'hor', 'gnd', 'sun', 'fog']) { const c = o[k]; mix(N[k], C(K[k]), day, c); c.lerp(D[k], dusk * { gnd: .12, sun: .32, top: .60, hor: .50, fog: .32 }[k]); }
  if (!K.fix) { const cl = sm(.30, .75, el) * .85; o.fog.lerp(CL.fog, cl * .62); o.hor.lerp(CL.hor, cl * .55); o.top.lerp(CL.top, cl * .7); o.sun.lerp(CL.sun, cl * .55); }
  const up = el > -.03, a = up ? (h - 6) / 12 * Math.PI : ((h + 6) % 24) / 12 * Math.PI, e = Math.max(.20, Math.abs(Math.sin(a))), az = K.dir[0] > 0 ? 1 : -1; o.d.set(-Math.cos(a) * az, e * 1.05, K.dir[2] * .9 + .18).normalize();
  const cut = Math.min(1, Math.abs(el + .03) * 9); o.si = (up ? K.si * (.25 + .62 * sm(0, .55, el)) : 1.15) * cut; o.hemi = (K.hemi || 1.5) * (.62 + .38 * day + .16 * NIGHT.k); o.env = K.env * (.75 + .08 * day) * (1 - .45 * NIGHT.k); o.exp = K.exp * (1 + .75 * NIGHT.k); o.day = day; return o;
}
export const clock = h => `${h < 5 || h >= 19 ? 'กลางคืน' : h < 7 ? 'ย่ำรุ่ง' : h < 11 ? 'เช้า' : h < 13 ? 'เที่ยง' : h < 16 ? 'บ่าย' : h < 18 ? 'เย็น' : 'พลบค่ำ'} ${String(h | 0).padStart(2, '0')}:${String((h % 1 * 6 | 0) * 10).padStart(2, '0')}`;

// ---------- ฝุ่นจากกีบม้า ----------
let dTex = null, dN = 0; const dPool = [];
export function hoofDust(scene, x, y, z, col, k) {
  if (!dTex) { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 4 + (i * 7 % 13), q = g.createRadialGradient(32 + Math.cos(a) * r, 32 + Math.sin(a) * r, 0, 32 + Math.cos(a) * r, 32 + Math.sin(a) * r, 14); q.addColorStop(0, 'rgba(255,255,255,.20)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); } dTex = new T.CanvasTexture(c); }
  for (let i = 0; i < 2; i++) { let s = dPool[dN]; if (!s) { s = dPool[dN] = new T.Sprite(new T.SpriteMaterial({ map: dTex, transparent: true, depthWrite: false, opacity: 0 })); s.layers.set(1); } dN = (dN + 1) % 28; if (s.parent !== scene) scene.add(s); s.visible = true; s.material.color.set(col).multiplyScalar(.16 + .30 * LIT.lum); s.material.rotation = Math.random() * 6; s.position.set(x + (Math.random() - .5) * .25, y, z + (Math.random() - .5) * .25); s.userData = { t: 0, d: .7 + Math.random() * .5, k: k * (.7 + Math.random() * .5), vx: (Math.random() - .5) * .7, vy: .35 + Math.random() * .4, vz: (Math.random() - .5) * .7 }; }
}
export function dustTick(dt) { for (const s of dPool) { const u = s.userData; if (!s.visible) continue; u.t += dt; const f = u.t / u.d; if (f >= 1) { s.visible = false; continue; } s.position.x += u.vx * dt; s.position.y += u.vy * dt * (1 - f); s.position.z += u.vz * dt; s.scale.setScalar(u.k * (.35 + f * 1.25)); s.material.opacity = .50 * (1 - f) * Math.min(1, f * 9); } }

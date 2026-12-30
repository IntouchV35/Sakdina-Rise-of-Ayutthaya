import {g,b} from './tt.mjs';import fs from 'fs';const D='/home/claude/work/film/',TL=JSON.parse(fs.readFileSync(D+'tl.json'));
let t=TL.logo;const at={},ev=[];for(const [k,d] of TL.scenes){at[k]=t;if(fs.existsSync(D+k+'.json'))for(const [f,n,p,v] of JSON.parse(fs.readFileSync(D+k+'.json')))if(f<d&&!['ui','deny','quest','rank','coin'].includes(n))ev.push([t+f,n,p,v]);t+=d}const T0=t,T=t+TL.end;ev.sort((a,b)=>a[0]-b[0]);console.log('เสียงประกอบ',ev.length,'ยาว',T.toFixed(2));
const r=await g.evaluate(async(ev,at,T0,T,LG)=>{const st=window.setTimeout;window.setTimeout=(f,m,...a)=>m>5000?0:st(f,m,...a);const SR=48000,A=new OfflineAudioContext(2,Math.ceil(T*SR),SR),m=await import('/src/audio.js?film');m.init(A);const X=m._test;for(let i=0;i<200&&!(X.B.fx&&X.B.mus);i++)await new Promise(r=>st(r,100));const bs=X.buses();bs.fxb.gain.value=.62;bs.mus.gain.value=.8;
const seq=(k,t0,bars,i0=0)=>{const x=15/X.M[k].bpm;for(let i=0;i<bars*16;i++)X.note(t0+i*x+.01,k,i0+i)};
seq('court',LG,5,8*16);seq('war',at.run,8);seq('boss',at.duel1,7);
// เปิดและปิด: ฆ้องกับกลองใหญ่ ใช้เครื่องดนตรีชุดเดียวกับในเกม
const hit=(t)=>{for(const n of ['stomp','cannon'])X.S[n]?.(t,bs.fxb,.7)};
const groups=new Map();const Q=128/SR;for(const e of ev){const k=Math.max(1,Math.round(e[0]*60))/60;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(e)}
for(const [k,L] of groups)if(k<T-.1)A.suspend(k).then(()=>{for(const [,n,p,v] of L){if(p){m.listen(0,0,p[2]);m.sfx(n,p[0],p[1],v)}else m.sfx(n,undefined,undefined,v)}A.resume()});
const boom=t=>{X.note(t,'war',0);X.note(t,'boss',0)};boom(.45);boom(T0);X.note(T0+.42,'war',0);
const o=await A.startRendering(),L=o.getChannelData(0),R=o.getChannelData(1),n=L.length,u=new Int16Array(n*2);let pk=0;for(let i=0;i<n;i++){const s=i/SR,e=s>T-1.8?(T-s)/1.8:1;pk=Math.max(pk,Math.abs(L[i]));u[i*2]=Math.max(-1,Math.min(1,L[i]*e))*32767;u[i*2+1]=Math.max(-1,Math.min(1,R[i]*e))*32767}
const by=new Uint8Array(u.buffer);let s='';for(let i=0;i<by.length;i+=32768)s+=String.fromCharCode(...by.subarray(i,i+32768));return [pk,btoa(s)]},ev,at,T0,T,TL.logo);
fs.writeFileSync(D+'mix.raw',Buffer.from(r[1],'base64'));console.log('พีค',r[0]);await b.close();process.exit()

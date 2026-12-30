// เนื้อเรื่องเปิดและฉากจบ
import * as T from 'three';
let C, el, seq = null, i = 0, t = 0, done = null, orbit = 0; export const init = c => { C = c; el = document.querySelector('#story'); el.addEventListener('click', next); addEventListener('keydown', e => { if (!seq) return; if ([' ', 'Enter', 'Escape', 'e', 'E'].includes(e.key)) { e.preventDefault(); e.stopImmediatePropagation(); e.key === 'Escape' ? close() : next(); } }, true); };
export const on = () => !!seq, filming = () => !!seq && orbit > 0;
const INTRO = [['แผ่นดินที่ไม่เคยหลับ', 'ข้าศึกยกมาประชิดชายแดนเป็นปีที่สาม ข้าวในยุ้งเหลือน้อยลง คนหนุ่มถูกเรียกเข้าทัพทุกหมู่บ้าน'], ['ไพร่ไร้ชื่อ', 'เจ้าเกิดริมคลอง ไม่มีตระกูล ไม่มีที่นา มีแต่สองมือกับอาวุธเก่าของพ่อ'], ['ศักดินา', 'แผ่นดินนี้วัดคนด้วยศักดินา ใครรับใช้บ้านเมืองมากก็สูงขึ้นมาก เริ่มจากไปหาผู้ใหญ่คงก่อนเถิด']];
const END = n => [['สิ้นเสียงกลองศึก', 'จอมทัพข้าศึกล้มลงหน้าพลับพลาของตัวเอง ทัพที่เหลือแตกพ่ายข้ามชายแดนไปก่อนรุ่งสาง'], ['ข่าวถึงกรุง', 'ชาวบ้านริมน้ำออกมายืนสองฝั่งคลอง ไม่มีใครโห่ร้อง มีแต่คนยกมือไหว้ทหารที่ได้กลับบ้าน'], ['ใบบอกความชอบ', `ออกญาวังอ่านชื่อ “${n}” ต่อหน้าขุนนางทั้งท้องพระโรง ชื่อที่เมื่อก่อนไม่มีใครเคยจด`], ['คนริมคลอง', 'คืนนั้นเจ้ากลับไปนั่งท่าน้ำที่บ้านเกิด ยศอยู่บนกระดาษ แต่แผ่นดินที่สงบอยู่ตรงหน้า'], ['Sakdina: Rise of Ayutthaya', 'ขอบคุณที่เล่นจนจบ เจ้ายังอยู่ในแผ่นดินนี้ต่อได้ ทุกฉากและทุกภารกิจยังเปิดอยู่']];
function show() { document.body.classList.add('sty'); const [a, b] = seq[i]; el.hidden = false; el.innerHTML = `<div><h2>${a}</h2><p></p><small>${i < seq.length - 1 ? 'คลิกหรือกด Space เพื่ออ่านต่อ  Esc เพื่อข้าม' : 'คลิกเพื่อเล่นต่อ'}</small></div>`; el.querySelector('p').textContent = b; el.classList.remove('a'); void el.offsetWidth; el.classList.add('a'); t = 0; }
function next() { if (!seq) return; if (++i >= seq.length) return close(); show(); }
function close() { document.body.classList.remove('sty'); seq = null; orbit = 0; el.hidden = true; const f = done; done = null; f?.(); }
export function intro() { seq = INTRO; i = 0; orbit = 0; show(); }
export function tell(list, f) { seq = list; i = 0; orbit = 0; done = f; show(); }
export function ending(name, f) { seq = END(String(name).replace(/[<>&"]/g, '')); i = 0; orbit = .001; done = f; show(); }
export function cam(c, dt) { orbit += dt; const a = orbit * .045 + .5, R = 40 - Math.min(9, orbit * .25); c.position.set(Math.sin(a) * R, 9 + Math.sin(orbit * .06) * 2, -30 + Math.cos(a) * R + 8); c.lookAt(0, 8, -30); }

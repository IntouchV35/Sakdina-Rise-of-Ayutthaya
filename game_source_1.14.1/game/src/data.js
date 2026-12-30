// ข้อมูลเกมทั้งหมด ไม่มีโค้ดแสดงผล ย้ายไปใช้บนเซิร์ฟเวอร์ตอนทำ online ได้ทันที
import { TALES } from './tales.js';
export const RANKS = [
  { name: 'ไพร่', min: 0 }, { name: 'นายกอง', min: 50 }, { name: 'พัน', min: 200 }, { name: 'หมื่น', min: 600 },
  { name: 'ขุน', min: 900 }, { name: 'หลวง', min: 1200 }, { name: 'พระ', min: 3000 }, { name: 'พระยา', min: 5000 },
];
export const MAX_SAKDINA = 10000;
export const rankOf = s => { let r = 0; RANKS.forEach((k, i) => { if (s >= k.min) r = i; }); return r; };
// ยิ่งศักดินาสูง ยิ่งขึ้นช้า
export const slow = s => 1 / (1 + s / 2500);
// จังหวะการขึ้นยศ: ภารกิจครั้งแรกได้ตามส่วนนี้ ทำซ้ำได้น้อยลงเรื่อยๆ ส่วนการล้มศัตรูได้เต็ม
export const PACE = { q: .4, again: [1, .45, .3] };
export const pay = (q, done) => q.dyn ? q.base * PACE.q : q.base * PACE.q * PACE.again[Math.min(done || 0, PACE.again.length - 1)];

export const WEAPONS = {
  dual: { name: 'ดาบคู่', desc: 'โจมตีไว ต่อเนื่อง ประชิดตัว', dmg: 11, speed: .42, range: 2.3, arc: 1.3, skills: [
    { name: 'ฟันไขว้', cd: 4, en: 15, mul: 2.4, type: 'hit', icon: 'cross' }, { name: 'พายุดาบ', cd: 9, en: 28, mul: 2.6, type: 'spin', r: 3.6, icon: 'spin' }, { name: 'คาถาคงกระพัน', cd: 22, en: 30, type: 'guard', icon: 'shield' }, { name: 'ดาบสองมือไร้เงา', cd: 45, en: 60, type: 'ult', icon: 'ult' }] },
  spear: { name: 'ทวน', desc: 'ระยะยาว ถือโล่ลดความเสียหายจากด้านหน้า', dmg: 16, speed: .62, range: 3.3, arc: .75, skills: [
    { name: 'แทงทะลวง', cd: 5, en: 16, mul: 2.6, type: 'dash', icon: 'thrust' }, { name: 'กวาดทวน', cd: 9, en: 28, mul: 2.2, type: 'spin', r: 4.4, icon: 'spin' }, { name: 'ปลุกใจทัพ', cd: 24, en: 30, type: 'rage', icon: 'flame' }, { name: 'นาคราชทะลวงทัพ', cd: 45, en: 60, type: 'ult', icon: 'ult' }] },
  bow: { name: 'ธนู', desc: 'ยิงไกล เคลื่อนที่คล่อง', dmg: 13, speed: .7, range: 16, proj: 'arrow', skills: [
    { name: 'ศรไฟ', cd: 5, en: 16, mul: 2.6, type: 'shot', proj: 'fire', icon: 'flame' }, { name: 'ห่าศร', cd: 11, en: 30, mul: 2.3, type: 'rain', r: 4.2, icon: 'rain' }, { name: 'ย่างพราน', cd: 20, en: 24, type: 'haste', icon: 'wind' }, { name: 'ศรพรหมาสตร์', cd: 45, en: 60, type: 'ult', icon: 'ult' }] },
  musket: { name: 'ปืนคาบศิลา', desc: 'แรงที่สุดต่อนัด แต่บรรจุช้า', dmg: 32, speed: 1.55, range: 19, proj: 'bullet', skills: [
    { name: 'กระสุนเจาะเกราะ', cd: 7, en: 20, mul: 2.3, type: 'shot', proj: 'bullet', icon: 'thrust' }, { name: 'ลูกปราย', cd: 10, en: 28, mul: 1.5, type: 'cone', r: 8, icon: 'rain' }, { name: 'บรรจุไว', cd: 24, en: 30, type: 'rage', icon: 'flame' }, { name: 'ระดมปืนใหญ่', cd: 45, en: 60, type: 'ult', icon: 'ult' }] },
  shaman: { name: 'หมอผี', desc: 'เวทมนตร์ โจมตีหมู่ และรักษา', dmg: 14, speed: .8, range: 13, proj: 'orb', skills: [
    { name: 'ผีพราย', cd: 5, en: 18, mul: 2.6, type: 'shot', proj: 'ghost', icon: 'cross' }, { name: 'ยันต์อัคคี', cd: 10, en: 32, mul: 2.6, type: 'rain', r: 4.4, icon: 'flame' }, { name: 'เป่ามนตร์', cd: 18, en: 34, type: 'heal', icon: 'leaf' }, { name: 'ปลุกทัพผี', cd: 45, en: 60, type: 'ult', icon: 'ult' }] },
};
export const SKILL_RANK = [0, 1, 2, 4];

export const SLOTS = { head: 'ศีรษะ', torso: 'ลำตัว', shoulder: 'ไหล่', arms: 'แขน', waist: 'เอว', legs: 'ขา', feet: 'เท้า' };
const PIECE = {
  head: ['', 'ผ้าโพกหัว', 'หมวกหนังปีก', 'หมวกเหล็ก', 'หมวกสำริด', 'หมวกเหล็กยอดทอง', 'หมวกเกล็ดทอง', 'หมวกยอดทอง'],
  torso: ['ผ้าขาวม้าพาดบ่า', 'เสื้อผ้าฝ้ายแดง', 'เกราะหนัง', 'เกราะโซ่', 'เกราะสำริด', 'เกราะเหล็กขลิบทอง', 'เกราะเกล็ดทอง', 'เกราะทองลายกระหนก'],
  shoulder: ['', '', 'บ่าหนัง', 'บ่าเหล็ก', 'บ่าสำริดซ้อน', 'บ่าเหล็กซ้อน', 'บ่าเกล็ดทอง', 'บ่าทองปีกหงส์'],
  arms: ['', 'ผ้าพันแขน', 'ปลอกแขนหนัง', 'ปลอกแขนเหล็ก', 'ปลอกแขนสำริด', 'ปลอกแขนเหล็กทอง', 'ปลอกแขนเกล็ดทอง', 'ปลอกแขนทอง'],
  waist: ['ผ้าคาดเอว', 'ผ้าคาดเอวคราม', 'ผ้าคาดเอวแดง', 'เข็มขัดหัวทองเหลือง', 'ผ้าคาดเอวไหม', 'เข็มขัดเงิน', 'เข็มขัดทอง', 'ปั้นเหน่งทอง'],
  legs: ['โจงกระเบนผ้าดิบ', 'โจงกระเบนคราม', 'ผ้านุ่งบุนวมแดง', 'ผ้านุ่งแดงขลิบ', 'ผ้านุ่งยกดอก', 'ผ้านุ่งไหมทอง', 'ผ้านุ่งยกทอง', 'ผ้านุ่งลายทองยาว'],
  feet: ['', 'ผ้าพันแข้ง', 'สนับแข้งหนัง', 'สนับแข้งเหล็ก', 'สนับแข้งสำริด', 'สนับแข้งเหล็กทอง', 'สนับแข้งเกล็ดทอง', 'สนับแข้งทอง'],
};
const WNAME = ['ฝึกหัด', 'ชาวบ้าน', 'เหล็กน้ำพี้', 'ทหารหลวง', 'ขลิบสำริด', 'ขลิบเงิน', 'ขลิบทอง', 'พระยา'];
const COST = [10, 60, 220, 620, 1200, 2200, 4800, 9000];
export const ITEMS = {};
for (const s in PIECE) PIECE[s].forEach((n, t) => { if (n) ITEMS[`${s}${t}`] = { id: `${s}${t}`, slot: s, tier: t, name: n, def: Math.round((t + .4) * { head: 3, torso: 5, shoulder: 2, arms: 2, waist: 1.5, legs: 3, feet: 2 }[s]), hp: Math.round(t * { head: 8, torso: 16, shoulder: 5, arms: 5, waist: 6, legs: 8, feet: 5 }[s]), cost: Math.round(COST[t] * { head: .7, torso: 1.2, shoulder: .5, arms: .5, waist: .4, legs: .7, feet: .5 }[s]) }; });
for (const w in WEAPONS) WNAME.forEach((n, t) => { ITEMS[`${w}${t}`] = { id: `${w}${t}`, slot: 'weapon', weapon: w, tier: t, name: `${w === 'shaman' ? 'ไม้เท้าอาคม' : WEAPONS[w].name}${n}`, atk: Math.round(WEAPONS[w].dmg * Math.pow(1.42, t) * 10) / 10, cost: Math.round(COST[t] * 1.5) }; });
ITEMS.potion = { id: 'potion', name: 'ยาหม้อสมุนไพร', use: true, heal: .45, cost: 12 };
export const MOUNTS = {
  horse: { name: 'ม้าศึก', rank: 4, cost: 1500, speed: 1.75, hp: 0, atk: 1.1 },
  elephant: { name: 'ช้างศึก', rank: 7, cost: 9000, speed: 1.3, hp: .6, atk: 1.6 },
};

export const ENEMIES = {
  rooster: { name: 'ไก่ป่าดุ', model: 'rooster', tier: 0, hp: 22, atk: 3, spd: 3.4, sak: .3, coin: 2, r: .4 },
  boar: { name: 'หมูป่า', model: 'boar', tier: 0, hp: 46, atk: 6, spd: 3.6, sak: .5, coin: 4, r: .7 },
  thug: { name: 'โจรลูกแถว', model: 'human', look: 'bandit', wep: 'dual', tier: 1, hp: 85, atk: 9, spd: 3.3, sak: .8, coin: 9, r: .5 },
  archer: { name: 'พรานโจร', model: 'human', look: 'bandit', wep: 'bow', tier: 1, hp: 75, atk: 10, spd: 3.1, range: 12, proj: 'arrow', sak: 1, coin: 11, r: .5 },
  tiger: { name: 'เสือโคร่ง', model: 'tiger', tier: 2, hp: 210, atk: 19, spd: 5, sak: 2, coin: 22, r: .9 },
  chief: { name: 'หัวหน้าชุมโจร', model: 'human', look: 'chief', wep: 'dual', tier: 2, hp: 620, atk: 23, spd: 3.6, sak: 12, coin: 130, r: .6, boss: true, scale: 1.18 },
  soldier: { name: 'ทหารเลวข้าศึก', model: 'human', look: 'foe', wep: 'spear', tier: 3, hp: 300, atk: 26, spd: 3.5, sak: 3, coin: 30, r: .5 },
  gunner: { name: 'พลปืนข้าศึก', model: 'human', look: 'foe', wep: 'musket', tier: 4, hp: 330, atk: 42, spd: 3, range: 15, proj: 'bullet', sak: 4, coin: 44, r: .5, slowAtk: 2.6 },
  captain: { name: 'นายกองข้าศึก', model: 'human', look: 'foeCaptain', wep: 'dual', tier: 5, hp: 1900, atk: 52, spd: 4, sak: 30, coin: 420, r: .6, boss: true, scale: 1.15 },
  undead: { name: 'ผีดิบ', model: 'human', look: 'undead', wep: 'none', tier: 5, hp: 640, atk: 48, spd: 2.6, sak: 6, coin: 62, r: .5 },
  phantom: { name: 'ทหารผีเฝ้าวัด', model: 'human', look: 'phantom', wep: 'spear', tier: 6, hp: 980, atk: 66, spd: 3.7, sak: 9, coin: 95, r: .5 },
  lancer: { name: 'ทหารทวนข้าศึก', model: 'human', look: 'foeElite', wep: 'spear', tier: 6, hp: 1100, atk: 66, spd: 3.9, sak: 10, coin: 105, r: .5 },
  cavalry: { name: 'ทหารม้าข้าศึก', model: 'mounted', mount: 'horse', look: 'foeElite', wep: 'spear', tier: 6, hp: 1500, atk: 78, spd: 6.2, sak: 15, coin: 150, r: 1.0, h: 2.5, cry: 'horse' },
  warlord: { name: 'แม่ทัพข้าศึก', model: 'mounted', mount: 'elephant', look: 'foeLord', wep: 'spear', tier: 7, hp: 13000, atk: 120, spd: 3.6, sak: 120, coin: 2600, r: 2.2, h: 4.9, cry: 'elephant', boss: true, duel: true },
  pirate: { name: 'สลัดแม่น้ำ', model: 'human', look: 'pirate', wep: 'dual', tier: 4, hp: 400, atk: 36, spd: 3.9, sak: 5, coin: 52, r: .5 },
  pirateGun: { name: 'สลัดปืนไฟ', model: 'human', look: 'pirate2', wep: 'musket', tier: 4, hp: 370, atk: 44, spd: 3.1, range: 15, proj: 'bullet', sak: 6, coin: 60, r: .5, slowAtk: 2.6 },
  pirateLord: { name: 'จอมสลัดดำ', model: 'human', look: 'pirateLord', wep: 'dual', tier: 6, hp: 4800, atk: 70, spd: 4.1, sak: 55, coin: 900, r: .7, boss: true, scale: 1.2 },
  bat: { name: 'ค้างคาวถ้ำ', model: 'bat', tier: 4, hp: 270, atk: 34, spd: 5.4, sak: 4, coin: 38, r: .5, h: 2.1, cry: 'bat' },
  relic: { name: 'ผีเฝ้าสมบัติ', model: 'human', look: 'phantom', wep: 'dual', tier: 5, hp: 640, atk: 50, spd: 3.5, sak: 8, coin: 84, r: .5 },
  naga: { name: 'พญานาคเฝ้าถ้ำ', model: 'snake', tier: 6, hp: 6400, atk: 84, spd: 3.3, sak: 72, coin: 1400, r: 1.3, h: 4.3, cry: 'hissy', boss: true },
  royalguard: { name: 'องครักษ์ข้าศึก', model: 'human', look: 'foeGuard', wep: 'spear', tier: 7, hp: 1800, atk: 92, spd: 4.1, sak: 16, coin: 190, r: .5 },
  royalgun: { name: 'พลปืนองครักษ์', model: 'human', look: 'foeGuard', wep: 'musket', tier: 7, hp: 1500, atk: 104, spd: 3.2, range: 16, proj: 'bullet', sak: 17, coin: 200, r: .5, slowAtk: 2.6 },
  warbeast: { name: 'ช้างศึกข้าศึก', model: 'mounted', mount: 'elephant', look: 'foeElite', wep: 'spear', tier: 7, hp: 5200, atk: 118, spd: 3.3, sak: 46, coin: 640, r: 2.0, h: 4.9, cry: 'elephant' },
  overlord: { name: 'จอมทัพข้าศึก', model: 'human', look: 'foeKing', wep: 'dual', tier: 7, hp: 22000, atk: 142, spd: 4.4, sak: 260, coin: 9000, r: .8, boss: true, scale: 1.28 },
  nightblade: { name: 'คนชุดดำ', model: 'human', look: 'night', wep: 'dual', tier: 4, hp: 380, atk: 34, spd: 4.2, sak: 4, coin: 48, r: .5 },
  nightbow: { name: 'พลธนูชุดดำ', model: 'human', look: 'night', wep: 'bow', tier: 4, hp: 340, atk: 34, spd: 3.4, range: 13, proj: 'arrow', sak: 4, coin: 48, r: .5 },
  spylord: { name: 'ขุนเทพโกศล', model: 'human', look: 'spylord', wep: 'dual', tier: 5, hp: 2400, atk: 56, spd: 4.2, sak: 30, coin: 520, r: .6, boss: true, scale: 1.08 },
  ronin1: { name: 'ไดสุเกะ', model: 'human', look: 'jronin2', wep: 'dual', tier: 3, hp: 900, atk: 40, spd: 4, sak: 0, coin: 0, r: .5 },
  ronin2: { name: 'โกโร่', model: 'human', look: 'jronin', wep: 'dual', tier: 4, hp: 1080, atk: 38, spd: 4.5, sak: 0, coin: 0, r: .5 },
  ronin3: { name: 'อาจารย์คันเบ', model: 'human', look: 'jmaster', wep: 'dual', tier: 5, hp: 1900, atk: 48, spd: 4.3, sak: 0, coin: 0, r: .6, boss: true, scale: 1.05 },
  spar1: { name: 'หมื่นไกรพลทวน', model: 'human', look: 'stable', wep: 'spear', tier: 3, hp: 900, atk: 40, spd: 3.9, sak: 0, coin: 0, r: .5 },
  spar2: { name: 'ขุนเพชรดาบซ้าย', model: 'human', look: 'khun', wep: 'dual', tier: 4, hp: 1200, atk: 46, spd: 4.4, sak: 0, coin: 0, r: .5 },
  spar3: { name: 'หลวงพิชัยอาวุธ', model: 'human', look: 'spar3', wep: 'spear', tier: 5, hp: 2000, atk: 54, spd: 4.2, sak: 0, coin: 0, r: .6, boss: true, scale: 1.08 },
  yaksha: { name: 'ยักษ์เฝ้าวัด', model: 'human', look: 'yaksha', wep: 'club', tier: 7, hp: 7200, atk: 105, spd: 3.9, sak: 80, coin: 1600, r: 1.2, boss: true, scale: 2.3 },
};

export const ZONES = {
  village: { name: 'บ้านริมน้ำ', sub: 'หมู่บ้านไพร่ฟ้าริมคลอง', level: 'ปลอดภัย', min: 0, size: 78, sky: 'gold', spawn: [0, 14], gates: [{ to: 'forest', at: [62, -8] }, { to: 'city', at: [-58, -34] }],
    npcs: [
      { id: 'headman', name: 'ผู้ใหญ่คง', role: 'ผู้ใหญ่บ้าน', look: 'elder', at: [4, 3], face: .3, quests: true, talk: 'บ้านเราอยู่ริมน้ำ อาศัยปลาอาศัยข้าว แต่ช่วงนี้สัตว์ป่ากับโจรลงมารบกวนไม่เว้นวัน' },
      { id: 'healer', name: 'ยายบุญ', role: 'หมอยาสมุนไพร', look: 'healer', at: [-9, 6], face: .9, shop: ['potion'], quests: true, talk: 'ยาหม้อของยายขมหน่อย แต่กินแล้วลุกขึ้นสู้ได้อีกยก' },
      { id: 'smith', name: 'ช่างอิน', role: 'ช่างตีเหล็ก', look: 'smith', at: [14, -7], face: -.7, shop: 'gear:0-2', quests: true, talk: 'เหล็กดีต้องตีตอนร้อน คนดีต้องฝึกตอนหนุ่ม เลือกดูเอาเถิด' },
      { id: 'ricefarmer', name: 'ลุงมี', role: 'ชาวนา', look: 'farmer', at: [1, 39], face: 3.0, quests: true, talk: 'ข้าวออกรวงเหลืองทั้งทุ่งแล้ว ลงแขกกันสักวันก็เสร็จ' },
      { id: 'angler', name: 'ตาหนู', role: 'ชาวประมง', look: 'fisher', at: [28.5, 13], face: -1.2, quests: true, talk: 'ปลาในคลองนี้กินเบ็ดตอนใจเย็น คนใจร้อนกลับบ้านมือเปล่าทุกที' },
      { id: 'vendor', name: 'แม่จัน', role: 'แม่ค้าตลาด', look: 'seller', at: [-1.5, 15.5], face: .5, shop: ['potion'], quests: true, talk: 'ของสดต้องถึงมือลูกค้าก่อนตะวันตกดิน ไม่อย่างนั้นขาดทุนหมด' }],
    spawns: [] },
  forest: { name: 'ป่าชายทุ่ง', sub: 'ชายป่าดงดิบ', level: 'ศักดินา 0-200', min: 0, size: 86, sky: 'forest', spawn: [-66, 6], gates: [{ to: 'village', at: [-74, 6] }, { to: 'camp', at: [66, -40] }],
    npcs: [{ id: 'hunter', name: 'พรานเมฆ', role: 'พรานป่า', look: 'hunter', at: [-52, 0], face: 1.4, quests: true, talk: 'ป่านี้ลึกเข้าไปมีชุมโจร อย่าเดินคนเดียวถ้ายังไม่พร้อม' }],
    spawns: [['rooster', 7, [-30, 14], 16], ['boar', 8, [-32, -20], 14], ['thug', 6, [32, -20], 15], ['tiger', 2, [28, 40], 14]], herbs: 9 },
  camp: { name: 'ชุมโจรป่า', sub: 'ค่ายลับกลางดง', level: 'ศักดินา 100-600', min: 50, size: 74, sky: 'forest', spawn: [0, 58], gates: [{ to: 'forest', at: [0, 66] }],
    npcs: [{ id: 'spy', name: 'หมื่นชาญ', role: 'สายลับกรุงศรี', look: 'spy', at: [-9, 52], face: 2.6, quests: true, talk: 'เบาเสียงหน่อย พวกมันอยู่แค่หลังรั้วนั่น' }],
    spawns: [['thug', 9, [-14, 6], 17], ['archer', 7, [16, 2], 15], ['tiger', 2, [-48, 10], 9], ['chief', 1, [0, -26], 3]] },
  city: { name: 'กรุงศรีอยุธยา', sub: 'ราชธานี', level: 'ปลอดภัย', min: 0, size: 96, sky: 'gold', spawn: [0, 58], gates: [{ to: 'village', at: [47, 69] }, { to: 'front', at: [-78, 0] }, { to: 'port', at: [-34, 74] }, { to: 'grand', at: [34, 8] }, { to: 'japan', at: [6, 84] }, { to: 'dutch', at: [28, 82] }, { to: 'siege', at: [-70, -30] }, { to: 'kraal', at: [66, -36] }],
    npcs: [
      { id: 'commander', name: 'ขุนศรี', role: 'นายด่าน', look: 'khun', at: [-7, 34], face: .5, quests: true, talk: 'บ้านเมืองมีศึก ผู้ใดมีฝีมือ แผ่นดินย่อมตอบแทนด้วยศักดินา' },
      { id: 'armorer', name: 'หลวงช่าง', role: 'ร้านศาสตราวุธและเกราะ', look: 'merchant', at: [20, 24], face: -.9, shop: 'gear:2-7', talk: 'ของดีมีตามยศ ถ้ายศไม่ถึง ต่อให้มีเงินข้าก็ขายให้ไม่ได้' },
      { id: 'stable', name: 'หมื่นอัศว', role: 'โรงม้าโรงช้างหลวง', look: 'stable', at: [-30, 22], face: .8, mounts: true, talk: 'ม้าศึกสำหรับขุนขึ้นไป ช้างศึกมีได้เฉพาะพระยาเท่านั้น' },
      { id: 'monk', name: 'หลวงตาแสง', role: 'สมภารวัด', look: 'monk', at: [9, -6], face: 0, quests: true, talk: 'อาวุธอยู่ในมือ แต่สติต้องอยู่ในใจนะโยม' },
      { id: 'grocer', name: 'แม่บุญมี', role: 'แม่ค้าในกรุง', look: 'seller2', at: [5.5, 41], face: -1.4, shop: ['potion'], quests: true, talk: 'ของจากบ้านริมน้ำสดกว่าที่ไหน ส่งมาเท่าไรก็ขายหมด' },
      { id: 'crier', name: 'หมื่นประกาศ', role: 'กระดานหมายหลวง', look: 'khun', at: [4.6, 24], face: -.9, quests: true, talk: 'หมายใหม่มาทุกวัน คนดีหายาก คนร้ายไม่เคยขาด รับแผ่นไหนก็ฉีกไปได้เลย' }],
    spawns: [] },
  port: { name: 'ท่าเรือสำเภา', sub: 'ตลาดน้ำบางกะจะ', level: 'ศักดินา 500-3000', min: 400, size: 88, sky: 'river', spawn: [-66, 4], gates: [{ to: 'city', at: [-78, 4] }, { to: 'cave', at: [-33, -64] }],
    npcs: [
      { id: 'harbor', name: 'ขุนท่องสมุทร', role: 'เจ้าท่า', look: 'harbor', at: [2.6, 9], face: -1.2, quests: true, talk: 'เรือทุกลำที่เข้ากรุงต้องผ่านด่านข้า ยกเว้นพวกสลัดฝั่งโน้น มันไม่เคยเสียภาษีให้ใคร' },
      { id: 'boatma', name: 'ป้าแช่ม', role: 'แม่ค้าเรือเร่', look: 'seller2', at: [19.6, .2], face: 1.2, shop: ['potion'], quests: true, talk: 'ตลาดน้ำต้องมาแต่เช้า สายแล้วแดดร้อน ของก็เหี่ยว คนก็หงุดหงิด' },
      { id: 'junkman', name: 'เจ้าสัวหลิน', role: 'นายสำเภา', look: 'qlin', at: [27, 12.7], face: 3.0, quests: true, talk: 'สำเภาลำนี้แล่นมาจากเมืองกวางตุ้ง ถ้วยชามไม่แตกสักใบ เหลือแค่ขนขึ้นฝั่ง' },
      { id: 'farang', name: 'กัปตันดูอาร์เต', role: 'พ่อค้าอาวุธโปรตุเกส', look: 'farang', at: [-4.2, -30.4], face: 1.4, shop: 'gear:3-6', talk: 'อาวุธดีมาจากทั่วโลก แต่ข้าขายให้เฉพาะคนที่ยศถึงเท่านั้น' },
      { id: 'hok', name: 'เถ้าแก่ฮก', role: 'เจ้าของร้านฮกเฮง', look: 'qmerch', at: [620, -1.75], face: 0, shop: ['potion'], quests: true, talk: 'ผ้าไหมต้องใช้มือดู ลายครามต้องใช้หูฟัง ส่วนคนน่ะ ต้องใช้เวลา' },
      { id: 'storekeep', name: 'หมื่นศรีคลัง', role: 'นายโกดังท่าเรือ', look: 'merchant', at: [691.9, -3.7], face: .3, quests: true, talk: 'ของเข้าเท่าไร ของออกเท่าไร ข้าจดทุกชิ้น นอนหลับก็ยังฝันเห็นตัวเลข' },
      { id: 'opper', name: 'ฟาน เดน เบิร์ก', role: 'นายสถานีการค้าฮอลันดา', look: 'voc', at: [761.9, -2.2], face: -.4, quests: true, talk: 'บริษัทของข้าเชื่อสองอย่าง คือตราชั่งกับลายเซ็น อย่างอื่นเปลี่ยนไปตามลม' },
      { id: 'maria', name: 'มาเรีย', role: 'แม่บ้านสถานีฮอลันดา', look: 'vocwife', at: [-2.2, -35.6], face: 1.4, shop: ['potion'], quests: true, talk: 'พริกไทย อบเชย กานพลู ตลาดที่นี่มีครบ ขาดแต่เนยแข็งกับลมหนาว' },
      { id: 'jansen', name: 'จ่ายันเซิน', role: 'หัวหน้ายามสถานี', look: 'vocgun', at: [-4.6, -26.6], face: 1.3, quests: true, talk: 'ปืนของข้าหนักสิบชั่ง ไม้ง่ามนี่ไม่ได้มีไว้เท่ แต่มีไว้ให้แขนยังใช้ได้ถึงเย็น' },
      { id: 'piet', name: 'ปีเตอร์', role: 'กรรมกรท่าเรือฮอลันดา', look: 'docker', at: [29, -16.5], face: 2.4, quests: true, talk: 'หีบใบนี้เขียนว่าเบา คนเขียนคงไม่ได้เป็นคนยก' },
      { id: 'meihua', name: 'เหมยฮวา', role: 'แม่ค้าผ้าไหม', look: 'qwoman', at: [-4, 20.4], face: 1.2, shop: ['potion'], quests: true, talk: 'ผ้าพับนี้ข้ามทะเลมาสองเดือน สียังสดเหมือนวันที่ออกจากหี่' },
      { id: 'ahseng', name: 'อาหลง', role: 'คนหาบของ', look: 'coolie', at: [7, 12.4], face: 2.6, quests: true, talk: 'หาบให้เท่ากันสองข้างแล้วเดินให้เข้าจังหวะ ของหนักเท่าไรก็ถึง' }],
    spawns: [['pirate', 10, [66, -2], 13], ['pirateGun', 6, [65, -24], 10], ['pirateLord', 1, [76, -10], 2]] },
  front: { name: 'ค่ายหน้าศึก', sub: 'แนวรบชายแดน', level: 'ศักดินา 600-3000', min: 200, size: 92, sky: 'war', spawn: [0, 70], gates: [{ to: 'city', at: [0, 80] }, { to: 'temple', at: [-76, -16] }, { to: 'duel', at: [76, -16] }],
    npcs: [{ id: 'general', name: 'พระพิชัย', role: 'แม่กองหน้า', look: 'phra', at: [7, 60], face: 3.6, quests: true, talk: 'ข้าศึกตั้งค่ายประชิดเราแล้ว ตีให้แตกก่อนฝนลง' }],
    spawns: [['soldier', 11, [0, 8], 24], ['gunner', 7, [22, -20], 16], ['soldier', 5, [-30, -16], 12], ['captain', 1, [0, -52], 3]] },
  duel: { name: 'ทุ่งยุทธหัตถี', sub: 'สมรภูมิชนช้าง', level: 'ศักดินา 3000-7000', min: 3000, size: 104, sky: 'field', spawn: [0, 84], gates: [{ to: 'front', at: [0, 95] }, { to: 'warcamp', at: [0, -97] }],
    npcs: [
      { id: 'warchief', name: 'พระยาสีหราช', role: 'แม่ทัพใหญ่', look: 'phraya', at: [-9.5, 68], face: .9, quests: true, talk: 'แม่ทัพข้าศึกไสช้างท้าอยู่กลางทุ่ง ศึกนี้ตัดสินกันบนคอช้าง ไม่ใช่ด้วยจำนวนคน' },
      { id: 'mahout', name: 'หลวงคชบาล', role: 'หมอช้างหลวง', look: 'mahout', at: [13.5, 70], face: -.6, lend: 'elephant', quests: true, talk: 'ช้างหลวงอาบน้ำว่านแล้วทุกเชือก ใครยังไม่มีช้างของตัวเอง ข้าให้ยืมออกศึกได้' }],
    spawns: [['lancer', 11, [0, 10], 27], ['cavalry', 5, [-24, -16], 18], ['lancer', 5, [34, -14], 11], ['warlord', 1, [0, -52], 3]] },
  cave: { name: 'ถ้ำเขาหินปูน', sub: 'โถงสมบัติใต้เขา', level: 'ศักดินา 1200-4500', min: 1000, size: 56, sky: 'cave', spawn: [0, 44], gates: [{ to: 'port', at: [0, 51] }],
    npcs: [{ id: 'caver', name: 'ตาเปรม', role: 'คนเก็บหินถ้ำ', look: 'crafter', at: [-6, 43], face: 2.6, shop: ['potion'], quests: true, talk: 'เอาคบไฟติดตัวไว้ ถ้าได้ยินเสียงเกล็ดครูดหินให้หยุดเดิน มันอยู่ใกล้กว่าที่คิด' }],
    spawns: [['bat', 11, [-6, 14], 20], ['relic', 8, [14, -8], 17], ['naga', 1, [2, -36], 2]] },
  warcamp: { name: 'ค่ายหลวงข้าศึก', sub: 'ศึกสุดท้าย', level: 'ศักดินา 5500-10000', min: 5500, size: 100, sky: 'siege', spawn: [0, 80], gates: [{ to: 'duel', at: [0, 91] }],
    npcs: [{ id: 'vanguard', name: 'พระยากล้าณรงค์', role: 'แม่ทัพกองทะลวงฟัน', look: 'phraya', at: [-7, 72], face: 2.4, quests: true, talk: 'หลังกำแพงนั่นคือจอมทัพของมัน ถ้าคืนนี้เราเข้าไม่ถึงพลับพลา พรุ่งนี้มันจะเข้าถึงกรุง' }],
    spawns: [['royalguard', 10, [0, 30], 20], ['royalgun', 6, [0, -10], 26], ['royalguard', 6, [0, -26], 20], ['warbeast', 3, [0, -16], 30], ['overlord', 1, [0, -54], 2]] },
  palace: { name: 'เขตพระราชฐาน', sub: 'วังหน้าแห่งกรุงศรีอยุธยา', level: 'ปลอดภัย', min: 200, size: 84, sky: 'gold', spawn: [0, 58], gates: [{ to: 'grand', at: [0, 68] }],
    npcs: [
      { id: 'chamberlain', name: 'ออกญาวัง', role: 'เจ้ากรมวัง', look: 'okya', at: [-2.9, -1.6], face: .5, quests: true, talk: 'ในเขตนี้ไม่มีใครเดินเสียงดัง แม้แต่คนที่เพิ่งชนะศึกมา' },
      { id: 'artisan', name: 'ขุนวิจิตร', role: 'ช่างสิบหมู่', look: 'khun', at: [-23, 32], face: .9, shop: 'gear:5-7', quests: true, talk: 'ทองคำเปลวบางกว่าลมหายใจ เกราะที่ข้าทำก็ต้องสวยพอให้ศัตรูลังเล' },
      { id: 'lady', name: 'คุณท้าวผกา', role: 'หัวหน้าห้องเครื่อง', look: 'lady', at: [22, 30], face: -.9, shop: ['potion'], quests: true, talk: 'ดอกบัวต้องเก็บก่อนมันรู้ตัวว่าบาน กลิ่นจึงจะอยู่ถึงเย็น' }],
    spawns: [] },
  temple: { name: 'วัดร้างกลางป่า', sub: 'โบราณสถานต้องอาถรรพ์', level: 'ศักดินา 3000-10000', min: 1200, size: 84, sky: 'ghost', spawn: [0, 64], gates: [{ to: 'front', at: [0, 73] }],
    npcs: [{ id: 'hermit', name: 'ฤๅษีตาไฟ', role: 'ผู้ทรงวิทยาคม', look: 'hermit', at: [-7, 57], face: 2.8, quests: true, talk: 'วิญญาณที่นี่ยังยึดมั่นในหน้าที่ ปลดปล่อยเขาเสียเถิด' }],
    spawns: [['undead', 11, [-6, 22], 22], ['phantom', 9, [10, -12], 19], ['yaksha', 1, [0, -44], 3]] },
  grand: { name: 'พระราชวังกรุงศรีอยุธยา', sub: 'มหาปราสาทกลางกรุง', level: 'ปลอดภัย', min: 0, size: 112, sky: 'gold', spawn: [0, 97], gates: [{ to: 'city', at: [0, 104] }, { to: 'palace', at: [0, -70] }],
    npcs: [
      { id: 'gatelord', name: 'พระยาธรรมา', role: 'ผู้รักษาประตูวัง', look: 'phraya', at: [5.2, 50], face: 3.6, quests: true, talk: 'วังนี้สร้างมาหลายแผ่นดิน เดินช้าๆ แล้วเงยหน้าดูยอดปราสาท จะรู้ว่าเรารบเพื่อรักษาสิ่งใด' },
      { id: 'abbot', name: 'พระพิมลธรรม', role: 'ผู้ดูแลพระเจดีย์', look: 'monk', at: [18.9, 41.4], face: -1.4, quests: true, talk: 'เจดีย์สามองค์นี้บรรจุอัฐิพระเจ้าอยู่หัวสามรัชกาล เวียนขวาแล้วค่อยขึ้นบันไดนะโยม' },
      { id: 'royalstable', name: 'หมื่นคชสิทธิ์', role: 'กรมช้างกรมม้า', look: 'stable', at: [-36, 40], face: .4, mounts: true, quests: true, talk: 'ช้างต้นม้าต้นอยู่คอกนี้ทั้งหมด จะแลกจะซื้อก็ดูยศตัวเองก่อน' },
      { id: 'pavilion', name: 'เจ้าจอมแสงจันทร์', role: 'นางในพระที่นั่งกลางสระ', look: 'lady2', at: [52.4, -30.6], face: .3, shop: ['potion'], quests: true, talk: 'ลมจากสระพัดผ่านที่นี่ทั้งวัน ฤดูร้อนก็ยังเย็นเหมือนต้นหนาว' }],
    spawns: [] },
  japan: { name: 'บ้านญี่ปุ่น', sub: 'ชุมชนริมแม่น้ำเจ้าพระยา', level: 'ปลอดภัย', min: 0, size: 92, sky: 'river', spawn: [21, 72], gates: [{ to: 'city', at: [21, 82] }],
    npcs: [
      { id: 'kenzo', name: 'ออกขุนเคนโซ', role: 'หัวหน้ากรมอาสาญี่ปุ่น', look: 'jcommand', at: [-6.6, 9], face: 1.2, quests: true, talk: 'เราข้ามทะเลมาโดยไม่มีนาย แผ่นดินนี้ให้ที่อยู่ เราจึงให้ดาบตอบแทน' },
      { id: 'tokube', name: 'โทคุเบ', role: 'พ่อค้าเรือตราแดง', look: 'jmerch', at: [30.4, -2.4], face: -1.3, quests: true, talk: 'หนังกวางไปนางาซากิ ทองแดงกลับมาอยุธยา ลมเปลี่ยนเมื่อไรข้าก็รวยเมื่อนั้น' },
      { id: 'muneto', name: 'ช่างมุเนโตะ', role: 'ช่างตีดาบ', look: 'jsmith', at: [24.8, 41], face: -1.4, shop: 'gear:3-7', quests: true, talk: 'เหล็กพับสิบห้าครั้งจึงจะจำมือคนตีได้ ของรีบทำข้าไม่ขาย' },
      { id: 'oharu', name: 'โอฮารุ', role: 'ผู้ดูแลศาลเจ้า', look: 'jmiko', at: [-22, 50.6], face: 1.9, shop: ['potion'], quests: true, talk: 'ลอดเสาแดงแล้วเดินชิดข้าง ตรงกลางเป็นทางของเทพ' }],
    spawns: [] },
  dutch: { name: 'หมู่บ้านฮอลันดา', sub: 'ชุมชนพ่อค้าริมแม่น้ำเจ้าพระยา', level: 'ปลอดภัย', min: 0, size: 92, sky: 'river', spawn: [22, 72], gates: [{ to: 'city', at: [22, 82] }],
    npcs: [
      { id: 'anneke', name: 'อันเนเกอ', role: 'แม่บ้านตึกอิฐ', look: 'dwife', at: [18.4, -20.6], face: 1.3, shop: ['potion'], quests: true, talk: 'ตะกร้านี้มีสมุนไพรครบทุกอย่าง ขาดอย่างเดียวคือคนกินที่ไม่ทำหน้าเบ้' },
      { id: 'willem', name: 'วิลเลม', role: 'พ่อค้าใหญ่แห่งบริษัท', look: 'dmerch', at: [18.4, -27.6], face: 1.7, shop: 'gear:2-6', quests: true, talk: 'หนังกวาง ไม้ฝาง ดีบุก สามอย่างนี้ทำให้คนยอมนั่งเรือแปดเดือนมาหาข้า' },
      { id: 'lotte', name: 'ลอตเตอ', role: 'เด็กหญิงกับตุ๊กตา', look: 'dgirl', at: [10.6, 7.6], face: -.6, quests: true, talk: 'ตุ๊กตาชื่อฟีน เธอพูดไทยได้คำเดียว คือคำว่าหิว' },
      { id: 'jan', name: 'ยาน', role: 'เด็กชายกับเรือไม้', look: 'dboy', at: [26.2, 8.6], face: 1.4, quests: true, talk: 'พ่อข้าเป็นนายเรือ เรือจริงใหญ่กว่านี้ร้อยเท่า แต่ลำนี้ไม่เคยรั่ว' }],
    spawns: [] },
  siege: { name: 'กำแพงกรุงศรีอยุธยา', sub: 'เชิงเทินด้านเหนือ', level: 'ศักดินา 600 ขึ้นไป', min: 600, size: 94, sky: 'siege', spawn: [0, 66], gates: [{ to: 'city', at: [0, 82] }],
    npcs: [
      { id: 'warden', name: 'พระยาพิทักษ์บุรี', role: 'แม่ทัพรักษากำแพงกรุง', look: 'phraya', at: [4.6, 34], face: .2, quests: true, talk: 'กำแพงนี้กันลูกปืนได้ แต่กันความกลัวไม่ได้ ถ้าพร้อมแล้วไปตีกลองศึก ข้าศึกได้ยินมันก็มา' },
      { id: 'gunmaster', name: 'หลวงแม่นปืน', role: 'เจ้ากรมปืนใหญ่', look: 'khun', at: [-5, 35], face: -.2, quests: true, talk: 'ปืนใหญ่ยิงไกลได้ แต่ยิงชิดกำแพงไม่ได้ ตรงนั้นต้องใช้น้ำมันเดือด จำไว้แค่นี้ก็รอดแล้ว' },
      { id: 'warmed', name: 'ยายเปลื้อง', role: 'หมอยาประจำเชิงเทิน', look: 'healer', at: [-11, 41], face: .9, shop: ['potion'], quests: true, talk: 'หม้อยาเดือดแล้ว ใครเลือดออกมาทางนี้ ใครแค่ใจเสียไปล้างหน้าแล้วกลับขึ้นไป' }],
    spawns: [] },
  kraal: { name: 'เพนียดคล้องช้าง', sub: 'ชายป่าเหนือกรุง', level: 'ศักดินา 300 ขึ้นไป', min: 300, size: 96, sky: 'gold', spawn: [0, 72], gates: [{ to: 'city', at: [0, 86] }],
    npcs: [
      { id: 'kruchang', name: 'ครูปาน', role: 'หมอเฒ่าคล้องช้าง', look: 'elder', at: [-3.6, 52.4], face: .1, quests: true, talk: 'ช้างป่าไม่ได้กลัวคน มันกลัวคนที่ใจร้อน ถ้าพร้อมแล้วเป่าเขาข้างข้านี่' },
      { id: 'kcaptain', name: 'ขุนราชวังเมือง', role: 'กรมคชบาล', look: 'khun', at: [8.4, 48.6], face: -.4, quests: true, talk: 'เข้าทางด้านหลังช้างจังหวะจะกว้าง เข้าทางหน้ามีแต่งากับความเสียใจ' },
      { id: 'namfon', name: 'น้ำฝน', role: 'ลูกควาญ', look: 'kidkwan', at: [-40, 13], face: 1.2, quests: true, talk: 'พังทองจำเสียงข้าได้นะ แต่จำชื่อตัวเองไม่ได้ ข้าเรียกอะไรมันก็หัน' },
      { id: 'canelady', name: 'ป้าอ้อย', role: 'แม่ค้าอ้อยเลี้ยงช้าง', look: 'seller2', at: [14, 53], face: -.6, shop: ['potion'], quests: true, talk: 'อ้อยสามท่อนช้างก็รัก กล้วยหวีเดียวช้างก็ตามกลับบ้าน อย่าให้เยอะเชียว' }],
    spawns: [] }
};

// ภารกิจ: ศักดินาที่ได้จริง = base x slow(ศักดินาปัจจุบัน) ปรับจังหวะที่ PACE
export const QUESTS = [
  { id: 'q1', by: 'headman', min: 0, kill: 'rooster', n: 4, base: 12, coin: 25, name: 'ไก่ป่าจิกข้าว', text: 'ไก่ป่าลงมากินข้าวเปลือกจนเกือบหมดยุ้ง ออกประตูทางทิศตะวันออก ไปไล่มันที่ป่าชายทุ่งที' },
  { id: 'q2', by: 'healer', min: 0, gather: 'สมุนไพร', zone: 'forest', n: 5, base: 14, coin: 30, item: 'potion', name: 'เก็บสมุนไพรให้ยาย', text: 'ยายเดินป่าไม่ไหวแล้ว ช่วยเก็บสมุนไพรดอกสีทองในป่าชายทุ่งมาให้ยายห้าต้น' },
  { id: 'q3', by: 'headman', min: 10, kill: 'boar', n: 5, base: 18, coin: 45, item: 'head1', name: 'หมูป่าทำลายไร่', text: 'หมูป่าขุดไร่เผือกจนพรุน จัดการมันห้าตัว แล้วข้าจะให้ผ้าโพกหัวผืนใหม่' },
  { id: 'q4', by: 'hunter', min: 25, kill: 'thug', n: 5, base: 24, coin: 70, item: 'torso1', name: 'โจรดักปล้น', text: 'โจรลูกแถวมาดักปล้นคนเดินทางแถวชายป่าด้านใน กวาดล้างให้ที' },
  { id: 'q5', by: 'hunter', min: 60, kill: 'tiger', n: 2, base: 42, coin: 110, item: 'arms2', name: 'เสือกินคน', text: 'เสือโคร่งตัวใหญ่สองตัวลากควายไปกินแล้วสามคืน ระวังตัวด้วย' },
  { id: 'q6', by: 'spy', min: 50, kill: 'thug', n: 8, base: 45, coin: 110, item: 'legs2', name: 'ตัดกำลังชุมโจร', text: 'ข้าเฝ้าค่ายนี้มาสิบวัน ลดจำนวนพวกมันก่อน แล้วค่อยคิดเรื่องหัวหน้า' },
  { id: 'q7', by: 'spy', min: 90, kill: 'archer', n: 6, base: 52, coin: 130, item: 'torso2', name: 'เก็บพลธนูโจร', text: 'พรานโจรบนหอคอยเห็นทุกอย่าง เก็บพวกมันให้หมด ทัพเราจะได้เข้ามาได้' },
  { id: 'q8', by: 'spy', min: 130, kill: 'chief', n: 1, base: 95, coin: 320, item: 'head2', name: 'จับหัวหน้าชุมโจร', text: 'หัวหน้าอยู่เรือนใหญ่ท้ายค่าย มันฟันหนัก หลบให้เป็นแล้วค่อยสวน' },
  { id: 'q9', by: 'commander', min: 30, talk: 'monk', base: 15, coin: 40, name: 'สารถึงหลวงตา', text: 'นำใบบอกนี้ไปถวายหลวงตาแสงที่ลานพระเจดีย์ แล้วเรื่องราวต่อไปท่านจะบอกเอง' },
  { id: 'q10', by: 'commander', min: 200, kill: 'soldier', n: 8, base: 115, coin: 300, item: 'torso3', name: 'รักษาแนวหน้า', text: 'ออกประตูตะวันตกไปค่ายหน้าศึก ต้านทหารเลวข้าศึกไว้อย่าให้ข้ามคูค่าย' },
  { id: 'q11', by: 'general', min: 400, kill: 'gunner', n: 6, base: 170, coin: 420, item: 'shoulder3', name: 'ปิดปากปืน', text: 'พลปืนข้าศึกยิงทัพช้างเราเสียหลายเชือก บุกเข้าประชิดก่อนมันบรรจุทัน' },
  { id: 'q12', by: 'general', min: 650, kill: 'soldier', n: 14, base: 210, coin: 520, item: 'legs4', name: 'ตีค่ายหน้า', text: 'ทัพหลวงจะยกมารุ่งสาง กวาดหน้าค่ายให้โล่งก่อน' },
  { id: 'q13', by: 'general', min: 850, kill: 'captain', n: 1, base: 330, coin: 1100, item: 'head4', name: 'ดวลนายกองข้าศึก', text: 'นายกองผู้นั้นท้าดวลมาสามวันแล้ว วันนี้ข้าส่งเจ้าไปรับคำท้า' },
  { id: 'q14', by: 'monk', min: 1200, kill: 'undead', n: 8, base: 420, coin: 900, item: 'torso5', name: 'ปลดปล่อยวิญญาณ', text: 'วัดร้างทางตะวันตกของค่ายหน้าศึกมีวิญญาณค้างคาอยู่มาก โยมช่วยส่งเขาไปสู่สุคติเถิด' },
  { id: 'q15', by: 'hermit', min: 2000, kill: 'phantom', n: 8, base: 640, coin: 1500, item: 'head6', name: 'ทหารผีเฝ้าวัด', text: 'ทหารเหล่านั้นตายไปร้อยปีแต่ยังไม่รู้ว่าศึกจบแล้ว บอกเขาด้วยคมอาวุธ' },
  { id: 'q16', by: 'hermit', min: 3000, kill: 'yaksha', n: 1, base: 1100, coin: 4200, item: 'torso6', name: 'ยักษ์เฝ้าวัด', text: 'ยักษ์ตนนั้นเฝ้าพระปรางค์มาก่อนข้าเกิด มีแต่ผู้มีบุญบารมีจึงจะล้มมันได้' },
  { id: 'q26', by: 'boatma', min: 400, gather: 'เรือนแพ', zone: 'port', n: 4, base: 130, coin: 380, item: 'feet3', name: 'พายเรือส่งของ', text: 'ลงเรือพายที่ปลายสะพาน เอาของไปส่งเรือนแพให้ครบสี่หลัง สองฝั่งน้ำมีแพอยู่ฝั่งละสอง' },
  { id: 'q27', by: 'junkman', min: 500, gather: 'หีบสินค้า', zone: 'port', n: 4, base: 145, coin: 430, item: 'waist3', name: 'ขนของขึ้นท่า', text: 'หีบเครื่องลายครามอยู่บนดาดฟ้านี่ ยกทีละหีบไปวางหน้าโกดังให้ครบสี่หีบ ระวังตกน้ำล่ะ' },
  { id: 'q28', by: 'harbor', min: 600, kill: 'pirate', n: 10, base: 235, coin: 640, item: 'arms3', name: 'สลัดฝั่งตะวันออก', text: 'พวกสลัดตั้งค่ายอยู่ฝั่งโน้น ไม่มีสะพานข้าม ต้องลงเรือพายไป กวาดมันสักสิบคน' },
  { id: 'q29', by: 'harbor', min: 850, kill: 'pirateGun', n: 6, base: 300, coin: 850, item: 'shoulder4', name: 'ดับปืนริมน้ำ', text: 'สลัดปืนไฟซุ่มอยู่ทางเหนือของค่าย ยิงเรือสินค้าทุกลำที่ผ่าน จัดการให้หมด' },
  { id: 'q30', by: 'harbor', min: 1200, kill: 'pirateLord', n: 1, base: 540, coin: 2300, item: 'head5', name: 'จอมสลัดดำ', text: 'หัวหน้ามันอยู่ท้ายค่าย เรือใบแดงนั่นของมัน ถ้าล้มมันได้ น้ำแถวนี้จะสงบไปอีกหลายปี' },
  { id: 'q60', by: 'hok', min: 300, talk: 'opper', base: 70, coin: 200, name: 'ไหมตัวอย่าง', text: 'เอาผ้าไหมผืนนี้ไปให้นายสถานีฮอลันดาดูเนื้อ ตึกจั่วขั้นบันไดทางเหนือของโกดัง บอกเขาว่าของแท้ไม่ต้องส่องเทียน' },
  { id: 'q61', by: 'opper', min: 300, after: 'q60', gather: 'พิรุธในคลัง', court: 1, rm: 1, zone: 'port', n: 3, base: 120, coin: 340, name: 'หนังกวางที่หายไป', text: 'หนังกวางขาดไปสองมัด แต่น้ำหนักในบัญชีครบ เข้าไปดูในโกดังให้ข้าที สามจุดก็พอ แล้วอย่าเพิ่งบอกใคร' },
  { id: 'q62', by: 'storekeep', min: 500, after: 'q61', gather: 'สลัดในโกดัง', court: 1, rm: 1, zone: 'port', base: 280, coin: 900, item: 'arms4', name: 'คืนปิดประตูโกดัง', text: 'บัญชีเล่มที่สองเป็นลายมือข้าเอง สลัดจับลูกชายข้าไว้ คืนนี้พวกมันจะมาขนของ ช่วยข้าปิดประตูดักมันที' },
  { id: 'q63', by: 'opper', min: 500, after: 'q62', talk: 'hok', cut: 'port', base: 160, coin: 620, item: 'waist4', name: 'ปิดบัญชี', text: 'เรื่องนี้จะไม่อยู่ในรายงานของข้า ไปบอกเถ้าแก่ฮกว่าเรือออกได้ตามกำหนด เขาจะเข้าใจเอง' },
  { id: 'q70', by: 'chamberlain', min: 600, gather: 'ขบวนเสด็จ', court: 1, rt: 1, zone: 'palace', base: 300, coin: 1100, item: 'shoulder4', name: 'คุ้มกันขบวนเสด็จ', text: 'วันนี้ช้างพระที่นั่งจะเข้าวังทางประตูใหญ่ ไปประจำที่หน้าประตู เดินข้างช้างจนถึงท้องพระโรง ข้าได้ข่าวว่ามีคนไม่หวังดี' },
  { id: 'q31', by: 'lady', min: 200, gather: 'ดอกบัว', zone: 'palace', n: 6, base: 75, coin: 220, item: 'waist2', name: 'บัวถวายพระ', text: 'เก็บดอกบัวจากสระสองข้างทางให้ครบหกดอก เย็นนี้จะร้อยถวายพระในวัง' },
  { id: 'q40', by: 'gatelord', min: 0, talk: 'pavilion', base: 24, coin: 70, name: 'ดอกไม้จากหน้าประตู', text: 'นำพานดอกไม้นี้ไปถวายที่พระที่นั่งกลางสระ ข้ามคลองในแล้วเลี้ยวขวา เดินตามสะพานไม้ไปจนสุด' },
  { id: 'q41', by: 'pavilion', min: 20, talk: 'abbot', base: 34, coin: 110, name: 'ผ้าห่มพระเจดีย์', text: 'ผ้าผืนนี้ทอเสร็จเมื่อคืน ฝากไปถวายพระพิมลธรรมที่หน้าเจดีย์สามองค์ ท่านรอห่มพระธาตุอยู่' },
  { id: 'q42', by: 'abbot', min: 200, talk: 'chamberlain', base: 95, coin: 280, name: 'ใบบอกจากพระอาราม', text: 'นำใบบอกนี้ไปส่งออกญาวังที่เขตพระราชฐาน ผ่านท้องพระโรงไปออกประตูด้านหลังพระมหาปราสาท' },
  { id: 'q50', by: 'gatelord', min: 300, gather: 'ร่องรอย', court: 1, zone: 'grand', n: 3, base: 100, coin: 260, name: 'เงาบนกำแพง', text: 'เมื่อคืนยามได้ยินเสียงบนกำแพงตะวันตก ข้าไม่อยากให้ลือกันทั้งวัง เจ้าเดินดูเงียบๆ แล้วหาร่องรอยมาสามอย่าง' },
  { id: 'q51', by: 'gatelord', min: 300, after: 'q50', gather: 'ที่นัดพบ', court: 1, zone: 'grand', base: 140, coin: 380, name: 'ตามคนหาบหญ้า', text: 'คืนนี้คนหาบหญ้าจะออกจากหลังโรงช้าง ตามไปให้ถึงที่นัดพบ อย่าเข้าใกล้ และอย่าขยับตอนเขาเหลียวหลัง' },
  { id: 'q52', by: 'gatelord', min: 600, after: 'q51', gather: 'หัวหน้าไส้ศึก', court: 1, zone: 'grand', base: 330, coin: 1300, item: 'shoulder5', name: 'คืนจับไส้ศึก', text: 'ขุนเทพโกศลจะกลับไปที่ข้างวิหารอีกครั้งคืนนี้ พาตัวเองไปก่อนเขา และเตรียมยาหม้อไปด้วย เขาไม่มาคนเดียวแน่' },
  { id: 'q53', by: 'royalstable', min: 400, gather: 'คู่ประลอง', court: 1, zone: 'grand', n: 3, base: 260, coin: 900, item: 'waist5', name: 'ประลองหน้าโรงช้าง', text: 'ลานหน้าโรงช้างเปิดรับคนมีฝีมือ สามยก สามคน ห้ามขี่สัตว์ ห้ามออกนอกวง แพ้แล้วกลับมาสู้คนเดิมได้' },
  { id: 'q54', by: 'gatelord', min: 600, after: 'q52', talk: 'chamberlain', cut: 'court', base: 220, coin: 800, item: 'legs6', name: 'กุญแจวัง', text: 'กุญแจประตูตะวันตกอยู่ในมือเราแล้ว นำไปคืนออกญาวังที่เขตพระราชฐานด้วยมือเจ้าเอง ท่านจะอยากเห็นหน้าเจ้า' },
  { id: 'q55', by: 'commander', min: 100, talk: 'kenzo', base: 60, coin: 160, name: 'สารถึงบ้านญี่ปุ่น', text: 'ชาวญี่ปุ่นตั้งบ้านอยู่ริมแม่น้ำทางใต้ของกรุง ออกประตูทิศใต้แล้วนำใบบอกนี้ไปให้ออกขุนเคนโซที่ลานฝึก' },
  { id: 'q56', by: 'kenzo', min: 400, gather: 'นักดาบ', court: 1, zone: 'japan', n: 3, base: 280, coin: 950, item: 'arms6', name: 'สามดาบที่ลานฝึก', text: 'กรมอาสารับแต่คนที่ยืนอยู่ในวงได้ สู้กับคนของข้าสามคน ทีละคน ห้ามขี่สัตว์ ห้ามออกนอกวง' },
  { id: 'q57', by: 'oharu', min: 100, gather: 'โคมหิน', zone: 'japan', n: 5, base: 85, coin: 240, item: 'feet4', name: 'จุดโคมทางศาลเจ้า', text: 'ลมแม่น้ำพัดโคมหินดับหมดทั้งทาง ช่วยจุดให้ห้าดวงก่อนค่ำ คนเรือจะได้เห็นทางมาไหว้' },
  { id: 'q58', by: 'tokube', min: 200, talk: 'armorer', base: 110, coin: 420, name: 'ทองแดงจากนางาซากิ', text: 'หลวงช่างในกรุงสั่งทองแดงไว้ตั้งแต่ลมก่อน บอกท่านว่าของถึงท่าแล้ว ให้ส่งคนมารับ' },
  { id: 'q59', by: 'muneto', min: 500, kill: 'pirate', n: 8, base: 240, coin: 780, item: 'head5', name: 'เหล็กที่ถูกปล้น', text: 'เหล็กทรายของข้าอยู่ในค่ายสลัดที่ท่าเรือสำเภา ข้ามน้ำไปฝั่งตะวันออก ไล่พวกมันออกไปแล้วคนของข้าจะไปขนเอง' },
  { id: 'q32', by: 'caver', min: 1000, kill: 'bat', n: 9, base: 270, coin: 720, item: 'legs5', name: 'เสียงปีกในความมืด', text: 'ค้างคาวฝูงนี้ตัวเท่าแมว มันพุ่งใส่คบไฟทุกดวง ไล่มันไปให้พ้นทางเดินที' },
  { id: 'q33', by: 'caver', min: 1300, gather: 'แก้วผลึก', zone: 'cave', n: 5, base: 320, coin: 900, item: 'feet5', name: 'แก้วใต้เขา', text: 'ผลึกแก้วสีฟ้าขึ้นอยู่ตามพื้นถ้ำ ช่างในวังรับซื้อแพง ทุบมาให้ข้าห้ากอ' },
  { id: 'q34', by: 'caver', min: 2200, kill: 'naga', n: 1, base: 820, coin: 3200, item: 'arms5', name: 'พญานาคเฝ้าสมบัติ', text: 'พญานาคขนดกายอยู่บนกองทองท้ายถ้ำ ตอนท่านเงื้อเศียรขึ้นให้ถอยก่อน แล้วค่อยสวนตอนเศียรลงใกล้พื้น' },
  { id: 'q35', by: 'vanguard', min: 5500, kill: 'royalguard', n: 10, base: 1300, coin: 4200, item: 'legs7', name: 'ทะลวงแนวองครักษ์', text: 'พวกหน้าประตูไม่ใช่ทหารเลว มันคือองครักษ์ของจอมทัพ ฝ่าไปพร้อมกับทหารเรา' },
  { id: 'q36', by: 'vanguard', min: 5800, gather: 'คลังดินปืน', zone: 'warcamp', n: 3, base: 1450, coin: 4800, item: 'arms7', name: 'เผาคลังดินปืน', text: 'ในค่ายมีคลังดินปืนสามหลัง จุดชนวนแล้ววิ่งหนีให้ทัน ถ้ามันเหลือปืนไว้ กำแพงกรุงรับไม่ไหวแน่' },
  { id: 'q37', by: 'vanguard', min: 6300, kill: 'warbeast', n: 3, base: 1700, coin: 6000, item: 'shoulder7', name: 'ล้มช้างศึก', text: 'ช้างศึกสามเชือกยืนคุมลานกลางค่าย ล้มมันให้หมดก่อน แล้วจอมทัพจะไม่มีทางหนี' },
  { id: 'q38', by: 'vanguard', min: 7000, kill: 'overlord', n: 1, base: 3400, coin: 18000, item: 'head7', name: 'ศึกสุดท้าย', text: 'จอมทัพรออยู่หน้าพลับพลา จบศึกนี้เสีย แล้วเราจะได้กลับบ้านกันทุกคน' },
  { id: 'q39', by: 'vanguard', min: 7000, after: 'q38', talk: 'chamberlain', base: 2600, coin: 12000, end: 1, name: 'ใบบอกชัยชนะ', text: 'นำใบบอกนี้ไปส่งออกญาวังที่เขตพระราชฐาน ออกประตูตะวันออกในกรุง เดินผ่านพระราชวังไปหลังพระมหาปราสาท' },
  { id: 'q22', by: 'warchief', min: 3000, kill: 'lancer', n: 10, base: 720, coin: 1900, item: 'legs6', name: 'ตรึงแนวทุ่ง', text: 'ทหารทวนข้าศึกดันแนวเราทั้งวัน ลงไปรบเคียงข้างทหารเรา ตีให้มันถอย' },
  { id: 'q23', by: 'warchief', min: 3300, gather: 'ธง', zone: 'duel', n: 3, base: 780, coin: 2100, item: 'arms6', name: 'ชักธงชัย', text: 'ข้าศึกปักธงเขียวไว้สามจุด ยืนคุมที่ธงให้ครบห้าอึดใจ แล้วชักธงแดงของเราขึ้นแทน' },
  { id: 'q24', by: 'mahout', min: 3600, kill: 'cavalry', n: 6, base: 860, coin: 2400, item: 'shoulder6', name: 'ตัดกำลังม้า', text: 'ทหารม้ามันวิ่งกวนเท้าช้างข้าจนตื่น ปราบม้าศึกพวกนั้นหกม้าก่อนออกชน' },
  { id: 'q25', by: 'warchief', min: 4200, kill: 'warlord', n: 1, base: 1700, coin: 7000, item: 'torso7', name: 'ยุทธหัตถี', text: 'ขี่ช้างไปกลางทุ่งด้านเหนือ พอแม่ทัพข้าศึกพุ่งชนให้ไสช้างเข้ารับแล้วดันให้ชนะ ช้างไม่มีก็ยืมจากหลวงคชบาล' },
  { id: 'q17', by: 'ricefarmer', min: 0, gather: 'ข้าว', zone: 'village', n: 6, base: 11, coin: 28, name: 'ลงแขกเกี่ยวข้าว', text: 'ช่วยเกี่ยวข้าวในนาหลังบ้านหกกอ ตรงที่มีเครื่องหมายสีทองลอยอยู่' },
  { id: 'q18', by: 'angler', min: 0, gather: 'ปลา', zone: 'village', n: 3, base: 13, coin: 36, name: 'ปลาขึ้นคลอง', text: 'ยืนที่ปลายท่าน้ำหรือริมตลิ่ง หย่อนเบ็ดแล้วรอ พอทุ่นจมให้ตวัดทันที เอามาสามตัว' },
  { id: 'q19', by: 'vendor', min: 5, talk: 'grocer', base: 15, coin: 55, name: 'หาบของเข้ากรุง', text: 'หาบผลไม้สองกระบุงนี้ออกประตูทางทิศตะวันตกไปส่งแม่บุญมีที่ตลาดในกรุง' },
  { id: 'q20', by: 'ricefarmer', min: 15, gather: 'วัว', zone: 'village', n: 2, base: 17, coin: 48, item: 'waist1', name: 'วัวหลงทุ่ง', text: 'วัวข้าหลุดไปเล็มหญ้ากลางทุ่ง ไปจูงมันกลับเข้าคอกริมคลองให้ครบสองตัว' },
  { id: 'q21', by: 'grocer', min: 40, kill: 'thug', n: 6, base: 34, coin: 95, item: 'feet1', name: 'เปิดทางเกวียน', text: 'กองเกวียนข้าโดนโจรในป่าชายทุ่งดักทุกเที่ยว ไล่มันไปให้พ้นทางที' },
  ...TALES,
  ...[[1, 60], [2, 600], [3, 1200]].map(([d, min]) => ({ id: 'w' + d, by: 'crier', min, dyn: d, n: 1, base: 60, coin: 100, steps: [], name: 'หมายหลวง', text: '' })),
];

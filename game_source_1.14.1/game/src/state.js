// กติกาเกมล้วน ไม่แตะหน้าจอ: ฝั่ง online ใช้ไฟล์นี้บนเซิร์ฟเวอร์เป็นผู้ตัดสิน
import { pay, RANKS, rankOf, slow, MAX_SAKDINA, ITEMS, QUESTS, WEAPONS, MOUNTS } from './data.js';
let KEY = 'ayutthaya-save-1'; export const slot = k => { KEY = k; }; // โหมดนักพัฒนาใช้ช่องเซฟแยก
export const fresh = (name, weapon) => ({ v: 1, name, weapon, sakdina: 0, coin: 60, zone: 'village', hp: 1e9, en: 100, bag: { potion: 3 }, equip: { weapon: weapon + '0', torso: 'torso0', waist: 'waist0', legs: 'legs0' }, quests: {}, done: {}, mounts: [], mount: null });
export const save = s => { try { localStorage.setItem(KEY, JSON.stringify(s)); return true; } catch { return false; } };
export const load = () => { try { const s = JSON.parse(localStorage.getItem(KEY)); return s?.v === 1 ? s : null; } catch { return null; } };
export function stats(s) {
  const r = rankOf(s.sakdina); let hp = 110 + r * 55, def = r * 2, atk = ITEMS[s.equip.weapon].atk;
  for (const k in s.equip) { const i = ITEMS[s.equip[k]]; if (i && k !== 'weapon') { hp += i.hp; def += i.def; } }
  atk *= 1 + r * .06; const k = Math.max(0, Math.min(r, s.rite || 1) - 1); hp *= 1 + k * .02; atk *= 1 + k * .015; const m = s.mount && MOUNTS[s.mount]; if (m) { atk *= m.atk; hp *= 1 + m.hp; }
  return { rank: r, maxHp: Math.round(hp), def, atk, wep: WEAPONS[s.weapon], maxEn: 100 + r * 8 };
}
export function gain(s, base) {
  const a = rankOf(s.sakdina), v = Math.max(base >= 5 ? 1 : .05, base * slow(s.sakdina));
  const got = Math.min(MAX_SAKDINA - s.sakdina, base >= 5 ? Math.round(v) : v); s.sakdina = Math.round((s.sakdina + got) * 100) / 100;
  return { got, up: rankOf(s.sakdina) > a ? rankOf(s.sakdina) : null };
}
export const hurt = (raw, def) => Math.max(1, Math.round(raw * 60 / (60 + def)));
export const avail = (s, by) => QUESTS.filter(q => q.by === by && !q.auto && !(s.pro === 1 && !s.done.first3) && !s.quests[q.id] && s.sakdina >= q.min && (!q.after || s.done[q.after])).sort((a, b) => (s.done[a.id] || 0) - (s.done[b.id] || 0));
export const need = q => q.n || 1;
export const ready = (s, q) => (s.quests[q.id]?.c ?? -1) >= need(q);
export const accept = (s, id) => { s.quests[id] = { c: 0 }; };
export function progress(s, kind, what) {
  const hit = []; for (const q of QUESTS) { const p = s.quests[q.id]; if (p && q[kind] === what && p.c < need(q)) { p.c++; hit.push(q); } } return hit;
}
export function reward(s, q) {
  const again = s.done[q.id] || 0, k = again && !q.dyn ? .6 : 1; delete s.quests[q.id]; s.done[q.id] = again + 1;
  const coin = Math.round(q.coin * k), item = q.item === 'wep1' ? s.weapon + 1 : q.item; s.coin += coin; if (item && !again) addItem(s, item);
  return { coin, item: !again && item, ...gain(s, pay(q, again)) };
}
export const addItem = (s, id, n = 1) => { s.bag[id] = (s.bag[id] || 0) + n; };
export const canWear = (s, i) => rankOf(s.sakdina) >= i.tier && (!i.weapon || i.weapon === s.weapon);
export function equip(s, id) {
  const i = ITEMS[id]; if (!i?.slot || !s.bag[id] || !canWear(s, i)) return false;
  const old = s.equip[i.slot]; if (--s.bag[id] <= 0) delete s.bag[id]; if (old) addItem(s, old); s.equip[i.slot] = id; return true;
}
export function buy(s, id) { const i = ITEMS[id]; if (s.coin < i.cost || (i.slot && !canWear(s, i))) return false; s.coin -= i.cost; addItem(s, id); return true; }
export function sell(s, id) { if (!s.bag[id]) return 0; const c = Math.floor(ITEMS[id].cost * .35); if (--s.bag[id] <= 0) delete s.bag[id]; s.coin += c; return c; }
export function buyMount(s, m) { const d = MOUNTS[m]; if (s.mounts.includes(m) || rankOf(s.sakdina) < d.rank || s.coin < d.cost) return false; s.coin -= d.cost; s.mounts.push(m); return true; }

// ย้ายเซฟข้ามเครื่องหรือข้ามโปรแกรม: ตรวจทุกช่องก่อนรับ เพราะไฟล์มาจากนอกเกม
export const exportSave = s => JSON.stringify({ game: 'sakdina-ayutthaya', save: s });
export function importSave(text) {
  let j; try { j = JSON.parse(text); } catch { return null; } const q = j?.game === 'sakdina-ayutthaya' ? j.save : null, own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k); if (!q || q.v !== 1 || !own(WEAPONS, q.weapon)) return null;
  const num = (v, a, b, d) => Number.isFinite(v) ? Math.min(b, Math.max(a, v)) : d, s = fresh(String(q.name || 'นายจัน').slice(0, 24), q.weapon), qid = new Set(QUESTS.map(x => x.id));
  s.sakdina = num(q.sakdina, 0, MAX_SAKDINA, 0); s.coin = Math.floor(num(q.coin, 0, 1e9, 60)); s.hp = num(q.hp, 1, 1e9, 1e9); s.en = num(q.en, 0, 1e4, 100); if (typeof q.zone === 'string' && /^[a-z]+$/.test(q.zone)) s.zone = q.zone; s.tod = num(q.tod, 0, 24, 8); if (q.rite) s.rite = Math.floor(num(q.rite, 1, 7, 1));
  s.bag = {}; for (const k of Object.keys(q.bag || {})) if (own(ITEMS, k) && q.bag[k] > 0) s.bag[k] = Math.floor(num(q.bag[k], 1, 999, 1));
  for (const k of Object.keys(q.equip || {})) if (own(ITEMS, q.equip[k]) && ITEMS[q.equip[k]].slot === k && (k !== 'weapon' || ITEMS[q.equip[k]].weapon === s.weapon)) s.equip[k] = q.equip[k];
  for (const k of Object.keys(q.quests || {})) if (qid.has(k)) s.quests[k] = { ...q.quests[k], c: num(q.quests[k]?.c, 0, 999, 0) }; for (const k of Object.keys(q.done || {})) if (qid.has(k)) s.done[k] = typeof q.done[k] === 'number' ? num(q.done[k], 0, 1e6, 1) : q.done[k] ? 1 : 0;
  if (q.fl && typeof q.fl === 'object') { s.fl = {}; for (const k of Object.keys(q.fl).slice(0, 20)) if (/^[a-z0-9]{1,8}$/.test(k) && /^[a-z]{1,8}$/.test(q.fl[k])) s.fl[k] = q.fl[k]; }
  if (q.pro === 1 || q.pro === 2) s.pro = q.pro; s.mounts = (Array.isArray(q.mounts) ? q.mounts : []).filter(m => own(MOUNTS, m)); s.mount = s.mounts.includes(q.mount) ? q.mount : null; return s;
}

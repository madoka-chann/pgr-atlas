// 大家投票采纳了的地点，就算在新位置上。打开网页时把资料里的位置改掉，再摆模型：
// 后面的地图、搜索、列表、卡片、路线、事件都照改过的资料走，不用各自知道投票这回事。票被别处超过，下次打开就跟着换。
// 投票那边仍然记得正文给的原位置，“原来的位置就对”照样能投。
import { MARKED } from '../shared/maps.mjs'; import { LOCKED, nests } from './marks-text.mjs';
const LAST = 'pgr-map-votes-last', WEEK = 6048e5;
// 打开网页不等它：和资料一起问，摆模型时票已经到了就用，没到就用这个浏览器上次收到的，第一次来又没到的按原位置摆。
// 后到的票由 crowd.mjs 收下、记住，先在新位置立一座，下次打开全部跟过去
export function votesNow(url) { let got = null; try { const o = JSON.parse(localStorage.getItem(LAST)); if (o && Date.now() - o.t < WEEK) got = o.p; } catch { /* 存不了就只看这次问到的 */ }
  // 问到了马上记住：跳去别的图时，那边一打开就用得上，不会来回跳。done 等这次问完，问不到也算完
  const done = fetch(url + '/now', { cache: 'no-store', signal: AbortSignal.timeout(15000) }).then(r => r.ok ? r.json() : null).then(o => { if (!o) return; got = o.mode === 'off' ? {} : o.p; try { if (o.mode === 'off') localStorage.removeItem(LAST); else localStorage.setItem(LAST, JSON.stringify({ t: Date.now(), p: got })); } catch { /* 同上 */ } }).catch(() => {}); return Object.assign(() => got || {}, { done }); }
// 这一处现在该在哪：[a, b, 哪张图]，没人采纳、不能挪的是 null
export const settledAt = (votes, id, all) => { const [, , spots, lead, stand] = votes[id] || [], c = stand && spots.find(c => c[0] === lead), e = all.get(id); if (!c || c[2]?.in || !e || e.from || LOCKED.has(id)) return null; const [a, b, k = 'earth'] = c.slice(2); return MARKED.includes(k) ? [a, b, k] : null; };
// 放进别的地点里的，成了那张卡片里的一页，和那里原来的几处模型排在一起。p 是它自己的资料，记上 within；hosts 是写着外面那处的几份资料
const KEEP = ['name', 'desc', 'first', 'lm', 'turn', 'k', 'light', 'dim', 'lift', 'stage', 'note', 'expo'];
export function tuck(e, id, p, city, hosts) { const v = { ...Object.fromEntries(KEEP.filter(k => e.data[k] != null).map(k => [k, e.data[k]])), id, inn: true }; p.within = city; for (const h of hosts) h.views = [...h.views || [], v, ...(e.data.views || []).map(w => ({ ...w, part: id })) /* 它自己也有几处的，一起带过去 */]; }
export function untuck(id, p, hosts) { delete p.within; for (const h of hosts) { h.views = (h.views || []).filter(v => !(v.inn && v.id === id) && v.part !== id); if (!h.views.length) delete h.views; } }
// all 是 marks-text.mjs 的 places（正文给的位置）；info、earth、boards 就地改。返回 编号对 { at 新位置, was 原来在哪张图 }
export function adopt(votes, { all, info, earth, boards }) { const out = new Map();
  for (const id in votes) { const to = settledAt(votes, id, all); if (!to) continue;
    const [a, b, k] = to; let was = null, old = null; for (const n in boards) { const i = boards[n].places.findIndex(p => p.id === id); if (i >= 0) { [old] = boards[n].places.splice(i, 1); was = n; } }
    let p = info.get(id); if (!p) info.set(id, p = { ...info.get(old?.of), ...old, id, of: undefined }); if (!was && p.lat != null) was = 'earth'; const land = k === 'earth';
    if (land) { if (old) { const { x, z, up, r, of, ...more } = old; Object.assign(p, more, { up: 0 }); } if (!earth.includes(p)) earth.push(p); Object.assign(p, { lat: a, lon: b, dx: 0, dz: 0, r: old?.r || p.r ? Math.min(16, old?.r || p.r) : undefined }); }
    else { Object.assign(p, { lat: null, lon: null }); boards[k].places.push(old ? { ...old, x: a, z: b } : { id, x: a, z: b, r: Math.min(26, p.r || 16), up: 0 }); }
    p.on = k; p.sure = 'voted'; out.set(id, { at: land ? [a, b] : [a, b, k], was }); }
  // 位置都挪好了，再把放进别处的收进去：从原来那张图上拿掉，只在外面那处的卡片里
  const put = Object.entries(votes).flatMap(([id, [, , spots, lead, stand]]) => { const c = stand && spots.find(c => c[0] === lead); return c?.[2]?.in ? [[id, c[2].in, c[1]]] : []; });
  for (const [id, city] of nests(put, all).to) { const c = info.get(city); if (!c) continue; for (const n in boards) boards[n].places = boards[n].places.filter(p => p.id !== id); let p = info.get(id); if (!p) info.set(id, p = { ...all.get(id).data, id }); Object.assign(p, { lat: null, lon: null }); for (const k of ['x', 'z', 'on']) delete p[k]; tuck(all.get(id), id, p, city, [c, ...Object.values(boards).flatMap(b => b.places).filter(b => b.id === city && b.views)]); }
  return out; }

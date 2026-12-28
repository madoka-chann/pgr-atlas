// 大家投票采纳了的地点，就算在新位置上。打开网页时把资料里的位置改掉，再摆模型：
// 后面的地图、搜索、列表、卡片、路线、事件都照改过的资料走，不用各自知道投票这回事。票被别处超过，下次打开就跟着换。
// 投票那边仍然记得正文给的原位置，“原来的位置就对”照样能投。
import { MARKED } from '../shared/maps.mjs'; import { LOCKED } from './marks-text.mjs';
const LAST = 'pgr-map-votes-last', WEEK = 6048e5;
// 打开网页不等它：和资料一起问，摆模型时票已经到了就用，没到就用这个浏览器上次收到的，第一次来又没到的按原位置摆。
// 后到的票由 crowd.mjs 收下、记住，先在新位置立一座，下次打开全部跟过去
export function votesNow(url) { let got = null; try { const o = JSON.parse(localStorage.getItem(LAST)); if (o && Date.now() - o.t < WEEK) got = o.p; } catch { /* 存不了就只看这次问到的 */ }
  // 问到了马上记住：跳去别的图时，那边一打开就用得上，不会来回跳。done 等这次问完，问不到也算完
  const done = fetch(url + '/now', { cache: 'no-store', signal: AbortSignal.timeout(15000) }).then(r => r.ok ? r.json() : null).then(o => { if (!o) return; got = o.mode === 'off' ? {} : o.p; try { if (o.mode === 'off') localStorage.removeItem(LAST); else localStorage.setItem(LAST, JSON.stringify({ t: Date.now(), p: got })); } catch { /* 同上 */ } }).catch(() => {}); return Object.assign(() => got || {}, { done }); }
// 这一处现在该在哪：[a, b, 哪张图]，没人采纳、不能挪的是 null
export const settledAt = (votes, id, all) => { const [, , spots, lead, stand] = votes[id] || [], c = stand && spots.find(c => c[0] === lead), e = all.get(id); if (!c || !e || e.from || LOCKED.has(id)) return null; const [a, b, k = 'earth'] = c.slice(2); return MARKED.includes(k) ? [a, b, k] : null; };
// all 是 marks-text.mjs 的 places（正文给的位置）；info、earth、boards 就地改。返回 编号对 { at 新位置, was 原来在哪张图 }
export function adopt(votes, { all, info, earth, boards }) { const out = new Map();
  for (const id in votes) { const to = settledAt(votes, id, all); if (!to) continue;
    const [a, b, k] = to; let was = null, old = null; for (const n in boards) { const i = boards[n].places.findIndex(p => p.id === id); if (i >= 0) { [old] = boards[n].places.splice(i, 1); was = n; } }
    let p = info.get(id); if (!p) info.set(id, p = { ...info.get(old?.of), ...old, id, of: undefined }); if (!was && p.lat != null) was = 'earth'; const land = k === 'earth';
    if (land) { if (old) { const { x, z, up, r, of, ...more } = old; Object.assign(p, more, { up: 0 }); } if (!earth.includes(p)) earth.push(p); Object.assign(p, { lat: a, lon: b, dx: 0, dz: 0, r: old?.r || p.r ? Math.min(16, old?.r || p.r) : undefined }); }
    else { Object.assign(p, { lat: null, lon: null }); boards[k].places.push(old ? { ...old, x: a, z: b } : { id, x: a, z: b, r: Math.min(26, p.r || 16), up: 0 }); }
    p.on = k; p.sure = 'voted'; out.set(id, { at: land ? [a, b] : [a, b, k], was }); }
  return out; }

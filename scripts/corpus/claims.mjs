// 网站上的每一条结论：编号、写了什么、从哪一章开始给人看（gate）。账本 audit/ledger.jsonl 用这里的编号指过来。
// 地点、停靠点自己的 cite 不用再抄进账本，verify 会一起查。
import { createHash } from 'node:crypto';
export const LEDGER = 'audit/ledger.jsonl';
export const sum = t => createHash('sha256').update(t).digest('hex').slice(0, 8);
export function claims({ earth = [], other = [], people = {}, story = {}, days = [], route = [] }) {
  const all = new Map(), put = (id, parts, gate, of) => { let k = id; for (let i = 2; all.has(k); i++) k = `${id}~${i}`; all.set(k, { text: parts.map(p => p ?? '').join('|'), gate: gate || null }); if (of) all.id.set(of, k); }; all.id = new Map(); // 同一组里同名的站会带 ~2，用 all.id 从那一站查编号
  for (const p of [...earth, ...other]) put(`place/${p.id}`, [p.name, p.lat, p.lon, p.sure, p.why], p.first);
  for (const g of people.groups || []) put(`group/${g.id}`, [g.name, g.desc]);
  for (const p of people.people || []) { put(`person/${p.id}`, [p.name, p.group, p.desc, p.born], p.first); for (const l of p.later || []) if (l.text) put(`later/${p.id}/${l.from}`, [l.text, ...(l.aka || []), l.group], l.from); if (p.fate) put(`fate/${p.id}`, [p.fate], p.fateFrom || p.first); }
  for (const l of people.links || []) put(`link/${l.a}/${l.b}/${l.kind}`, [l.label], l.from);
  for (const e of story.events || []) { put(`event/${e.id}`, [e.when, e.title, e.text]); if (e.places?.length) put(`event/${e.id}/places`, e.places); }
  for (const d of days) put(`day/${d.month}-${d.day}/${d.title}`, [d.year, d.month, d.day, d.title, d.text], d.node);
  for (const c of route) for (const g of c.groups) { put(`route/${c.id}/${g.who}`, [g.note], c.id, g); for (const s of g.stops) put(`route/${c.id}/${g.who}/${s.name}`, [s.name, s.say], c.id, s); }
  return all;
}
export const parse = s => s.split('\n').filter(Boolean).map((l, i) => { try { return { ...JSON.parse(l), i: i + 1 }; } catch { return { i: i + 1, broken: true }; } });

// 账本的写法对不对。不用资料库，网上的检查也跑这一条；引文对不对要在有资料库的电脑上跑 npm run corpus
export const LONG = 60;
export function ledger(rows, all) {
  const bad = [], seen = new Set(), no = (r, t) => bad.push(`${LEDGER} 第 ${r.i} 行${t}`);
  for (const r of rows) {
    if (r.broken) { no(r, '不是一行完整的 JSON'); continue; }
    if (!all.has(r.on)) no(r, `指的 ${r.on} 网站上没有了。改了编号就跟着改，结论删了就把这一行也删掉`);
    if (!/^[^\s:]+:\d+$/.test(r.at || '')) no(r, `的 at 要写成“剧本:行号”，现在是 ${r.at}`);
    if (!r.quote?.trim()) no(r, '没写 quote（原句）'); else if ([...r.quote].length > LONG) no(r, `的原句有 ${[...r.quote].length} 个字，最多 ${LONG}：只摘能证明的那一句，不要整段搬`);
    if (!/^[0-9a-f]{8}$/.test(r.sum || '')) no(r, '没有 sum，用 node scripts/corpus/cite.mjs 来加');
    const k = `${r.on} ${r.at} ${r.quote}`; if (seen.has(k)) no(r, '和前面重复了'); seen.add(k);
  }
  return bad;
}

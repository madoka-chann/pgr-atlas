// 拿资料库核对网站上的内容：node scripts/corpus/verify.mjs [--version 7.0.0] [--out 报告.md] [--all]
// 只报告，不改数据。“错”是引文对不上；“提醒”要人看原文再定。引文对得上只说明原文真有这句，不等于结论就对。
import fs from 'node:fs';
import path from 'node:path';
import { root, arg, which, open, locate, reader, norm, spot } from './lib.mjs';
import { claims, sum, parse, ledger, LEDGER } from './claims.mjs';
import { table } from '../english.mjs';

export const WHY = { quote: '引文在原文里找不到', chapter: '引文不在写的那一章', moved: '引文还在，行号变了', spoil: '可能提前剧透：人物、下落、关系的依据出自更后面的章节', later: '地点和行踪的依据出自更后面的章节', stale: '写了依据之后，结论又改过', bare: '还没有依据的结论', who: '名句的说话人和原文不一样', order: '行踪的顺序和原文先后不一样', empty: '大事没写章节，点不进剧情', term: '译名表和游戏里的官方译名不一样' };
export const HARD = ['quote', 'chapter'];

// data 是网站数据，rows 是账本，lines(剧本) 给出那一份的每一行，nodeOf(剧本) 是它在哪一章，within(章节) 是那一章的全部剧本
export function verify({ data, rows, lines, nodeOf, within, scripts }) {
  const out = [], say = (kind, on, text) => out.push({ kind, on, text }), all = claims(data), order = new Map(data.story.nodes.map(n => [n.id, n.order])), when = n => order.get(n);
  const look = (on, at, quote, node) => {
    const [doc, n] = spot(at), r = locate(lines(doc), quote, n);
    if (r.how === 'nodoc') say('quote', on, `没有 ${doc} 这份剧本`); else if (r.how === 'gone') say('quote', on, `${at} 没有这句：${quote}`); else if (r.how === 'changed') say('quote', on, `${at} 写的是“${quote}”，原文最像的是第 ${r.at} 行“${r.text.slice(0, 80)}”`); else if (r.how === 'moved' || r.how === 'split') say('moved', on, `${at} → ${doc}:${r.at}${r.how === 'split' ? '（跨了几行）' : ''}　${quote.slice(0, 30)}`);
    const real = nodeOf(doc); if (node && real && real !== node) say('chapter', on, `写的是 ${node}，${doc} 其实在 ${real}`); return !['nodoc', 'gone', 'changed'].includes(r.how);
  };
  const proof = new Map(), add = (id, doc) => { const n = when(nodeOf(doc)); if (n != null) proof.set(id, Math.min(proof.get(id) ?? Infinity, n)); else if (!proof.has(id)) proof.set(id, Infinity); };
  for (const p of [...data.earth, ...data.other]) if (p.cite) { const c = p.cite, id = `place/${p.id}`; if (!c.movie) { if (!within(c.node).some(d => ['same', 'moved', 'split'].includes(locate(lines(d), c.quote, null, true).how))) say('quote', id, `${c.node} 里没有这句：${c.quote}`); else proof.set(id, when(c.node)); } else if (look(id, `${c.movie}:${c.line}`, c.quote, c.node)) add(id, c.movie); }
  for (const r of rows) if (!r.broken && all.has(r.on)) { if (look(r.on, r.at, r.quote)) add(r.on, spot(r.at)[0]); }
  const old = new Map(); for (const r of rows) if (all.has(r.on)) old.set(r.on, (old.get(r.on) || false) || r.sum === sum(all.get(r.on).text)); for (const [id, ok] of old) if (!ok) say('stale', id, all.get(id).text.slice(0, 120));
  for (const [id, c] of all) { if (!proof.has(id)) { if (!old.has(id)) say('bare', id, c.text.slice(0, 80)); continue; } const g = when(c.gate), p = proof.get(id); if (g != null && p < Infinity && p > g) say(/^(person|fate|link)/.test(id) ? 'spoil' : 'later', id, `从 ${c.gate} 就给人看，依据最早在 ${data.story.nodes.find(n => n.order === p).id}　${c.text.slice(0, 60)}`); }
  for (const [id, s] of Object.entries(data.stops || {})) for (const at of (s.cite || '').split(/\s+/).filter(Boolean)) { const [doc, n] = spot(at), L = lines(doc); if (!L.length) say('quote', `stops/${id}`, `没有 ${doc} 这份剧本`); else if (!L.some(l => l.n === n)) say('quote', `stops/${id}`, `${doc} 没有第 ${n} 行`); }
  for (const p of data.people.people || []) if (p.cite && !rows.some(r => r.on === `person/${p.id}` && locate(lines(spot(r.at)[0]), p.cite, null, true).how !== 'gone') && !scripts.has(p.cite)) say('quote', `person/${p.id}`, `整个剧情里没有这句：${p.cite}`);
  for (const w of data.words || []) { const hit = within(w.node).map(d => [d, locate(lines(d), w.text, null, true)]).find(([, r]) => ['same', 'moved', 'split'].includes(r.how)), id = `words/${w.node}/${w.text.slice(0, 10)}`; if (!hit) say('quote', id, `${w.node} 里没有这句：${w.text}`); else { const l = lines(hit[0]).find(l => l.n === hit[1].at), a = norm(l?.who), b = norm(w.who === '旁白' ? '' : w.who); if (hit[1].how !== 'split' && a !== b && !(a && (b.includes(a) || a.includes(b)))) say('who', id, `网站写 ${w.who}，${hit[0]}:${l.n} 写 ${l.who || '（旁白）'}`); } }
  for (const e of data.story.events) if (!e.now?.length && !e.from?.length) say('empty', `event/${e.id}`, e.title);
  // 行踪：同一组里每一站最早的依据应该越来越晚。倒叙是正常的，所以只提醒
  const pos = at => { const [d, n] = spot(at), L = within(nodeOf(d)); return L.indexOf(d) * 1e4 + n; };
  for (const c of data.route) for (const g of c.groups) { let last = -1, name = ''; for (const s of g.stops) { const a = rows.filter(r => r.on === all.id.get(s) && nodeOf(spot(r.at)[0]) === c.id).map(r => pos(r.at)); if (!a.length) continue; const m = Math.min(...a); if (m < last) say('order', `route/${c.id}/${g.who}`, `“${s.name}”排在“${name}”后面，依据却更早`); last = m; name = s.name; } }
  return out;
}
// 译名：表里写“官方”的要和游戏一样；写“非官方”的，游戏里要是有，就该换。同一个中文名有好几种官方译法时，对上一种就算对
export function named(g, rows, official) { const out = [], key = s => String(s).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu, ''); for (const r of rows) { const o = [...new Set(official(r.zh).map(t => t[g]).filter(Boolean))]; if (o.length && !o.some(v => key(v) === key(r.en))) out.push({ kind: 'term', on: `${g}/${r.zh}`, text: `网站 ${r.en}（${r.sure}）　游戏 ${o.slice(0, 4).join('、')}` }); } return out; }

export const site = (dir = root) => { const J = n => JSON.parse(fs.readFileSync(path.join(dir, 'public/data', n + '.json'), 'utf8')); return Object.fromEntries(['earth', 'other', 'people', 'story', 'days', 'route', 'stops', 'words'].map(n => [n, J(n)])); };
export const rows = (dir = root) => { const f = path.join(dir, LEDGER); return fs.existsSync(f) ? parse(fs.readFileSync(f, 'utf8')) : []; };
export function source(db) {
  const q = db.prepare('select doc, node from docs').all(), node = new Map(q.map(r => [r.doc, r.node])), by = new Map(), text = norm; for (const r of db.prepare("select doc, node from docs where kind in ('movie','drama') and node is not null order by ord, doc").all()) by.set(r.node, [...by.get(r.node) || [], r.doc]);
  const has = s => { const long = s.split(/[^\p{L}\p{N}]+/u).sort((a, b) => b.length - a.length)[0]; return db.prepare('select text from lines where instr(text, ?) > 0').all(long).some(r => text(r.text).includes(text(s))) || db.prepare("select text from lines where doc in (select doc from docs where kind in ('movie','drama'))").all().some(r => text(r.text).includes(text(s))); }; // 原文中间夹着记号或换行时，第一种找不到，再慢慢找一遍
  return { lines: reader(db), nodeOf: d => node.get(d) ?? null, within: n => by.get(n) || [], scripts: { has } };
}
if (process.argv[1] === import.meta.filename) {
  const file = which(arg('version')), db = await open(file), data = site(), L = rows(), bad = ledger(L, claims(data)); for (const b of bad) console.error('✗ ' + b);
  const T = db.prepare('select zh,tw,ja,ko,en from terms where zh = ?'), out = [...verify({ data, rows: L, ...source(db) }), ...['en', 'ja', 'ko', 'tw'].flatMap(g => named(g, table(g), zh => T.all(zh)))], by = Object.groupBy(out, o => o.kind), max = process.argv.includes('--all') ? Infinity : 8;
  const all = claims(data), md = [`# 网站内容和游戏原文核对`, '', `资料库 ${path.basename(file)}，网站结论 ${all.size} 条，账本 ${L.length} 行。引文对得上，只说明原文真有这句，不等于结论就对。`, ''];
  console.log(`${path.basename(file)}　结论 ${all.size} 条，账本 ${L.length} 行`);
  for (const [k, t] of Object.entries(WHY)) { const a = by[k] || []; console.log(`${HARD.includes(k) ? (a.length ? '✗' : '✓') : '·'} ${t}：${a.length}`); for (const o of a.slice(0, max)) console.log(`    ${o.on}　${o.text}`); if (a.length > max) console.log(`    还有 ${a.length - max} 条，加 --all 或 --out 看全部`); if (a.length) md.push(`## ${t}（${a.length}）`, '', ...a.map(o => `- \`${o.on}\`　${o.text.replaceAll('\n', ' / ')}`), ''); }
  if (arg('out')) fs.writeFileSync(arg('out'), md.join('\n')); process.exitCode = bad.length || HARD.some(k => by[k]?.length) ? 1 : 0;
}

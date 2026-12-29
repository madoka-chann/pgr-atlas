// 两版游戏差在哪，网站上哪些内容要跟着看：node scripts/corpus/diff.mjs 7.0.0 7.1.0 [--out 报告.md]
// 新剧本、改过的剧本、没了的剧本，新章节，网站引用过的句子有没有动，名字的新译法。只报告，不改数据。
import fs from 'node:fs';
import { arg, which, open, locate, reader, spot } from './lib.mjs';
import { site, rows } from './verify.mjs';
import { LABEL } from './build.mjs';

// 网站用到的每一句：[用在哪, 剧本, 行号, 原句]
export function used(data, L) { const out = L.filter(r => !r.broken).map(r => [r.on, ...spot(r.at), r.quote]); for (const p of [...data.earth, ...data.other]) if (p.cite?.movie) out.push([`place/${p.id}`, p.cite.movie, p.cite.line, p.cite.quote]); for (const [id, s] of Object.entries(data.stops || {})) for (const at of (s.cite || '').split(/\s+/).filter(Boolean)) out.push([`stops/${id}`, ...spot(at), null]); return out; }
// a、b 是两版的 { docs: Map(剧本 → { kind, hash, name, chapter }), lines, chapters: Map(编号 → 名字), terms: Map(中文 → { en, ja, ko, tw }) }
export function diff(a, b, uses) {
  const add = [], gone = [], change = [], hit = [], shift = [], name = [], chapter = [...b.chapters].filter(([id]) => !a.chapters.has(id));
  for (const [d, x] of b.docs) { const y = a.docs.get(d); if (!y) add.push([d, x]); else if (y.hash !== x.hash) change.push([d, x]); } for (const [d, x] of a.docs) if (!b.docs.has(d)) gone.push([d, x]);
  const moved = new Set([...change, ...gone].map(([d]) => d));
  for (const [on, doc, n, quote] of uses) { if (!moved.has(doc)) continue; const q = quote ?? a.lines(doc).find(l => l.n === n)?.text, r = q ? locate(b.lines(doc), q, n) : { how: 'gone' }; if (r.how === 'same') continue; (r.how === 'moved' || r.how === 'split' ? shift : hit).push({ on, at: `${doc}:${n}`, how: r.how, to: r.at, quote: q || '', text: r.text || '' }); }
  for (const [zh, x] of b.terms) { const y = a.terms.get(zh); if (y) for (const g of ['tw', 'ja', 'ko', 'en']) if (x[g] && y[g] && x[g] !== y[g]) name.push([zh, g, y[g], x[g]]); }
  return { add, gone, change, chapter, hit, shift, name };
}
export function load(db) { const terms = new Map(); for (const r of db.prepare("select * from terms where kind = 'names'").all()) if (!terms.has(r.zh)) terms.set(r.zh, r); return { docs: new Map(db.prepare('select doc, kind, hash, name, chapter, n from docs').all().map(r => [r.doc, r])), lines: reader(db), chapters: new Map(db.prepare('select id, name, grp from chapters order by ord').all().map(r => [r.id, `${r.name}（${r.grp}）`])), terms }; }
if (process.argv[1] === import.meta.filename) {
  const v = process.argv.slice(2).filter((a, i, all) => !a.startsWith('--') && !all[i - 1]?.startsWith('--')); if (v.length !== 2) { console.error('要写两个版本号，旧的在前'); process.exit(1); }
  const [x, y] = await Promise.all(v.map(async n => load(await open(which(n))))), r = diff(x, y, used(site(), rows())), md = [`# ${v[0]} → ${v[1]}`, ''], put = (t, a, f) => { console.log(`${t}：${a.length}`); if (a.length) md.push(`## ${t}（${a.length}）`, '', ...a.map(f), ''); }, count = a => Object.entries(Object.groupBy(a, ([, d]) => d.kind)).map(([k, l]) => `${LABEL[k]} ${l.length}`).join('，'), one = ([d, i]) => `- ${LABEL[i.kind]}　\`${d}\`${i.chapter ? '　' + (y.chapters.get(i.chapter) || x.chapters.get(i.chapter)) : ''}${i.name ? '　' + i.name : ''}　${i.n} 行`, sort = a => a.sort(([d, i], [e, j]) => i.kind === j.kind ? d < e ? -1 : 1 : Object.keys(LABEL).indexOf(i.kind) - Object.keys(LABEL).indexOf(j.kind));
  put('网站引用的原句改了或没了，要重看', r.hit, h => `- \`${h.on}\`　${h.at}　${h.how === 'changed' ? `原来“${h.quote}”，现在第 ${h.to} 行“${h.text.replaceAll('\n', ' / ').slice(0, 100)}”` : `“${h.quote}”没有了`}`);
  put('网站引用的原句还在，行号变了', r.shift, h => `- \`${h.on}\`　${h.at} → ${h.to}`); put('新章节', r.chapter, ([id, n]) => `- ${id}　${n}`);
  for (const [t, a] of [['新的', r.add], ['改过的', r.change], ['没了的', r.gone]]) { put(t, sort(a), one); if (a.length) console.log('    ' + count(a)); } if (!x.terms.size || !y.terms.size) console.log('译名没有比：' + v.filter((_, i) => ![x, y][i].terms.size).join('、') + ' 没有五种语言的对照'); else put('译名变了', r.name, ([zh, g, p, q]) => `- ${zh}　${g}：${p} → ${q}`);
  if (arg('out')) fs.writeFileSync(arg('out'), md.join('\n'));
}

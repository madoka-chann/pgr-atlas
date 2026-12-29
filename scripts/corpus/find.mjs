// 查剧情原文。
//   node scripts/corpus/find.mjs 杜衡 自我封存          同一行里两个词都有
//   node scripts/corpus/find.mjs ZX04612BA:32 --around 8  看这一行和前后各 8 行
//   node scripts/corpus/find.mjs ZX04612BA               看整份
// 可以加：--who 谁说的　--in 章节编号或剧本开头　--kind movie,drama,archive…　--max 60　--count 只数每份有几处　--version 7.0.0
import { which, open, arg, spot } from './lib.mjs';
import { LABEL } from './build.mjs';
const flag = new Set(['--count']), words = []; for (let i = 2; i < process.argv.length; i++) { const a = process.argv[i]; if (flag.has(a)) continue; if (a.startsWith('--')) { i++; continue; } words.push(a); }
if (!words.length && !arg('who')) { console.error('要写查什么，用法见文件开头'); process.exit(1); }
const db = await open(which(arg('version'))), head = d => `${d.doc}　${LABEL[d.kind]}${d.node ? '　' + d.node : ''}${d.name ? '　' + d.name : ''}`, line = (l, mark = '') => `${mark}${String(l.n ?? '·').padStart(5)}  ${l.who ? l.who + '：' : ''}${l.text.replaceAll('\n', ' / ')}`;
const [doc, at] = spot(words[0] || ''), D = words.length === 1 && db.prepare('select * from docs where doc = ? or doc = ?').get(doc, doc.toUpperCase());
if (D) {
  const L = db.prepare('select * from lines where doc = ? order by id').all(D.doc), i = at == null ? -1 : L.findIndex(l => l.n === at), r = +arg('around', 6); console.log(head(D) + `　共 ${L.length} 行`);
  if (at != null && i < 0) { console.error(`没有第 ${at} 行`); process.exit(1); } for (const l of i < 0 ? L : L.slice(Math.max(0, i - r), i + r + 1)) console.log(line(l, l === L[i] ? '>' : ' '));
} else {
  const kinds = arg('kind')?.split(','), inn = arg('in'), who = arg('who'), max = +arg('max', 60);
  const rows = db.prepare(`select l.*, d.kind, d.node, d.name from lines l join docs d on d.doc = l.doc where ${['true', ...words.map(() => 'instr(l.text, ?) > 0')].join(' and ')} ${who ? 'and instr(l.who, ?) > 0' : ''} ${kinds ? `and d.kind in (${kinds.map(() => '?')})` : ''} ${inn ? 'and (d.node = ? or d.doc like ?)' : ''} order by l.id`).all(...words, ...(who ? [who] : []), ...(kinds || []), ...(inn ? [inn, inn + '%'] : []));
  const by = Object.groupBy(rows, r => r.doc); console.log(`${rows.length} 处，在 ${Object.keys(by).length} 份里`); let n = 0;
  if (process.argv.includes('--count')) for (const L of Object.values(by)) console.log(`${String(L.length).padStart(4)}  ${head(L[0])}`);
  else { for (const L of Object.values(by)) { if (n >= max) break; console.log(head(L[0])); for (const l of L) if (n++ < max) console.log(line(l)); } if (rows.length > max) console.log(`只列了前 ${max} 处，还有 ${rows.length - max} 处没列，加 --max ${rows.length} 看全部`); }
}

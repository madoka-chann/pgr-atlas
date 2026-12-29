// 剧情资料库的公用部分：在哪、怎么读、怎么比对引文。库是从游戏里读出来的全文，只放自己电脑上，不进仓库。
import fs from 'node:fs';
import path from 'node:path';
export const root = path.resolve(import.meta.dirname, '../..');
export const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };

// 放库的文件夹：--dir，或者环境变量 PGR_CORPUS，或者 local/corpus.txt 里写的那一行（local 不进仓库）。不指定哪一份就用版本最新的
const ver = f => f.match(/(\d+(?:\.\d+)+)/)?.[1].split('.').map(Number) || [0], newer = (a, b) => { const x = ver(a), y = ver(b); for (let i = 0; i < 4; i++) if ((x[i] || 0) !== (y[i] || 0)) return (y[i] || 0) - (x[i] || 0); return 0; };
export function home() { const f = path.join(root, 'local/corpus.txt'); return arg('dir') || process.env.PGR_CORPUS || (fs.existsSync(f) ? fs.readFileSync(f, 'utf8').trim() : ''); }
export function which(name) {
  if (name && fs.existsSync(name)) return name;
  const d = home(), all = d && fs.existsSync(d) ? fs.readdirSync(d).filter(f => f.endsWith('.sqlite')).sort(newer) : [], f = name ? all.find(f => f === `pgr_${name}.sqlite`) : all[0];
  if (!f) { console.error(name ? `没有 ${name} 这一版的资料库` : '这台电脑上没有剧情资料库。把放库的文件夹写进 local/corpus.txt，或者先用 scripts/corpus/build.mjs 建一份'); process.exit(2); } return path.join(d, f);
}
export async function open(file) { const { DatabaseSync } = await import('node:sqlite'); return new DatabaseSync(file, { readOnly: true }); }

// 去掉颜色、换行这些记号，剩下玩家看得到的字
export const plain = v => v == null ? '' : String(v).replace(/<\/?(?:b|i|u|color|size|material|quad|link)\b[^<>]*>/gi, '').replaceAll('\\n', '\n').trim();
// 比对用：标点、空白、大小写都不算
export const norm = s => String(s ?? '').normalize('NFKC').toLowerCase().replace(/<[^>]+>/g, '').replace(/[^\p{L}\p{N}]+/gu, '');

// 两段字有多像，0 到 1（两字一组的重合度）
export function alike(a, b) { const g = s => { const m = new Map(); for (let i = 0; i < s.length - 1; i++) { const k = s.slice(i, i + 2); m.set(k, (m.get(k) || 0) + 1); } return m; }, x = g(a), y = g(b); let n = 0; for (const [k, v] of x) n += Math.min(v, y.get(k) || 0); return a === b ? 1 : 2 * n / Math.max(1, a.length + b.length - 2); }

// 在一份剧本里找一句话。引文才是准的，行号只是线索：游戏补一行台词，后面的行号全会变
//   same 原处就有；moved 换了行；split 跨了几行；changed 字改了，at 是最像的那一行；gone 没有了；nodoc 没有这份剧本
export function locate(lines, quote, at, exact) {
  if (!lines?.length) return { how: 'nodoc' };
  const q = norm(quote), L = lines.map(l => { l.k ??= norm(l.text); return l; }), here = L.filter(l => l.n === at);
  if (!q) return here.length ? { how: 'same', at } : { how: 'gone' };
  if (here.some(l => l.k.includes(q))) return { how: 'same', at };
  const part = String(quote).split(/\s\/\s|\n/).map(norm).filter(Boolean); if (part.length > 1 && here.some(l => part.every(p => l.k.includes(p)))) return { how: 'same', at }; // 场景字幕一行里有好几段，中间可以略去时间
  const near = (a, b) => Math.abs((a.n ?? 0) - (at ?? 0)) - Math.abs((b.n ?? 0) - (at ?? 0)), hit = L.filter(l => l.k.includes(q)).sort(near)[0]; if (hit) return { how: 'moved', at: hit.n, text: hit.text };
  let s = ''; const from = []; for (const l of L) { from.push([s.length, l]); s += l.k; } const i = s.indexOf(q); if (i >= 0) { const l = from.findLast(([p]) => p <= i)[1]; return { how: 'split', at: l.n, text: l.text }; }
  if (exact) return { how: 'gone' }; let best = null, top = 0; for (const l of L) { const v = l.k.length > q.length * 2 ? Math.max(...Array.from({ length: Math.ceil(l.k.length / q.length) * 2 }, (_, i) => alike(q, l.k.slice(i * q.length / 2 | 0, (i / 2 + 1) * q.length | 0)))) : alike(q, l.k); if (v > top) { top = v; best = l; } }
  return top >= .5 ? { how: 'changed', at: best.n, text: best.text, like: top } : { how: 'gone' };
}
export const reader = db => { const q = db.prepare('select n, row, who, text from lines where doc = ? order by id'), had = new Map(); return doc => { if (!had.has(doc)) had.set(doc, q.all(doc)); return had.get(doc); }; };
export const spot = s => { const m = /^(.+):(\d+)$/.exec(s); return m ? [m[1], +m[2]] : [s, null]; };

// 给一条结论记一条依据：node scripts/corpus/cite.mjs fate/duheng ZX03517BA:118 "杜衡监正在守城时就已经牺牲了"
// 不写原句就用那一整行。先在资料库里找到这句才写进 audit/ledger.jsonl；结论改过以后重看了原文，再跑一遍同一条就行。
//   --drop  删掉这条结论的全部依据
import fs from 'node:fs';
import path from 'node:path';
import { root, arg, which, open, locate, reader, spot } from './lib.mjs';
import { claims, sum, parse, ledger, LEDGER, LONG } from './claims.mjs';
import { site } from './verify.mjs';
export const write = rows => [...rows].sort((a, b) => a.on < b.on ? -1 : a.on > b.on ? 1 : a.at < b.at ? -1 : a.at > b.at ? 1 : 0).map(({ on, at, quote, sum, read }) => JSON.stringify({ on, at, quote, sum, ...(read && { read }) })).join('\n') + '\n';
if (process.argv[1] === import.meta.filename) {
  const [on, at, text] = process.argv.slice(2).filter(a => !a.startsWith('--')), file = path.join(root, LEDGER), all = claims(site()), die = t => { console.error('✗ ' + t); process.exit(1); }; let L = fs.existsSync(file) ? parse(fs.readFileSync(file, 'utf8')) : [];
  if (!all.has(on)) die(`没有 ${on} 这条结论。像的有：${[...all.keys()].filter(k => k.includes(String(on).split('/')[1] ?? on)).slice(0, 8).join('　') || '没有'}`);
  if (process.argv.includes('--drop')) L = L.filter(r => r.on !== on);
  else { const db = await open(which(arg('version'))), [doc, n] = spot(at || ''), lines = reader(db)(doc), quote = text || lines.find(l => l.n === n)?.text || '', r = locate(lines, quote, n); if (!quote || !['same', 'moved'].includes(r.how)) die(r.how === 'nodoc' ? `没有 ${doc} 这份剧本` : `${at} 没有这句${r.text ? `，最像的是第 ${r.at} 行：${r.text}` : ''}`);
    const now = sum(all.get(on).text), row = { on, at: `${doc}:${r.at}`, quote, sum: now, read: new Date().toISOString().slice(0, 10) }, bad = ledger([{ ...row, i: L.length + 1 }], all); if (bad.length) die(bad.join('\n') + `（原句最多 ${LONG} 个字）`); L = [...L.filter(x => !(x.on === on && x.at === row.at)), row]; console.log(`${row.at}　${quote}`); }
  fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, write(L));
}

// npm run types [-- --all | --save]   查类型（tsc）和常见的写错（oxlint）。npm run check 也会跑。
// 旧代码还有的问题，每个文件几处记在 debt.json，只许少、不许多；没记的文件一处都不能有。src 里新写的文件用 .ts、.tsx，从严查。
// 改好了几处，或者把旧文件换成了 .ts，跑一次 --save 把数目降下来，一起提交。--save 只会往下降，不会帮你把新问题记进去。--all 把旧问题也列出来。
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execFile } from 'node:child_process';
const root = path.resolve(import.meta.dirname, '..'), at = path.join(import.meta.dirname, 'debt.json'), OLD = /^src\/.*\.(mjs|jsx)$/;

// found 是 [文件, 行, 写着什么]，old 是 { 文件: 几处 }。回来的 bad 是要改的，next 是降下来以后的数目
export function compare(old, found, what) {
  const by = new Map(), bad = [], next = {}; for (const f of found) by.set(f[0], [...by.get(f[0]) || [], f]);
  for (const [file, list] of by) { const most = old[file] || 0; if (list.length > most) bad.push(`${file} 的${what}有 ${list.length} 处，${most ? `原来是 ${most} 处，只许少不许多` : '这个文件一处都不能有'}：\n${list.slice(0, 12).map(([, line, t]) => `    第 ${line} 行 ${t}`).join('\n')}${list.length > 12 ? `\n    还有 ${list.length - 12} 处，用 npm run types -- --all 看` : ''}`); }
  for (const [file, n] of Object.entries(old)) { const now = Math.min(n, by.get(file)?.length || 0); if (now) next[file] = now; }
  return { bad, next };
}
// src 里旧写法的文件都登记着，没登记的就是新写的
export const fresh = (old, files) => files.filter(f => OLD.test(f) && !old.includes(f)).map(f => `${f} 是新文件，写成 .ts${f.endsWith('jsx') ? 'x' : ''}。是从别处合并来的旧代码，就把它加进 scripts/debt.json 的 js`);

const need = createRequire(import.meta.url), run = (...a) => new Promise((done, no) => execFile(process.execPath, a, { cwd: root, maxBuffer: 1 << 28 }, (e, out, err) => e && !out ? no(Error(err || e.message)) : done(out)));
async function types(config) {
  const out = await run(path.join(path.dirname(need.resolve('typescript/package.json')), 'bin/tsc'), '-p', config, '--pretty', 'false'), list = [];
  for (const line of out.split(/\r?\n/)) { const m = /^(.+?)\((\d+),\d+\): error (TS\d+: .*)$/.exec(line); if (m) { const f = m[1].replaceAll('\\', '/'); if (!f.startsWith('scripts/model/')) list.push([f, +m[2], m[3]]); } // 那里的工具另外装依赖，装没装数目会不一样，不查
    else if (/^error TS/.test(line)) throw Error(line); }
  return list;
}
async function lint() { const { diagnostics } = JSON.parse(await run(path.join(path.dirname(need.resolve('oxlint/package.json')), 'bin/oxlint'), '-f', 'json', '.')); return diagnostics.map(d => [d.filename.replaceAll('\\', '/'), d.labels[0]?.span.line || 1, `${d.code} ${d.message}`]); }
function walk(d) { return fs.readdirSync(path.join(root, d), { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(`${d}/${e.name}`) : [`${d}/${e.name}`]); }

if (process.argv[1] === import.meta.filename) {
  const debt = JSON.parse(fs.readFileSync(at, 'utf8')), files = walk('src'), strict = files.some(f => /(?<!\.d)\.tsx?$/.test(f)), TS = /\.tsx?$/;
  const [loose, tight, wrong] = await Promise.all([types('tsconfig.json'), strict ? types('tsconfig.strict.json') : [], lint()]);
  const T = [...loose.filter(f => !TS.test(f[0])), ...tight.filter(f => TS.test(f[0]))]; if (!strict) T.push(...loose.filter(f => TS.test(f[0])));
  if (process.argv.includes('--all')) for (const [f, line, t] of [...T, ...wrong]) console.log(`${f}:${line} ${t}`);
  const a = compare(debt.types, T, '类型问题'), b = compare(debt.lint, wrong, '写错的地方'), bad = [...fresh(debt.js, files), ...a.bad, ...b.bad], js = debt.js.filter(f => files.includes(f)), sum = o => Object.values(o).reduce((x, y) => x + y, 0);
  if (process.argv.includes('--save')) fs.writeFileSync(at, JSON.stringify({ types: a.next, lint: b.next, js }, null, 1) + '\n');
  if (bad.length) { console.error(bad.map(t => '✗ ' + t).join('\n')); process.exit(1); }
  const less = sum(debt.types) - sum(a.next) + sum(debt.lint) - sum(b.next) + debt.js.length - js.length;
  console.log(`类型和代码检查通过。旧代码还剩：类型 ${sum(a.next)} 处，写法 ${sum(b.next)} 处，没换成 TS 的 ${js.length} 个文件${less && !process.argv.includes('--save') ? '。比记着的少了，跑 npm run types -- --save 记下来' : ''}`);
}

// 原来写在说明文档里的约定，改成这里自动查。npm run check 会跑，每一条都写明错在哪、该怎么改。自己的测试在 test-rules.mjs。
// 每个函数收下内容、返回一串要改的地方，不读硬盘；读文件在最底下的 rules。
import fs from 'node:fs';
import path from 'node:path';
import { DATA } from './english.mjs';
import { claims, ledger, parse, LEDGER } from './corpus/claims.mjs';

const HAN = /[\u3400-\u9fff]/;

// 一、样式。字号、粗细用现成的；间距从固定几档里挑。OLD 是定规矩以前就有的，只许少、不许多
const STEP = new Set([0, 1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 28, 40, 48, 72, 96]);
export const OLD = { size: { 'src/docs/docs.css': 2, 'src/map/map.css': 8, 'src/shared/chat.css': 2, 'src/shared/shell.css': 7 }, gap: { 'src/docs/docs.css': 5, 'src/map/map.css': 38, 'src/shared/fullhint.css': 1, 'src/shared/news.css': 3, 'src/shared/shell.css': 4 } };
export function css(file, s, old = { size: OLD.size[file] || 0, gap: OLD.gap[file] || 0 }) {
  const bad = [], all = (re, f) => [...s.replace(/\/\*[\s\S]*?\*\//g, '').matchAll(re)].filter(f).map(m => m[0].trim());
  const size = all(/(?<![\w-])font-size:\s*([^;}]+)/g, m => !/var\(--[ti]\d+\)|^(inherit|1em|0)\b/.test(m[1])), gap = all(/(?<![\w-])(?:padding|margin|gap|row-gap|column-gap)(?:-(?:top|right|bottom|left|inline|block))?:\s*([^;}]+)/g, m => [...m[1].replace(/\b(calc|max|min|clamp|env|var)\((?:[^()]|\([^()]*\))*\)/g, '').matchAll(/-?([\d.]+)px/g)].some(n => !STEP.has(+n[1])));
  if (size.length > old.size) bad.push(`${file} 有 ${size.length} 处直接写的字号，最多 ${old.size} 处。字号用 --t1 到 --t12，图标用 --i1 到 --i5，各自用在哪见 shell.css 开头：${size.slice(-3).join('；')}`);
  if (gap.length > old.gap) bad.push(`${file} 有 ${gap.length} 处间距不在档位里，最多 ${old.gap} 处。只用 ${[...STEP].slice(2).join(' ')}：${gap.slice(-3).join('；')}`);
  for (const w of all(/(?<![\w-])font-weight:\s*([^;}]+)/g, m => !/^(400|normal|inherit)/.test(m[1].trim()))) bad.push(`${file} 里 ${w}：粗细靠换字体（PGR Bold、PGR Mid），font-weight 一律 400`);
  return bad;
}

// 二、三套样子的字和底色看得清：正文至少 4.5:1。每一对是 [字, 底]
const PAIRS = [['ink', 'bg'], ['soft', 'bg'], ['s-ink', 's-bg'], ['s-soft', 's-bg'], ['sel-ink', 'sel'], ['main-ink', 'main']];
const light = h => { h = h.length === 4 ? [...h.slice(1)].map(c => c + c).join('') : h.slice(1); const [r, g, b] = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
export const ratio = (a, b) => { const [x, y] = [light(a), light(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
export function clear(shell) {
  const bad = [], looks = [...shell.matchAll(/^\[data-look=(\w+)\]\{(--[^}]*)\}/gm)]; if (looks.length !== 3) return [`shell.css 里该有三套颜色，现在认出 ${looks.length} 套`];
  const vars = looks.map(([, n, b]) => [n, new Map([...b.matchAll(/--([\w-]+):\s*([^;]+)/g)].map(m => [m[1], m[2].trim()]))]);
  for (const [n, v] of vars) { for (const [m, w] of vars) for (const k of w.keys()) if (!v.has(k)) bad.push(`${n} 这套少了 --${k}，${m} 有。新颜色三套都要写`);
    for (const [a, b] of PAIRS) if (/^#/.test(v.get(a)) && /^#/.test(v.get(b)) && ratio(v.get(a), v.get(b)) < 4.5) bad.push(`${n} 里 --${a} 压在 --${b} 上只有 ${ratio(v.get(a), v.get(b)).toFixed(1)}:1，至少要 4.5:1`); }
  return [...new Set(bad)];
}

// 三、界面上的字和站内链接。el、btn、link、say 会自己翻译；直接写进网页的要包一层
export function code(file, s) {
  const bad = [], no = (re, t) => { for (const m of s.matchAll(re)) bad.push(`${file} ${t}：${m[0].slice(0, 60)}`); };
  no(/\.(?:textContent|innerText|title|placeholder|ariaLabel|alt)\s*=\s*(['"])(?:(?!\1).)*[\u3400-\u9fff]/g, "直接写进网页的中文要包 tr('…')，不然别的语言里还是中文");
  no(/setAttribute\(\s*['"](?:title|aria-label|placeholder|alt)['"]\s*,\s*(['"])(?:(?!\1).)*[\u3400-\u9fff]/g, "直接写进网页的中文要包 tr('…')，不然别的语言里还是中文");
  no(/\b(?:fillText|strokeText)\(\s*(['"])(?:(?!\1).)*[\u3400-\u9fff]/g, "画到画布上的中文要包 tr('…')");
  if (/\.[jt]sx$/.test(file)) {
    no(/(?<![\w-])(?:title|aria-label|placeholder|alt)=\{\s*(['"])(?:(?!\1).)*[\u3400-\u9fff]/g, "属性里的中文要写成 {tr('…')}，不然别的语言里还是中文"); no(/<[a-z][^<>]*>\s*\{\s*(['"])(?:(?!\1).)*[\u3400-\u9fff]/g, "网页标签中间的中文要写成 {tr('…')}，不然别的语言里还是中文");
    no(/\bfont(?:Size|Weight):\s*(?!['"`]var\()[^,}]+/g, '字号和粗细写在样式文件里，不写在标签上');
  }
  if (!/shared\/lang\.(mjs|ts)$/.test(file)) { no(/location\.href\s*=\s*(?:BASE\b|`\$\{BASE\})[^;]*/g, '站内网址要包 pageUrl(…)，不然会跳回中文'); no(/location\.(?:assign|replace)\(\s*(?:BASE\b|`\$\{BASE\})[^;]*/g, '站内网址要包 pageUrl(…)，不然会跳回中文'); no(/(['"`])https:\/\/atlas\.050818\.xyz/g, '站内地址不写死域名，用 BASE'); }
  return bad;
}

// 四、数据。会显示的字段要让 english.mjs 的 DATA 知道，不然缺译文没人提醒。下面是确实不显示、或者照原文显示的
const QUIET = new Set(['earth.cite.quote', 'other.cite.quote', 'stops.cite.quote', 'people.people.cite', 'earth.full', 'other.full', 'people.groups.desc', 'route.groups.chars', 'story.eras.lead', 'story.nodes.title', 'story.nodes.region', 'story.nodes.words', 'story.events.placeWhy', 'where.zh', 'where.ja', 'where.tw']);
export function fields(name, data) {
  const known = new Set(DATA[name] ? DATA[name](data) : []), odd = new Map();
  const walk = (v, at) => { if (typeof v === 'string') { if (HAN.test(v) && !known.has(v) && !QUIET.has(at) && !odd.has(at)) odd.set(at, v); } else if (Array.isArray(v)) for (const x of v) walk(x, at); else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) walk(x, /^[a-zA-Z]+$/.test(k) ? `${at}.${k}` : at); };
  walk(data, name); return [...odd].map(([at, v]) => `${at} 里有中文，但是查译文的不认识这个字段：${v.slice(0, 20)}。会显示的写进 scripts/english.mjs 的 DATA，不显示的写进 scripts/rules.mjs 的 QUIET`);
}
const KIND = 'city base facility port region sea ship building natural ruin mountain'.split(' '), SURE = ['stated', 'inferred', 'region', 'unknown'], MATCH = ['exact', 'chapter', 'alike'], LINK = 'family made team love friend foe teach same serve kill'.split(' ');
export function shape({ earth, other, people, days = [] }) {
  const bad = [], no = (v, t) => { if (!v) bad.push(t); }, one = (v, list, t) => no(list.includes(v), `${t}写的是 ${JSON.stringify(v)}，只能是 ${list.join('、')}`);
  for (const p of [...earth, ...other]) { no(/^[a-z0-9]+(-[a-z0-9]+)*$/.test(p.id), `地点编号 ${p.id} 只用小写英文、数字和短横线`); if (p.kind != null || earth.includes(p)) one(p.kind, KIND, `地点 ${p.id} 的 kind `); no(p.desc, `地点 ${p.id} 没写 desc`); if (p.cite) no(p.cite.node && p.cite.quote, `地点 ${p.id} 的 cite 要写 node 和 quote（那一行的原句）`); if (p.match) one(p.match, MATCH, `地点 ${p.id} 的 match `); }
  for (const p of earth) { one(p.sure, SURE, `地点 ${p.id} 的 sure `); no((p.sure === 'unknown') === (p.lat == null), `地点 ${p.id}：正文没写在哪，lat、lon 写 null、sure 写 unknown；写了大概的才给位置`); no((p.lat == null) === (p.lon == null), `地点 ${p.id} 的 lat、lon 要么都写要么都是 null`); no(p.first, `地点 ${p.id} 没写 first，剧透收不起来`); no(p.cite, `地点 ${p.id} 没写 cite（正文出处）`); }
  for (const p of other) one(p.map, ['orbit', 'moon', 'beyond', 'region'], `地点 ${p.id} 的 map `);
  for (const l of people.links) one(l.kind, LINK, `关系 ${l.a}–${l.b} 的 kind `);
  for (const d of days) no(d.month >= 1 && d.month <= 12 && d.day >= 1 && d.day <= 31, `日子“${d.title}”的月日不对`);
  return bad;
}

// 五、文档。链接指的文件要在；AGENTS.md 每次都会塞给 AI，只放自动查不出来的，超过这么大就不过
export const ROOM = 900;
export function docs(file, s, has) {
  const bad = [], dir = path.posix.dirname(file);
  if (file.endsWith('.md')) for (const [, u] of s.replace(/```[\s\S]*?```/g, '').matchAll(/\]\(([^)\s]+)\)/g)) { if (/^(https?:|mailto:|#)/.test(u)) continue; const t = path.posix.normalize(path.posix.join(dir, decodeURIComponent(u.split('#')[0]))); if (!has(t)) bad.push(`${file} 链接的 ${u} 不在了`); }
  for (const [, u] of s.matchAll(/github\.com\/madoka-chann\/pgr-atlas\/blob\/main\/([^)\s#'"`]+)/g)) if (!has(decodeURIComponent(u))) bad.push(`${file} 链接的 ${u} 不在了`);
  for (const [u] of s.matchAll(/\bdocs\/[\u3400-\u9fff\w-]+\.md/g)) if (!has(u)) bad.push(`${file} 提到的 ${u} 不在了`);
  if (file === 'AGENTS.md' && Buffer.byteLength(s) > ROOM) bad.push(`AGENTS.md 有 ${Buffer.byteLength(s)} 字节，最多 ${ROOM}。能自动查的写成 scripts/rules.mjs 里的一条，不往这里加`);
  return bad;
}

// 六、提交说明。log 是 git log 打出来的：短编号、\0、说明、\x01
export const unsaid = (log, test) => log.split('\x01').map(r => r.trim().split('\0')).filter(r => r[1]).flatMap(([id, t]) => test(t).map(b => `提交 ${id}：${b}`));

export function rules(root, files) {
  const read = f => fs.readFileSync(path.join(root, f), 'utf8'), J = n => JSON.parse(read(`public/data/${n}.json`)), have = new Set(files), has = f => have.has(f) || fs.existsSync(path.join(root, f)), bad = [];
  for (const f of files) { if (/^src\/.*\.css$/.test(f)) bad.push(...css(f, read(f))); if (/^src\/.*\.(mjs|jsx|tsx?)$/.test(f)) bad.push(...code(f, read(f))); if (/\.(md|mjs|jsx|js|tsx?|py|yml|html)$/.test(f) && f !== 'scripts/rules.mjs' && f !== 'scripts/test-rules.mjs') bad.push(...docs(f, read(f), has)); if (/^public\/looks\/in-.*\.webp$/.test(f) && fs.statSync(path.join(root, f)).size > (f.endsWith('/in-babylonia.webp') ? 91 : 70) * 1024 /* 巴比伦尼亚定规矩以前就超了，重拍时压下来 */) bad.push(`${f} 超过 70 KB，首页会变慢，压小一点`); }
  bad.push(...clear(read('src/shared/shell.css')), ...shape({ earth: J('earth'), other: J('other'), people: J('people'), days: J('days') }));
  // 七、证据账本：每一行指的结论还在，写法对。引文和原文对不对要有资料库才能查，见 scripts/corpus/verify.mjs
  if (has(LEDGER)) bad.push(...ledger(parse(read(LEDGER)), claims(Object.fromEntries(['earth', 'other', 'people', 'story', 'days', 'route'].map(n => [n, J(n)])))));
  for (const f of files) { const n = f.match(/^public\/data\/([\w-]+)\.json$/)?.[1]; if (n && !['icons', 'credits'].includes(n)) bad.push(...fields(n, J(n))); }
  return bad;
}

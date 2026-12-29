// node scripts/corpus/build.mjs --version 7.0.0 --tables <数据表文件夹> [--drama <新式剧本文件夹>] [--subs <视频字幕.json>] [--terms <五语对照库.db>] [--nodes <章节对照.tsv>] [--from <上一版.sqlite>]
// 把一版游戏的文字全部装进一个文件，给 find、verify、diff 用。每一版单独一个文件，建好就不再改。
// 数据表：每张一个 .json（一行一个对象），两种排法都认：Client/Movie/Movies/…，或者公开镜像的 bytes/client/movie/movies/…。
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { arg, home, plain } from './lib.mjs';
const HAN = /[\u3400-\u9fff]/, hash = s => createHash('sha256').update(s).digest('hex').slice(0, 16);

// 公开镜像里的 Params 是 Python 的写法：{1: 'a', 2: "b'c"}
export function python(s) { const j = s.replace(/'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|\bNone\b|\bTrue\b|\bFalse\b|([{,]\s*)(\d+)\s*:/g, (m, a, b, p, k) => k ? `${p}"${k}":` : a != null || b != null ? JSON.stringify((a ?? b).replace(/\\(x[0-9a-f]{2}|u[0-9a-f]{4}|.)/gi, (_, c) => c.length > 1 ? String.fromCharCode(parseInt(c.slice(1), 16)) : { n: '\n', t: '\t', r: '\r' }[c] ?? c)) : { None: 'null', True: 'true', False: 'false' }[m]); return JSON.parse(j); }
const list = v => Array.isArray(v) ? v : typeof v === 'string' && /^[[{]/.test(v) ? Object.values(python(v)) : v ? [v] : [];

// 旧式剧本一行一个动作，只有这些带字。行号数的是读者看得到的行，和剧情站、网站数据里的出处是同一套
const TEXT = { 102: [1, 2, 4], 107: [1, 2, 3, 4, 5], 109: [2], 301: [3], 304: [1], 307: [1], 310: [1], 708: [2] }, PICK = [2, 4, 6, 15];
export function movie(rows) {
  const out = []; let n = 0;
  for (const r of [...rows].sort((a, b) => a.Id - b.Id)) { const p = typeof r.Params === 'string' ? python(r.Params) : r.Params || {}, put = (who, text, count = true) => out.push({ n: count ? n++ : null, row: String(r.Id), who, text });
    if (TEXT[r.Type]) { const t = TEXT[r.Type].map(k => plain(p[k])).filter(Boolean).join('\n'); if (t && !(r.Type === 307 && String(p[2]) === '1') && !(r.Type === 310 && String(p[7]) === '1')) { put(r.Type === 301 ? plain(p[2]) : '', t); if (r.Type === 301 && HAN.test(p[4] || '')) put(plain(p[2]), plain(p[4]), false); continue; } }
    else if (r.Type === 302) { const t = PICK.map(k => plain(p[k])).filter(Boolean).join(' / '); if (t) put('选项', t); continue; }
    else if (r.Type === 313) { put('选项', '继续'); continue; }
    const rest = Object.values(p).map(plain).filter(v => HAN.test(v)).join(' / '); if (rest) put('', rest, false); } // 不算行的字也收着，搜得到
  return out;
}
// 新式剧本（第 45 章起）已经由剧情站解成 { lines }
export const drama = d => d.lines.map((l, n) => ({ n, row: l.id.replace(/^a/, ''), who: l.choices ? '选项' : l.speaker || '', text: l.choices ? l.choices.map(c => plain(c.label.zh)).join(' / ') : plain(l.text.zh) }));
// 别的表：凡是有中文的格子都收，免得以后又有哪类文字“搜不到”。同一行里重复的只收一次
export function table(rows) { const out = []; rows.forEach((r, n) => { const id = r.Id ?? r.TextId ?? r.StageId ?? r.Key ?? Object.values(r)[0], seen = new Set(), who = plain(r.ActorName || r.Name || r.Title); for (const v of Object.values(r)) for (const x of v && typeof v === 'object' ? Object.values(v) : [v]) { const t = typeof x === 'string' && HAN.test(x) ? plain(x) : ''; if (t && !seen.has(t)) { seen.add(t); out.push({ n, row: String(id ?? n), who: t === who ? '' : who, text: t }); } } }); return out; }
// 哪类文字。没列到的都归“别的表”
const KINDS = [['dialogue', /dramalines\//], ['world', /bigworld\/.*text|bigworld\/.*(message|quest)/], ['favor', /\/trust\//], ['archive', /\/archive\//], ['stage', /share\/fuben\/|bigworld\/fuben\//]];
export const kind = doc => KINDS.find(([, r]) => r.test(doc))?.[0] || 'table';
export const LABEL = { movie: '剧情剧本', drama: '新式剧本', dialogue: '大世界对话', world: '大世界读物', favor: '好感档案', archive: '图鉴', stage: '关卡', sub: '视频字幕', table: '别的表' };

const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : e.name.endsWith('.json') ? [path.join(d, e.name)] : []);
export async function build({ version, tables, dramas, subs, terms, nodes, from, out }) {
  const { DatabaseSync } = await import('node:sqlite'), tmp = out + '.tmp'; fs.rmSync(tmp, { force: true }); const db = new DatabaseSync(tmp);
  db.exec(`pragma journal_mode=off; pragma synchronous=off; begin;
    create table meta(key text primary key, value text);
    create table docs(doc text primary key, kind text, chapter text, node text, ord integer, name text, hash text, n integer);
    create table lines(id integer primary key, doc text, n integer, row text, who text, text text);
    create table subs(doc text, n integer, lang text, text text);
    create table chapters(id text primary key, name text, grp text, ord integer);
    create table terms(kind text, zh text, tw text, ja text, ko text, en text);`);
  const D = db.prepare('insert into docs values(?,?,?,?,?,?,?,?)'), I = db.prepare('insert into lines(doc,n,row,who,text) values(?,?,?,?,?)'), at = {}, node = new Map();
  if (nodes) for (const l of fs.readFileSync(nodes, 'utf8').split('\n')) { const [id, , m] = l.split('\t'); if (m && !node.has(m)) node.set(m, [id, node.size]); }
  const files = walk(tables).map(f => [f, path.relative(tables, f).replaceAll('\\', '/').toLowerCase().replace(/^(?:.*\/)?bytes\//, '').replace(/\.json$/, '')]), J = f => JSON.parse(fs.readFileSync(f, 'utf8').replace(/^\ufeff/, ''));
  for (const [f, k] of files) if (/^share\/archive\/story(chapter|detail|group)$/.test(k)) at[k.split('/')[2]] = J(f);
  const group = new Map((at.storygroup || []).map(g => [g.Id, g])), chap = new Map((at.storychapter || []).map(c => [c.Id, c])), where = new Map();
  for (const c of chap.values()) db.prepare('insert into chapters values(?,?,?,?)').run(String(c.Id), c.Name, group.get(c.GroupId)?.Name || '', (group.get(c.GroupId)?.Order || 99) * 1000 + c.Order);
  for (const d of at.storydetail || []) list(d.StoryId).forEach((m, i) => { if (!where.has(m)) where.set(m, [String(d.ChapterId), d.Order * 10 + i, d.Name]); });
  const count = {}, put = (doc, kind, L) => { if (!L.length) return; const w = where.get(doc) || [], s = node.get(doc) || []; D.run(doc, kind, w[0] ?? null, s[0] ?? null, w[1] ?? s[1] ?? null, w[2] ?? null, hash(L.map(l => l.who + '\t' + l.text).join('\n')), L.length); for (const l of L) I.run(doc, l.n, l.row, l.who, l.text); (count[kind] ||= [0, 0])[0]++; count[kind][1] += L.length; };
  for (const [f, k] of files) { const m = /^client\/movie\/movies\/movie(.+)$/.exec(k); if (!m && !HAN.test(fs.readFileSync(f, 'utf8').replace(/\\u([0-9a-f]{4})/gi, (_, h) => String.fromCharCode(parseInt(h, 16))))) continue; const d = J(f); if (!Array.isArray(d) || k === 'receipt') continue; put(m ? m[1].toUpperCase() : k, m ? 'movie' : kind(k), m ? movie(d) : table(d)); }
  if (dramas) for (const f of walk(dramas)) { const d = J(f); if (d.lines) put(d.id, 'drama', drama(d)); }
  if (subs) for (const v of J(subs)) { put(v.id, 'sub', v.lines.filter(l => l.lang === 'zh').map((l, n) => ({ n, row: String(l.at), who: '', text: l.text }))); const S = db.prepare('insert into subs values(?,?,?,?)'), c = {}; for (const l of v.lines) S.run(v.id, c[l.lang] = (c[l.lang] ?? -1) + 1, l.lang, l.text); }
  // “隐藏剧情”是另一章，名字和正篇那一章一样（有的前面多个章号，像“17 歧海循光”），归到正篇去。还对不上、但同一组里只有一章网站有的，归到那一章：黄金之涡一到四就是这样
  if (at.storychapter) { const bare = s => (s || '').replace(/^\d+\s+/, ''), byName = new Map(), byGroup = new Map(), set = db.prepare('update docs set node = ? where node is null and chapter = ?');
    for (const r of db.prepare('select distinct c.id, c.name, c.grp, d.node from docs d join chapters c on c.id = d.chapter where d.node is not null').all()) { byName.set(bare(r.name), r.node); if (r.grp) byGroup.set(r.grp, (byGroup.get(r.grp) || new Set()).add(r.node)); }
    for (const c of db.prepare('select id, name, grp from chapters').all()) { const g = byGroup.get(c.grp), n = byName.get(bare(c.name)) || (g?.size === 1 && [...g][0]); if (n) set.run(n, c.id); } }
  if (terms) { const t = new DatabaseSync(terms, { readOnly: true }), T = db.prepare('insert into terms values(?,?,?,?,?,?)'); for (const r of t.prepare('select kind,zh,tw,ja,ko,en from name').all()) T.run(r.kind, r.zh, r.tw, r.ja, r.ko, r.en); t.close(); }
  for (const [k, v] of Object.entries({ version, built: new Date().toISOString(), count: JSON.stringify(count) })) db.prepare('insert into meta values(?,?)').run(k, v);
  db.exec('create index a on lines(doc); create index b on terms(zh); commit;');
  // 少了哪一类要马上说，免得又像以前那样整类漏掉还不知道
  const bad = []; for (const k of ['movie', 'archive', 'stage']) if (!count[k]) bad.push(`一份${LABEL[k]}都没有，数据表的文件夹可能给错了`);
  if (from) { const old = new DatabaseSync(from, { readOnly: true }), was = JSON.parse(old.prepare("select value from meta where key='count'").get().value); old.close(); for (const [k, [n]] of Object.entries(was)) if ((count[k]?.[0] || 0) < n * .98) bad.push(`${LABEL[k]}从 ${n} 份变成 ${count[k]?.[0] || 0} 份，多半是有哪类文件没读到`); }
  db.close(); if (bad.length) { fs.rmSync(tmp, { force: true }); throw Error(bad.join('\n')); } fs.renameSync(tmp, out); return count;
}
if (process.argv[1] === import.meta.filename) {
  const version = arg('version'), tables = arg('tables'), out = arg('out', path.join(home() || '.', `pgr_${version}.sqlite`)); if (!version || !tables) { console.error('要写 --version 和 --tables，用法见文件开头'); process.exit(1); } if (fs.existsSync(out) && !process.argv.includes('--force')) { console.error(`${out} 已经有了，要重建加 --force`); process.exit(1); }
  const t = Date.now(); try { const c = await build({ version, tables, dramas: arg('drama'), subs: arg('subs'), terms: arg('terms'), nodes: arg('nodes'), from: arg('from'), out }); for (const [k, [n, l]] of Object.entries(c)) console.log(`${LABEL[k]}：${n} 份，${l} 行`); console.log(`${out}，${(fs.statSync(out).size / 1e6).toFixed(0)} MB，用了 ${((Date.now() - t) / 1000).toFixed(0)} 秒`); } catch (e) { console.error('✗ ' + e.message); process.exit(1); }
}

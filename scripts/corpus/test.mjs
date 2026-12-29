// 资料库几个脚本的测试。用自己编的小表，不需要游戏文件：npm run test:corpus
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { open, locate, norm, alike, spot } from './lib.mjs';
import { build, movie, python, table, drama } from './build.mjs';
import { claims, sum, ledger, parse } from './claims.mjs';
import { verify, named, source } from './verify.mjs';
import { diff, load, used } from './diff.mjs';
const eq = assert.deepEqual;

// 行号数的是看得到的行；不算行的字也留着
const M = [{ Id: 1, Type: 107, Params: { 1: '甲城', 2: '东门', 3: '地面' } }, { Id: 2, Type: 301, Params: { 2: '甲', 3: '<b>你好</b>\\n世界' } }, { Id: 3, Type: 1, Params: { 1: '只给程序看的字' } }, { Id: 4, Type: 302, Params: { 1: 1, 2: '走', 4: '留' } }, { Id: 5, Type: 313, Params: {} }, { Id: 6, Type: 304, Params: { 1: '天黑了。' } }];
eq(movie(M).map(l => [l.n, l.who, l.text]), [[0, '', '甲城\n东门\n地面'], [1, '甲', '你好\n世界'], [null, '', '只给程序看的字'], [2, '选项', '走 / 留'], [3, '选项', '继续'], [4, '', '天黑了。']]);
eq(python(`{1: 'a', 2: "b'c", 3: None, 4: '\\u4f60\\n好'}`), { 1: 'a', 2: "b'c", 3: null, 4: '你\n好' });
eq(table([{ Id: 7, Name: '丙', Desc: '丙的介绍', Path: 'a/b' }, { Id: 8, Texts: ['一句', '一句', '两句'] }]).map(l => [l.n, l.row, l.text]), [[0, '7', '丙'], [0, '7', '丙的介绍'], [1, '8', '一句'], [1, '8', '两句']]);
eq(drama({ lines: [{ id: 'a9', speaker: '丁', text: { zh: '新式' } }] }), [{ n: 0, row: '9', who: '丁', text: '新式' }]);

// 找引文：引文才准，行号只是线索
const L = ['第一句话在这里。', '他说：明天再见，朋友。', '后半句', '接着说完。', '城里 / 8:30 / 东门'].map((text, n) => ({ n, text })), how = (q, n) => { const r = locate(L, q, n); return [r.how, r.at]; };
eq(how('第一句话', 0), ['same', 0]); eq(how('明天再见', 0), ['moved', 1]); eq(how('后半句接着说完', 2), ['split', 2]); eq(how('城里 / 东门', 4), ['same', 4]); eq(how('他说：明天不见，朋友。', 1), ['changed', 1]); eq(how('完全没有写过的内容', 1), ['gone', undefined]); eq(locate([], '甲', 0).how, 'nodoc'); eq(locate(L, '他说：明天不见，朋友。', 1, true).how, 'gone');
eq(norm('<color=#fff>Ａ-b，丙</color>'), 'ab丙'); assert(alike('明天再见朋友', '明天不见朋友') > .5); eq(spot('ZX1:20'), ['ZX1', 20]); eq(spot('杜衡'), ['杜衡', null]);

// 网站一小份，配两版小资料库
const node = (id, order) => ({ id, order, name: id }), data = { earth: [{ id: 'jia', name: '甲城', lat: 1, lon: 2, sure: 'stated', why: '写明', first: 'c-1', cite: { node: 'c-1', movie: 'ZX1', line: 0, quote: '甲城' } }], other: [], people: { groups: [], people: [{ id: 'a', name: '甲', desc: '主角', first: 'c-1', fate: '离开了', fateFrom: 'c-1', cite: '你好世界' }], links: [] }, story: { nodes: [node('c-1', 0), node('c-2', 1)], events: [{ id: 'e', when: '', title: '大事', text: '发生了', now: [], from: [], places: [] }] }, days: [], stops: { 's-1': { cite: 'ZX1:4' } }, route: [{ id: 'c-1', groups: [{ who: '甲', note: '走了', stops: [{ name: '城', say: '先' }, { name: '城', say: '后' }] }] }], words: [{ text: '你好世界', who: '甲', node: 'c-1' }] };
const all = claims(data); assert(all.has('route/c-1/甲/城~2')); eq(all.id.get(data.route[0].groups[0].stops[1]), 'route/c-1/甲/城~2');
const row = (on, at, quote, s = sum(all.get(on)?.text ?? '')) => ({ on, at, quote, sum: s }), rows = r => parse(r.map(x => JSON.stringify(x)).join('\n'));
const opened = [], dir = fs.mkdtempSync(path.join(os.tmpdir(), 'corpus-')); try {
  const put = (v, f, d) => { const p = path.join(dir, v, f + '.json'); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, JSON.stringify(d)); }, base = v => { put(v, 'Client/Movie/Movies/MovieZX1', M); put(v, 'Client/Movie/Movies/MovieZX2', [{ Id: 1, Type: 304, Params: { 1: '他离开了这里。' } }, { Id: 2, Type: 304, Params: { 1: '再也没有回来。' } }]); put(v, 'Share/Archive/StoryChapter', [{ Id: 1, GroupId: 1, Order: 1, Name: '一' }, { Id: 2, GroupId: 1, Order: 2, Name: '二' }]); put(v, 'Share/Archive/StoryGroup', [{ Id: 1, Name: '主线', Order: 1 }]); put(v, 'Share/Archive/StoryDetail', [{ ChapterId: 1, Order: 1, Name: '头', StoryId: ['ZX1'] }, { ChapterId: 2, Order: 1, Name: '尾', StoryId: ['ZX2'] }]); put(v, 'Share/Fuben/Stage', [{ Id: 1, Name: '第一关' }]); };
  base('1'); base('2'); put('2', 'Client/Movie/Movies/MovieZX2', [{ Id: 1, Type: 304, Params: { 1: '多了一行。' } }, { Id: 2, Type: 304, Params: { 1: '他离开了这里。' } }, { Id: 3, Type: 304, Params: { 1: '再也没有回到这里。' } }]); put('2', 'Client/Movie/Movies/MovieZX3', [{ Id: 1, Type: 304, Params: { 1: '新的一章' } }]);
  const nodes = path.join(dir, 'n.tsv'); fs.writeFileSync(nodes, 'c-1\t一\tZX1\nc-2\t二\tZX2\n'); const make = async (v, o) => { const out = path.join(dir, `pgr_${v}.sqlite`); await build({ version: v, tables: path.join(dir, v), nodes, out, ...o }); const db = await open(out); opened.push(db); return db; };
  const a = await make('1'), b = await make('2', { from: path.join(dir, 'pgr_1.sqlite') });
  eq(a.prepare('select doc, chapter, node, name from docs where kind = ? order by doc').all('movie').map(r => ({ ...r })), [{ doc: 'ZX1', chapter: '1', node: 'c-1', name: '头' }, { doc: 'ZX2', chapter: '2', node: 'c-2', name: '尾' }]);
  // 少了一整类就不给建，也不留下半个文件
  fs.rmSync(path.join(dir, '2/Share/Fuben'), { recursive: true }); await assert.rejects(build({ version: '3', tables: path.join(dir, '2'), nodes, out: path.join(dir, 'pgr_3.sqlite') }), /关卡/); assert(!fs.existsSync(path.join(dir, 'pgr_3.sqlite')) && !fs.existsSync(path.join(dir, 'pgr_3.sqlite.tmp')));

  const run = (r, d = data, db = a) => verify({ data: d, rows: rows(r), lines: source(db).lines, ...source(db) }).map(o => [o.kind, o.on]), base1 = [['bare', 'person/a'], ['bare', 'event/e'], ['bare', 'route/c-1/甲'], ['bare', 'route/c-1/甲/城'], ['bare', 'route/c-1/甲/城~2'], ['empty', 'event/e']];
  eq(run([row('fate/a', 'ZX1:1', '你好')]), base1); // 都对得上，只剩没依据的
  assert(run([row('fate/a', 'ZX1:1', '你好世界上的另一句')]).some(o => o[0] === 'quote' && o[1] === 'fate/a')); // 剧本在、话不在也要算错
  assert(run([row('fate/a', 'ZX9:1', '你好')]).some(o => o[0] === 'quote')); assert(run([row('fate/a', 'ZX1:4', '你好')]).some(o => o[0] === 'moved'));
  assert(run([row('fate/a', 'ZX2:0', '他离开了')]).some(o => o[0] === 'spoil')); assert(run([row('fate/a', 'ZX1:1', '你好', '00000000')]).some(o => o[0] === 'stale'));
  assert(run([row('route/c-1/甲/城', 'ZX1:4', '天黑了'), row('route/c-1/甲/城~2', 'ZX1:1', '你好')]).some(o => o[0] === 'order')); assert(!run([row('route/c-1/甲/城', 'ZX1:1', '你好'), row('route/c-1/甲/城~2', 'ZX1:4', '天黑了')]).some(o => o[0] === 'order'));
  const with_ = o => ({ ...data, ...o }); assert(run([], with_({ stops: { x: { cite: 'ZX1:40' } } })).some(o => o[1] === 'stops/x')); assert(run([], with_({ words: [{ text: '你好世界', who: '乙', node: 'c-1' }] })).some(o => o[0] === 'who')); assert(run([], with_({ words: [{ text: '没说过', who: '甲', node: 'c-1' }] })).some(o => o[0] === 'quote')); assert(run([], with_({ earth: [{ ...data.earth[0], cite: { ...data.earth[0].cite, node: 'c-2' } }] })).some(o => o[0] === 'chapter'));

  const d = diff(load(a), load(b), used(data, rows([row('fate/a', 'ZX2:0', '他离开了'), row('person/a', 'ZX2:1', '再也没有回来'), row('person/a', 'ZX1:1', '你好')])));
  eq([d.add.map(x => x[0]), d.change.map(x => x[0]), d.gone, d.shift.map(x => [x.on, x.to]), d.hit.map(x => [x.on, x.how, x.to])], [['ZX3'], ['ZX2'], [], [['fate/a', 1]], [['person/a', 'changed', 2]]]);
} finally { for (const db of opened) db.close(); fs.rmSync(dir, { recursive: true, force: true }); }
eq(named('en', [{ zh: '甲', en: 'Jia', sure: '官方' }, { zh: '乙', en: 'Yi', sure: '官方' }, { zh: '丙', en: 'Bing', sure: '非官方' }], zh => ({ 甲: [{ en: 'Other' }, { en: 'JIA' }], 乙: [{ en: 'B' }] })[zh] || []).map(o => o.on), ['en/乙']);
eq(ledger(rows([row('fate/a', 'ZX1:1', '你好')]), all), []);
console.log('资料库脚本的测试都过了');

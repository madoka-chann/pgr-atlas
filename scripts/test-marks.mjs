// node scripts/test-marks.mjs   标注的写法和 marks-table.mjs 自己的测试
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import * as T from '../src/map/marks-text.mjs';
import { MAPS, MARKED } from '../src/shared/maps.mjs';
import { places, person, table, decode } from './marks-table.mjs';
const { write, read, parse, text, km, about, fix } = T, all = places(), known = id => all.has(id), ids = [...all.keys()], url = 'https://example.com/map/#';
for (const id of ids) assert.match(id, /^[A-Za-z0-9-]+$/, `编号里有链接用到的符号：${id}`);
// 能选哪几张图：跟着 maps.mjs 走，“位置不详”不算；图的代号要能写进链接
assert.ok(MARKED.length > 3 && !MARKED.includes('lost') && MARKED.every(k => /^[a-z]+$/.test(k) && MAPS[k])); assert.equal(new Set(MARKED.map(k => MAPS[k][0])).size, MARKED.length);
// 每一处现在在哪张图
assert.deepEqual(all.get('kowloon').at, [22.3, 114.2]); assert.equal(all.get('constanze').at, null); for (const k of ['orbit', 'moon', 'worlds']) assert.ok([...all.values()].some(e => e.at?.[2] === k), k); assert.ok([...all.values()].every(e => !e.at || T.inside(e.at)));
// 路线里没有编号的站：用 sid 当编号，写清哪一章；和别的站同一处、在某个地点里面的不列
const stop = [...all].filter(([, e]) => e.from); assert.ok(stop.length && stop.every(([, e]) => e.data.name && !e.at && e.data.first)); { const J = { stops: {}, earth: [], other: [], boards: {}, route: [{ id: 'c', name: '一章', book: '第一部', groups: [{ stops: [{ sid: 'c-s1', name: '甲' }, { sid: 'c-s2', name: '乙' }, { sid: 'c-s3', name: '丙' }, { id: 'x', name: '有编号' }] }] }] };
  assert.deepEqual([...T.places(J).keys()], ['c-s1', 'c-s2', 'c-s3']); const some = T.places({ ...J, stops: { 'c-s1': { name: '新名字' }, 'c-s2': { name: '乙', same: 'c-s1' }, 'c-s3': { name: '丙', in: 'x' } } }); assert.deepEqual([...some.keys()], ['c-s1']); assert.equal(T.full(some.get('c-s1')), '新名字（第一部 一章）'); }

// 链接：少的写得明白，多的写得短，所有地点一起标也写得下、读得回；旧链接照样能读
const some = n => ids.slice(0, n).map((id, i) => [id, fix(-85 + i * 170 / n), fix(180 - i * 360.7 / n + (i ? .37 : 0))]); assert.equal(write([['kowloon', 22.3, 114.2]]), 'at-kowloon_22.3_114.2');
for (const n of [1, 2, 60, 61, ids.length]) { const list = some(n); assert.deepEqual(read(write(list), known), list, `${n} 处写了读不回来`); } assert.ok(ids.length > 60); const full = write(some(ids.length)); assert.ok(full.length < ids.length * 20, '长链接没有变短'); assert.match(full, /^[\w~-]+$/, '链接里有要转义的符号');
const rand = Array.from({ length: 140 }, (_, i) => [ids[i], fix(Math.sin(i * 7.3) * 85), fix(Math.cos(i * 3.1) * 180)]); assert.deepEqual(read(write(rand), known), rand);
assert.deepEqual(read('at-constanze_48_20~sophia-city_40.5_-100.25', known), [['constanze', 48, 20], ['sophia-city', 40.5, -100.25]]);
assert.deepEqual(read('at-没有_1_1~nobody_1_1~drake_1_1~kowloon_86_1~kowloon_1_181~kowloon_zzzzz~kowloon_00000~kowloon_1~kowloon_1_1_x~cradle_1e1_2~', known), [], '认不出的编号、范围外的坐标要丢掉');
// 别的图：写上是哪张，长链接里也认得；没有的图、“位置不详”、太远的丢掉
{ const list = [['kowloon', 12, -30, 'orbit'], ['constanze', -5, 0, 'moon'], ['cradle', 1.5, 2.25], ['drake', 0, 7, 'worlds']].filter(([id]) => known(id)); assert.match(write(list), /^at-kowloon_orbit_12_-30~constanze_moon_-5_0~cradle_1\.5_2\.25/); assert.deepEqual(read(write(list), known), list); const long = [...some(100).slice(5), ['kowloon', 12, -30, 'orbit']]; assert.deepEqual(new Map(read(write(long), known).map(([id, ...a]) => [id, a])).get('kowloon'), [12, -30, 'orbit']);
  assert.deepEqual(read('at-kowloon_lost_1_2~constanze_mars_1_2~cradle_moon_1001_2~kowloon_earth_1_2~kowloon_moon_1.5_2', known), []); }

// 文字：写出来再读回去一样，被聊天软件改过也认得
const rows = [{ id: 'kowloon', name: '九龙', old: [22.3, 114.2], at: [25.04, 120.1] }, { id: 'constanze', name: '康斯塔雷耶', old: null, at: [-5, -60.25] }], t = text(rows, url + 'at-x');
assert.equal(t, `【战双剧情地图 位置标注】共 2 处\n九龙｜编号 kowloon｜原位置 地面 北纬 22.30° 东经 114.20°（22.3,114.2）｜新位置 地面 北纬 25.04° 东经 120.10°（25.04,120.1）\n康斯塔雷耶｜编号 constanze｜原位置 没有｜新位置 地面 南纬 5.00° 西经 60.25°（-5,-60.25）\n链接：${url}at-x`);
const [head, one, two] = t.split('\n'); assert.deepEqual(parse(head), { head: 2 }); assert.deepEqual(parse(one), { id: 'kowloon', at: [25.04, 120.1] }); assert.deepEqual(parse(two), { id: 'constanze', at: [-5, -60.25] });
for (const s of [one.replace(/\s/g, ''), one.replace(/｜/g, ' | ').replace(/（/g, '(').replace(/）/g, ')'), one.replace(/\d/g, d => String.fromCharCode(0xff10 + +d)).replace(/\./g, '．').replace(/,/g, '，'), '小明 21:03： ' + one.replace(/ /g, '\u3000'), one.replace(/（[^（）]*）/g, ''), one.replace(/[｜（）]/g, ' '), one.replace(/北纬 25.*?°（/, '（')]) assert.deepEqual(parse(s), { id: 'kowloon', at: [25.04, 120.1] }, s);
assert.deepEqual(parse(two.replace(/-/g, '－')), { id: 'constanze', at: [-5, -60.25] }); assert.deepEqual(parse(two.replace(/-/g, '−')), { id: 'constanze', at: [-5, -60.25] }); assert.deepEqual(parse(two.replace(/（.*/, '')), { id: 'constanze', at: [-5, -60.25] });
// 上一版的文字没写是哪张图，当成地面；写在别的图上的，写法被改过也认得
assert.deepEqual(parse(one.replaceAll('地面 ', '')), { id: 'kowloon', at: [25.04, 120.1] }); for (const k of MARKED.slice(1)) { const s = text([{ id: 'kowloon', name: '九龙', old: [22.3, 114.2], at: [-12, 30, k] }], url).split('\n')[1]; assert.match(s, new RegExp(`新位置 ${MAPS[k][0]} 横 -12 纵 30（-12,30）$`)); for (const v of [s, s.replace(/\s/g, ''), s.replace(/-/g, '－').replace(/,/g, '，'), s.replace(/（-12.*/, ''), s.replace(/横.*（/, '（'), s.replace(/[｜（）]/g, ' ')]) assert.deepEqual(parse(v), { id: 'kowloon', at: [-12, 30, k] }, v); }
assert.match(parse('编号 kowloon 新位置 火星（1,2）').bad, /火星/); assert.ok(parse('编号 kowloon 新位置 位置不详（1,2）').bad); assert.ok(parse('编号 kowloon 新位置 月面 横 1 纵 2（3,4）').bad);
assert.equal(parse('我觉得九龙放得太靠南了'), null); assert.ok(parse(one.replace('25.04,', '52.04,')).bad, '两种写法对不上要说出来'); assert.ok(parse(one.split('｜新位置')[0]).bad); assert.ok(parse(one.replace('编号 kowloon', '')).bad); assert.ok(parse('编号 kowloon 新位置 （88,20）').bad);
assert.ok(Math.abs(km([0, 0], [0, 180]) - 20015) < 5 && Math.abs(km([22.3, 114.2], [25.04, 121.5]) - 805) < 10); assert.equal(about(.2), '不到 1 公里'); assert.equal(about(12.4), '约 12 公里');

// 对比表：聊天、改过的空格、重复贴、单独的链接、没贴全、认不出的行
const a = person(`大家看看这个\n${t}\n改一下\n${one.replace('25.04°', '26.04°').replace('25.04', '26.04')}`, all), b = person(`${url}at-kowloon_22_113~cradle_1_2\n${head.replace('2', '9')}\n${two}\n不存在｜编号 abc｜新位置（1,2）`, all);
assert.deepEqual([...a.marks], [['kowloon', [26.04, 120.1]], ['constanze', [-5, -60.25]]]); assert.deepEqual(a.odd.map(o => o.n), [1, 6]); assert.equal(a.notes.length, 0); assert.deepEqual([...b.marks.keys()], ['kowloon', 'cradle', 'constanze']); assert.match(b.odd[0].why, /abc/); assert.match(b.notes[0], /9 处，只认出 1 处/);
const md = table([{ who: '小|明', ...a }, { who: '小红', ...b }], all); assert.match(md, /\| 九龙（kowloon） \| 地面 北纬 22\.30° 东经 114\.20°（22\.3, 114\.2） \| 小\\\|明：.*离现在约 \d+ 公里<br>小红：.* \| 最多约 \d+ 公里 \| 2 人 \|/); assert.match(md, /康斯塔雷耶（constanze） \| 没有 \| .* \| 最多不到 1 公里 \| 2 人/); assert.match(md, /只有一个人 \| 1 人/); assert.match(md, /第 6 行/);
{ const p = (who, s) => ({ who, ...person('编号 kowloon 新位置 ' + s, all) }), row = (...a) => table(a, all).split('\n')[2]; assert.match(row(p('甲', '（1,2）'), p('乙', '月面（1,2）')), /乙：月面 横 1 纵 2（1, 2），和现在不在同一张图上 \| 标在不同的图上 \| 2 人/); assert.match(row(p('甲', '月面（8,2）'), p('乙', '月面（1,2）')), /标在同一张图上 \| 2 人/); assert.doesNotMatch(row(p('甲', '月面（8,2）'), p('乙', '月面（1,2）')), /公里/); }
assert.equal(decode(Buffer.from('\ufeff九龙', 'utf16le')), '九龙'); assert.equal(decode(Buffer.from([0xbe, 0xc5, 0xc1, 0xfa])), '九龙'); assert.equal(decode(Buffer.from('\ufeff九龙')), '九龙');
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pgr-marks-')), run = path.join(import.meta.dirname, 'marks-table.mjs'); try { const f = path.join(dir, '小明.txt'); fs.writeFileSync(f, t.replace(/\n/g, '\r\n')); assert.match(execFileSync(process.execPath, [run, f], { encoding: 'utf8' }), /^\| 地点 [\s\S]*小明：地面 北纬 25\.04°/); assert.equal(spawnSync(process.execPath, [run]).status, 1); } finally { fs.rmSync(dir, { recursive: true, force: true }); }
// 放进别的地点里：打开网页时从原来那张图上拿掉，成了外面那处卡片里的一页。城市哪里也不放，票不够不动
{ const { adopt } = await import('../src/map/adopt.mjs'), get = n => JSON.parse(fs.readFileSync(path.join(import.meta.dirname, '../public/data', n + '.json'), 'utf8')), go = votes => { const d = Object.fromEntries(['earth', 'other', 'boards', 'route', 'stops'].map(n => [n, get(n)])), info = new Map([...d.earth, ...d.other].map(p => [p.id, p])); adopt(votes, { all: T.places(d), info, earth: d.earth, boards: d.boards }); return { info, lost: d.boards.lost.places, tabs: id => (d.boards.lost.places.find(p => p.id === id)?.views || info.get(id).views || []).filter(v => v.inn).map(v => v.id) }; }, th = 'constanze-theatre', inn = (city, stand = true) => [3, 0, [[1, 3, { in: city }]], 1, stand];
  let r = go({ [th]: inn('constanze') }); assert.deepEqual(r.tabs('constanze'), [th]); assert.ok(!r.lost.some(p => p.id === th) && r.info.get(th).within === 'constanze' && r.info.get('constanze').views.some(v => v.lm === 'constanze-theatre')); r = go({ [th]: inn('constanze'), constanze: [3, 0, [[2, 3, 40, -4]], 2, true] }); assert.deepEqual([r.info.get('constanze').lat, r.info.get('constanze').views.filter(v => v.inn).length, r.info.get('constanze').views.length], [40, 1, 3]);
  r = go({ [th]: inn('constanze', false) }); assert.deepEqual(r.tabs('constanze'), []); assert.ok(r.lost.some(p => p.id === th)); r = go({ 'city-015': inn('constanze'), [th]: inn('cradle') }); assert.ok(!r.info.get('city-015').within && r.info.get(th).within === 'cradle' && r.info.get('cradle').views.some(v => v.id === th));
  // 一层套一层：都放进最外面的卡片；互相套成圈的，票少的那条不算
  r = go({ [th]: inn('constanze'), 'constanze-gallery': inn(th) }); assert.deepEqual([r.tabs('constanze').sort(), r.info.get('constanze-gallery').within], [['constanze-gallery', th], 'constanze']); const W = 'constanze-windmill', G = 'constanze-gallery', { up, to } = T.nests([[W, G, 3], [G, W, 5], [th, W, 3], ['kowloon', th, 9], [th, th, 9]], all); assert.deepEqual([[...up], to.get(th)], [[[G, W], [th, W]], W]); r = go({ [W]: inn(G), [G]: [5, 0, [[1, 5, { in: W }]], 1, true] }); assert.ok(r.info.get(G).within === W && !r.info.get(W).within && r.lost.some(p => p.id === W)); assert.deepEqual([...T.nests([['a', 'b', 5], ['b', 'c', 4], ['c', 'a', 3]], new Map(['a', 'b', 'c'].map(k => [k, { data: {} }]))).to], [['a', 'c'], ['b', 'c']]); }
for (const e of [...all.values()]) if (e.data.inside) assert.ok(T.fits(all, e.data.id, e.data.inside), e.data.id);
console.log(`标注的测试通过，${ids.length} 个能标的地点一起写成链接是 ${full.length} 个字符`);

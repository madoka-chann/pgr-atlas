// node scripts/test-rules.mjs   rules.mjs 自己的测试：对的不报，错的要报出来
import assert from 'node:assert/strict';
import { css, clear, ratio, code, fields, shape, docs, unsaid, ROOM } from './rules.mjs';
import { ledger, parse } from './corpus/claims.mjs';
import { commit } from './check-pr.mjs';
const yes = r => assert.deepEqual(r, []), no = (r, w) => assert.ok(r.some(x => x.includes(w)), `应该提示“${w}”，实际是 ${JSON.stringify(r)}`), none = { size: 0, gap: 0 };

yes(css('a.css', '.a{font-size:var(--t3);font-weight:400;padding:4px 12px;gap:8px;margin-top:-8px;border-width:3px}/* font-size:9px */', none)); yes(css('a.css', '.a{padding:calc(3px + env(safe-area-inset-top)) 8px;font-size:clamp(var(--t9),3vw,var(--t12))}', none));
no(css('a.css', '.a{font-size:17px}', none), '直接写的字号'); no(css('a.css', '.a{padding:8px 13px}', none), '间距'); no(css('a.css', '.a{gap:7px}', none), '间距'); no(css('a.css', '.a{font-weight:700}', none), 'font-weight'); yes(css('a.css', '.a{font-size:17px}', { size: 1, gap: 0 }));

const look = (n, x = '') => `[data-look=${n}]{--bg:#ffffff;--ink:#000000;--soft:#444;${x}}`; yes(clear(['sand', 'paper', 'night'].map(n => look(n)).join('\n'))); no(clear([look('sand'), look('paper', '--soft:#999;'), look('night')].join('\n')), 'paper 里 --soft'); no(clear([look('sand'), look('paper', '--new:#111;'), look('night')].join('\n')), '--new'); no(clear(look('sand')), '三套'); assert.equal(ratio('#000', '#ffffff'), 21);

yes(code('src/a.mjs', "a.textContent = tr('好'); el('p', '', '好'); location.href = pageUrl(BASE + 'map/'); l.href = BASE + 'a.css'; a.title = name;"));
no(code('src/a.mjs', "a.textContent = '好';"), 'tr('); no(code('src/a.mjs', "b.setAttribute('aria-label', '关掉')"), 'tr('); no(code('src/a.mjs', "g.fillText('九龙', 1, 2)"), '画布'); no(code('src/a.mjs', "location.href = BASE + 'map/#a';"), 'pageUrl'); no(code('src/a.mjs', "const u = 'https://atlas.050818.xyz/map/'"), '域名');

no(code('src/a.tsx', "<a title={'关掉'}/>"), 'tr('); yes(code('src/a.jsx', "<Why>{'自己会翻译的零件'}</Why>")); yes(code('src/a.jsx', "<a title={tr('关掉')} href={pageUrl(BASE + 'map/')}>{tr('好')}</a>")); no(code('src/a.jsx', "<a title={'关掉'}/>"), 'tr('); no(code('src/a.jsx', "<p>{'好'}</p>"), 'tr('); no(code('src/a.jsx', "<p style={{ fontSize: 17 }}/>"), '样式文件'); no(code('src/a.jsx', "location.href = BASE + 'map/';"), 'pageUrl');

yes(fields('days', [{ title: '生日', text: '', note: '' }])); no(fields('days', [{ title: '生日', hint: '新字段' }]), 'days.hint'); no(fields('brandnew', [{ a: '新文件' }]), 'brandnew.a');

const p = { id: 'a-b', kind: 'city', lat: 1, lon: 2, sure: 'region', why: '甲', desc: '乙', first: 'x-1', cite: { node: 'x-1', quote: '丙' } }, all = (q, more) => shape({ earth: [{ ...p, ...q }], other: [], people: { links: [] }, ...more });
yes(all({})); yes(all({ lat: null, lon: null, sure: 'unknown' })); no(all({ id: 'A_b' }), '编号'); no(all({ kind: 'town' }), 'kind'); no(all({ sure: 'maybe' }), 'sure'); no(all({ sure: 'unknown' }), '没写在哪'); no(all({ lat: null, lon: null }), '没写在哪'); no(all({ first: '' }), 'first'); no(all({ cite: null }), 'cite'); no(all({ cite: { node: 'x-1' } }), 'quote'); no(all({ match: 'same' }), 'match'); no(all({}, { people: { links: [{ a: 'x', b: 'y', kind: 'rival' }] } }), 'kind'); no(all({}, { days: [{ title: '甲', month: 13, day: 1 }] }), '月日');

yes(docs('docs/a.md', '[b](b.md#c) [d](../README.md) [e](https://x.y)', f => ['docs/b.md', 'README.md'].includes(f))); no(docs('docs/a.md', '[b](没了.md)', () => false), '不在了'); no(docs('src/a.mjs', '// 见 docs/没了.md', () => false), '不在了'); no(docs('docs/a.md', 'https://github.com/madoka-chann/pgr-atlas/blob/main/GONE.md)', () => false), '不在了'); no(docs('docs/a.md', '写法见 docs/没了.md', () => false), '不在了'); yes(docs('AGENTS.md', 'a'.repeat(ROOM), () => true)); no(docs('AGENTS.md', 'a'.repeat(ROOM + 1), () => true), '字节');
const log = 'a1\0fix(data): move kowloon to pearl river estuary\n\x01\nb2\0data: add a place\n\x01\n'; assert.deepEqual(unsaid(log, commit).map(x => x.slice(0, 5)), ['提交 b2']); yes(unsaid('', commit));
const known = new Map([['fate/a', {}]]), book = o => ledger(parse(typeof o === 'string' ? o : JSON.stringify({ on: 'fate/a', at: 'ZX1:3', quote: '原句', sum: '0123abcd', ...o })), known);
yes(book({})); yes(book('')); no(book('{坏的'), 'JSON'); no(book({ on: 'fate/b' }), '没有了'); no(book({ at: 'ZX1' }), '行号'); no(book({ quote: '' }), 'quote'); no(book({ quote: '长'.repeat(61) }), '最多 60'); no(book({ sum: '' }), 'cite.mjs'); no(ledger(parse((JSON.stringify({ on: 'fate/a', at: 'ZX1:3', quote: '原句', sum: '0123abcd' }) + '\n').repeat(2)), known), '重复');
console.log('约定检查的测试通过');

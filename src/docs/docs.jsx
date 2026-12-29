// 地图以外的页面：人物、关系、统计、台词、几步之内、元素表、今天。都用 React 写；关系图的画布在 kin.mjs。
import { useEffect, useMemo, useReducer, useRef, useState } from 'react';
import { createPortal, flushSync } from 'react-dom';
import { $, get, story, rank, REPO, AUTHOR, lang, away, TAGS, tr, joined, joinDots, num, finds, pageUrl, readUrl } from '../shared/shell.mjs';
import { about, known, names } from '../shared/known.mjs';
import { fullHint } from '../shared/fullhint.mjs';
import { menuRows } from '../shared/install.jsx';
import { shell } from '../shared/rail.jsx';
import { Btn, Icon, Off, mount } from '../shared/ui.jsx';
import { Face, Lines, Read, Thanks, ThenCrew, ThenDiscord, To } from '../shared/parts.jsx';
import { Chips, Field } from './bits.jsx';

const page = document.documentElement.dataset.page, need = { kin: ['people'], people: ['people', 'words', 'route'], stat: ['count'], words: ['words', 'people', 'route'], six: ['count', 'people'], table: ['people'], today: ['days'] }[page], d = await story(), D = {}; await Promise.all(need.map(async n => D[n] = await get(n)));
const T = (id, name, ico) => ({ id, name, icon: ico, run: () => window.kinTool?.(id) }), { toggle: menuOpen, press, top: menuTop } = shell(page, { data: d, tools: page === 'kin' ? [T('find', '搜索', 'magnifying-glass'), T('mark', '高亮', 'funnel'), T('key', '图例', 'list-dashes')] : [] });
menuTop(menuRows(fullHint(), () => menuOpen(false)));
const main = $('main'), KIND = { family: '亲人', made: '制造', team: '同队', love: '恋人', friend: '朋友', foe: '对手', teach: '师徒', same: '同一人', serve: '效力', kill: '死于' };
const by = D.people && new Map(D.people.people.map(p => [p.id, p])), named = D.people && new Map(D.people.people.flatMap(p => names(p).map(n => [n, p]))), groups = D.people && new Map(D.people.groups.map(g => [g.id, g]));
const ok = id => d.done(d.nodes.get(id)), seen = p => ok(p.first), now = p => known(p, ok), pic = p => names(p).map(n => d.faces[n]).find(Boolean), links = () => D.people.links.filter(l => ok(l.from) && by.has(l.a) && by.has(l.b) && seen(by.get(l.a)) && seen(by.get(l.b)));
const F = ({ p, c }) => <Face name={p.name} src={pic(p)} className={c} />;
const Top = ({ title, lead, children }) => <header className="head wrap"><h1>{title}</h1>{lead && <p className="intro">{lead}</p>}{children}</header>;
const Foot = () => <footer className="wrap"><Thanks /><p>{tr`头像、封面、画面和台词来自游戏。联系作者：QQ ${AUTHOR}`}<ThenDiscord /><ThenCrew /></p><p><Off href={REPO}>{tr('开源地址：GitHub')}</Off></p></footer>;
// brief：只写章名，不写“去读这一章的剧情”
const Chapter = ({ id, brief }) => { const n = d.nodes.get(id); return readUrl(n) ? <Read className="chap" n={n}><span>{tr(n.name)}{!brief && <small>{tr('去读这一章的剧情')}</small>}</span></Read> : <span className="chap">{tr(n.name)}</span>; };
const Person = ({ p, sub, href }) => <To className="person" href={href}><F p={p} /><Lines name={tr(p.name)} sub={sub} /></To>;
const hash = () => decodeURIComponent(location.hash.slice(1));
// 换了读到哪里就重画
const useRead = () => { const [n, again] = useReducer(n => n + 1, 0); useEffect(() => d.onRead(again), []); return n; };
const letters = 'ABCDEFGHJKLMNOPQRSTWXYZ', marks = '阿八嚓哒妸发旮哈讥咔垃痳拏噢妑七呥扨它穵夕丫帀', han = lang === 'zh' || lang === 'tw', coll = new Intl.Collator(han ? 'zh-CN' : lang), say1 = n => lang === 'tw' ? n : tr(n), sort = (a, b) => coll.compare(say1(a), say1(b)), KANA = 'アカサタナハマヤラワ', letter = n => { const c = say1(n)[0]; /* 日文按五十音的行分，韩文按第一个辅音分，繁体照中文原文的拼音分 */ if (/[A-Za-z]/.test(c)) return c.toUpperCase(); if (/[ぁ-ヺ]/.test(c)) { const k = String.fromCharCode(c.normalize('NFD').charCodeAt(0) | 0).replace(/[ぁ-ゖ]/, x => String.fromCharCode(x.charCodeAt(0) + 96)); return [...KANA].filter(x => x <= k || x === 'ア').at(-1); } if (/[가-힣]/.test(c)) return 'ㄱㄱㄴㄷㄷㄹㅁㅂㅂㅅㅅㅇㅈㅈㅊㅋㅌㅍㅎ'[(c.charCodeAt(0) - 0xac00) / 588 | 0]; if (lang === 'ja' && /[\u4e00-\u9fff]/.test(c)) return '漢'; if (!/[\u4e00-\u9fff]/.test(c)) return '#'; let r = 'A'; for (let i = 0; i < letters.length; i++) if (coll.compare(c, marks[i]) >= 0) r = letters[i]; return r; };

const PAGE = document.title; // 构建时写好的标题，结尾是网站名，见 scripts/search.mjs

// 人物：按拼音排的卡片墙；点开是一个人的一页。
function Wall({ group, q, set }) {
  const at = useRef(new Map()), ps = D.people.people.filter(seen).map(now).filter(p => (!group || p.group === group || p.also?.includes(group)) && (!q || [p.name, ...(p.aka || [])].some(n => finds(n, q)))).sort((a, b) => sort(a.name, b.name)), m = new Map();
  if (q) ps.sort((a, b) => rank(a, q) - rank(b, q)); for (const p of ps) { const l = q ? '找到' : letter(p.name); if (!m.has(l)) m.set(l, []); m.get(l).push(p); } const ls = [...m].sort((a, b) => a[0] === '#' ? 1 : b[0] === '#' ? -1 : a[0] < b[0] ? -1 : 1);
  return <><Top title={tr('人物')} lead={tr('按名字找人。点开看出身、同伴和走过的地方。')} />
    <div className="stick wrap"><Field label={tr('找一个人')} start={q} run={q => set({ group, q })} /><select className="field" aria-label={tr('所属')} value={group} onChange={e => set({ group: e.target.value, q })}><option value="">{tr('所有人')}</option>{D.people.groups.map(g => <option key={g.id} value={g.id}>{tr(g.name)}</option>)}</select>
      <nav className="abc" aria-label={tr('按字母跳')} hidden={!!q}>{ls.map(([l]) => <Btn key={l} onClick={() => at.current.get(l).scrollIntoView({ behavior: 'smooth' })}>{tr(l)}</Btn>)}</nav><To className="act" href={BASE + 'kin/'}><Icon name="tree-structure" />{tr('打开关系图')}</To></div>
    <div className="wrap wall">{ls.map(([l, ps]) => <section key={l} ref={e => { at.current.set(l, e); }}><h2>{tr(l)}</h2><div className="cards">{ps.map(p => <Person key={p.id} p={p} href={'#' + p.id} sub={tr(groups.get(p.group)?.name || (p.aka || [])[0] || '')} />)}</div></section>)}{!ps.length && <p className="intro">{tr('没有这个人，或者还没读到。')}</p>}</div><Foot /></>;
}
function One({ p }) {
  const w = now(p), ls = links().filter(l => l.a === p.id || l.b === p.id), ev = d.events.filter(e => d.told(e) && d.cast(e).some(n => named.get(n) === p)), ws = D.words.filter(v => named.get(v.who) === p && ok(v.node)), chs = D.route.filter(c => ok(c.id) && (d.nodes.get(c.id).cast.some(n => named.get(n) === p) || c.groups.some(g => (g.chars || []).some(n => named.get(n) === p))));
  const kinds = [...new Set(ls.map(l => l.kind))], fate = p.fate && (p.fateFrom ? ok(p.fateFrom) : chs.length > 0 && d.whole({ now: [d.nodes.get(chs.at(-1).id)], from: [] }));
  return <><div className="wrap back"><To href="#"><Icon name="caret-left" />{tr('所有人物')}</To></div>
    <div className="who-top wrap"><F p={p} c="huge" /><div><p className="eye">{joinDots([groups.get(w.group)?.name, ...(w.also || []).map(g => groups.get(g)?.name)])}</p><h1>{tr(p.name)}</h1>{w.aka?.length > 0 && <p className="eye">{tr`也叫 ${joined(w.aka)}`}</p>}<p className="intro">{about(w)}</p>
      <div className="acts">{ev.length > 0 && <To className="main" href={BASE + 'map/#who-' + encodeURIComponent(p.name)}><Icon name="path" />{tr('看走过的地方')}</To>}<To href={BASE + 'kin/#' + p.id}><Icon name="tree-structure" />{tr('在关系图里看')}</To></div></div></div>
    <div className="wrap cols"><div>{(p.born || p.fate) && <dl className="facts">{p.born && <><dt>{tr('出身')}</dt><dd>{tr(p.born)}</dd></>}{fate && <><dt>{tr('结局')}</dt><dd>{tr(p.fate)}</dd></>}</dl>}
      {ws.length > 0 && <section><h2>{tr('说过的话')}</h2>{ws.slice(0, 4).map((w, i) => <blockquote key={i}><p>{tr(w.text)}</p><small>{tr(w.where)}</small></blockquote>)}</section>}
      {ev.length > 0 && <section><h2>{tr('经历')}</h2><div className="line">{ev.slice(0, 24).map(e => <To key={e.id} href={BASE + 'time/#e-' + e.id}><small>{tr(e.when)}</small><b>{tr(e.title)}</b></To>)}</div></section>}</div>
    <div>{ls.length > 0 && <section><h2>{tr('和谁有关')}</h2>{kinds.map(k => <div className="rel" key={k}><h3>{tr(KIND[k] || k)}</h3>{ls.filter(l => l.kind === k).map((l, i) => { const o = by.get(l.a === p.id ? l.b : l.a); return <Person key={i} p={o} href={'#' + o.id} sub={tr(l.label)} />; })}</div>)}</section>}
      {chs.length > 0 && <section><h2>{tr('出场的章节')}</h2>{READER && <p className="hint">{tr('点一章，去剧情站读这一章的剧情。')}</p>}<div className="chaps">{chs.map(c => <Chapter key={c.id} id={c.id} brief />)}</div></section>}</div></div><Foot /></>;
}
function People() {
  useRead(); const [id, go] = useState(hash), [find, set] = useState({ group: '', q: '' }), p = by.get(id), one = p && seen(p) ? p : null;
  useEffect(() => { const f = () => { flushSync(() => go(hash())); if (seen(by.get(hash()) || { first: '' })) scrollTo(0, 0); }; addEventListener('hashchange', f); return () => removeEventListener('hashchange', f); }, []);
  useEffect(() => { document.title = one ? tr(one.name) + PAGE.slice(PAGE.lastIndexOf(' - ')) : PAGE; }, [one]);
  return one ? <One key={one.id} p={one} /> : <Wall {...find} set={set} />;
}

// 统计：一种颜色的横条，指上去看原数，可以换成表格。
const short = n => away ? new Intl.NumberFormat(TAGS[lang], { notation: 'compact', maximumFractionDigits: 1 }).format(n) : n >= 10000 ? (n / 10000).toFixed(1).replace(/\.0$/, '') + ' 万' : String(n);
function Chart({ title, lead, rows, unit, tip, box }) {
  const [table, turn] = useState(false), max = Math.max(...rows.map(r => r.v));
  const bar = (r, i) => { const Tag = r.href ? To : 'div'; return <Tag key={i} className="bar" href={r.href} onPointerMove={e => tip({ x: e.clientX, y: e.clientY, r, unit })} onPointerLeave={() => tip(null)}><span className="name">{r.face && <Face name={r.n} src={r.face} />}{tr(r.n)}</span><span className="track"><i style={{ width: r.v / max * 100 + '%' }} /><em>{short(r.v)}</em></span></Tag>; };
  return <section className="chart" ref={box}><div className="chart-top"><div><h2>{title}</h2><p>{lead}</p></div><Btn className="swap" onClick={() => turn(!table)}>{table ? tr('看图') : tr('看表格')}</Btn></div>
    <div className="bars">{table ? <table><tbody><tr><th>{tr('名称')}</th><th>{unit}</th></tr>{rows.map((r, i) => <tr key={i}><td>{tr(r.n)}</td><td>{num(r.v)}</td></tr>)}</tbody></table> : rows.map(bar)}</div></section>;
}
function Stat() {
  useRead(); const [at, tip] = useState(null), box = useRef([]), P = v => D.count.people.filter(p => p.name && p.ch.some(ok)).map(p => ({ n: p.name, v: v(p), face: d.faces[p.name] })).sort((a, b) => b.v - a.v).slice(0, 20);
  const ch = D.count.main.filter(c => ok(c.id)).map(c => ({ n: d.nodes.get(c.id).name, v: c.chars, href: BASE + 'map/#follow-' + c.id })), pl = D.count.places.map(p => ({ n: p.name, v: p.ch.filter(ok).length, href: BASE + 'map/#' + p.id })).filter(p => p.v).sort((a, b) => b.v - a.v).slice(0, 16);
  const cs = [d.choice === 'all' && [tr('谁说的话最多'), tr('按台词字数，活动和联动也算在内。'), P(p => p.chars), tr('字')], [tr('谁出场的章节最多'), tr('有台词就算一次，活动和支线也算在内。'), P(p => p.ch.filter(ok).length), tr('章')], ch.length && [tr('每章有多长'), tr('主线各章的正文字数，按先后排。'), ch, tr('字')], pl.length && [tr('哪里去得最勤'), tr('主线里各拨人停留过的章节数。'), pl, tr('章')]].filter(Boolean);
  return <><Top title={tr('统计')} lead={tr('从剧情正文里数出来的。')}><div className="chips jump">{cs.map(([t], i) => <Btn key={t} onClick={() => box.current[i].scrollIntoView({ behavior: 'smooth' })}>{t}</Btn>)}</div></Top>
    <div className="wrap charts">{cs.map(([title, lead, rows, unit], i) => <Chart key={title} title={title} lead={lead} rows={rows} unit={unit} tip={tip} box={e => { box.current[i] = e; }} />)}</div><Foot />
    {createPortal(<div id="tip" hidden={!at} style={at ? { left: Math.min(innerWidth - 240, at.x + 16), top: at.y + 14 } : undefined}>{at && <p><small>{tr(at.r.n)}</small>{num(at.r.v)} {at.unit}</p>}</div>, document.body)}</>;
}

// 台词
function Words() {
  useRead(); const [{ theme, book, who, q }, put] = useState({ theme: '', book: '', who: '', q: '' }), set = v => put(o => ({ ...o, ...v })), bookOf = w => D.route.find(c => c.id === w.node)?.book || d.nodes.get(w.node).kind, all = D.words.filter(w => ok(w.node)), n = new Map(); for (const w of all) n.set(w.who, (n.get(w.who) || 0) + 1);
  const ws = all.filter(w => (!theme || w.theme === theme) && (!book || bookOf(w) === book) && (!who || w.who === who) && (!q || [w.text, w.who, d.nodes.get(w.node).name].some(s => finds(s, q)))), pick = (t, items, now, set) => <section><h3>{t}</h3><Chips list={[['', '全部'], ...items.map(i => [i, i])]} now={now} pick={set} label={t} /></section>;
  return <><Top title={tr('台词')} lead={tr('单拎出来也站得住的话。')}><div className="bar"><Field label={tr('找一句话、一个人或一章')} run={q => set({ q })} /></div></Top>
    <div className="wrap library"><div className="quotes">{ws.map(w => { const p = named.get(w.who); return <figure key={w.node + w.who + w.text}><blockquote>{tr(w.text)}</blockquote><figcaption>{p && <To href={BASE + 'people/#' + p.id}><F p={p} /></To>}<Lines name={tr(w.who)} sub={tr(w.where)} /><Chapter id={w.node} /></figcaption></figure>; })}{!ws.length && <p className="intro">{tr('没有符合的话。')}</p>}</div>
      <aside className="pickers">{pick(tr('主题'), [...new Set(all.map(w => w.theme))], theme, theme => set({ theme }))}{pick(tr('哪本书'), [...new Set(all.map(bookOf))], book, book => set({ book }))}{pick(tr('谁说的'), [...n].filter(e => e[1] > 1).sort((a, b) => b[1] - a[1]).map(e => e[0]), who, who => set({ who }))}</aside></div><Foot /></>;
}

// 几步之内：同一段戏里都说过话，就算认识一步。
const meet = () => { const g = new Map(); for (const [x, y, n, first, most] of D.count.pairs) { if (!ok(first) || !named.has(x) || !named.has(y) || named.get(x).name === '灰鸦指挥官' || named.get(y).name === '灰鸦指挥官') continue; const X = named.get(x).name, Y = named.get(y).name; if (X === Y) continue; for (const [i, j] of [[X, Y], [Y, X]]) { if (!g.has(i)) g.set(i, new Map()); const o = g.get(i).get(j); if (!o || o.n < n) g.get(i).set(j, { n, at: ok(most) ? most : first }); } } return g; };
// 先求最少步数，再把一样短的路都找出来，同台多的排前面。
const paths = (g, a, b) => { if (!g.size) return []; if (a === b) return [[a]]; const dist = new Map([[b, 0]]); let ring = [b]; while (ring.length && !dist.has(a)) { const next = []; for (const x of ring) for (const y of (g.get(x) || new Map()).keys()) if (!dist.has(y)) { dist.set(y, dist.get(x) + 1); next.push(y); } ring = next; } if (!dist.has(a)) return []; const out = [], walk = (r, w) => { const x = r.at(-1); if (x === b) { out.push([w, r]); return; } if (out.length > 400) return; for (const [y, o] of [...g.get(x)].sort((p, q) => q[1].n - p[1].n)) if (dist.get(y) === dist.get(x) - 1) walk([...r, y], Math.min(w, o.n)); }; walk([a], 1e9); return out.sort((p, q) => q[0] - p[0]).slice(0, 12).map(e => e[1]); };
function Six() {
  const read = useRead(), g = useMemo(meet, [read]), names = useMemo(() => [...g.keys()].sort(sort), [g]), [ends, put] = useState(() => { const h = hash().split('-'); return h.length === 2 ? h : ['露西亚', '常羽']; }), [at, turn] = useState(0), [a, b] = ends.map(v => g.has(v) ? v : names[0] || ''), all = useMemo(() => paths(g, a, b), [g, a, b]), r = all[at % all.length];
  useEffect(() => { turn(0); history.replaceState(null, '', '#' + encodeURIComponent(a + '-' + b)); }, [g, a, b]);
  const pick = (v, f) => <select className="field" aria-label={tr('选一个人')} value={v} onChange={e => f(e.target.value)}>{names.map(n => <option key={n} value={n}>{tr(n)}</option>)}</select>, any = () => names[Math.random() * names.length | 0], more = n => turn((at + n + all.length) % all.length);
  return <><Top title={tr('几步之内')} lead={tr('两个人在同一段戏里都说过话，就连上一步。指挥官和谁都说过话，不算在内。')}><div className="bar">{pick(a, v => put([v, b]))}<Btn className="swap" label={tr('换个方向')} onClick={() => put([b, a])}><Icon name="arrow-right" /></Btn>{pick(b, v => put([a, v]))}<Btn className="swap" onClick={() => put([any(), any()])}>{tr('随便挑两个')}</Btn></div></Top>
    <div className="wrap chain">{!r ? <p className="intro">{tr('读到的地方还连不上这两个人。')}</p> : <><p className="steps">{r.length > 2 && <b>{r.length - 1}</b>}{r.length === 1 ? tr('是同一个人。') : r.length === 2 ? tr`${a}和${b}直接说过话。` : tr`步，从${a}到${b}。`}</p>
      <ol>{r.map((n, i) => { const p = named.get(n), node = <li key={n} className={'node' + (i && i < r.length - 1 ? '' : ' end')}><To href={BASE + 'people/#' + p.id}><F p={p} /><Lines name={tr(n)} sub={tr(groups.get(now(p).group)?.name || '')} /></To></li>; return i ? [<li key={n + '-'} className="edge"><small>{tr('一起出现在')}</small><Chapter id={g.get(r[i - 1]).get(n).at} /></li>, node] : node; })}</ol>
      {all.length > 1 && <div className="bar"><Btn className="swap" onClick={() => more(-1)}>{tr('上一条')}</Btn><Btn className="swap" onClick={() => more(1)}>{tr('换一条路')}</Btn></div>}</>}</div><Foot /></>;
}

// 元素表：照周期表的外形排，一族一列，颜色跟所属走。边上几列高、中间几列矮
const families = () => { const all = D.people.people.map(now), gs = D.people.groups.map(g => [g, all.filter(p => p.group === g.id)]).filter(x => x[1].length).sort((a, b) => b[1].length - a[1].length), big = gs.filter(x => x[1].length > 2).slice(0, 11), rest = all.filter(p => !big.some(x => x[1].includes(p))); return [...big, [{ id: '_', name: '其他', desc: '人数少的一组和没有写明所属的人。' }, rest]].filter(x => x[1].length); };
function Table() {
  const read = useRead(), cols = useMemo(families, [read]), [only, light] = useState(''), [shown, show] = useState(null), info = useRef(null), touch = matchMedia('(hover:none)').matches; useEffect(() => { light(''); show(null); }, [read]);
  const cells = cols.map(([g, ps], i) => [g, ps.filter(seen), i]).filter(x => x[1].length), h = Array.from({ length: 30 }, (_, k) => 9 + k).find(h => cells.reduce((n, c) => n + Math.ceil(c[1].length / h), 0) <= 19) /* 一列最多几个人：平常 9 个，超过 19 列电脑上放不下，就排高一点 */, wide = cells.flatMap(([g, ps, i]) => { const n = Math.ceil(ps.length / h); return Array.from({ length: n }, (_, k) => [g, ps.slice(k * h, k * h + h), i]); }).sort((a, b) => b[1].length - a[1].length), left = [], right = []; wide.forEach((c, i) => i % 2 ? right.unshift(c) : left.push(c));
  const all = [...left, ...right], rows = Math.max(...all.map(c => c[1].length)), tall = c => c.filter(x => x[1].length > rows - 3).length, flat = all.flatMap(([g, ps]) => ps.map(p => [p, g])), [p, g] = shown || flat.find(x => x[0].id === 'lucia') || flat[0] || [];
  const cell = (p, g, i, x, y, n) => { const href = BASE + 'people/#' + p.id, look = () => show([p, g]); return <Btn key={g.id + p.id} className={only && g.id !== only ? 'cell dim' : 'cell'} label={tr(p.name)} data-g={g.id} style={{ gridColumn: x + 1, gridRow: rows - n + y + 1, '--h': i }} onPointerEnter={look} onFocus={look} onClick={() => { look(); if (info.current.offsetWidth && touch) return; location.href = pageUrl(href); }}><small>{letter(p.name) + (y + 1)}</small><F p={p} /><b>{tr(han && p.name.length > 5 ? p.name.replace(/[·．].*/, '').slice(0, 2) : p.name)}</b></Btn>; };
  return <><Top title={tr('元素表')} lead={touch ? tr('一列是一伙人，点一下看是谁。') : tr('一列是一伙人，指上去看是谁。')} />
    <div className="wrap"><div className="legend">{cells.map(([g, , i]) => <Btn key={g.id} aria-pressed={only === g.id} style={{ '--h': i }} onClick={() => light(only === g.id ? '' : g.id)}><i />{tr(g.name)}</Btn>)}</div>
      <div className="ptable" style={{ '--cols': all.length }}><div className="info" ref={info} style={{ gridColumn: `${tall(left) + 1} / ${all.length - tall(right) + 1}`, gridRow: '1 / span 3' }}>{p && <><F p={p} c="huge" /><div><p className="eye">{tr(g.name)}</p><h3>{tr(p.name)}</h3><p>{about(p)}</p><To className="open" href={BASE + 'people/#' + p.id}>{tr('看这个人')}<Icon name="arrow-right" /></To></div></>}</div>
        {all.flatMap(([g, ps, i], x) => ps.map((p, y) => cell(p, g, i, x, y, ps.length)))}</div></div><Foot /></>;
}

// 今天
const LEN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31], keyOf = x => x.month * 100 + x.day;
function Today() {
  useRead(); const now = new Date(), T0 = (now.getMonth() + 1) * 100 + now.getDate(), [k, setK] = useState(T0), [mon, setMon] = useState(now.getMonth()), all = D.days.filter(x => ok(x.node)).sort((a, b) => keyOf(a) - keyOf(b)), pick = v => { setK(v); setMon((v / 100 | 0) - 1); };
  const step = n => { const ks = [...new Set(all.map(keyOf))]; if (!ks.length) return; const i = n > 0 ? ks.findIndex(x => x > k) : ks.findLastIndex(x => x < k); pick(ks[i < 0 ? n > 0 ? 0 : ks.length - 1 : i]); }, here = all.filter(x => keyOf(x) === k), next = all.find(x => keyOf(x) > k) || all[0], near = !here.length || k === T0 ? all.filter(x => next && keyOf(x) === keyOf(next) && keyOf(x) !== k) : [];
  const entry = (x, i) => <article key={i}><h3>{tr(x.title)}</h3>{(x.year || x.note) && <p className="eye">{joinDots([x.year, x.note])}</p>}<p>{tr(x.text)}</p><div className="acts">{x.event && <To href={BASE + 'time/#e-' + x.event}><Icon name="clock-counter-clockwise" />{tr('在年表里看')}</To>}<Chapter id={x.node} /></div></article>;
  const has = new Set(all.map(keyOf)), per = Array.from({ length: 12 }, (_, i) => all.filter(x => x.month === i + 1).length), max = Math.max(1, ...per), day = i => { const v = (mon + 1) * 100 + i + 1; return <Btn key={v} className={has.has(v) ? 'has' : undefined} label={tr`${mon + 1} 月 ${i + 1} 日${has.has(v) ? '，有事' : ''}`} aria-pressed={v === k} onClick={() => pick(v)}>{i + 1}</Btn>; };
  return <><Top title={tr('今天')} lead={tr('剧情里的今天发生过什么。只收正文写明月和日的事。')} /><div className="wrap library">
    <div className="days"><div className="dayhead"><div><p className="eye">{k === T0 && tr('今天')}</p><h2>{tr`${k / 100 | 0} 月 ${k % 100} 日`}</h2></div><Btn className="swap" label={tr('前一个有事的日子')} onClick={() => step(-1)}><Icon name="caret-left" /></Btn><Btn className="swap" label={tr('后一个有事的日子')} onClick={() => step(1)}><Icon name="caret-right" /></Btn></div>
      {here.length ? <div>{here.map(entry)}</div> : <p className="intro">{k === T0 ? tr('正文里没有写明是今天的事。') : tr('这一天没有写明的事。')}</p>}{near.length > 0 && <section><h2>{tr`接下来是 ${near[0].month} 月 ${near[0].day} 日`}</h2>{near.map(entry)}</section>}</div>
    <aside className="year"><div className="cal"><div className="calhead"><Btn label={tr('上个月')} onClick={() => setMon((mon + 11) % 12)}><Icon name="caret-left" /></Btn><b>{tr`${mon + 1} 月`}</b><Btn label={tr('下个月')} onClick={() => setMon((mon + 1) % 12)}><Icon name="caret-right" /></Btn></div><div className="grid">{Array.from({ length: LEN[mon] }, (_, i) => day(i))}</div><div className="calfoot"><span><i />{tr('有事的日子')}</span><Btn className="swap" onClick={() => pick(T0)}>{tr('回到今天')}</Btn></div></div>
      <h3>{tr('一年里哪几个月事多')}</h3><div className="months">{per.map((n, i) => <Btn key={i} label={tr`${i + 1} 月`} aria-pressed={i === mon} onClick={() => { const x = all.find(x => x.month === i + 1); x ? pick(keyOf(x)) : setMon(i); }}><i style={{ height: n ? 6 + n / max * 74 : 1 }} /><span>{i + 1}</span></Btn>)}</div></aside></div><Foot /></>;
}

const pages = { people: People, stat: Stat, words: Words, six: Six, table: Table, today: Today }, Page = pages[page];
if (Page) mount(main).draw(<Page />); else import('./kin.mjs').then(m => m.kin({ d, D, by, groups, links, seen, now, F, KIND, hash, pic, main, press }));
document.fonts.ready.then(() => document.documentElement.dataset.ready = '1');

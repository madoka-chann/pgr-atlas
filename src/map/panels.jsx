// 左边滑出来的面板：事件、搜索、路线、标注、图层、说明，用 React 写。里面用的都是 shell.mjs、map.mjs 传进来的资料。
import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { input, el, copy, AUTHOR, CREW, DISCORD, GROUP, REPO, tr, joined, joinDots, get, readUrl, pageUrl } from '../shared/shell.mjs';
import { known as now, names } from '../shared/known.mjs';
import { MAP, LEVEL } from '../shared/keys.mjs';
import { terms, has, grade, chapterNo } from './find.mjs';
import { MAPS, bid } from '../shared/maps.mjs';
import { Btn, Icon, Off, mount } from '../shared/ui.jsx';
import { Face, Hit, KeyList, Lines, Pic, Read, ReadHome, Thanks } from '../shared/parts.jsx';

const BLURB = tr`战双的剧情，现在能在地图上看了。
九龙、空中花园、卡塔尼亚……剧情里去过的地方放到了地图上，地标大多取自游戏关卡，也有玩家自己建的，可以转着看，还能走进去。还能顺着年表走，或者挑一章，看每拨人从哪里走到哪里。
网页打开就能看，不用下载。没读完也不怕，设好读到哪里，后面的内容会收起来。
${HOME}
玩家自制，非官方。想一起做的来 QQ 群 ${GROUP}，代码在 ${REPO}`;

const Frame = ({ title, lead, close, children }) => <><header><p className="eye">{tr('地图')}</p><h2>{title}</h2><Btn className="x" label={tr('收起')} onClick={close}><Icon name="caret-double-left" /></Btn></header>
  <div className="scroll">{lead && <p className="lead">{lead}</p>}{children}</div></>;
const None = ({ children }) => <p className="none">{children}</p>;

function Events({ ctx, api, P }) {
  const { d, m, route, show } = ctx, list = api.list(), eras = d.eras.map(era => [era, list.filter(e => e.era === era)]).filter(x => x[1].length);
  const jump = era => { const s = document.querySelector(`#panel [data-era="${era.id}"]`); if (s) s.closest('.scroll').scrollTo({ top: s.offsetTop - 4, behavior: 'smooth' }); };
  const row = e => { const ok = d.told(e), at = ok && joined(e.places.map(id => (m.byId.get(id) || m.other.get(id))?.name).filter(Boolean));
    return <button type="button" key={e.id} className={'ev' + (P.lit === e ? ' now' : '')} data-e={e.id} disabled={!ok} style={{ '--c': `rgb(${e.era.light.map(v => v * 255 | 0).join(' ')})` }} onClick={() => route.event(e) || show.event(e)}>
      {ok && route.has(e) && <i className="dot" />}<small>{ok ? tr(e.when) : tr('还没读到')}</small><b>{ok ? tr(e.title) : tr('读到以后才显示')}</b>{at && <span>{at}</span>}</button>; };
  const pick = v => { P.who = v; api.draw(); if (P.lit) api.mark(P.lit); if (v) route.person(v); else route.stop(); ctx.redraw(); };
  return <Frame title={tr('年表')} lead={tr('点一件事，地图会飞到它发生的地方。')} close={api.close}>
    <div className="eras">{d.eras.map(era => <button type="button" key={era.id} onClick={() => jump(era)}>{tr(era.name)}</button>)}</div>
    <div className="tools"><select aria-label={tr('跟随一个人')} value={P.who} onChange={e => pick(e.target.value)}><option value="">{tr('跟随谁都行')}</option>{d.people().map(p => <option key={p.name} value={p.name}>{tr(p.name)}</option>)}</select>
      <label><input type="checkbox" checked={P.only} onChange={e => { P.only = e.target.checked; api.draw(); if (P.lit) api.mark(P.lit); }} />{tr('只看图上有的')}</label></div>
    <div className="evs">{eras.map(([era, es]) => <section key={era.id} data-era={era.id}><h3>{tr(era.name)}<small>{tr(era.span)}</small></h3>{es.map(row)}</section>)}{!eras.length && <None>{tr('没有符合的事。')}</None>}</div>
  </Frame>;
}

// 一组结果，对得越准越靠前。先放几条，其余点开再看
function Group({ title, rows, most }) {
  const [all, open] = useState(false), box = useRef(null), left = rows.length - most; useEffect(() => { if (all && input.keys) box.current.querySelectorAll('.hit')[most]?.focus({ preventScroll: true }); }, [all]);
  return <section ref={box}><h3>{tr(title)}</h3>{(all ? rows : rows.slice(0, most)).map(r => r[1])}{left > 0 && !all && <button type="button" className="hit rest" onClick={() => open(true)}>{tr`还有 ${left} 条`}</button>}</section>;
}

let cast = null; // 人物表，第一次搜的时候才下载
// 每一行是 [对得多准, 画出来的样子]
function find(v, { ctx, api, P }) {
  const { d, m, show, route } = ctx, ws = terms(v), no = chapterNo(v); if (!ws.length) return null;
  const spots = [...m.byId.values(), ...m.other.values()].filter(p => !p.dark && has(ws, p.name, p.full)).map(p => [grade(v, p.name, p.full), <Hit key={p.id} sign={p.x != null || p.within ? 'map-pin' : p.on ? 'planet' : 'question'} name={tr(p.name)} sub={p.within ? tr`在${tr((m.byId.get(p.within) || m.other.get(p.within)).name)}里面` : tr(p.x != null ? p.desc : p.on ? MAPS[p.on][0] : '正文没写在哪里')} onClick={() => show.place(p)} />]);
  spots.push(...[...m.byId.values()].filter(p => !p.dark && p.views).flatMap(p => p.views.filter(w => !w.inn && has(ws, w.name) && (!w.first || d.done(d.nodes.get(w.first)))).map(w => [grade(v, w.name), <Hit key={p.id + '/' + (w.id || w.name)} sign="map-pin" name={tr(w.name)} sub={tr(p.name)} onClick={() => show.place(p, true, w)} />])));
  // 人：别名也认。年表里没有他的事，就去人物页看
  const went = new Map(d.people().map(p => [p.name, p])), known = new Set(), ok = id => d.done(d.nodes.get(id)), folk = (cast || []).filter(p => ok(p.first)).map(p => { const all = [p.name, ...now(p, ok).aka || []], every = names(p), w = every.map(n => went.get(n)).find(Boolean); for (const n of every) known.add(n); return { all, p, w }; }); for (const w of went.values()) if (!known.has(w.name)) folk.push({ all: [w.name], w });
  const people = folk.filter(f => has(ws, ...f.all)).map(f => { const by = f.all.find(n => has(ws, n)) || f.all[0], head = <Face name={f.all[0]} src={f.w?.face || (f.p ? names(f.p) : f.all).map(n => d.faces[n]).find(Boolean)} />, sub = joinDots([by === f.all[0] ? '' : tr`也叫 ${by}`, f.w ? '看这个人走过的地方' : '看人物介绍']);
    return [grade(v, ...f.all), f.w ? <Hit key={f.all[0]} head={head} name={tr(f.all[0])} sub={sub} onClick={() => { P.who = f.w.name; api.open('events'); route.person(f.w.name); }} /> : <a key={f.all[0]} className="hit" href={pageUrl(BASE + 'people/#' + f.p.id)}>{head}<Lines name={tr(f.all[0])} sub={sub} /></a>]; });
  const events = d.events.filter(e => d.told(e) && has(ws, e.title, d.whole(e) && e.text)).map(e => [grade(v, e.title), <Hit key={e.id} sign="flag-banner" name={tr(e.title)} sub={tr(e.when)} onClick={() => show.event(e)} />]);
  // 章节：能跟着走的直接走，只有正文的去剧情站读。搜书名出来整本
  const walks = new Set(ctx.follow.map(c => c.id)), chapters = [...ctx.follow.filter(c => d.done(d.nodes.get(c.id)) && (no ? c.name.startsWith(no + ' ') : has(ws, c.name, c.book))).map(c => [no ? 0 : grade(v, c.name, c.book), <Hit key={c.id} sign="path" name={tr(c.name)} sub={joinDots([c.book, '跟着这一章走'])} onClick={() => route.chapter(c.id)} />]),
    ...no ? [] : d.all.filter(n => !walks.has(n.id) && d.done(n) && has(ws, n.name) && readUrl(n)).map(n => [grade(v, n.name), <Read key={n.id} className="hit" n={n}><Lines name={tr(n.name)} sub={tr('去读这一章的剧情')} /></Read>])];
  // 每一站的剧情：几个词里至少有一个在站名或这句话里，其余的可以是章名、书名、哪拨人
  const stops = ctx.follow.filter(c => d.done(d.nodes.get(c.id))).flatMap(c => { let n = 0; return c.groups.flatMap(g => g.stops.map(s => { const at = n++; return ws.some(w => has([w], s.name, s.say)) && has(ws, s.name, s.say, c.name, c.book, g.who) && [grade(v, s.name), <Hit key={c.id + at} sign="person-simple-walk" name={tr(s.name)} sub={joinDots([c.name, s.say])} onClick={() => route.chapter(c.id, false, '~' + (c.order.indexOf(at) + 1))} />]; })); }).filter(Boolean);
  // 有一模一样的那一组提到最前，回车打开的就是它
  return [['地点', spots, 8], ['人物', people, 8], ['事件', events, 8], ['章节', chapters, 12], ['路线上的剧情', stops, 8]].filter(g => g[1].length).map(([title, rows, most]) => ({ title, most, rows: rows.sort((a, b) => a[0] - b[0]) })).sort((a, b) => (a.rows[0][0] ? 1 : 0) - (b.rows[0][0] ? 1 : 0));
}
function Search(all) {
  const { api, P } = all, [q, type] = useState(P.asked), [, redraw] = useState(0), field = useRef(null), out = useRef(null), v = P.asked = q.trim(), found = find(v, all); // asked 是上次搜的，看完一条回来不用再打
  useEffect(() => { const t = setTimeout(() => { field.current.focus({ preventScroll: true }); field.current.select(); }, 60); let on = true; if (!cast) get('people').then(p => { cast = p.people; if (on) redraw(1); }, () => {}); return () => { on = false; clearTimeout(t); }; }, []);
  // 回车打开第一条，上下键在结果里挑；拼音还没选字时的回车不算
  const pick = e => { if (e.nativeEvent.isComposing) return; const q = field.current, hits = [...out.current.querySelectorAll('.hit')], i = hits.indexOf(document.activeElement), go = e.key === 'Enter' && e.target === q, to = e.key === 'ArrowDown' ? hits[i + 1] : e.key === 'ArrowUp' ? i === 0 ? q : hits[i - 1] : null; if (to || go) { e.preventDefault(); e.stopPropagation(); } if (go) hits[0]?.click(); else to?.focus(); };
  return <Frame title={tr('搜索')} close={api.close}>
    <input className="field" type="search" ref={field} value={q} placeholder={tr('地点、人物、剧情、章节')} aria-label={tr('搜索')} autoComplete="off" onChange={e => type(e.target.value)} onKeyDown={pick} />
    <div className="evs" ref={out} onKeyDown={pick}>{!found ? <None>{input.touch ? tr('输入名字或剧情里的几个字就能找。') : tr('输入名字或剧情里的几个字就能找。按 / 随时回到这里。')}</None> : found.length ? found.map(g => <Group key={g.title + v} {...g} />) : <None>{tr('没找到。换个短一点的词试试。')}</None>}</div>
  </Frame>;
}

function Book({ name, list, cover, done, route }) {
  const [open, set] = useState(false);
  return <><div className="shelf"><button type="button" className={cover ? 'book' : 'book plain'} onClick={() => route.chapter(list[0].id)}><Pic src={cover} /><Lines name={tr(name)} sub={tr`${list[0].name.slice(0, 2)} 到 ${list.at(-1).name.slice(0, 2)}`} /></button>
    <Btn className="pick" label={tr`${name}：选一章`} aria-expanded={open} onClick={() => set(!open)}><Icon name="caret-right" /></Btn></div>
    <div className="chs" hidden={!open}>{list.map(c => { const ok = done(c); return <Hit key={c.id} name={tr(c.name)} sub={ok ? null : tr('还没读到')} disabled={!ok} onClick={() => route.chapter(c.id)} />; })}</div></>;
}
function Route({ ctx, api }) {
  const { d, route, follow } = ctx, on = ctx.resume(), books = [...new Set(follow.map(c => c.book))], done = c => d.done(d.nodes.get(c.id));
  return <Frame title={tr('路线')} lead={tr('挑一本书，一章章看各拨人去了哪里。')} close={api.close}><div className="evs">
    {on.length > 0 && <section><h3>{tr('接着上次看')}</h3>{on.map(o => <Hit key={o.c.id} sign="path" name={tr(o.c.name)} sub={tr`第 ${o.n} 站 ${o.stop}`} onClick={() => route.chapter(o.c.id, false, o.mark)} />)}</section>}
    <section><h3>{tr('跟着读')}</h3>{books.map(b => { const list = follow.filter(c => c.book === b); return <Book key={b} name={b} list={list} cover={d.nodes.get(list[0].id).cover} done={done} route={route} />; })}</section>
    <section><h3>{tr('跟着一个人')}</h3><div className="folk">{d.people().slice(0, 18).map(p => <button type="button" key={p.name} onClick={() => route.person(p.name)}><Face name={p.name} src={p.face} />{tr(p.name)}</button>)}</div></section>
  </div></Frame>;
}

function Marks({ ctx, api }) {
  return <Frame title={tr('标注')} lead={tr(VOTES && !ctx.marks().people.off ? '选一个地方，点出你觉得它该在的位置，确认就算投了一票，大家马上能看到。地图上显示票最多的那处。' : '选一个地方，选好在哪张图，再点出你觉得它该在的位置。已经在图上的也能标，原来的不会动。标的位置只存在这个浏览器里，复制下来才能给别人看。')} close={api.close}>{ctx.marks().panel()}</Frame>;
}

function Layer({ ctx, api }) {
  const { m, layers, show } = ctx, [, redraw] = useState(0), others = [...m.other.values()].filter(p => !p.dark), people = VOTES && ctx.marks()?.people;
  const rows = [GAME && ['lm', '关卡地标'], !(m.board && GAME) && ['pin', GAME ? '其他地点' : '地点'], ['big', m.board ? '分组名' : '大区和海名'], ['ev', '事件的点'], people && !people.off && ['votes', '大家标的、还没定下来的位置']].filter(Boolean);
  const turn = (k, v) => { layers[k] = v; if (k === 'votes') try { localStorage.setItem('pgr-map-layer-votes', +v); } catch { /* 存不了就只管这一次 */ } ctx.redraw(); redraw(n => n + 1); };
  const fold = (k, name, ps) => ps.length > 0 && <details key={k}><summary>{tr(name)}</summary>{ps.map(p => <Hit key={p.id} sign={p.on ? 'planet' : 'question'} name={tr(p.name)} sub={tr(p.desc)} onClick={() => show.place(p)} />)}</details>;
  return <Frame title={tr('图层')} close={api.close}><div className="evs">
    <section><h3>{tr('显示什么')}</h3>{rows.map(([k, t]) => <label className="sw" key={k}><input type="checkbox" checked={layers[k]} onChange={e => turn(k, e.target.checked)} /><span>{tr(t)}</span></label>)}</section>
    <section><h3>{tr('不在图上的地方')}</h3>{Object.entries(MAPS).filter(([k]) => k !== bid).map(([k, t]) => fold(k, t[0], others.filter(p => p.on === k)))}{fold('none', '正文没写在哪里', others.filter(p => !p.on))}</section>
  </div></Frame>;
}

function About({ api }) {
  const way = input.touch ? 'touch' : 'pc', P = ({ children }) => <p>{tr(children)}</p>, H = ({ children }) => <h3>{tr(children)}</h3>;
  const Copy = ({ label, text, value }) => <Btn label={label} onClick={() => copy(value, text)}><span>{tr(value === AUTHOR ? '联系作者：QQ ' : '一起做：QQ 群 ')}<span className="copyable">{value}</span></span><Icon name="copy" /></Btn>, Out = ({ href, children }) => <Off href={href}>{tr(children)}<Icon name="arrow-square-out" /></Off>;
  return <Frame title={tr('说明')} close={api.close}><div className="prose">
    <H>{'这是什么'}</H><P>{'玩家自己做的《战双帕弥什》剧情地图。剧情里去过的城市、基地和海上设施，正文写了在哪的就放在哪。可以转着看，可以顺着年表走，也可以挑一章，看每拨人从哪里走到哪里。'}</P>
    {READER && <><P>{'这里不放正文。带书本图标的“去读这一章的剧情”，会在新标签页打开剧情站的那一章。'}</P><ReadHome className="site" /></>}
    <H>{'怎么看地图'}</H><KeyList rows={MAP[way]} />{GAME && <><H>{'走进关卡以后'}</H><KeyList rows={LEVEL[way]} /></>}
    <H>{'画面从哪来'}</H>{GAME ? <><P>{'地图上的立体地标，大部分切自游戏里的关卡。游戏里没有对应关卡的，有一部分是玩家自己建的模型，卡片上都注明了。两样都没有的地点只画标记。'}</P><P>{'走进去看到的就是游戏里的那一关，场景、贴图和光影都取自游戏。人物、怪物和战斗特效没有放。'}</P></> : <P>{'这个公开版不含游戏模型，地点只画标记。'}</P>}
    <P>{'头像、封面、剧情画面和台词来自游戏。地形用美国海洋和大气管理局的 ETOPO5，海岸、河流和湖泊用 Natural Earth。'}</P>
    {GAME && <><H>{'做模型，署你的名字'}</H><P>{'地图上的模型都可以改，还没有模型的地方可以新建。收下以后，那座的卡片上会写“建模”“优化”或“修补”，后面是你的名字。不想署名也行。'}</P><P>{'点开一个地点，卡片上有“上传模型”；还没有模型的，写着“提供模型”。不会用 Blender，就复制卡片上给 AI 的说明，让 AI 帮你改。'}</P></>}
    <H>{'位置从哪来'}</H><P>{'每个地点都从剧情正文里找。正文写明的、按正文推出来的、只知道大致方位的，卡片上分开标明。查不到的不放在图上。'}</P>
    <H>{'联系和参与'}</H><P>{'发现哪里不对、有想法，直接找作者。熟剧情、会画图、会做模型、会写代码，或者只想挑错，都欢迎来。'}</P>
    <div className="join"><Copy label={tr('复制作者的 QQ 号')} text={tr('QQ 号已复制')} value={AUTHOR} /><Out href={DISCORD}>Discord</Out><Copy label={tr('复制 QQ 群号')} text={tr('群号已复制')} value={GROUP} /><Out href={CREW}>{'Discord 群组'}</Out><Out href={REPO}>{'开源地址：GitHub'}</Out>
      <Btn label={tr('复制介绍，转发时用')} onClick={() => copy(BLURB, '介绍已复制，可以直接粘贴')}>{tr('复制介绍，发给朋友')}<Icon name="share-network" /></Btn></div>
    <H>{'致谢'}</H><Thanks />
  </div></Frame>;
}

const VIEWS = { events: Events, search: Search, route: Route, marks: Marks, layer: Layer, about: About };
export function panels(ctx) {
  const { d, m } = ctx, box = document.body.appendChild(el('aside', 'panel sheet')), page = mount(box); box.id = 'panel'; box.hidden = true;
  // who 跟着谁，only 只看图上有的，lit 亮着哪一件。shown 是画着哪一块，收起时要滑出去，所以比 now 晚走；turn 每打开一次、刷新标注一次加一，里面从头来
  const P = { who: '', only: false, lit: null, asked: '' }; let now = null, shown = '', turn = 0;
  const onMap = e => e.places.some(id => m.byId.get(id)?.x != null), draw = () => { const V = VIEWS[shown]; if (V) page.draw(<V key={turn} ctx={ctx} api={api} P={P} />); };
  const api = { draw, get now() { return now; }, get who() { return P.who; }, set who(v) { P.who = v; }, list: () => d.events.filter(e => (!P.who || d.told(e) && d.cast(e).includes(P.who)) && (!P.only || onMap(e))),
    mark(e) { if (P.lit !== e) { P.lit = e; draw(); } const b = e && box.querySelector(`.ev[data-e="${e.id}"]`); if (b) { const s = b.closest('.scroll'), r = b.getBoundingClientRect(), q = s.getBoundingClientRect(); if (r.top < q.top + 60 || r.bottom > q.bottom - 10) s.scrollTo({ top: s.scrollTop + r.top - q.top - q.height * .35, behavior: 'smooth' }); } },
    open(id) { if (now === id) return; now = shown = id; turn++; draw(); box.dataset.p = id; box.hidden = false; void box.offsetWidth; box.classList.add('in'); document.body.classList.add('panelled'); ctx.moved(); if (input.keys && id !== 'search' && !box.contains(document.activeElement)) box.querySelector('.x').focus({ preventScroll: true }); }, toggle: id => now === id ? api.close() : api.open(id),
    refresh() { if (!now) return; const s = box.querySelector('.scroll'), top = s?.scrollTop; if (now === 'marks') turn++; draw(); const q = box.querySelector('.scroll'); if (q && q !== s) q.scrollTop = top; ctx.moved(); },
    close() { if (!now) return; if (input.keys && box.contains(document.activeElement)) document.querySelector(`#rail [data-n="${now}"]`)?.focus({ preventScroll: true }); now = null; box.classList.remove('in'); document.body.classList.remove('panelled'); setTimeout(() => { if (!now) box.hidden = true; }, 350); ctx.moved(); } };
  return api;
}

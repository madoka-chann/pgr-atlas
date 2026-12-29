// 左栏、总菜单、换主题、换语言，用 React 写，每一页都有。样式在 shell.css。
import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { createPortal } from 'react-dom';
import { $, el, LOOKS, PAGES, READY, look, setLook, switchLang, news, say, en, lang, TAGS, NAMES, pageUrl, tr } from './shell.mjs';
import { Btn, Icon, Seg, mount, store } from './ui.jsx';

const tongueTitle = tr('语言') + (en ? '' : ' / Language');
export const LangPick = () => <select aria-label={tongueTitle} value={lang} onChange={e => switchLang(e.target.value)}>{Object.keys(NAMES).map(k => <option key={k} value={k} lang={TAGS[k]}>{NAMES[k]}</option>)}</select>;

// 选读到哪里的框：菜单里、首页第一屏、第一次打开地图时的说明里都用。从没选过的人，菜单以外的框写明“还没选”，免得以为已经收起了。菜单里的那个写 id
export function Upto({ data, id }) {
  const [, redraw] = useState(0); useEffect(() => data.onRead(() => redraw(n => n + 1)), [data]);
  const pick = e => { if (!e.target.value) return; data.read(e.target.value); say(data.choice === 'all' ? '好，全部显示' : '后面的内容已按读到的地方收起'); };
  return <select id={id} aria-label={tr('读到哪里')} value={id || data.picked ? data.choice : ''} onChange={pick}>
    {!id && !data.picked && <option value="">{tr('还没选，现在全都显示')}</option>}<option value="all">{tr('全部读完了')}</option><option value="none">{tr('还没开始读')}</option>
    {[1, 2].map(c => <optgroup key={c} label={c === 1 ? tr('一周目') : tr('二周目')}>{data.main.filter(n => n.cycle === c).map(n => <option key={n.id} value={n.id}>{tr(n.name)}</option>)}</optgroup>)}
  </select>;
}

// 菜单里的一行：左边名字，右边按钮或选单。sub 是名字后面的小字，例如快捷键
export const Row = ({ name, sub, as: Tag = 'div', children, ...rest }) => <Tag className="row" {...rest}><span>{name}{sub && <kbd>{sub}</kbd>}</span>{children}</Tag>;
// 给 .mjs 用的：右边一个按钮的一行
export const lineOf = ({ id, name, text, run }) => <Row key={id} id={id} name={tr(name)}><Seg><button type="button" aria-pressed="false" onClick={run}>{tr(text)}</button></Seg></Row>;

const Item = ({ kind = '', sign, name, ...rest }) => <button type="button" className={'item' + kind} {...rest}><Icon name={sign} /><span>{name}</span></button>;
const Themes = ({ swatch }) => LOOKS.map(([v, n]) => <button type="button" key={v} aria-pressed={v === look} onClick={() => setLook(v)}>{swatch && <i className="swatch" data-look={v} />}<span>{tr(n)}</span></button>);

function Rail({ page, tools, data, state, menu }) {
  const { open, on, top, end } = useSyncExternalStore(state.on, state.get), refs = useRef({}), [skins, setSkins] = useState(false);
  const toggle = id => state.set({ open: open === id ? '' : id });
  // 左栏上点开的小窗：菜单、主题、语言。开一个就收起另一个，点别处、按 Esc 都收起
  useEffect(() => {
    const away = e => { const { open } = state.get(); if (open && !document.getElementById(open).contains(e.target) && !refs.current[open].contains(e.target)) state.set({ open: '' }); };
    const key = e => { const { open } = state.get(); if (e.key !== 'Escape' || !open) return; state.set({ open: '' }); refs.current[open].focus(); e.stopImmediatePropagation(); };
    addEventListener('pointerdown', away, true); addEventListener('keydown', key, true); return () => { removeEventListener('pointerdown', away, true); removeEventListener('keydown', key, true); }; }, [state]);
  const pop = (id, kind, sign, name, more) => <Item kind={kind + (open === id ? ' on' : '')} sign={sign} name={name} aria-expanded={open === id} aria-controls={id} data-guide={id} ref={e => { refs.current[id] = e; }} onClick={() => { setSkins(!refs.current.themes.offsetWidth); toggle(id); }} {...more} />;
  const box = (id, kids) => createPortal(<div className="menu sheet" id={id} hidden={open !== id}>{kids}</div>, document.body);
  // 地图上的“年表”不换页，就在眼前这张图上打开列表，所以站在它自己的位置上，却是个开关
  const list = tools.find(t => t.id === 'events'), tool = t => <Item key={t.id} sign={t.icon} name={tr(t.name)} data-n={t.id} data-guide={t.id} aria-pressed={on.includes(t.id)} onClick={() => t.run()} />;
  const go = p => <a key={p[0]} className={'item page' + (p[0] === page ? ' now' : '')} href={pageUrl(p[3])} aria-current={p[0] === page ? 'page' : undefined}><Icon name={p[2]} /><span>{tr(p[1])}</span></a>;
  const leaf = p => <a key={p[0]} className={p[0] === page ? 'now' : undefined} href={pageUrl(p[3])} onClick={e => { menu(false); if (p[0] === 'time' && list && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); list.run(true); } }}><Icon name={p[2]} /><span>{tr(p[1])}</span></a>;
  return <>
    <a className="logo" href={pageUrl(BASE)} title={tr('首页')} aria-label={tr('首页')} />
    {['map', 'time', 'kin', 'stat'].filter(p => READY.has(p)).map(p => p === 'time' && list ? tool(list) : go(PAGES.find(q => q[0] === p)))}
    {tools.length > 0 && <hr />}{tools.filter(t => t !== list).map(tool)}<div className="gap" />
    {pop('menu', '', 'list', tr('菜单'))}{pop('themes', ' skin', 'palette', tr('主题'))}{/* 换语言单独占左栏最下面一格 */ pop('tongues', ' tongue', 'translate', tr('语言'), { title: tongueTitle })}
    {box('menu', <>
      <nav className="pages">{PAGES.filter(p => READY.has(p[0])).map(leaf)}<button type="button" onClick={() => { menu(false); news('news'); }}><Icon name="megaphone" /><span>{tr('公告')}</span></button></nav>
      {top}{data && <Row as="label" name={tr('读到哪里')}><Upto data={data} id="upto" /></Row>}
      {/* 手机上左栏、底栏放不下“主题”，写在菜单里；看得见那个按钮时这一行不出现 */}<Row name={tr('主题')} hidden={!skins}><Seg><Themes swatch /></Seg></Row>
      <Row as="label" name={tr('语言')}><LangPick /></Row>{end}</>)}
    {box('themes', <Themes swatch />)}
    {box('tongues', Object.keys(NAMES).map(k => <button type="button" key={k} lang={TAGS[k]} aria-pressed={k === lang} onClick={() => switchLang(k)}><span>{NAMES[k]}</span></button>))}
  </>;
}

// 换语言以后回到原来滑到的地方。两种文字长短不一样，按滑了几成算
const settle = () => { let v = null; try { v = sessionStorage.getItem('pgr-map-scroll'); sessionStorage.removeItem('pgr-map-scroll'); } catch { /* 存不了就不回 */ } if (+v) requestAnimationFrame(() => requestAnimationFrame(() => { const h = document.documentElement; h.scrollTop = v * (h.scrollHeight - innerHeight); })); };

// toggle(开不开) 管菜单；press(...编号) 说哪几个工具现在开着；top、end 往菜单的“读到哪里”前面、最后面加行
export function shell(page, { tools = [], data = null } = {}) {
  const rail = $('#rail') || document.body.appendChild(el('nav')); rail.id = 'rail'; rail.classList.toggle('has-tools', !!tools.length); rail.setAttribute('aria-label', tr('主导航'));
  const state = store({ open: '', on: [], top: null, end: null }), toggle = (v = state.get().open !== 'menu') => state.set({ open: v ? 'menu' : '' });
  rail.replaceChildren(); mount(rail).draw(<Rail page={page} tools={tools} data={data} state={state} menu={toggle} />);
  settle(); if (CHAT) import('./chat.mjs').then(m => m.chat(page)); // 右下角的聊天框，没接聊天室的不出现
  return { rail, toggle, press(...on) { if (on.join() !== state.get().on.join()) state.set({ on }); }, top(top) { state.set({ top }); }, end(end) { state.set({ end }); } };
}

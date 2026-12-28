// 公告的样子，用 React 写。内容、什么时候弹在 news.mjs，样式在 news.css。
import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { CREW, DISCORD, GROUP, TAGS, lang, tr } from './shell.mjs';
import { Btn, Dialog, Icon, Off, mount } from './ui.jsx';

const KINDS = [['add', '新增'], ['change', '改进'], ['fix', '修复']], TABS = [['news', '公告'], ['updates', '更新']];
const date = d => new Intl.DateTimeFormat(TAGS[lang], { dateStyle: 'long', timeZone: 'UTC' }).format(new Date(d));

const Item = ({ n }) => <article><time>{date(n.day)}</time><h2>{tr(n.title)}</h2><p>{tr(n.text)}</p>
  {n.links && <div className="go">{(lang === 'zh' ? n.links : n.links.toReversed()).map(([name, url]) => <Off key={url} href={url}><Icon name="play-circle" /><span>{tr(name)}</span><Icon name="arrow-square-out" /></Off>)}</div>}
</article>;
const Day = ({ u }) => <article><h2>{date(u.day)}</h2>{KINDS.filter(([k]) => u[k]).map(([k, name]) => [<h3 key={k}>{tr(name)}</h3>, <ul key={k + '-'}>{u[k].map(s => <li key={s}>{tr(s)}</li>)}</ul>])}</article>;

// 联系方式，接在公告后面。复制成没成写在按钮上，不用 copy 的提示条，那个会被弹窗挡在后面
function Contact() {
  const [said, say] = useState(null); useEffect(() => { if (!said) return; const t = setTimeout(() => say(null), 2600); return () => clearTimeout(t); }, [said]);
  const copy = async () => { const done = await navigator.clipboard?.writeText(GROUP).then(() => 1, () => 0); say({ text: done ? tr('群号已复制') : tr('没能复制') }); };
  return <div className="join"><div><Btn label={tr('复制 QQ 群号')} onClick={copy}><span role="status">{said?.text ?? tr('QQ 群')}</span><b>{GROUP}</b><Icon name="copy" /></Btn></div>
    <Off href={CREW}>{tr('Discord 群组')}<Icon name="arrow-square-out" /></Off><Off href={DISCORD}>{tr('找作者')}<Icon name="arrow-square-out" /></Off></div>;
}

function News({ list, ups, start, done }) {
  const [tab, go] = useState(start), roll = useRef(null), last = !tab && ups[0] && KINDS.flatMap(([k]) => ups[0][k] || [])[0], split = tab && ups.length > 0;
  useLayoutEffect(() => { roll.current.scrollTop = 0; }, [tab]);
  return <Dialog id="news" className={split ? 'board' : ''} label={tr('公告')} done={done}>
    {split && <div className="seg">{TABS.map(([k, name]) => <button type="button" key={k} data-t={k} aria-pressed={k === tab} onClick={() => go(k)}>{tr(name)}</button>)}</div>}
    <div className="list" ref={roll}>{tab === 'updates' ? ups.map(u => <Day key={u.day} u={u} />) : <>{(tab ? list : list.slice(0, 1)).map(n => <Item key={n.day + n.title} n={n} />)}<Contact /></>}</div>
    {last && <button type="button" className="last" onClick={e => { e.currentTarget.closest('dialog').focus(); go('updates'); }}><b>{tr('最近更新')}</b><span>{tr(last)}</span><Icon name="arrow-right" /></button>}
  </Dialog>;
}

// 关掉了才算完
export const board = props => new Promise(done => { const box = document.body.appendChild(document.createElement('div')), page = mount(box); page.draw(<News {...props} done={() => { page.end(); box.remove(); done(); }} />); });

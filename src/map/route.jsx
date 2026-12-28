// 镜头那排按钮，和沿路线走时的操作和文字，用 React 写：看整章、换看法、操作条、字幕、时间条、分幕的一排。什么时候画、镜头和人怎么走在 map.mjs、walk.mjs、time.mjs、acts.mjs。
// 跟着地图每帧挪的（头像、地名、说明、小图）不在这里，那些还是直接写网页元素。
import { pageUrl, tr } from '../shared/shell.mjs';
import { MAPS, MARKED, bid } from '../shared/maps.mjs';
import { Btn, Icon } from '../shared/ui.jsx';
import { Face, Full, Read } from '../shared/parts.jsx';
import { Upto } from '../shared/rail.jsx';
import { COLORS } from './trail.mjs';

export const asks = t => t === '这是哪儿？你来标' ? 'note wanted' : 'note';
// 文字里的地名：run 是点了做什么，没写在哪里的不能点
export const Name = ({ name, run }) => run ? <Btn className="name" onClick={run}>{tr(name)}</Btn> : <b className="name">{tr(name)}</b>;
export const Note = ({ text, run, className = asks(text) }) => <Btn className={className} onClick={run}><Icon name="map-pin" />{tr(text)}</Btn>;

// 看整章：这一章各拨人依次去了哪里。book 是这本书的几章，c 是现在这章，node 是它的资料，没读到时没有
export function Whole({ c, book, node, read, data, prev, next, open, walk, hot, close }) {
  const Turn = ({ to, label, sign }) => <Btn className="turn" label={label} disabled={!to} onClick={() => open(to.id)}><Icon name={sign} /></Btn>;
  return <><Turn to={prev} label={tr('上一章')} sign="caret-left" />
    <div className="page" key={c.id}><p className="eye">{tr(c.book)}</p><h2>{tr(c.name)}</h2>
      {read ? <ul>{c.groups.map((g, i) => <li key={i} style={{ '--c': COLORS[i % 4] }} onPointerEnter={() => hot(i)} onPointerLeave={() => hot(-1)}><i /><span><b>{tr(g.who)}</b><span className="seq">{g.stops.map((s, k) => <Btn key={k} label={tr('从这一站走')} onClick={() => walk(i, k)}>{tr(s.name)}</Btn>)}</span></span></li>)}</ul>
        : <div className="far"><p>{tr('这一章还没读，路线先收起。读到了就在这里改：')}</p><Upto data={data} /></div>}
      <div className="foot"><div className="dots">{book.map(b => <Btn key={b.id} label={tr(b.name)} aria-current={b === c} onClick={() => open(b.id)} />)}</div>{read && <Btn className="read" onClick={() => walk()}><Icon name="person-simple-walk" />{tr('一起走一遍')}</Btn>}<Read className="read" n={node} /></div></div>
    <Turn to={next} label={tr('下一章')} sign="caret-right" /><Btn className="x" label={tr('关闭')} onClick={close}><Icon name="x" /></Btn></>;
}

// 顶上换看法的那一条。now 是第几种，alone 是跟着一个人走，没有别的看法
const WAYS = ['一站站走', '拖时间', '分幕'];
export const Ways = ({ now, alone, pick, share, whole, stop }) => <><div className="ways" hidden={alone}>{WAYS.map((n, i) => <Btn key={n} label={tr(n)} aria-pressed={i === now} onClick={() => pick(i)}>{tr(n)}</Btn>)}</div>
  <div className="tools"><Btn label={tr('复制这一站的链接')} onClick={share}><Icon name="link-simple" /></Btn><Btn label={alone ? tr('看全部') : tr('看整章')} onClick={whole}><Icon name="list-dashes" /></Btn><Btn label={tr('不走了')} onClick={stop}><Icon name="x" /></Btn></div></>;

// 一站站走的操作条。only 是只跟着第几拨，null 是一起看；next 是 [字, 图标, 点了做什么]
export function WalkBar({ groups, only, faces, playing, view, auto, prev, next }) {
  const [label, sign, run] = next, pic = g => { const n = g.chars?.find(n => faces[n]) || g.who; return <Face name={n} src={faces[n]} />; }, say = playing ? '暂停' : '自动播放';
  return <>{groups.length > 1 && <div className="who"><Btn className="together" label={tr('大家一起看')} aria-pressed={only == null} onClick={() => view(null)}><Icon name="users-three" /></Btn>{groups.map((g, i) => <Btn key={i} label={tr`只跟着${g.who}`} aria-pressed={i === only} style={{ '--c': COLORS[i % 4] }} onClick={() => view(i)}>{pic(g)}</Btn>)}</div>}
    <Btn className="auto" label={tr(say)} onClick={auto}><Icon name={playing ? 'pause' : 'play'} /><span>{tr(say)}</span></Btn><Btn className="prev" label={tr('上一站')} disabled={!prev} onClick={prev}><Icon name="caret-left" /></Btn><Btn className="main" label={tr(label)} onClick={run}><Icon name={sign} /><span>{tr(label)}</span></Btn></>;
}
// 底下的字幕。note 是地方不在图上、谁标的；more 是同一站的另外几处
export const Words = ({ s, run, note, more, open, label }) => <div className="words"><p className="at"><i className="dot" /><Name name={s.name} run={run} />{note && <Note text={note} run={() => open(s.stops[0])} />}<span className="who">{tr(s.who)}</span>{more.map((q, i) => <Note key={i} className="note" text={tr`还有${label(q)}`} run={() => open(q)} />)}</p><p className="text" key={s.text}>{tr(s.text)}</p></div>;
export const Rejoin = ({ held }) => <><Icon name="person-simple-walk" /><span>{held ? tr('接着走') : tr('回到这一站')}</span></>;

// 拖时间的字幕和时间条。时间条的画布由 time.mjs 画
export const Cap = ({ name, run, note, who, text }) => <><p><i className="dot" /><Name name={name} run={run} />{note && <Note {...note} />}<span>{tr(who)}</span></p><p className="text">{tr(text)}</p></>;
export const TimeBar = ({ playing, toggle, count, ...rest }) => <><Btn className="play" label={playing ? tr('暂停') : tr('自动播放')} onClick={toggle}><Icon name={playing ? 'pause' : 'play'} /></Btn><canvas tabIndex={0} role="slider" aria-label={tr('拖时间')} aria-valuemin={1} aria-valuemax={count} {...rest} /></>;

// 分幕底下的一排：上一幕、每一幕、下一幕
export const ActsBar = ({ names, now, pick }) => <><Btn label={tr('上一幕')} disabled={!now} onClick={() => pick(now - 1)}><Icon name="caret-left" /></Btn>{names.map((n, i) => <Btn className="seg" key={i} aria-pressed={i === now} onClick={() => pick(i)}>{tr(n)}</Btn>)}<Btn label={tr('下一幕')} disabled={now === names.length - 1} onClick={() => pick(now + 1)}><Icon name="caret-right" /></Btn></>;

// 第一次打开地图时说清这是什么，顺便问读到哪里
export const Hi = ({ data, go, close }) => <><p>{tr('玩家做的剧情地图，点地标看介绍。没读完的话，先选读到哪里。')}</p><Upto data={data} /><div className="row"><Btn className="main" onClick={go}>{tr('从序章跟着走')}</Btn><Btn onClick={close}>{tr('知道了')}</Btn></div></>;

// 底下那排镜头按钮。立体亮不亮、倾斜拉到哪，map.mjs 每帧直接改
export function Tools({ zoom, home, turn, lift, tilt }) {
  const T = ({ sign, label, run, wide }) => <Btn className={wide && 'wide'} label={label} onClick={run}><Icon name={sign} /></Btn>;
  return <>{T({ sign: 'plus', label: tr('放大'), run: () => zoom(.6) })}{T({ sign: 'minus', label: tr('缩小'), run: () => zoom(1.65) })}{T({ sign: 'globe-hemisphere-east', label: tr('看全图'), run: home })}<Full className="full" /><i className="wide" />{T({ sign: 'arrow-counter-clockwise', label: tr('向左转'), run: () => turn(Math.PI / 4), wide: true })}{T({ sign: 'arrow-clockwise', label: tr('向右转'), run: () => turn(-Math.PI / 4), wide: true })}<i className="wide" />{T({ sign: 'cube', label: tr('立体'), run: lift, wide: true })}<input type="range" className="wide" min={0} max={78} defaultValue={41} aria-label={tr('倾斜')} onInput={e => tilt(+e.target.value)} /></>;
}

// 顶上那排地图名。id 是正在投票的地点：接着标同一个地点，写上那张图有几处；“位置不详”没地方可标，收起来
export const Tabs = ({ id, count, page, keep }) => Object.entries(MAPS).map(([k, v]) => { const n = count(k); return <a key={k} href={pageUrl(v[1]) + (id && '#votes-' + id)} hidden={!!id && !MARKED.includes(k)} aria-current={k === bid ? 'page' : undefined}
  onClick={e => { if (k === bid && page === 'time') { e.preventDefault(); return; } /* 年表的网址就是地面图，打开时带着列表 */ if (!e.ctrlKey && !e.metaKey && !e.shiftKey) keep(); }}>{tr(v[0]) + (n ? ' ' + tr`${n} 处` : '')}</a>; });

// 自己标位置用到的几块界面，用 React 写：标的时候底下那条、标过的地点的卡片、“标注”面板。存在哪、立在哪张图这些在 marks.mjs。
import { useState } from 'react';
import { copy, finds, GROUP, tr } from '../shared/shell.mjs';
import { MAPS, MARKED, bid } from '../shared/maps.mjs';
import { Btn, Icon, Seg } from '../shared/ui.jsx';
import { Hit } from '../shared/parts.jsx';
import { on as mapOf } from './marks-text.mjs';

// 选图、在图上点、确认。put 是已经点了一处
export const Place = ({ go, name, put, off, sure }) => <><div className="seg" role="group" aria-label={tr('在哪张图上')}>{MARKED.map(k => <Btn key={k} aria-pressed={k === bid} onClick={() => { if (k !== bid) go(k); }}>{tr(MAPS[k][0])}</Btn>)}</div><span>{put ? tr('不对就点别处，对了点确认') : tr`选好图，点一下“${name}”该在的位置`}</span><Btn className="no" onClick={off}>{tr('取消')}</Btn><Btn className="main" disabled={!put} onClick={sure}>{tr('确认')}</Btn></>;
export const Theirs = ({ others, go, keep, drop }) => <><span>{tr('这是别人标的位置')}</span>{others.map(k => <Btn key={k} onClick={() => go(k)}>{tr`去看${MAPS[k][0]}上的`}</Btn>)}<Btn className="main" onClick={keep}>{tr('存成我的')}</Btn><Btn onClick={drop}>{tr('关掉')}</Btn></>;

// 标过的地点，卡片里写的。old 是正文给的原位置，gap 是差多远，both 是两处一起看（原来那座也在这张图上才有）
export const Body = ({ mean, their, old, at, gap, board, begin, take, both }) => {
  const todo = <div className="views">{!their && <><Btn onClick={begin}>{tr('换个位置')}</Btn><Btn onClick={take}>{tr('撤掉')}</Btn></>}{both && <Btn onClick={both}>{tr('两处一起看')}</Btn>}</div>;
  return <><p className="body">{tr(mean)}</p><p className="sure">{their ? tr('别人标的位置') : tr('你标的位置')}</p>{old ? <><dl className="spots"><dt>{tr('原位置')}</dt><dd>{old}</dd><dt>{their ? tr('别人标的') : tr('你标的')}</dt><dd>{at}</dd>{gap && <><dt>{tr('差多远')}</dt><dd>{tr(gap)}</dd></>}</dl>{todo}<p className="why">{both ? tr('原来那座没动，地图上写着“原位置”。这里立的是玩家的猜测。') : tr`原来那座没动，还在“${board}”那张图上。这里立的是玩家的猜测。`}</p></> : <><p className="why">{tr`${at}。正文没写在哪里，这是玩家的猜测。`}</p>{todo}</>}</>;
};
export const Station = ({ text, children }) => <><p className="body">{tr(text)}</p>{children}</>;

// 折起来的，展开那一下才生成里面的行；正在找的直接展开
function Fold({ title, open, children }) { const [seen, see] = useState(open); return <details open={open || undefined} onToggle={e => { if (e.currentTarget.open) see(true); }}><summary>{title}</summary>{seen && children()}</details>; }
// 左边“标注”面板的内容。x 是 marks.mjs 给的资料和动作
export function List({ x }) {
  const [q, find] = useState(''), [n, again] = useState(0), { all, mine, people, polls, dark, locked, card, begin, from } = x, v = q.trim().toLowerCase(), live = polls && !people.off, seen = id => live && people.of(id)?.c.length;
  const look = id => { const s = people.of(id); polls.look(id, s.lead || s.c[0].id); }; // 有人标过的，先打开卡片看；还没人标的才直接去标
  const row = ([id, e]) => { const has = mine.has(id), say = has && live && polls.state(id); return <Hit key={id} sign={has ? 'map-pin' : 'map-pin-plus'} name={tr(e.data.name)} sub={has ? tr`标在“${MAPS[mapOf(mine.get(id))][0]}”` + (say ? ' · ' + tr(say) : e.from ? tr('，') + from(e) : '') : tr(from(e) || e.data.desc || '')} onClick={() => seen(id) ? look(id) : live && (people.of(id) || !has) ? polls.pick(id) : has ? card(id) : begin(id)} />; };
  const poll = ([id, e]) => { const s = people.of(id); return <Hit key={id} sign="map-pin" name={tr(e.data.name)} sub={tr`${s.c.length} 个位置，${s.n} 票`} onClick={() => look(id)} />; }, fold = (t, es) => es.length > 0 && <Fold key={t + v + n} title={tr(t)} open={!!v}>{() => es.map(row)}</Fold>;
  const es = [...all].filter(([id, e]) => !dark(id) && (!locked(id) || mine.has(id)) && (!v || finds(e.data.name, v) || finds(e.from, v))), busy = live ? es.filter(([id]) => people.of(id)?.c.length).sort((a, b) => people.of(b[0]).n - people.of(a[0]).n) : [], got = es.filter(([id]) => mine.has(id)), rest = es.filter(([id]) => !mine.has(id)), voted = x.voted(), old = voted ? got.filter(([id]) => !people.my(id) && !locked(id)) : [], left = voted && !v ? polls.left() : 0;
  const lost = rest.filter(([, e]) => !e.at && !e.from), put = [bid, ...MARKED.filter(k => k !== bid)].map(k => fold(MAPS[k][0], rest.filter(([, e]) => e.at && mapOf(e.at) === k))).filter(Boolean), names = rest.filter(([, e]) => e.from);
  return <><input className="field" type="search" placeholder={tr('找一个地方')} aria-label={tr('找一个地方')} autoComplete="off" value={q} onChange={e => find(e.target.value)} /><div className="evs">
    {old.length > 0 && <div className="views send"><Btn onClick={() => { x.cast(old.map(a => a[0])); again(n + 1); }}><Icon name="map-pin-plus" />{tr`把我以前标的 ${old.length} 处也投出去`}</Btn></div>}
    {busy.length > 0 && <section><h3>{tr('大家正在标')}</h3>{busy.slice(0, 6).map(poll)}</section>}{busy.length > 6 && <Fold key={'more' + v + n} title={tr`还有 ${busy.length - 6} 个地方`}>{() => busy.slice(6).map(poll)}</Fold>}
    {got.length > 0 && <section><h3>{tr('你标过的')}</h3>{!v && <><div className="views send"><Btn onClick={() => copy(x.whole(), '标注已复制，可以直接贴到群里')}><Icon name="copy" />{tr('复制整张地图的标注')}</Btn><Btn onClick={() => copy(x.link(), '链接已复制，发给别人就能看到你标的位置')}><Icon name="link-simple" />{tr('复制链接')}</Btn></div>{!voted && <p className="hint">{tr`想让地图照着改，就把整张地图的标注贴到 QQ 群 ${GROUP}。`}</p>}</>}{got.map(row)}</section>}
    {(left > 0 || lost.length > 0) && <section><h3>{tr('正文没写在哪里')}</h3>{left > 0 && <div className="views send"><Btn className="ask" onClick={() => polls.start()}><Icon name="map-pin-plus" /><span><b>{tr('连着标')}</b><small>{tr`还有 ${left} 个没标，随时能停`}</small></span></Btn></div>}{lost.map(row)}</section>}
    {put.length > 0 && <section><h3>{tr('已经在图上，觉得位置不对')}</h3>{put}</section>}{names.length > 0 && <section><h3>{tr('路线里只有名字的站')}</h3>{fold('展开看是哪些', names)}</section>}
    {!es.length && <p className="none">{tr('没找到。换个短一点的词试试。')}</p>}</div></>;
}

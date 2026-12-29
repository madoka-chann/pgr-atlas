// 投票在界面上的两块，用 React 写：卡片里“大家标的位置”那一段（Polls），和标的时候底下那条（Bar）。投给谁、地图上的图钉、连着标这些在 votes-ui.mjs。
import { useState, useSyncExternalStore } from 'react';
import { lang, tr } from '../shared/shell.mjs';
import { MAPS, bid } from '../shared/maps.mjs';
import { Btn, Icon } from '../shared/ui.jsx';
import { on as mapOf, WHY } from './marks-text.mjs';
import { split, PIN, PERSON } from './votes.mjs';
const FEW = 3;

export const Bar = ({ off, back, next, first, run, name, hint, join, joined, sure, can, undo, find, cities }) => <><Btn className="go no" onClick={off}><Icon name="x" />{tr('取消')}</Btn><p><b>{name}</b><small role="status">{hint}</small><Btn className="join" hidden={!join} onClick={joined}>{join}</Btn><Btn className="join" hidden={!find} aria-expanded={!!cities} onClick={find}>{tr('在某个地点里面？搜地点名')}</Btn></p>
  <Btn className="go" label={tr('上一个')} hidden={!run} disabled={first} onClick={back}><Icon name="caret-left" /></Btn><Btn className="go" label={tr('跳过，下一个')} hidden={!run} onClick={next}><Icon name="caret-right" /></Btn><Btn className="main" disabled={!can} onClick={sure}>{undo ? tr('撤掉') : tr('确认')}</Btn>{cities}</>;

// 放进哪个地点，按名字搜。卡片里和标的时候底下那条用的是同一个
export function Cities({ x, id }) {
  const [q, type] = useState(''), list = x.cities(id, q.trim().toLowerCase());
  return <div className="sheet cities" role="group" aria-label={tr('在哪个地点里面？')}><p>{tr('在哪个地点里面？')}<Btn className="shut" label={tr('关闭')} onClick={x.unseek}><Icon name="x" /></Btn></p><input type="text" placeholder={tr('搜地点名')} aria-label={tr('搜地点名')} autoComplete="off" enterKeyHint="done" value={q} onChange={e => type(e.target.value)} onFocus={x.lift} onBlur={x.lift} onKeyDown={e => { e.stopPropagation(); if (e.nativeEvent.isComposing) return; if (e.key === 'Enter') { e.preventDefault(); if (q.trim() && list.length) x.into(id, list[0].id); } else if (e.key === 'Escape') x.unseek(); }} />
    <div className="found" role="list" onKeyDown={e => e.stopPropagation()}>{list.map(c => <div role="listitem" key={c.id}><Btn aria-pressed={c.on} onClick={() => x.into(id, c.id)}><b>{c.name}</b><small>{c.sub}</small></Btn></div>)}{!list.length && <p className="none">{tr('没有找到这个地点。')}</p>}</div></div>;
}

// 每行左边的图钉，和地图上的一样；0 是自己投的那处，画小人，读屏念“你投的”
const Nail = ({ no }) => <svg viewBox="-15 -15 30 41" className={no ? 'nail' : 'nail me'} role="img" aria-label={no ? String(no) : tr('你投的')}><path d={PIN} />{no ? <text y="6">{no}</text> : <path d={PERSON} />}</svg>;
// 离哪里多远，各种语言的次序不一样；cut 是放不下时截短的那一截
const far = ([name, n]) => { const away = tr`${n} 公里`, it = <span key="n" className="cut">{name}</span>; return { en: [[away + ' from ', it], `${away} from ${name}`], ja: [[it, 'から ' + away], `${name}から ${away}`], ko: [[it, '에서 ' + away], `${name}에서 ${away}`] }[lang] || [[tr('离'), it, ' ' + away], `${tr('离')}${name} ${away}`]; };
const part = (n, s) => (s.n ? Math.round(n / s.n * 100) : 0) + '%';
// 别人写的原因：一人一条，各有各的引号，中间隔一条线。平时只露最早的一条，写明还有几条；只有一条的就是一行字，不能点。写的字原样放进去，不翻译
const Quote = ({ list, all, turn, tail }) => <div className="whys">{(all ? list : list.slice(0, 1)).map((t, i) => <div className="says" key={i}><Icon name="quotes" /><div><span>{t}</span></div></div>)}{list.length > 1 && <div className="rest"><Btn aria-expanded={all} onClick={turn}><span>{all ? tr('收起') : tr`还有 ${list.length - 1} 条原因`}</span><Icon name="caret-right" /></Btn>{tail}</div>}</div>;
// 写原因的框，只有一个，点开才有，在点的那一行下面。to 是写在别人标的那一处：加上就算同意，按钮和下面那句都写明
const Pen = ({ x, to, moves }) => <><div className={to ? 'reason to-them' : 'reason'}><input type="text" maxLength={WHY} placeholder={tr('为什么是这里？')} aria-label={tr('为什么是这里？')} autoComplete="off" enterKeyHint="done" defaultValue={x.typed} onChange={e => { x.typed = e.target.value; }} onFocus={x.lift} onBlur={x.lift} onKeyDown={e => { e.stopPropagation(); if (e.nativeEvent.isComposing) return; if (e.key === 'Enter') { e.preventDefault(); x.tell(); } else if (e.key === 'Escape') x.back(); }} /><Btn onClick={x.tell}>{to ? tr('同意并加上') : tr('加上')}</Btn></div>{to && moves && <p className="state">{tr('加上以后，你投给别处的那一票会挪到这里')}</p>}</>;
// 自己那一行下面：没写过是“写原因”，写过就是那句，点了就地变成输入框
const Own = ({ x, id }) => { if (x.people.closed) return null; if (x.writing === id && !x.aim) return <Pen x={x} />; const t = x.said(id); return <Btn className="says mine" onClick={() => x.write(id)}><Icon name="quotes" /><div><span>{t || tr('写原因，可以不写')}</span></div>{t && <em>{tr('修改')}</em>}</Btn>; };
// 别人标的每一处下面也都能写
const Add = ({ x, id, c, moves }) => x.people.closed ? null : x.writing === id && x.aim?.key === c.id ? <Pen x={x} to moves={moves} /> : <Btn className="says add" data-k={c.id} onClick={() => x.write(id, true, { key: c.id, at: c.at })}><Icon name="quotes" /><div><span>{tr('写原因')}</span></div></Btn>;
// 一处一行。o 是投给它要用的 { at, no, old }
const Line = ({ x, id, o, on, n, s, lit, children, ...rest }) => <div className={'poll' + (on ? ' on' : '') + (lit ? ' lit' : '')} role="listitem" style={{ '--p': part(n, s) }} {...rest}>{children}<Btn className="pick" disabled={x.people.closed} aria-label={on ? tr('撤掉你投的这一票') : o.old ? tr('原来的位置就对') : o.no ? tr`同意第 ${o.no} 处` : tr('你标的位置')} onClick={() => x.give(id, { ...o, mine: on })}>{on ? tr('撤掉') : tr('同意')}</Btn></div>;

function Row({ x, id, c, no, s, me }) {
  const inn = !!c.at.in, away = inn ? !x.cityOn(c.at) : !x.here(c.at) /* 在别的图上：这一行点了不动，下面单给一个写明去哪张图的按钮 */, on = me?.to === c.id, mine = on || !no, [name, spot] = x.spell(c.at), by = no && x.nearest(id, c.at), gap = by && far(by), info = no ? [tr`${c.n} 票`, part(c.n, s), ...inn && !on ? [s.stand && s.lead === c.id ? tr('已经放进去了') : c.n < 3 ? tr`再有 ${3 - c.n} 票就放进去` : ''].filter(Boolean) : []] : [me.sent ? tr('你标的位置') : tr('正在发出去')];
  const what = <><Nail no={mine ? 0 : no} /><span><b>{name && <span className="cut">{tr(name)}</span>}<small>{spot}</small></b><small className="info">{info.map((t, i) => <span key={i}>{t}</span>)}{gap && <span className="far">{gap[0]}</span>}</small></span></>, hot = () => x.hot(c.id), cool = () => x.hot(0);
  const list = [...c.why || []], i = on && me.why ? list.indexOf(me.why) : -1; if (i >= 0) list.splice(i, 1); const now = on && x.state(id);
  // 有“还有 N 条原因”的，“写原因”和它并排，省一行
  const add = !mine && <Add x={x} id={id} c={c} moves={!!me} />, beside = add && list.length > 1 && !(x.writing === id && x.aim?.key === c.id);
  return <><Line x={x} id={id} o={{ at: c.at, no }} on={mine} n={c.n || 0} s={s} lit={x.glow.has(c.id)} data-k={c.id} title={[name && tr(name), spot, ...info, gap?.[1]].filter(Boolean).join('\n')} onPointerEnter={hot} onFocus={hot} onPointerLeave={cool} onBlur={cool}>{away ? <div className="to away">{what}</div> : <Btn className="to" onClick={() => x.go(id, c)}>{what}</Btn>}</Line>
    {away && !inn && <div className="rest"><Btn onClick={() => x.leaf(mapOf(c.at), 'spot-' + id + '/' + c.id)}>{tr`去${MAPS[mapOf(c.at)][0]}那张图看`}<Icon name="caret-right" /></Btn></div>}{now && <p className="state">{tr(now)}</p>}{list.length > 0 && <Quote list={list} all={x.wide.has(c.id)} turn={() => x.widen(c.id)} tail={beside && add} />}{mine ? <Own x={x} id={id} /> : !beside && add}</>;
}
// 票数一变就地重画，不动卡片别的部分。平时露票最多的几处，自己投的那处不折起来。展开以后全都在一段自己滚动的列表里（服务器最多给 60 处，一次放得下），自己投的那处放在列表下面，不跟着滚走
export function Polls({ x, id }) {
  useSyncExternalStore(x.on, x.turn); const s = x.people.of(id) || { n: 0, keep: 0, c: [] }, me = x.people.my(id), old = x.spot(id), n = s.c.length, at = s.c.findIndex(c => c.id === me?.to), every = s.c.map((c, i) => [c, i + 1]), more = n - FEW - (at >= FEW), full = x.open && more > 0, own = at >= 0 && (full || at >= FEW) ? [every[at]] : [];
  // 自己投的那一行不管排到哪、票送没送到都是同一行，写到一半的原因才不会断
  const row = ([c, no]) => <Row key={!no || c.id === me?.to ? 'me' : c.id} x={x} id={id} c={c} no={no} s={s} me={me} />, fold = <Btn className={full ? 'fold' : undefined} aria-expanded={full} onClick={() => x.unfold(!full)}>{full ? tr('收起') : tr`还有 ${more} 处`}</Btn>, keys = e => { if (/^(Arrow(Up|Down)|Page|Home|End| $)/.test(e.key)) e.stopPropagation(); }, keep = me?.to === 'keep';
  return <section className="polls" id="polls"><h3>{n ? split(s) ? tr('意见不一，来投一票') : tr('大家标的位置') : old ? tr('觉得位置不对？') : tr('正文没写在哪里')}{n > 0 && <span>{tr`${n} 处` + ' · ' + tr`${s.n} 票`}</span>}{full && fold}</h3>
    {full && <div className="roll" tabIndex={0} role="list" aria-label={tr('大家标的位置') + ' ' + tr`${n} 处`} onKeyDown={keys /* 方向键归它，不去挪地图 */}>{every.filter(a => a !== own[0]).map(row)}</div>}{[...full ? [] : every.slice(0, FEW), ...own, ...me && !me.to && me.at !== 'keep' ? [[{ id: 'new', at: me.at }, 0]] : []].map(row)}
    {more > 0 && !full && <div className="rest">{fold}</div>}
    {old && (n > 0 || me) && <Line x={x} id={id} o={{ old: true }} on={keep} n={s.keep} s={s}><div className="to">{keep ? <Nail no={0} /> : <Icon name="map-pin" />}<span><b>{tr('原来的位置就对')}</b><small className="info"><span>{tr`${s.keep} 票`}</span><span>{part(s.keep, s)}</span><span>{x.spell(old)[1]}</span></small></span></div></Line>}
    {me && !me.sent && !x.people.live && <p className="why">{tr('你这一票还没发出去，连上以后自动补。')}</p>}{x.people.closed ? <p className="why">{tr('投票暂时停了，已经投的还在。')}</p> : x.now !== id && <Btn className={n ? 'ask quiet' : 'ask'} onClick={() => x.enter(id)}><Icon name="map-pin-plus" />{n ? tr('都不对？另标一处') : tr('你觉得它在哪？标到地图上')}</Btn>}{!x.people.closed && x.now !== id && x.canIn(id) && (x.seeking === id ? <Cities x={x} id={id} /> : <Btn className="ask quiet" onClick={() => x.seekCity(id)}><Icon name="magnifying-glass" />{tr('在某个地点里面？搜地点名')}</Btn>)}</section>;
}
// 标题里的“1 处 · 7 票”，卡片外面那一行也写
export function useTally(x, id) { useSyncExternalStore(x?.on || (() => () => {}), x?.turn || (() => 0)); const s = x?.people.of(id); return s?.c.length ? tr`${s.c.length} 处` + ' · ' + tr`${s.n} 票` : ''; }

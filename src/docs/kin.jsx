// 关系图上的按钮和小窗，用 React 写：放大缩小、总览、图例、搜索、高亮、点开一个人。画布在 kin.mjs。
import { useState } from 'react';
import { tr } from '../shared/shell.mjs';
import { about } from '../shared/known.mjs';
import { Btn, Icon } from '../shared/ui.jsx';
import { Lines, To } from '../shared/parts.jsx';
import { Chips, Field } from './bits.jsx';

export const Frame = ({ zoom, fit }) => <><canvas /><div className="title"><h1>{tr('关系')}</h1><p>{tr('点一个人，看这个人和谁有关')}</p></div><div className="zoom"><Btn label={tr('放大')} onClick={() => zoom(1.35)}><Icon name="plus" /></Btn><Btn label={tr('缩小')} onClick={() => zoom(1 / 1.35)}><Icon name="minus" /></Btn><Btn label={tr('看全图')} onClick={fit}><Icon name="corners-out" /></Btn></div></>;
export const Over = () => <><span>{tr('总览')}</span><canvas /></>;
export const Legend = ({ rows }) => rows.map(([t, n, c]) => <span key={t} style={{ '--c': c }}><i />{tr(n)}</span>);

const Shut = ({ label, onClick }) => <Btn className="x" label={label} onClick={onClick}><Icon name="x" /></Btn>, Person = ({ p, sub, F, onClick }) => <Btn className="person" onClick={onClick}><F p={p} /><Lines name={tr(p.name)} sub={tr(sub)} /></Btn>;
export function Find({ close, F, groups, find, pick }) {
  const [v, set] = useState('');
  return <><Shut label={tr('收起')} onClick={close} /><h2>{tr('搜索')}</h2><Field label={tr('找一个人')} run={set} /><div className="evs">{v && find(v).map(p => <Person key={p.id} p={p} F={F} sub={groups.get(p.group)?.name || ''} onClick={() => pick(p)} />)}</div></>;
}
export function Mark({ close, start, kinds, gangs, kind, gang }) {
  const [a, setA] = useState(start), [b, setB] = useState('');
  return <><Shut label={tr('收起')} onClick={close} /><h2>{tr('高亮')}</h2><h3>{tr('哪种关系')}</h3><Chips list={[['', '不高亮'], ...kinds]} now={a} pick={v => { setA(v); kind(v); }} label={tr('哪种关系')} /><h3>{tr('哪一伙人')}</h3><Chips list={gangs} now={b} pick={v => { setB(v); gang(v); }} label={tr('哪一伙人')} /></>;
}
// rows 是 [哪种关系, 叫什么, [那个人, 怎么说]]
export const Side = ({ p, group, F, close, rows, pick }) => <><Shut label={tr('关闭')} onClick={close} /><F p={p} c="huge" /><p className="eye">{tr(group)}</p><h2>{tr(p.name)}</h2><p>{about(p)}</p><To className="open" href={BASE + 'people/#' + p.id}>{tr('看这个人')}<Icon name="arrow-right" /></To>
  {rows.map(([t, name, list]) => [<h3 key={t}>{tr(name)}</h3>, list.map(([o, say], i) => <Person key={t + i} p={o} F={F} sub={say} onClick={() => pick(o)} />)])}</>;

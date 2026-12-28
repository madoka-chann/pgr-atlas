// 首页。标题和各段的小标题写在 index.html 里，其余的在这里用 React 填进去。
import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
import { $, NAMES, get, lang, look, story, tr, joined, PAGES, READY, AUTHOR, GROUP, REPO } from './shared/shell.mjs';
import { resume } from './shared/last.mjs';
import { dust } from './shared/dust.mjs';
import { Walks, Lead } from './walks.jsx';
import { fullHint } from './shared/fullhint.mjs';
import { menuRows } from './shared/install.jsx';
import { LangPick, Upto, shell } from './shared/rail.jsx';
import { Btn, Icon, Off, mount } from './shared/ui.jsx';
import { Pic, Read, ReadHome, Thanks, ThenCrew, ThenDiscord, To } from './shared/parts.jsx';

const [d, follow, days] = await Promise.all([story(), get('route'), get('days').catch(() => [])]); { const { toggle, top } = shell('home', { data: d }); top(menuRows(fullHint(), () => toggle(false))); }
const T = { map: ['地图', GAME ? '关卡里的城市、基地和海上设施，立在它们该在的位置上。' : '城市、基地和海上设施，放在它们该在的位置上。'], time: ['年表', '从大低谷到二周目，点一件事就飞过去。'], follow: ['跟着读', '一章章翻，看各拨人从哪里走到哪里。', BASE + 'map/#follow'], kin: ['关系', '姐妹、师徒、队友和对手，一张图连起来。'], people: ['人物', '按名字找人，看出身、同伴和走过的地方。'], stat: ['统计', '谁话最多，哪一章最长，哪里去得最勤。'], words: ['台词', '单拎出来也站得住的话。'], six: ['几步之内', '任选两个人，看中间隔着谁。'], table: ['元素表', '把人物排成一张周期表。'], today: ['今天', '剧情里的今天发生过什么。'] };
const page = id => PAGES.find(p => p[0] === id), Open = ({ children }) => <span className="open">{children}<Icon name="arrow-right" /></span>, Shot = ({ name }) => <Pic src={`${BASE}looks/${name}.webp`} loading={undefined} />;

// 第一屏给个起点：看过的接着看，没看过的从头跟着走；来找东西的直接去搜
const on = resume(follow, id => d.done(d.nodes.get(id)))[0];
const Start = () => <>{on ? <To className="go" href={BASE + 'map/#follow-' + on.c.id + on.mark}><Icon name="path" /><span>{tr`接着看：${on.c.name}`}<small>{tr`第 ${on.n} 站 ${on.stop}`}</small></span></To> : <To className="go" href={BASE + 'map/#follow-' + follow[0].id}><Icon name="path" /><span>{tr('从序章跟着走')}</span></To>}
  <To href={BASE + 'map/#search'}><Icon name="magnifying-glass" /><span>{tr('找地点、人物、剧情')}</span></To><label className="far"><span>{tr('没读完？选读到哪里，后面的先不显示')}</span><Upto data={d} /></label></>;
// 最想让人先看到的两样：能走进去，能自己建。图和网址都直达
const Hook = () => <><Walks title={tr('不开游戏，也能走进战双的关卡')} text={tr('几百个都能进入，并实时看到关卡内发生了什么事件，还能飞哦！！')} />
  <Lead to={BASE + 'map/#rainbow-base'} sign="hammer" title={tr('自己建的地方')} text={tr('游戏里没有这一关的，有玩家照着正文把模型建了出来。你也来建一座，收下以后卡片上会写你的名字。')} shot={<Shot name={look + '-made'} />} open={<Open>{tr('看看彩虹桥基地')}</Open>}><Off className="more" href={REPO + '/blob/main/docs/' + encodeURIComponent('做一座地标') + '.md#自己用-blender-建的模型'}>{tr('学着建一座')}<Icon name="arrow-square-out" /></Off></Lead></>;
const Explore = () => ['map', 'time', 'follow', 'kin', 'people', 'stat'].filter(p => READY.has(p)).map(id => <To key={id} className="tile" href={page(id)[3]}><div className="shot"><Shot name={look + '-' + id} /></div><div><h3>{tr(T[id][0])}</h3><p>{tr(T[id][1])}</p><Open>{tr('打开')}</Open></div></To>);
const Small = () => ['words', 'six', 'table', 'today'].filter(p => READY.has(p)).map(id => <To key={id} href={page(id)[3]}><Icon name={page(id)[2]} /><span><b>{tr(T[id][0])}</b><small>{tr(T[id][1])}</small></span></To>);
const Books = () => <><ReadHome className="site" /><div id="books" className="books">{[...new Set(follow.map(c => c.book))].map(b => { const cs = follow.filter(c => c.book === b), n = d.nodes.get(cs[0].id); return <To key={b} className={n.cover ? undefined : 'plain'} href={BASE + 'map/#follow-' + cs[0].id}><Pic src={n.cover} /><span><b>{tr(b)}</b><small>{joined(cs.map(c => tr(c.name).replace(/^\d+ /, '')))}</small></span><Icon name="arrow-right" /></To>; })}</div></>;
// 今天：有写明日期的就放当天的，没有就放接下来最近的一天。没选过读到哪里的，先不把后面章节的事摆出来
function Day() {
  const [, redraw] = useState(0), [peeped, peep] = useState(false); useEffect(() => d.onRead(() => redraw(n => n + 1)), []);
  const now = new Date(), key = (now.getMonth() + 1) * 100 + now.getDate(), ok = days.filter(x => d.done(d.nodes.get(x.node))).map(x => ({ ...x, k: x.month * 100 + x.day })).sort((a, b) => a.k - b.k), x = ok.find(x => x.k >= key) || ok[0], n = x && d.nodes.get(x.node);
  return <aside id="day" className="day" hidden={!x}>{x && <><p className="eye">{x.k === key ? tr('剧情里的今天') : tr('剧情里的下一个日子')}</p><h3>{tr`${x.month} 月 ${x.day} 日`}</h3>
    {!d.picked && !peeped ? <><p>{tr('可能是你还没读到的剧情。')}</p><Btn className="open" onClick={() => peep(true)}>{tr('看看是什么')}<Icon name="arrow-right" /></Btn></>
      : <><p><strong>{tr(x.title)}</strong></p><p>{tr(x.text)}</p><p className="eye">{tr(n.name)}</p><Read className="open" n={n} />{READY.has('today') && <To className="open" href={BASE + 'today/'}>{tr('看其他日子')}<Icon name="arrow-right" /></To>}</>}</>}</aside>;
}
const Foot = () => <><Thanks /><p>{tr`${GAME ? '地图上的地标大部分切自游戏关卡，一部分是玩家自己建的，卡片上有注明。' : ''}头像、封面、画面和台词来自游戏，没有放语音。`}</p><p>{tr`联系作者：QQ ${AUTHOR}`}<ThenDiscord /></p><p>{tr`一起玩、一起做：QQ 群 ${GROUP}`}<ThenCrew /></p>
  <p><Off href={REPO}>{tr('开源地址：GitHub')}</Off>{lang === 'en' || lang === 'ko' ? ' \u00a0 ' : '\u3000'}<Off href={REPO + '/issues'}>{tr('报错、提建议')}</Off></p></>;
// 右上的粒子聚成哪一处，就在旁边写它的名字
function Shape() {
  const [s, put] = useState(null), [on, show] = useState(null); useEffect(() => { dust($('#dust'), (s, on) => { if (on) put(s); show(on); }); }, []);
  return <To className="shape" href={BASE + 'map/' + (s?.id ? '#' + s.id : '')} style={on == null ? undefined : { opacity: +on }}>{s && <><Icon name="map-pin" />{tr(s.name)}</>}</To>;
}
const Tongue = () => <label className="tongue-top"><Icon name="translate" /><span>{NAMES[lang]}</span><LangPick /></label>;

const put = (what, to) => createPortal(what, $(to)); if (!GAME) $('#hook').remove();
mount(document.createElement('div')).draw(<>{put(<Start />, '#start')}{GAME && put(<Hook />, '#hook')}{put(<Explore />, '#explore')}{put(<Small />, '#small')}{put(<Books />, '.two>div')}{put(<Day />, '.two')}{put(<><Shape /><Tongue /></>, 'main .top')}{put(<Foot />, '#foot')}</>);
document.documentElement.dataset.ready = '1';

// 右边的卡片（地点、事件）和点地名开的小卡片里写什么，用 React 写。开关、焦点、飞过去这些在 map.mjs。
// 地点卡片的先后和轻重：剧情是主角，直接摊开；位置和投票收成一行，点开才展开；模型的话合成一小块，放最底下。
// 位置不详、正等人标的地点（lost）反过来：位置放最前，直接摊开。
import { Fragment, useLayoutEffect, useRef, useState } from 'react';
import { copy, lang, tr, pageUrl, readUrl, GROUP, REPO } from '../shared/shell.mjs';
import { MAPS, bid } from '../shared/maps.mjs';
import { Btn, Icon, Off } from '../shared/ui.jsx';
import { Face, Hit, Lines, Read } from '../shared/parts.jsx';
import { DID, ask, isOwn } from './credits.mjs';
import { useTally } from './votes-ui.jsx';

const KIND = { city: '城市', base: '据点', facility: '设施', port: '港口', region: '地区', sea: '海域', ship: '船只', building: '建筑', natural: '自然', ruin: '遗址', mountain: '山地' }, SURE = { stated: '正文写明了位置', inferred: '推算位置', region: '只知道大致方位', voted: '大家投票定的位置' };
export const kind = p => KIND[p.kind] || '地点';
// 展开过的，投完票卡片重做时还开着；换一个地点就从头来
let whose = '', kept = {}; const keep = id => { if (whose !== id) { whose = id; kept = {}; } return kept; };

// 卡片的外壳。row 是最底下那排按钮
export function Card({ eye, title, shut, row, children }) {
  return <><Btn className="x" label={tr('关闭')} onClick={shut}><Icon name="x" /></Btn><p className="eye">{tr(eye)}</p><h2 className={tr(title).length > ({ en: 18, ko: 13 }[lang] || 9) ? 'long' : undefined}>{tr(title)}</h2><div className="in-card">{children}</div>{row}</>;
}
const More = ({ title, side, told, children }) => <section className={told ? 'more told' : 'more'}><h3>{title}{side && <span>{side}</span>}</h3>{children}</section>;
const Why = ({ children }) => children ? <p className="why">{tr(children)}</p> : null;

// 一长串只先列几条，其余的点一下全列出来
const FEW = 4;
function Few({ st, name, word, children }) {
  const [all, open] = useState(st[name] || children.length <= FEW + 1), box = useRef(null), more = useRef(false);
  useLayoutEffect(() => { if (!more.current) return; const e = box.current.children[FEW]; (e.querySelector('button') || e).focus({ preventScroll: true }); }, [all]);
  return <div ref={box}>{all ? children : children.slice(0, FEW)}{!all && <Btn className="all" onClick={() => { st[name] = more.current = true; open(true); }}>{word(children.length - FEW)}<Icon name="caret-right" /></Btn>}</div>;
}
// 大家放进来的那一页：先只说一句，要改投再展开各处
function Inside({ id, st, polls, guess }) {
  useTally(polls, id); const [open, set] = useState(!!st.inn || polls?.writing === id), s = polls?.people.of(id), c = s?.c.find(c => c.id === s.lead), mine = !!c && polls.people.my(id)?.to === c.id;
  if (polls && open) return guess;
  return <section className="polls"><h3>{tr('大家投票放进来的')}{c && <span>{tr`${c.n} 票` + (mine ? tr('，有你一票') : '')}</span>}</h3>{polls ? <Btn className="ask quiet" onClick={() => { st.inn = true; set(true); }}><Icon name="map-pin-plus" />{tr('不在这里面？改投别处')}</Btn> : guess}</section>;
}
// 卡片上那排按钮：里面的地点名字前面带着外面那处名字的，省掉
const brief = (o, p) => { const a = tr(o.name), b = tr(p.name), s = o.inn && a.startsWith(b) ? a.slice(b.length).replace(/^['’]s |^[的の의\s·-]+/, '') : ''; return s || a; };
function Spot({ id, st, lost, sure, why, guess, polls }) {
  const t = useTally(polls, id), [open, set] = useState(!!st.place);
  if (lost) return <section className="spot lost"><p className="sure" hidden={!!polls && !t /* 还没人标时，投票那块的标题就是“正文没写在哪里”，不说两遍 */}>{tr(sure)}</p>{why}{guess}</section>;
  const line = <><Icon name="map-pin" /><div><span className="sure">{tr(sure)}</span><em>{t && tr`大家标了 ${t}`}</em></div></>;
  return !why && !guess ? <div className="spot"><p className="line">{line}</p></div> : <details className="spot" open={open} onToggle={e => { st.place = e.currentTarget.open; set(st.place); }}><summary className="line">{line}<Icon name="caret-right" /></summary><div>{why}{guess}</div></details>;
}
// 这一站的剧情画面，没下来的整块不要
function Shot({ src }) { const [bad, fail] = useState(false); return bad ? null : <More title={tr('这一站的剧情画面')} told><img className="scene" src={src} alt="" onError={() => fail(true)} /></More>; }
function Img({ src, className }) { const [bad, fail] = useState(false); return bad ? null : <img className={className} src={src} alt="" onError={() => fail(true)} />; }

// “这座模型是谁做的”，请人来改（收下就署名），“上传模型”和用 AI 帮忙的入口。数据是 public/data/credits.json
function Made({ data, name, lm, t, url }) {
  const by = (data.models[lm] || []).filter(c => c.who), up = `${BASE}swap/?lm=${lm}`;
  const Who = ({ p }) => p.github ? <Off href={'https://github.com/' + p.github}>{p.name}</Off> : <b>{p.name}</b>;
  return <div className="made">{by.length > 0 && <p className="by">{by.map((c, i) => <span key={i}>{tr`${DID[c.did]}：`}<Who p={data.people[c.who]} /></span>)}</p>}
    <p className="invite">{isOwn(t) ? tr('改好它，收下以后这里会写上你的名字。') : tr('可以优化、修补这座模型，收下以后这里会写上你的名字。')}</p>
    <a className="up" href={pageUrl(up)}>{tr('上传模型')}</a><a className="up" href={pageUrl(up + '#own')}>{tr('下载模型')}</a>
    <details className="help"><summary>{tr('使用AI来帮助完善这座模型')}</summary><div><Btn onClick={() => copy(ask(name, lm, t, url), '已复制，粘贴给你用的 AI')}>{tr('复制给 AI 的说明')}<Icon name="link-simple" /></Btn><Btn label={tr('复制 QQ 群号')} onClick={() => copy(GROUP, '群号已复制')}>{tr('QQ 群')}<Icon name="link-simple" /></Btn></div></details></div>;
}
// 还没有模型的地方：先说建了会署名，点开是怎么交给我们
const Give = () => <div className="made"><p className="invite">{tr('这里还没有模型。你来建一座，收下以后这里会写上“建模”和你的名字。')}</p><details className="help"><summary><Icon name="cube" />{tr('提供模型')}</summary>
  <p>{tr('动手前先在 QQ 群说一声要建哪里，免得和别人做重，也问问游戏里有没有现成的场景。')}</p><p>{tr('交 .glb 文件：贴图连在“基础色”上，一起打包进去；材质最多 64 种；三角形最好在 6 万个以内；导出时不要勾“压缩”。大小、居中和贴地不用管。')}</p><p>{tr('附上地点的名字、想署的名，照着哪一章做的。会有人帮你放到图上。')}</p>
  <div><Btn label={tr('复制 QQ 群号')} onClick={() => copy(GROUP, '群号已复制')}>{tr`发到 QQ 群 ${GROUP}`}<Icon name="link-simple" /></Btn><Off href={REPO + '/issues/new?template=new-model.yml'}>{tr('在 GitHub 上提交')}<Icon name="arrow-square-out" /></Off><Off href={REPO + '/blob/main/docs/' + encodeURIComponent('做一座地标.md') + '#自己用-blender-建的模型'}>{tr('看教程')}<Icon name="arrow-square-out" /></Off></div></details></div>;

// x 是 map.mjs 给的资料和动作
export function cards(x) {
  const { d, art, credits, stops } = x, show = { place: (...a) => x.show.place(...a), event: (...a) => x.show.event(...a) }, route = { chapter: id => x.route.chapter(id), person: n => x.route.person(n) }, node = id => d.nodes.get(id);
  const whereIs = p => p.within ? tr`在${x.nameOf(p.within)}里面` : p.on && p.on !== bid ? tr`在“${MAPS[p.on][0]}”那张图上` : '正文没写在哪里';
  const Door = ({ p, ...rest }) => <button type="button" aria-label={tr`进入${p.view?.name || p.name}内部`} onClick={() => x.canEnter(p) ? x.into(p) : x.walkTo(p)} {...rest}><Icon name="person-simple-walk" />{tr('进入内部')}</button>;
  const Chapters = ({ list }) => list.filter(readUrl).map(n => <Read key={n.id} className="hit" n={n}><Lines name={tr(n.name)} sub={tr('去读这一章的剧情')} /></Read>);
  const Go = ({ main, onClick }) => <Btn className={main ? 'main' : undefined} onClick={onClick}><Icon name="map-pin" />{tr('定位')}</Btn>, Copy = ({ id }) => <Btn className="lone" label={tr('复制链接')} onClick={() => copy(x.here(id))}><Icon name="link-simple" /></Btn>;
  function Scene({ p }) { const a = art.items[p.id]; return !a || p.lm ? null : <div className="pic" style={{ backgroundPosition: `${a.art % art.cols / (art.cols - 1) * 100}% ${Math.floor(a.art / art.cols) / (art.rows - 1) * 100}%`, backgroundSize: `${art.cols * 100}% ${art.rows * 100}%` }} />; }
  // 正文没写在哪里的地方，卡片上问一句；已经在图上的，留一个不显眼的入口。“位置不详”那张图上不能标，点了去地面那张
  const guessIt = p => { const pins = x.pins(), id = p.id, lost = bid === 'lost'; if (!GAME || !(lost || pins?.can(id))) return {}; if (!lost && pins.locked(id)) return { guess: <Why>{'正文写明了经纬度，这里不投票'}</Why> };
    if (!lost && pins.polls && !pins.people.off) return { guess: pins.polls.inCard(id), polls: pins.polls.view };
    const had = !lost && pins.has(id), at = !lost && pins.placed(id); return { guess: <Btn className={at && !had ? 'ask quiet' : 'ask'} onClick={() => lost ? location.href = pageUrl(MAPS.earth[1] + '#mark-' + id) : had ? pins.card(id) : pins.begin(id)}><Icon name={had ? 'map-pin' : 'map-pin-plus'} />{had ? tr('看你标的位置') : at ? tr('觉得位置不对？标一个新的') : tr('你觉得它在哪？标到地图上')}</Btn> }; };

  let turn = 0;
  return {
    // v 是同一个地点里的哪一处，vs 是能选的几处；station 是从哪一站的字幕点进来的
    place(p, v, vs, station) {
      const t = v || p, own = v?.inn ? v.id : p.id, main = p.x != null, lost = bid === 'lost' || !main && (!p.on || p.on === 'lost'), st = keep(p.id), events = d.events.filter(e => d.told(e) && e.places.includes(own)), chapters = x.follow.filter(c => d.done(node(c.id)) && c.groups.some(g => g.stops.some(s => s.id === own)));
      const walk = main && x.dive.has(v || p.home || p), stood = !main && x.pins()?.list.find(q => q.id === p.id && q.stand && !q.own && q.x != null) /* 票到得晚：资料还没改，新位置的那座已经立在这张图上 */, said = main && !x.board ? SURE[p.sure] : main ? p.sure === 'voted' ? SURE.voted : MAPS[bid][0] : whereIs(p), src = station && x.stationPic(station);
      const lm = v ? v.lm : (p.home || p).lm, cut = t.stage ? tr`模型切自关卡“${t.stage}”。${t.note || ''}` : t.lm && t.note, made = lm ? <Made data={credits} name={tr(p.name) + (v ? ' · ' + tr(v.name) : '')} lm={lm} t={t} url={x.here(t.id)} /> : GAME && !t.lm && !p.pic && !p.views?.some(o => o.lm) && !/region|sea/.test(p.kind) && <Give />;
      return { eye: kind(p), title: p.name, row: <div className="row">
        {walk ? <><Btn className="main" onClick={() => x.walkIn(p)}><Icon name="person-simple-walk" />{tr('进入内部')}</Btn><Btn className="lone" label={tr('定位')} onClick={() => x.flyTo(p)}><Icon name="map-pin" /></Btn></> : main ? <Go main={!lost} onClick={() => x.flyTo(p)} /> : stood ? <Go main onClick={() => x.flyTo(stood)} /> : p.on && <>{x.doorOf(p) && <Btn className="main" onClick={() => x.walkTo(p)}><Icon name="person-simple-walk" />{tr('进入内部')}</Btn>}<Btn className={x.doorOf(p) ? 'lone' : lost ? undefined : 'main'} label={x.doorOf(p) ? tr('去那张图') : undefined} onClick={() => x.goTo(p, t.id)}><Icon name="navigation-arrow" />{!x.doorOf(p) && tr('去那张图')}</Btn></>}
        {main || p.on ? <Copy id={t.id} /> : <Btn onClick={() => copy(x.here(t.id))}><Icon name="link-simple" />{tr('复制链接')}</Btn>}</div>,
      children: <>
        {vs.length > 0 && <div className="views">{[null, ...vs].map(o => <Btn key={o?.id || o?.name || ''} aria-pressed={o === v} onClick={() => show.place(p, false, o)}>{o ? brief(o, p) : tr(p.here || p.name)}</Btn>)}</div>}
        <Scene p={p} /><p className="body">{tr(t.desc || p.desc)}</p>
        {v?.inn ? <><Inside key={own} id={own} st={st} {...guessIt({ id: own })} />{!lost && <Spot id={p.id} st={st} sure={said} />}</> : <Spot id={p.id} st={st} lost={lost} sure={lost ? '正文没写在哪里' : said} why={p.why && <Why>{p.why}</Why>} {...guessIt(p)} />}
        {src && <Shot src={src} />}
        {events.length > 0 && <More title={tr('在这里发生的事')} told><Few st={st} name="events" word={n => tr`还有 ${n} 件`}>{events.map(e => <Hit key={e.id} name={tr(e.title)} sub={tr(e.when)} onClick={() => show.event(e, false)} />)}</Few></More>}
        {chapters.length > 0 && <More title={tr('来过这里的章节')} side={tr('点章节名跟着走')} told><Few st={st} name="chapters" word={n => tr`还有 ${n} 章`}>{chapters.map(c => <div className="both" key={c.id}><Hit sign="path" title={tr('跟着这一章走')} name={tr(c.name)} onClick={() => route.chapter(c.id)} /><Read className="go" n={node(c.id)}><span>{tr('读剧情')}</span></Read></div>)}</Few></More>}
        {!chapters.length && t.first && readUrl(node(t.first)) && <More title={tr('第一次提到')} told><Chapters list={[node(t.first)]} /></More>}
        {(cut || made) && <footer className="about"><h3>{tr('关于模型')}</h3>{cut && <Why>{cut}</Why>}{made}</footer>}
      </> };
    },
    // ps 是在哪些地方；step(k) 是列表里往前往后第几件；far(p) 说它是不是在别的图上，go 是去那张图
    event(e, { main, ps, step, far, go }) {
      const cover = d.chapter(e)?.cover, read = d.src(e).filter(d.done), prev = step(-1), next = step(1);
      return { eye: tr`${e.era.name}　${e.when}`, title: e.title, row: <div className="row">{prev && <Btn onClick={() => show.event(prev)}><Icon name="caret-left" />{tr('较早')}</Btn>}{next && <Btn onClick={() => show.event(next)}>{tr('较晚')}<Icon name="caret-right" /></Btn>}<Btn label={tr('复制链接')} onClick={() => copy(x.here('e-' + e.id))}><Icon name="link-simple" /></Btn></div>,
      children: <>
        {cover && <Img className="cover" src={cover} />}<p className="body">{tr(d.text(e))}</p>{d.whole(e) && <Why>{e.note}</Why>}
        <div className="cast">{d.cast(e).slice(0, 8).map(n => <Btn key={n} label={tr`看${n}走过的地方`} onClick={() => route.person(n)}><Face name={n} src={d.faces[n]} /><span>{tr(n)}</span></Btn>)}</div>
        {ps.length > 0 && <More title={tr('发生在哪里')}>{ps.map(p => { const hit = <Hit key={p.id} sign={p.x != null || p.within ? 'map-pin' : p.on ? 'planet' : 'question'} name={tr(p.name)} sub={p.x == null ? tr(far(p) ? tr`去“${MAPS[p.on][0]}”看这件事` : whereIs(p)) : null} onClick={() => far(p) ? go(p) : show.place(p)} />; return x.canEnter(p) || x.doorOf(p) ? <div className="both" key={p.id}>{hit}<Door className="go" p={p} /></div> : hit; })}</More>}
        {read.some(readUrl) && <More title={tr('在哪一章')}><Chapters list={read.filter(readUrl).slice(0, 4)} /></More>}
      </> };
    },
    // 点缩略图开的小卡片：这是哪里，能看模型就去看，不知道在哪的能标位置，没有模型的能提供模型。away 是有模型的那座，own 是它自己的资料，lone 是图上只给它找了个空处，pic 是这一站的剧情画面
    peek(s, { close, pic, own, key, where, away, lone, back }) {
      const pins = x.pins(), on = own?.on, mark = pins?.can(key) && !pins.locked(key) && (!on || on === 'lost') && !s.at;
      return <Fragment key={++turn}><Btn className="x" label={tr('关闭')} onClick={close}><Icon name="x" /></Btn>{pic && <Img className="scene" src={pic} />}{where && <p className="eye">{tr(where)}</p>}<h2>{tr(s.name)}</h2>{own?.desc && <p className="body">{tr(own.desc)}</p>}
        {s.at ? <p className="why">{tr(stops[s.sid]?.why || '')}</p> : !(on && on !== 'lost') && <Why>{own?.why || '原作没写在哪里。'}</Why>}{lone && <Why>{'图上先给它找了个空处放着，不是真的位置。'}</Why>}
        <div className="views">{mark && <Btn className="main" onClick={() => { close(); pins.begin(key, { back }); }}><Icon name="map-pin-plus" />{pins.has(key) ? tr('换个位置') : tr('标位置')}</Btn>}{away && <Btn onClick={() => x.goTo(away)}><Icon name="cube" />{away === own ? tr('看模型') : tr`看${away.name}`}</Btn>}{x.canEnter(x.spotOf(s)) && <Door p={x.spotOf(s)} />}</div>{!away && <Give />}</Fragment>;
    },
    // 自己标的位置、路线里的一站，底下那排按钮
    row: ({ fly, share }) => <div className="row">{fly && <Btn className="main pin" label={tr('定位')} onClick={fly}><Icon name="map-pin" /></Btn>}<Btn onClick={share}><Icon name="link-simple" />{tr('复制链接')}</Btn></div>
  };
}

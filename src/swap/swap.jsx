// 换模型。?lm=编号：选一个 .glb，和现在的并排看，再交上去。
// ?lm=编号&from=仓库主人/仓库@提交：只看，右边是那个 PR 里的模型。PR 正文里放的就是这个网址。from=upload:… 是待审页给的，一天后失效。
import { useState, useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';
import { $, get, tr, num, away, copy, pageUrl, say, GROUP } from '../shared/shell.mjs'; import { shell } from '../shared/rail.jsx';
import { Btn, Icon, mount, store } from '../shared/ui.jsx';
import { To } from '../shared/parts.jsx';
import { DID, ask as tell } from '../map/credits.mjs';
import { where } from '../shared/where.mjs';
import { MAPS } from '../shared/maps.mjs';
import { current, save, viewer, yours } from './model.mjs';
const API = location.hostname === '127.0.0.1' ? 'http://127.0.0.1:8788/' : UPLOAD, MAX = 25; // 收件的程序在 server/，本机预览时用本机的
const q = new URLSearchParams(location.search), id = q.get('lm') || '', from = q.get('from') || '', main = $('main'); shell('swap');
const [earth, boards, other] = await Promise.all(['earth', 'boards', 'other'].map(get)), all = [...earth, ...other]; let place;
for (const [on, p] of [...earth.map(p => ['earth', p]), ...Object.entries(boards).flatMap(([k, b]) => b.places.map(p => [k, p]))]) for (const v of [p, ...(p.views || [])]) if (v.lm === id) { const n = p.name || all.find(o => o.id === (p.of || p.id))?.name; place ||= { at: `${MAPS[on][1]}#${v.id}`, name: v === p ? tr(n) : `${tr(n)} · ${tr(v.name)}`, own: /自己建的模型/.test(v.note || '') }; }

const count = n => num(Math.round(n)), shutOut = id.includes('_'); // 收件的程序还不认带下划线的编号，换了新版本就删掉这一条
// now 是地图上现在的模型，model 是选来的；seek 是改动的几处，at 是现在看第几处
const S = store({ now: null, file: null, model: null, seek: [], at: 0, over: false, open: false, busy: false, tip: '', state: '', shut: '', did: 'better', what: '', who: '', note: null, done: null }), put = more => flushSync(() => S.set(more)), box = s => main.querySelector(s);
let view, got; const ready = new Promise(r => got = r);

// 找出改动的地方，直接转过去；几处就给几个按钮
const go2 = at => { put({ at }); const q = S.get().seek[at]; q ? view.look(q.x, q.y, q.z, q.r * 1.3) : view.far(); }, show = o => { put({ seek: where(view.spread(S.get().now), view.spread(o)) }); go2(0); };
// 署名会写成什么样，边写边给看。规矩和 server/door.mjs 收的时候一样：超过 20 个字会截断，会变成链接的符号去掉
const sign = () => { const by = S.get().who.trim(), git = /^(?:@|(?:https?:\/\/)?github\.com\/)([A-Za-z0-9](?:[A-Za-z0-9-]{0,38}))\/?$/.exec(by)?.[1], all = [...by.replace(/https?:\/\/|www\./gi, ' ').replace(/[\x00-\x1f\x7f<>[\]()`@#|*_\\~\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, ' ').replace(/\s+/g, ' ').trim()], name = git || all.slice(0, 20).join(''); return { name, git, long: !git && all.length > 20, bad: /\S@\S+\.\w|\d{5,}/.test(by) }; };

// 收件没开或连不上时收起表单，只留去 QQ 群的路
const ask = () => shutOut ? put({ shut: '这一座暂时不能在网页上交。可以先在这里比一比，再把文件发到 QQ 群，写上想署的名。' }) : fetch(API + 'ok').then(r => r.json()).then(o => put({ open: !!o.open, shut: o.open ? '' : '网页收件还没开。可以先在这里比一比，再把文件发到 QQ 群。' })).catch(() => put({ open: false, shut: '连不上收件的程序。可以先在这里比一比，过会儿再来，或者把文件发到 QQ 群。' }));
// 文件不行就回到没选的样子，不留着上一个，免得交错
const refuse = t => { view.set(1, null); put({ model: null, file: null, seek: [], tip: tr(t) }); };
async function load(f) {
  const { busy, now } = S.get(); if (!f || busy) return; put({ state: '' }); if (!/\.glb$/i.test(f.name)) return refuse('要 .glb 文件。在 Blender 里用“导出 → glTF 2.0”，格式选 .glb。'); if (f.size > MAX * 1048576) return refuse(tr`文件有 ${(f.size / 1048576).toFixed(1)} MB，最多 ${MAX} MB。把贴图缩小一点再导出。`); put({ tip: tr('正在打开……') });
  try {
    const g = await yours(f, now.userData.far), u = g.userData, was = now.userData.tris; if (u.mats > 64) return refuse(tr`用了 ${u.mats} 种材质，最多 64 种。新加的东西改用原有的材质，或者几样共用一种，再选`); put({ file: f, model: g }); view.set(1, g); show(g);
    put({ tip: [tr`三角形 ${count(was)} → ${count(u.tris)}`, u.tris > Math.max(60000, was) ? tr`太多了，交上去会自动精简到 ${count(Math.max(60000, was))} 左右` : '', u.fit ? '大小和原来不一样，已经缩放到一样大' : '', ...u.odd, S.get().open ? '往下写两行就能交' : ''].filter(Boolean).map(s => tr(s)).join(tr('；')) }); box('.tip').scrollIntoView({ block: 'nearest' }); if (!S.get().open) ask();
  } catch (e) { refuse(tr`打不开这个文件：${/DRACO|meshopt/i.test(e.message) ? '导出时关掉“压缩”再试' : /没有模型/.test(e.message) ? '里面没有模型' : '可能没导出完整，在 Blender 里重新导出一次再选'}`); }
}
// 提交按钮一直能点，少写了什么点了会说
async function send() {
  const { what, who, did, model, file } = S.get(); if (!what.trim()) { put({ state: tr('先写改了哪里') }); return box('.what').focus(); } if (sign().bad) { put({ state: tr('署名里像是有邮箱、QQ 号或手机号，换成昵称') }); return box('.who').focus(); }
  put({ busy: true, state: tr('正在提交……') }); const f = new FormData(); f.set('lm', id); f.set('did', did); f.set('what', what.trim()); f.set('who', who.trim()); if (model.userData.fit) f.set('fit', '1'); f.set('file', file);
  try {
    const r = await fetch(API + 'submit', { method: 'POST', body: f }), j = await r.json().catch(() => ({})); if (!r.ok || !j.ticket) throw Error(j.error || '收件的程序出错了，过会儿再试'); put({ state: tr('收到了，正在转格式，要等一两分钟。先别关这一页，转不了会在这里写明原因。') });
    for (let k = 0; ; k++) { await new Promise(r => setTimeout(r, 3000)); let s; try { s = await fetch(`${API}see/${j.ticket}`).then(r => r.ok ? r.json() : null); } catch { } if (s?.at === 'bad') throw Error(s.why); if (s?.at === 'done') break; if (k > 300) throw Error('等太久了，再交一次试试'); }
    const { did: d } = S.get(), n = sign().name; put({ busy: false, done: { mine: n && tr`${DID[d]}：${n}` } }); box('.done').scrollIntoView({ block: 'nearest' });
  } catch (e) { const off = e instanceof TypeError; put({ busy: false, state: <>{tr`没交成：${off ? '连不上收件的程序。填的都还在，过会儿再点提交，或者把文件发到 QQ 群。' : e.message}`}{off && <QQ />}</> }); box('.state').scrollIntoView({ block: 'nearest' }); }
}

const Back = ({ href, children }) => <To className="back" href={href}><Icon name="caret-left" />{children}</To>, QQ = () => <Btn className="again" onClick={() => copy(GROUP, '群号已复制')}>{tr('复制 QQ 群号')}</Btn>;
// 还没改的人从这里拿模型。从卡片的“下载模型”过来的，直接打开
function Own({ now }) {
  const [busy, wait] = useState(false), n = now?.children.length, take = async () => { wait(true); try { await ready; await save(S.get().now, id); } catch { say('没能生成文件，换电脑上的浏览器再试'); } wait(false); };
  return <details className="own" open={location.hash === '#own'}><summary>{tr('还没改？先拿到现在的模型')}</summary><p>{tr('用 Blender 打开来改。改完选“文件 → 导出 → glTF 2.0”，格式选 .glb，不要勾“压缩”，再回到这里选文件。')}</p><p>{tr('不要整体移动、缩放，也不要给 L00、L01 这些材质改名，不然原来的光影对不上。贴图要连在“基础色”上，材质一共最多 64 种。')}</p>
    <p>{n && (n < 64 ? tr`这座现在用了 ${n} 种材质，还能加 ${64 - n} 种。` : tr('这座已经用满 64 种材质，不能再加新的。新做的东西直接用原有的材质（L00、L01……）。'))}</p>
    <p><Btn className="get" disabled={busy} onClick={take}>{tr('下载现在的模型（.glb）')}</Btn><Btn className="get" onClick={() => copy(tell(place.name, id, { note: place.own ? '自己建的模型' : '' }, new URL(pageUrl(place.at), location.href).href), '已复制，粘贴给你用的 AI')}>{tr('不会 Blender：复制给 AI 的说明')}</Btn></p></details>;
}
function Stage({ s }) {
  const pick = !from && s.now, drag = f => e => { e.preventDefault(); f(e); }, on = pick ? { onDragOver: drag(() => S.set({ over: true })), onDragLeave: drag(() => S.set({ over: false })), onDrop: drag(e => { S.set({ over: false }); load(e.dataTransfer.files[0]); }) } : {}, n = s.seek.length;
  return <div id="stage" {...on}><canvas /><i /><b>{tr('现在的')}</b><b>{from ? tr('改过的') : tr('你的')}</b>
    <div className="seek">{s.seek.map((q, i) => <Btn key={i} aria-pressed={i === s.at} onClick={() => go2(i)}>{n > 1 ? tr`改动 ${away ? i + 1 : '一二三'[i]}` : tr('改动处')}</Btn>)}{n > 0 && <Btn aria-pressed={s.at === n} onClick={() => go2(n)}>{tr('全貌')}</Btn>}</div>
    {pick && <label id="pick" className={s.over ? 'over' : undefined} hidden={!!s.model}><span className="big">{tr('选文件')}</span><span>{tr`.glb 文件，最大 ${MAX} MB，贴图要打包在里面`}</span><span className="drop">{tr('也可以直接拖到这里')}</span><input type="file" accept=".glb" aria-label={tr('选改过的 .glb')} onChange={e => { load(e.target.files[0]); e.target.value = ''; }} /></label>}</div>;
}
function Plate() { const s = sign(); return <p className="plate">{s.bad ? tr('这里像是有邮箱、QQ 号或手机号，换成昵称') : s.name ? <>{tr('收下以后，卡片上会写：')}<b>{tr`${DID[S.get().did]}：${s.name}`}</b>{s.git ? tr('（点名字打开你的 GitHub）') : s.long && tr('（最多 20 个字，后面的去掉了）')}</> : tr('不写也能交，就是不署名。')}</p>; }
function Form({ s }) {
  const type = k => e => S.set({ [k]: e.target.value, ...!s.busy && { state: '' } });
  if (s.done) return <div className="done"><h2>{tr('交上去了')}</h2><p>{tr('维护的人看过、同意以后，才会换到地图上。')}{s.done.mine && tr`到时候这座的卡片上会写“${s.done.mine}”。`}</p><p>{tr('收没收下都不会另外通知。过几天回地图看看这一座，或者去 QQ 群问，报上地点的名字。')}</p><To href={place.at}>{tr('回到地图')}</To><QQ /></div>;
  return <><div className="signed"><p>{tr('这次是（会写在卡片上）')}</p><div className="kinds">{[['better', '优化'], ['fix', '修补'], ...place.own ? [['make', '整个重做']] : []].map(([k, n]) => <Btn key={k} aria-pressed={k === s.did} onClick={() => S.set({ did: k })}>{tr(n)}</Btn>)}</div><small>{tr('加东西、改得更像，选优化；补破洞、修歪的地方，选修补。')}</small></div>
    <label>{tr('改了哪里')}<input className="field what" maxLength={80} placeholder={tr('例如：仓库门口加了一盏路灯')} value={s.what} onChange={type('what')} /></label>
    <div className="signed"><label>{tr('署名（可以不写）')}<input className="field who" maxLength={60} placeholder={tr('昵称，或者 @GitHub 用户名')} value={s.who} onChange={type('who')} /></label><Plate /><small>{tr('会公开显示，不要写邮箱、手机号和 QQ 号。')}</small></div>
    <p><Btn className="big" disabled={s.busy} onClick={send}>{tr('提交')}</Btn></p><p className="warn state" role="status">{s.state}</p></>;
}
function Swap() {
  const s = useSyncExternalStore(S.on, S.get);
  return <><Back href={place.at}>{tr('回到地图')}</Back><h1>{place.name}</h1>{from ? <p className="note">{tr('左边是地图上现在的，右边是改过的。拖动转动，两边一起转。')}</p> : <><p className="lead">{tr('把改好的模型交上来，收下以后，这座的卡片上会写你的名字。')}</p><Own now={s.now} /></>}<Stage s={s} />
    {!from && s.now && <>{!s.done && <><p className="warn tip" role="status">{s.tip}</p><Btn className="again" hidden={!s.model} disabled={s.busy} onClick={() => box('#pick input').click()}>{tr('换一个文件')}</Btn></>}<p className="warn" role="status">{s.shut && <>{tr(s.shut)}<QQ /></>}</p></>}
    <div className="form" hidden={!from && !!s.now && (!s.model || !s.open)}>{from ? s.note : s.now && <Form s={s} />}</div></>;
}

if (!place) mount(main).draw(<><h1>{tr('换模型')}</h1><p className="intro">{tr('没找到这座模型。从地图上打开一个地点，在卡片里点“上传模型”进来。')}</p><Back href={BASE + 'map/'}>{tr('去地图')}</Back></>);
else {
  document.title = tr`换模型：${place.name}`; mount(main).draw(<Swap />); view = viewer(box('#stage'), box('canvas')); view.far(); const now = await current(BASE + 'lm/', id); view.set(0, now); put({ now }); got();
  if (from) {
    const m = /^([\w-]+)\/([\w.-]+)@([0-9a-f]{7,40})$/.exec(from), l = /^upload:([\w.-]+)$/.exec(from);
    try { if (!m && !l) throw Error('网址不对'); const o = await current(l ? `${API}files/${l[1]}/` : `https://raw.githubusercontent.com/${m[1]}/${m[2]}/${m[3]}/public/lm/`, id); view.set(1, o); show(o); put({ note: <p className="note">{tr`三角形 ${count(now.userData.tris)} → ${count(o.userData.tris)}`}</p> }); }
    catch { put({ note: <p className="warn">{tr('改过的模型没下来。链接可能过期了，或者网络不通。')}</p> }); }
  } else { ask(); addEventListener('online', () => { if (!S.get().open) ask(); }); addEventListener('beforeunload', e => { if (S.get().busy) e.preventDefault(); }); }
  window.swap = { cam: view.cam, ctl: view.ctl, draw: view.draw };
}
document.documentElement.dataset.ready = '';

// 关卡里的按钮、提示和面板写什么，用 React 写：操作说明、画质、自定义键位、拍照、剧情小卡、各种提示。什么时候出现、点了怎么走在 roam.mjs、tune.mjs、layout.mjs、photo.mjs、story.mjs、tilt.mjs。
// 摇杆、升降键、浮着的标记、下载进度跟着手指或每一帧变，不在这里，还是直接写网页元素。
import { useEffect, useState } from 'react';
import { tr } from '../shared/shell.mjs';
import { LEVEL } from '../shared/keys.mjs';
import { Btn, Icon } from '../shared/ui.jsx';
import { KeyList, Read } from '../shared/parts.jsx';
import { ITEMS, RANGE } from './quality.mjs';
import { OUTLINE } from './view.mjs';

// 提示里的字：每一段是 [图标, 字]，small 是后面的小字
export const Say = ({ parts, small }) => <>{parts.map(([i, t], k) => <span key={k}>{i && <Icon name={i} />}{tr(t)}</span>)}{small && <small>{small}</small>}</>;
export const Big = ({ sign, text, small }) => <><Icon name={sign} /><span>{tr(text)}</span>{small != null && <small>{small}</small>}</>;
export const Gauge = ({ sign, text }) => <>{sign && <Icon name={sign} />}<b>{tr(text)}</b></>;
export const Tilt = ({ turn, never }) => { const say = <><Icon name="device-rotate" />{tr('旋转屏幕，获得最佳体验')}</>; return <>{turn ? <Btn className="dv-tilt-go" onClick={turn}>{say}</Btn> : <span className="dv-tilt-go">{say}</span>}<Btn className="dv-tilt-x" label={tr('关掉')} onClick={never}><Icon name="x" /></Btn></>; };

// 操作说明。tale 是剧情点开着没有，这里没有剧情点就是 null；reversed 是滑动方向反过来了没有
export function Keys({ touch, tale, reversed, act }) {
  const Row = ({ name, run, children }) => <Btn className={'dv-switch' + name} onClick={run}>{children}</Btn>;
  return <><h2>{tr('操作说明')}</h2><Btn className="x" label={tr('关掉操作说明')} onClick={act.close}><Icon name="x" /></Btn>
    <div className="list"><KeyList rows={LEVEL[touch ? 'touch' : 'pc']} />{tale != null && <Row name="" run={act.tale}>{tale ? tr('隐藏剧情点') : tr('显示剧情点')}</Row>}{touch && <><Row name=" dv-flip" run={act.flip}>{reversed ? tr('滑动方向：反向') : tr('滑动方向：正常')}</Row><Row name=" dv-keys" run={act.fit}>{tr('自定义键位')}</Row></>}<Row name=" dv-again" run={act.again}>{tr('重看引导')}</Row></div>
    <p className="invite">{tr('想改这座地标，回地图点它的卡片，选“上传模型”。收下以后，卡片上会写你的名字。')}</p></>;
}

// 剧情小卡
export const Tale = ({ t }) => <><small>{tr(t.eye)}</small><b>{tr(t.title)}</b>{t.text && <p>{tr(t.text)}</p>}{(t.lines || []).map(([who, say], i) => <p key={i}><i>{tr(who)}</i>{tr(say)}</p>)}{t.node && <Read className="dv-read" n={t.node}><span>{tr('去读这一章的剧情')}</span><kbd>R</kbd></Read>}</>;

// 走近可开关门或升降台时的非侵入式交互提示
export const Door = ({ open, touch, lift }) => {
  const sign = lift ? (open ? 'caret-double-down' : 'caret-double-up') : (open ? 'lock-simple' : 'lock-simple-open');
  const label = lift ? (open ? '复位升降台' : '启动升降台') : (open ? '关门' : '开门');
  return <>{!touch && <kbd>F</kbd>}<Icon name={sign} /><b>{tr(label)}</b></>;
};
// 飞行时的顶部状态与穿墙开关胶囊
export const Ghost = ({ on, touch }) => <><Icon name="bird" /><b>{tr(on ? '穿墙飞行中' : '飞行中')}</b><em>{!touch && <kbd>G</kbd>}{tr(on ? '关闭穿墙' : '穿墙')}</em></>;

// 拍照底下那条
export const PhotoBar = ({ close, snap, onInput }) => <><Btn className="dv-close" label={tr('退出拍照')} onClick={close}><Icon name="x" /></Btn><label><Icon name="minus" /><input type="range" min={0} max={1} step={.001} defaultValue={0} aria-label={tr('远近')} onInput={onInput} /><Icon name="plus" /></label>
  <Btn className="dv-shut" label={tr('拍一张')} onClick={snap}><svg className="shape" viewBox="0 0 100 100" aria-hidden="true"><path d={OUTLINE} /></svg><Icon name="camera" /></Btn></>;

// 自定义键位那条：less、more 能不能再小、再大
export const FitBar = ({ less, more, size, back, close }) => <><p>{tr('拖动按键换位置，点一下选中，再调大小')}</p><div><Btn label={tr('调小')} disabled={!less} onClick={() => size(-1)}><Icon name="minus" /></Btn><Btn label={tr('调大')} disabled={!more} onClick={() => size(1)}><Icon name="plus" /></Btn><Btn onClick={back}>{tr('恢复默认')}</Btn><Btn className="dv-fitok" onClick={close}>{tr('完成')}</Btn></div></>;

// 画质面板
const TIER = { auto: ['自动', '照这台设备来。太卡会自己降一点，稳住了再升回去'], smooth: ['流畅', '画面软一点，省电、少发热'], clear: ['清晰', '细节都在，转动时也稳'], max: ['极致', '全部拉满，很费显卡，手机会发热'], own: ['自定义', ''] };
const ITEM = { scale: ['精细度', '一个画面画多少个点。调高更细，最费显卡'], aa: ['抗锯齿', '多帧最稳，转动时细边和小灯不闪；单帧省一点'], sharp: ['锐化', '细节更分明。太高会显得生硬'], tex: ['贴图', '斜着看地面和墙时清不清楚'], mirror: ['倒影', '水面和地面照出来的东西'], fps: ['帧率', '限低一点省电，不限最顺'], view: ['视野', '一眼能看多宽。容易晕的可以调大一点'], drop: ['太卡时', '画不动时自己降一点，好了再升回去'] };
const SAY = { aa: { none: '关', fxaa: '单帧', taa: '多帧' }, tex: { 2: '普通', 8: '高', 16: '最高' }, mirror: { 0: '关', 1: '普通', 2: '高' }, fps: { 30: '30', 60: '60', 0: '不限' }, drop: { false: '不降', true: '自动降' } };
const Cells = ({ list, now, name, pick, off }) => list.map(v => <Btn key={v} aria-pressed={v === now} disabled={off} onClick={() => pick(v)}>{tr(name(v))}</Btn>);
// 每半秒看一次现在多少帧
function Rate({ Q }) { const [n, put] = useState(Q.fps); useEffect(() => { const t = setInterval(() => put(Q.fps), 500); return () => clearInterval(t); }, []); return <small className="dv-rate">{n ? tr`${n} 帧` : ''}</small>; }
function Slider({ k, name, top, now, off, change }) {
  const [lo, , step] = ITEMS[k], [v, put] = useState(Math.min(now, top)), say = v + (k === 'view' ? '°' : k === 'scale' ? '%' : '');
  return <><b>{name}</b><output>{say}</output><input type="range" min={lo} max={top} step={step} value={v} disabled={off} aria-label={name} aria-valuetext={say} style={{ '--at': (v - lo) / (top - lo) * 100 + '%' }} onChange={e => { put(+e.target.value); change(k, +e.target.value); }} /></>;
}
// at 是正在调的那一项；fresh 变了，拉条就照现在的值重来；hold 是“按住看原来的”要接的那几下
export function Tune({ Q, at, fresh, held, hold, pick, turn, change, slide, back, close }) {
  const t = Q.tier, own = t === 'own', now = Q.now, [name, note] = ITEM[at], flat = at === 'mirror' && !Q.hasMirror, off = at === 'sharp' && now.aa !== 'taa';
  return <><div className="dv-top"><div className="seg"><Cells list={Object.keys(TIER)} now={t} name={v => TIER[v][0]} pick={pick} /></div><Rate Q={Q} /><Btn className="x" label={tr('关掉画质')} onClick={close}><Icon name="x" /></Btn></div>
    <div className="dv-mid"><div className="dv-what"><div className="dv-item" hidden={!own}>{own && (RANGE.has(at) ? <Slider key={at + fresh} k={at} name={tr(name)} top={at === 'scale' ? Q.most : ITEMS[at][1]} now={now[at]} off={off} change={slide} /> : <><b>{tr(name)}</b><div className="seg"><Cells key={at} list={ITEMS[at]} now={now[at]} name={v => SAY[at][v]} pick={v => change(at, v)} off={flat} /></div></>)}</div>
      <p className="dv-why">{tr(!own ? TIER[t][1] : flat ? '这里没有会照出倒影的地方' : off ? '要先把抗锯齿设成多帧' : note)}</p></div><Btn className={held ? 'dv-old on' : 'dv-old'} {...hold}>{tr('按住看原来的')}</Btn></div>
    <div className="dv-tabs" hidden={!own}>{own && <><Cells list={Object.keys(ITEM)} now={at} name={k => ITEM[k][0]} pick={turn} /><Btn className="dv-reset" onClick={back}>{tr('恢复默认')}</Btn></>}</div></>;
}

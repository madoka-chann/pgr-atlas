// 首页“走进战双的关卡”那张卡片：图、地名和链接一起在几处能走进去的关卡之间轮换。
// 图到要换的时候才下载，下好了才换；网断了就停在原来那张。
import { useEffect, useRef, useState } from 'react';
import { tr } from './shared/shell.mjs';
import { Btn, Icon } from './shared/ui.jsx';
import { Pic, To } from './shared/parts.jsx';
import { WALKS } from './walks-list.mjs';
const STAY = 6000; // 一处停多久，毫秒
const src = w => `${BASE}looks/in-${w[0]}.webp`;

// 首页最大的两张卡片。shot 是图，open 是底下那行，children 接在链接后面
export const Lead = ({ to, sign, title, text, shot, open, children, box, swipe, ...rest }) => <div className="tile" ref={box} {...rest}><To className="to" href={to}><div className="shot" {...swipe}>{shot}</div><div><h2><Icon name={sign} />{title}</h2><p>{text}</p>{open}</div></To>{children}</div>;

export function Walks({ title, text }) {
  const [now, put] = useState(WALKS[0]), [pics, show] = useState([WALKS[0]]), [stop, setStop] = useState(() => matchMedia('(prefers-reduced-motion:reduce)').matches || !!navigator.connection?.saveData), [live, setLive] = useState('polite');
  const box = useRef(null), at = useRef({ over: false, seen: false, timer: 0, turn: 0 }).current; Object.assign(at, { now, stop });
  const free = () => !at.stop && !at.over && at.seen && !document.hidden && !box.current?.querySelector(':focus-visible');
  const wait = () => { clearTimeout(at.timer); const on = free(); setLive(on ? 'off' : 'polite'); if (on) at.timer = setTimeout(() => go(1, true), STAY); };
  const go = async (step, auto) => { const my = ++at.turn, w = WALKS[(WALKS.indexOf(at.now) + step + WALKS.length) % WALKS.length], i = new Image(); clearTimeout(at.timer); i.src = src(w);
    const ok = await i.decode().then(() => true, () => false); if (my !== at.turn) return; if (auto && (!ok || !free())) return wait(); // 等图的时候鼠标移上来了，就先不换
    at.now = w; put(w); show(l => ok ? [...l.filter(o => o !== w), w] : []); if (ok) setTimeout(() => show(l => l.at(-1) === w ? [w] : l), 700); wait(); };
  useEffect(() => { wait(); }, [stop]);
  useEffect(() => { const calm = matchMedia('(prefers-reduced-motion:reduce)'), turned = () => setStop(calm.matches), eye = new IntersectionObserver(e => { at.seen = e.at(-1).isIntersecting; wait(); }, { threshold: .4 });
    document.addEventListener('visibilitychange', wait); calm.addEventListener('change', turned); eye.observe(box.current); return () => { document.removeEventListener('visibilitychange', wait); calm.removeEventListener('change', turned); eye.disconnect(); clearTimeout(at.timer); }; }, []);
  // 手机上左右划图也能换
  const swipe = { onTouchStart(e) { at.x = e.touches[0].clientX; at.y = e.touches[0].clientY; }, onTouchEnd(e) { const t = e.changedTouches[0], dx = t.clientX - at.x; if (Math.abs(dx) > 40 && Math.abs(dx) > 2 * Math.abs(t.clientY - at.y)) { e.preventDefault(); go(dx < 0 ? 1 : -1); } } };
  // 几个名字叠在同一格里，只露出一个：长短不一也不会把下面的内容顶上顶下
  const names = <span className="opens" aria-live={live}>{WALKS.map(w => <span key={w[0]} className={w === now ? 'open' : 'open off'}>{tr`去${w[1]}走走`}<Icon name="arrow-right" /></span>)}</span>;
  return <Lead to={`${BASE}${now[2]}/#in-${now[0]}`} sign="person-simple-walk" title={title} text={text} box={box} swipe={swipe} shot={pics.map(w => <Pic key={w[0]} src={src(w)} loading={undefined} />)} open={names}
    onPointerEnter={e => { if (e.pointerType === 'mouse') { at.over = true; wait(); } }} onPointerLeave={() => { at.over = false; wait(); }} onFocus={wait} onBlur={() => setTimeout(wait)}>
    <span className="turns"><Btn label={tr('上一站')} onClick={() => go(-1)}><Icon name="caret-left" /></Btn><Btn label={stop ? tr('自动播放') : tr('暂停')} onClick={() => setStop(!stop)}><Icon name={stop ? 'play' : 'pause'} /></Btn><Btn label={tr('下一站')} onClick={() => go(1)}><Icon name="caret-right" /></Btn></span></Lead>;
}

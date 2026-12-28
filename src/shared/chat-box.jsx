// 聊天框的样子，用 React 写。收发和断线重连在 chat-room.mjs，这里只照着它的状态画。样式在 chat.css。
// 别人写的字一律当文字放上去，不认链接，也不认格式。
import { memo, useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from 'react';
import { el, tr, input, TAGS, lang } from './shell.mjs';
import { KEEPER, LONG, NAME } from './chat-rules.mjs';
import { enter, same } from './chat-room.mjs';
import { Btn, Icon, mount } from './ui.jsx';

const GAP = 6e5, raw = s => ({ toString: () => s }); // 隔了十分钟写一次时间
const clock = t => { const d = new Date(t), today = d.toDateString() === new Date().toDateString(); return d.toLocaleString(TAGS[lang], { ...!today && { month: 'numeric', day: 'numeric' }, hour: '2-digit', minute: '2-digit', hour12: false }); };

const Line = memo(({ m, time, follows, boss, room }) => <>
  {time && <time>{clock(m.t)}</time>}
  <div className={['msg', m.mine && 'mine', m.who === KEEPER && 'boss', follows && 'same'].filter(Boolean).join(' ')}>
    <b>{m.who === KEEPER ? tr(KEEPER) : m.who}</b><p>{m.text}</p>
    {boss && <>
      <Btn className="act" label={tr('删掉这句')} onClick={() => room.remove(m)}><Icon name="trash" /></Btn>
      <Btn className="act" label={tr('请出去，不让再来')} onClick={() => room.ban(m)}><Icon name="prohibit" /></Btn>
    </>}
  </div>
</>);

function Words({ room, list, more, boss, link, shown, note }) {
  const box = useRef(null), was = useRef({ height: 0, view: 0, first: '', last: '', boss: false });
  // 停在底下的跟着往下，底下冒出提示条时也不挡住最新一句；往上翻着看的不动；上面接上以前的，看的地方也不动
  useLayoutEffect(() => { const e = box.current, o = was.current, last = list.at(-1), low = o.height - e.scrollTop - o.view < 60;
    if (low || boss !== o.boss || last?.mine && last.id !== o.last) e.scrollTop = e.scrollHeight;
    else if (list[0]?.id !== o.first && last?.id === o.last) e.scrollTop += e.scrollHeight - o.height;
    was.current = { height: e.scrollHeight, view: e.clientHeight, first: list[0]?.id, last: last?.id, boss }; }, [list, more, boss, link, note]);
  useEffect(() => { if (!shown) return; const id = requestAnimationFrame(() => { const e = box.current; e.scrollTop = e.scrollHeight; Object.assign(was.current, { height: e.scrollHeight, view: e.clientHeight }); }); return () => cancelAnimationFrame(id); }, [shown]);
  return <div className="msgs" role="log" tabIndex={0} aria-label={tr('大家说的话')} ref={box} onScroll={e => { if (e.currentTarget.scrollTop < 40) room.older(); }}>
    {!more && (list.length > 0 || link === 'on') && <p className="hint">{list.length ? tr('聊天记录留 30 天，谁都能看到') : tr('还没有人说话，来开个头吧。聊天记录留 30 天，谁都能看到')}</p>}
    {list.map((m, i) => { const p = list[i - 1], time = !p || m.t - p.t > GAP; return <Line key={m.id} m={m} time={time} follows={!time && same(p, m)} boss={boss} room={room} />; })}
  </div>;
}

function Naming({ room, name, done }) {
  const field = useRef(null); useEffect(() => { field.current.focus(); field.current.select(); }, []);
  return <form className="naming" onSubmit={e => { e.preventDefault(); if (room.rename(field.current.value)) done(); }}>
    <input type="text" ref={field} defaultValue={name} maxLength={NAME} autoComplete="off" enterKeyHint="done" aria-label={tr('你的名字')} /><button type="submit">{tr('好')}</button>
  </form>;
}

function Chat({ room, close, shown, quiet }) {
  const { name, note, count, ...now } = useSyncExternalStore(room.on, room.get), [naming, setNaming] = useState(false), field = useRef(null), who = useRef(null);
  useEffect(() => setNaming(false), [name]); // 名字换成了
  useEffect(() => { if (!shown) { if (document.activeElement?.closest('.chat-box')) document.activeElement.blur(); return; }
    room.howMany(); const t = setInterval(() => { if (!document.hidden) room.howMany(); }, 6e4), id = requestAnimationFrame(() => { if (!quiet && input.mouse) field.current.focus(); }); return () => { clearInterval(t); cancelAnimationFrame(id); }; }, [shown]);
  // 在框里打字，地图和别的快捷键不跟着动；Esc 先收起改名，再收起整个框
  const key = e => { e.stopPropagation(); if (e.key !== 'Escape' || e.nativeEvent.isComposing) return; e.preventDefault(); if (naming) { setNaming(false); who.current.focus(); } else close(); };
  return <div style={{ display: 'contents' }} onKeyDown={key}>
    <header><h2>{tr('聊天')}</h2><small>{count}</small><Btn className="x" label={tr('收起')} onClick={close}><Icon name="x" /></Btn></header>
    <Words room={room} shown={shown} note={note} {...now} />
    <p className="state" role="status" hidden={!note}>{note?.text}{note?.retry && <Btn className="again" label={tr('马上重试')} onClick={room.again}>{tr('马上重试')}</Btn>}</p>
    {naming && <Naming room={room} name={name} done={() => setNaming(false)} />}
    <p className="me"><Btn className="who" label={tr('改名字')} ref={who} onClick={() => setNaming(!naming)}>{tr`你是 ${raw(name)}，点这里改名`}</Btn></p>
    <form className="say" onSubmit={e => { e.preventDefault(); if (room.tell(field.current.value)) field.current.value = ''; }}>
      <input type="text" ref={field} maxLength={LONG} autoComplete="off" enterKeyHint="send" placeholder={tr('随便聊聊')} aria-label={tr('随便聊聊')} />
      <button type="submit" className="send" title={tr('发送')} aria-label={tr('发送')}><Icon name="paper-plane-tilt" /></button>
    </form>
  </div>;
}

export function make(root, { close, news }) {
  const box = el('section', 'sheet chat-box'), room = enter({ news }), page = mount(box); box.setAttribute('aria-label', tr('聊天')); root.prepend(box);
  let shown = false; const draw = quiet => page.draw(<Chat room={room} close={close} shown={shown} quiet={quiet} />);
  // 手机上弹出键盘时，框缩到键盘上面
  const vv = window.visualViewport, fit = () => { const k = vv ? Math.max(0, innerHeight - vv.height - vv.offsetTop) : 0; root.classList.toggle('keys', k > 120); root.style.setProperty('--keys', k + 'px'); root.style.setProperty('--room', (vv?.height ?? innerHeight) + 'px'); const list = box.querySelector('.msgs'); if (shown && list) list.scrollTop = list.scrollHeight; }; vv?.addEventListener('resize', fit); fit();
  return { show(v, quiet) { shown = v; draw(quiet); } };
}

// 用 React 写的界面共用的零件：图标、按钮、去别的网站的链接、弹窗。样子和 shell.css 里的一样，新的一块先用这里的，不另写。
// 字要自己写成 {tr('…')}，这里不替人翻译。
// 收发和状态放在旁边的 .mjs，.jsx 只照着画，例子是 chat-room.mjs 和 chat-box.jsx。跟着镜头每一帧动的（地名、头像、字幕、摇杆）不用 React。
import { memo, useLayoutEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import { icon, pageUrl, tr } from './shell.mjs';

// name 是图标的名字；art 是现成的图形，给不在图标表里的用
export const Icon = memo(({ name, art }) => <svg viewBox="0 0 256 256" fill="currentColor" aria-hidden="true" dangerouslySetInnerHTML={{ __html: art || icon(name).innerHTML }} />);
export const Btn = ({ label, children, ...rest }) => <button type="button" title={label} aria-label={label} {...rest}>{children}</button>;
// 新标签页打开，不告诉对方从哪里来，和 shell.mjs 的 off 一样
export const Off = ({ href, children, ...rest }) => <a href={pageUrl(href)} target="_blank" rel="noreferrer" {...rest}>{children}</a>;

// 盖在整页上的弹窗。点关闭、点外面、按 Esc 都能关，关完焦点自己回到原来的地方；done 是关掉以后做什么
export function Dialog({ className = '', label, done, children, ...rest }) {
  const box = useRef(null), out = useRef(false);
  useLayoutEffect(() => { box.current.showModal(); box.current.focus(); /* 不然关闭键一出来就带着框 */ }, []);
  const stop = e => e.stopPropagation(); // 后面的地图也听键盘和滚轮，开着时不传过去
  return <dialog className={'sheet ' + className} aria-label={label} tabIndex={-1} ref={box} onClose={done} onKeyDown={stop} onWheel={stop}
    onPointerDown={e => { out.current = e.target === box.current; }} onClick={e => { if (out.current && e.target === box.current) box.current.close(); }} {...rest}>
    {children}<Btn className="x" label={tr('关闭')} onClick={() => box.current.close()}><Icon name="x" /></Btn>
  </dialog>;
}

// 把一块界面画到 box 里。draw 画完才返回，外面的代码接着就能找到画出来的东西
export function mount(box) { const react = createRoot(box); return { draw(node) { flushSync(() => react.render(node)); }, end() { react.unmount(); } }; }

// 几个选一个的切换条，里面放按钮，选中的写 aria-pressed
export const Seg = ({ children }) => <div className="seg">{children}</div>;
// 界面以外也要改的状态：set 改几项，画着它的地方自己跟着变（useSyncExternalStore）
export function store(now) { const run = new Set(); return { get: () => now, set(more) { now = { ...now, ...more }; for (const f of run) f(); }, on(f) { run.add(f); return () => run.delete(f); } }; }

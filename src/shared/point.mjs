// 指引：让真正的按键自己亮、自己演示一遍，旁边一句短话。地图的引导、关卡里的引导、指着“设置”的那一句都用它，别处要指按钮也用它。
//   两种形态：给了 next 时带“下一步/完成”和“跳过”（地图、设置指引用）；不给 next 时是关卡内“边做边学”HUD，带键帽、实时进度条与“跳过”，做到后打勾自动切下一步。
//   要指的元素写上 data-guide="名字"，这里只记名字，不记坐标：每帧现找一次，量它真正在哪、多大，所以换了位置、自定义过键位、转了屏幕、重画过都对得上。做法和 Floating UI 的逐帧 autoUpdate、flip、shift 一样。
//   短话先放上方，放不下或者会挡住 walls 里的东西，就换下方、左边、右边；左右超出屏幕的往里收。
//   show 里写 under: true 就先试下方，再试上方、左边、右边；dodge() 返回一个框，短话也不压它。指着地图上的地点时用，名字常在上方
//   样子在 map.css 的 .dv-say、.dv-finger、[data-show]：push 推摇杆，tap 点一下，twice 连点两下，hold 按住，swipe 在画面空着的地方滑，不写就只说话。
//   box：装它的层；walls：不能挡住的（选择器）；edge()：能放字的范围 { left, right }；area()：没有要指的元素时，画面上哪一块空着；miss(to)：要指的不在屏幕上，每帧叫一次
//   ring：按钮外面亮一圈，给按钮自己不会演的地方用；modal：提示在的时候别处都点不动，键盘也只管这两个按钮
//   用法：const p = point({ box }); p.show({ to: 'gear', short: '点这里', count: '1/3', next, skip }); 每帧叫 p.frame()，收起用 p.hide()。没在指的时候 frame 什么也不量
import { el, icon, tr } from '../shared/shell.mjs';
const GAP = 8, SOON = 350, clamp = (v, a, b) => Math.max(a, Math.min(b, v)); // SOON：刚换上来这么多毫秒里，再按“下一步”不算，免得连点时一口气跳过好几步
export function point({ box, walls = '', edge = () => null, area = () => null, miss = () => {}, ring: rung = false, modal = false }) {
  const say = el('div', 'dv-say'), ring = rung && el('i', 'dv-round'), wall = modal && el('div', 'dv-wall'), dot = el('div', 'dv-finger', el('i'), el('b')), at = n => `[data-guide="${n}"]`; let now = null, aim = null, back = null, since = 0, progBar = null; say.setAttribute('role', modal ? 'dialog' : 'status'); if (modal) say.setAttribute('aria-modal', 'true'); dot.setAttribute('aria-hidden', 'true'); say.hidden = dot.hidden = true; for (const e of [wall, ring]) if (e) { e.hidden = true; box.append(e); } box.append(dot, say);
  const rect = e => { const r = e?.checkVisibility({ visibilityProperty: true }) ? e.getBoundingClientRect() : null; return r?.width ? r : null; }, set = (e, k, v) => { if (e.style[k] !== v) e.style[k] = v; };
  // 同一种东西有好几个时（剧情点），指离画面正中最近的那个
  const find = s => { const all = [...box.querySelectorAll(at(s))].map(e => [e, rect(e)]).filter(([, r]) => r && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight), far = ([, r]) => Math.abs(r.left + r.right - innerWidth); return all.sort((a, b) => far(a) - far(b))[0]; };
  const press = (name, c, f, key) => { const b = el('button', c, name); b.type = 'button'; if (key) b.append(el('kbd', '', key)); b.addEventListener('click', f); return b; };
  const clear = () => { aim?.classList.remove('dv-aim'); aim = null; }, keys = e => { if (P.up) P.key(e); };
  const cover = v => { if (!modal) return; wall.hidden = !v; if (v && !say.contains(document.activeElement)) { back ||= document.activeElement; say.querySelector('.dv-next')?.focus({ preventScroll: true }); } };
  const P = {
    get on() { return !!now; }, get up() { return !!now && !say.hidden; }, // on：轮到它说；up：真的在屏幕上
    // to：指着谁（data-guide 的名字），空的就是画面本身，画布上的东西给一个返回框的函数；spot：不指东西，放中间 mid 或底下 low；or：要指的不在屏幕上时放哪；act：怎么演；sign：短话前面的图标
    // short：短话，两句的跟着动作轮流出；note：底下一行小字；count：第几步；last：最后一步；enter：按钮上写出 Enter；next、skip：两个按钮做什么（不给 next 则为边做边学 HUD 模式）；caps：键帽数组；bar：是否显示实时进度条
    show({ to, spot = '', or = '', act, sign, short, note = '', count = '', last = false, enter = false, next, skip, caps = null, bar = false, under = false, dodge = null }) { clear(); now = { to, spot, or, under, dodge, next, skip }; since = performance.now(); say.classList.remove('dv-ok', 'dv-nudge', 'dv-active'); say.classList.toggle('dv-act', !next);
      const text = el('div', 'dv-text', ...[short].flat().map(t => el('span', '', tr(t))), note && el('small', '', note));
      const keyRow = caps?.length ? el('div', 'dv-caps', ...caps.map(k => el('kbd', k.startsWith('×') ? 'dv-mul' : 'dv-cap', k))) : null;
      const foot = next ? el('div', 'dv-steps', el('small', '', count), press('跳过', 'dv-skip', () => P.skip()), press(last ? '完成' : '下一步', 'dv-next', () => P.next(), enter && 'Enter'))
        : (count || skip) ? el('div', 'dv-steps dv-lite', count && el('small', '', count), skip && press('跳过', 'dv-skip', () => P.skip())) : null;
      progBar = bar ? el('div', 'dv-prog') : null; if (progBar) { progBar.setAttribute('role', 'progressbar'); progBar.setAttribute('aria-valuemin', '0'); progBar.setAttribute('aria-valuemax', '100'); progBar.setAttribute('aria-valuenow', '0'); progBar.style.setProperty('--p', '0'); }
      say.replaceChildren(...sign ? [icon(sign)] : [], text, ...keyRow ? [keyRow] : [], ...foot ? [foot] : [], ...progBar ? [progBar] : []); if (modal) say.setAttribute('aria-label', text.textContent);
      act ? box.dataset.show = act : delete box.dataset.show; P.frame(); if (P.up) cover(true); },
    // 实时按住/动作充能进度（0..1，非倒计时），active 为当前是否正在按着对应键
    prog(v, active = false) { if (!now || say.classList.contains('dv-ok')) return; const p = clamp(v, 0, 1); say.classList.toggle('dv-active', !!active); if (progBar) { progBar.style.setProperty('--p', p.toFixed(3)); progBar.setAttribute('aria-valuenow', String(Math.round(p * 100))); } },
    // 做到了：打个勾，不演了。text：换成的话
    ok(text) { if (!now || say.classList.contains('dv-ok')) return; say.classList.remove('dv-active'); say.classList.add('dv-ok'); if (progBar) { progBar.style.setProperty('--p', '1'); progBar.setAttribute('aria-valuenow', '100'); } if (say.firstChild?.matches('svg')) say.firstChild.remove(); say.prepend(icon('check')); if (text) say.querySelector('.dv-text').replaceChildren(el('span', '', tr(text))); delete box.dataset.show; },
    next() { if (P.up && performance.now() - since > SOON) now.next?.(); }, skip() { if (now) now.skip?.(); },
    // 点了别处、按了不管用的键：闪一下，让人看见按钮在这里
    nudge() { say.classList.remove('dv-nudge'); void say.offsetWidth; say.classList.add('dv-nudge'); },
    // modal 时键盘都归这里：Enter 下一步，Esc 跳过，Tab 在两个按钮之间走。浏览器自己的组合键照常
    key(e) { if (e.ctrlKey || e.metaKey || e.altKey || /^F\d+$/.test(e.key)) return; e.stopImmediatePropagation(); say.classList.add('dv-keys'); /* 用键盘的才圈出现在在哪个按钮上 */ const on = document.activeElement, mine = say.contains(on) && on.matches('button'); if (mine && !e.repeat && (e.key === 'Enter' || e.key === ' ')) return; e.preventDefault();
      if (e.key === 'Tab') say.querySelector(on?.matches('.dv-next') ? '.dv-skip' : '.dv-next')?.focus(); else if (e.repeat) return; else if (e.key === 'Escape') P.skip(); else if (e.key === 'Enter') P.next(); else if (!/^(Shift|CapsLock)$/.test(e.key)) P.nudge(); },
    hide() { if (!now) return; now = null; progBar = null; clear(); delete box.dataset.show; say.classList.remove('dv-active'); say.hidden = dot.hidden = true; if (ring) ring.hidden = true; cover(false); const b = back; back = null; if (b?.isConnected && b !== document.body) b.focus({ preventScroll: true }); },
    frame() { if (!now) return; const got = typeof now.to === 'function' ? [null, now.to()] : now.to ? find(now.to) : [null, area()], [e, r] = got || [], spot = now.spot || (!r ? now.or : ''); say.classList.toggle('dv-center', spot === 'mid'); say.classList.toggle('dv-low', spot === 'low'); if (spot) { clear(); say.hidden = false; dot.hidden = true; if (ring) ring.hidden = true; if (say.style.transform) say.style.transform = ''; return; }
      say.hidden = !r; dot.hidden = !r || box.dataset.show === 'push'; /* 推摇杆的手指画在圆钮上，跟着它走 */ if (e !== aim) { clear(); if (e?.matches('button')) (aim = e).classList.add('dv-aim'); } if (ring) ring.hidden = !r; if (modal) cover(!!r); if (!r) return miss(now.to); if (ring) { set(ring, 'transform', `translate(${(r.left - 4).toFixed(1)}px,${(r.top - 4).toFixed(1)}px)`); set(ring, 'width', (r.width + 8).toFixed(1) + 'px'); set(ring, 'height', (r.height + 8).toFixed(1) + 'px'); }
      // 横着时两个键是一整个斜着切开的，手指要点在自己那一半的正中
      const cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2, half = e?.closest('.lift.cut') ? (e.matches('.hop') ? .16 : -.16) * r.width : 0; if (!dot.hidden) { set(dot, 'transform', `translate(${(cx + half).toFixed(1)}px,${(cy - half).toFixed(1)}px)`); dot.style.setProperty('--w', (r.width * (half ? .6 : 1)).toFixed(1) + 'px'); }
      // 短话的四个位置，挑第一个谁也不挡的
      const w = say.offsetWidth, h = say.offsetHeight, lim = edge(), x0 = lim?.left ?? 12, x1 = Math.max(x0 + w, lim?.right ?? innerWidth - 12) - w, y0 = 12, y1 = innerHeight - 12 - h, own = e?.closest('.lift.cut');
      const block = [r, now.dodge?.(), ...(walls ? [...box.querySelectorAll(walls)] : []).filter(o => o !== e && !(own && own.contains(o))).map(rect)].filter(Boolean), over = ([x, y], o) => Math.max(0, Math.min(x + w, o.right) - Math.max(x, o.left)) * Math.max(0, Math.min(y + h, o.bottom) - Math.max(y, o.top)), bad = s => block.reduce((n, o) => n + over(s, o), 0), into = ([x, y]) => [clamp(x, x0, x1), clamp(y, y0, y1)];
      // 四个方向先都试紧挨着的；都不行，再各自往外挪，越过所有挡着的，挑离得最近的
      const ways = [o => [cx - w / 2, o.top - GAP - h], o => [cx - w / 2, o.bottom + GAP], o => [o.left - GAP - w, cy - h / 2], o => [o.right + GAP, cy - h / 2]], spots = ways.map(f => into(f(r))), turn = now.under ? [1, 0, 2, 3] : [0, 1, 2, 3], far = ([x, y]) => Math.hypot(x + w / 2 - cx, y + h / 2 - cy);
      const past = (f, k) => { for (let o = r, n = 0; n < 5; n++) { const s = into(f(o)), hit = block.filter(q => over(s, q)); if (!hit.length) return s; o = hit.reduce((p, q) => [q.top < p.top, q.bottom > p.bottom, q.left < p.left, q.right > p.right][k] ? q : p); } return null; };
      // 也可以还贴着这一边，只沿着边滑开一点
      const slid = spots.flatMap((s, k) => block.filter(o => o !== r && over(s, o)).flatMap(o => k < 2 ? [[o.left - GAP - w, s[1]], [o.right + GAP, s[1]]] : [[s[0], o.top - GAP - h], [s[0], o.bottom + GAP]])).map(into).filter(s => !bad(s));
      const [x, y] = turn.map(i => spots[i]).find(s => !bad(s)) || [...ways.map(past).filter(Boolean), ...slid].sort((s, t) => far(s) - far(t))[0] || spots.sort((s, t) => bad(s) - bad(t))[0]; set(say, 'transform', `translate(${Math.round(x)}px,${Math.round(y)}px)`); },
  };
  // 透明的一层挡在下面：点、拖、滚轮都落在它上面，地图收不到
  if (modal) { for (const n of ['pointerdown', 'wheel', 'touchstart', 'contextmenu']) wall.addEventListener(n, e => { if (e.cancelable) e.preventDefault(); P.nudge(); }, { passive: false }); addEventListener('keydown', keys, true); }
  return P;
}

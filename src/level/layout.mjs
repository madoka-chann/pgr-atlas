// 手机上自定义键位：从“操作”里打开，拖着换位置，点一下选中再调大小，能恢复默认。做法和手机版《我的世界》的自定义控件一样：每个键单独调，互相不能叠。
//   竖着拿是上下两个键，各调各的；横着拿是一个斜着切成两半的大按键，当成一个调。
//   只管右边这些。摇杆不用调：左边一大片，按在哪就出现在哪。
//   横屏和竖屏分开记，存在这台设备上。位置记的是键的正中占屏幕的几成，换了屏幕大小也不会跑到外面。
import { el, btn, icon } from '../shared/shell.mjs';
const KEY = 'pgr-level-keys', MIN = 56, MAX = 136, WIDEST = 200, STEP = 8, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
// keys：{ 名字: 按键 }；onset(v)：开了还是关了
export function layout({ ui, c, lift, keys, onset }) {
  let data = {}, on = false, pick = null, drag = null; try { data = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* 没存过，或者存坏了，用默认 */ }
  // 横着时 both 是两半叠在一起的整个按键，竖着时一个键一份
  const flat = () => c.clientWidth > c.clientHeight, way = () => flat() ? 'wide' : 'tall', all = Object.values(keys), parts = () => flat() ? { both: all } : Object.fromEntries(Object.entries(keys).map(([n, b]) => [n, [b]])), of = b => Object.values(parts()).find(g => g.includes(b)), least = () => flat() ? MIN * 2 : MIN, most = () => flat() ? WIDEST : MAX;
  const box = ([b]) => { const w = b.offsetWidth, r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, k: w }; };
  const good = v => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite), save = () => { try { Object.keys(data).length ? localStorage.setItem(KEY, JSON.stringify(data)) : localStorage.removeItem(KEY); } catch { /* 存不了就只管这一次 */ } };
  const put = (g, x, y, k) => { for (const b of g) { b.style.setProperty('--k', k + 'px'); Object.assign(b.style, { position: 'fixed', left: x - k / 2 + 'px', top: y - k / 2 + 'px', right: 'auto', bottom: 'auto' }); } }, inside = (x, y, k) => [clamp(x, k / 2, c.clientWidth - k / 2), clamp(y, k / 2, c.clientHeight - k / 2)];
  // 两个键不能叠着，也不能盖住上面的按钮和这条工具栏
  const free = (g, x, y, k) => { const r = [x - k / 2, y - k / 2, x + k / 2, y + k / 2], hit = q => r[0] < q.right && r[2] > q.left && r[1] < q.bottom && r[3] > q.top; return ![...all.filter(o => !g.includes(o)), ...ui.querySelectorAll('.back, .corner'), bar].some(e => { const q = e.getBoundingClientRect(); return q.width && hit(q); }); };
  const less = btn('', '调小', () => size(-STEP), icon('minus')), more = btn('', '调大', () => size(STEP), icon('plus')), bar = el('div', 'dv-fitbar', el('p', '', '拖动按键换位置，点一下选中，再调大小'), el('div', '', less, more, btn('', '', () => { delete data[way()]; save(); L.apply(); }, '恢复默认'), btn('dv-fitok', '', () => L.set(false), '完成'))); bar.hidden = true; ui.append(bar);
  const mark = g => { pick = g; for (const o of all) o.classList.toggle('dv-pick', on && !!g?.includes(o)); const k = g ? g[0].offsetWidth : 0; less.disabled = k <= least(); more.disabled = k >= most(); };
  // 第一次动的时候，两个键的位置一起记下，不然没动过的那个会跟着默认的变
  const keep = () => { const w = c.clientWidth, h = c.clientHeight, d = {}, ps = parts(); for (const n in ps) { const q = box(ps[n]); d[n] = [q.x / w, q.y / h, q.k].map(v => +v.toFixed(4)); } data[way()] = d; save(); };
  // 放大时先往屏幕里让，放不下就不放大
  const size = d => { const q = box(pick), k = clamp(q.k + d, least(), most()); for (const [dx, dy] of [[0, 0], [0, -d / 2], [0, d / 2], [-d / 2, 0], [d / 2, 0]]) { const [x, y] = inside(q.x + dx, q.y + dy, k); if (d < 0 || free(pick, x, y, k)) { put(pick, x, y, k); keep(); break; } } mark(pick); };
  for (const b of all) {
    b.addEventListener('pointerdown', e => { if (!on || drag) return; const g = of(b), q = box(g); mark(g); drag = { id: e.pointerId, dx: q.x - e.clientX, dy: q.y - e.clientY, k: q.k, moved: false }; try { b.setPointerCapture(e.pointerId); } catch {} });
    b.addEventListener('pointermove', e => { if (!on || drag?.id !== e.pointerId || !pick.includes(b)) return; const [x, y] = inside(e.clientX + drag.dx, e.clientY + drag.dy, drag.k), q = box(pick); /* 横着、竖着分开试，贴着别的键也能滑过去 */ for (const [u, v] of [[x, y], [x, q.y], [q.x, y]]) if (free(pick, u, v, drag.k)) { if (u !== q.x || v !== q.y) { put(pick, u, v, drag.k); drag.moved = true; } break; } });
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, e => { if (drag?.id !== e.pointerId) return; const m = drag.moved; drag = null; if (m) keep(); });
  }
  const L = { get on() { return on; },
    // 照这个方向存的摆；没存过就用默认的。转屏、屏幕大小变了都要再叫一次
    apply() { drag = null; lift.classList.toggle('cut', flat()); const d = data[way()], ps = parts(), ok = d && Object.keys(ps).every(n => good(d[n])); for (const n in ps) { const g = ps[n]; if (!ok) { for (const b of g) b.style.cssText = ''; continue; } const k = clamp(d[n][2], least(), Math.min(most(), c.clientHeight / (flat() ? 1.6 : 2.4))); put(g, ...inside(d[n][0] * c.clientWidth, d[n][1] * c.clientHeight, k), k); } if (on) mark(of(pick?.[0] || all[0])); },
    set(v) { if (v === on) return; on = v; drag = null; bar.hidden = !v; ui.classList.toggle('dv-fit', v); mark(v ? of(all[0]) : null); onset(v); } };
  return L;
}

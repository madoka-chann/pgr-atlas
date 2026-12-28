// 画质面板：底部一条，画面露在外面，边看边调（Alan 2026-12-28 选的 B）。从右上角“设置”打开。
//   上面一排五档；选了“自定义”，下面才出现一项一项的。开着的时候照样能看四周、能走。
//   “按住看原来的”：按着时换回打开面板之前的样子，松手回到现在的，好比较。
import { createElement } from 'react';
import { mount } from '../shared/ui.jsx';
import { el, tr } from '../shared/shell.mjs';
import { Tune } from './panel.jsx';
// onset(v)：开了还是关了
export function tune({ ui, Q, onset }) {
  let on = false, at = 'scale', before = null, late = 0, due = null, held = false, fresh = 0;
  const bar = el('div', 'dv-tunebar sheet'), page = mount(bar); bar.hidden = true; bar.setAttribute('role', 'dialog'); bar.setAttribute('aria-label', tr('画质')); ui.append(bar);
  // 换大小要重新分配画布，拖着的时候别每动一下都换。拖完马上换到别的项：先把没生效的那一下用上
  const flush = () => { clearTimeout(late); const f = due; due = null; f?.(); }, drop = () => { clearTimeout(late); due = null; }, slide = (k, v) => { clearTimeout(late); due = () => Q.change(k, v); late = setTimeout(flush, k === 'scale' ? 120 : 0); };
  const peek = v => { if (v === held) return; if (v) flush(); held = v; Q.peek(v ? before : null); draw(); }, off = () => peek(false);
  const hold = { onPointerDown(e) { if (e.button) return; try { e.currentTarget.setPointerCapture(e.pointerId); } catch {} peek(true); }, onPointerUp: off, onPointerCancel: off, onLostPointerCapture: off, onBlur: off, onKeyUp: off, onContextMenu: e => e.preventDefault(), onKeyDown(e) { if (/^(Enter|Space)$/.test(e.code)) { e.preventDefault(); peek(true); } } }; addEventListener('blur', off);
  // 按着看原来的时候，面板上还是写现在选的
  const draw = () => { if (!on || held && !bar.firstChild) return; bar.classList.toggle('dv-own', Q.tier === 'own'); page.draw(createElement(Tune, { Q, at, fresh, held, hold, slide, close: () => X.set(false), pick(v) { drop(); Q.pick(v); show(); }, turn(k) { flush(); at = k; show(); }, change(k, v) { Q.change(k, v); draw(); }, back() { drop(); Q.back(); show(); } })); }, show = () => { fresh++; draw(); };
  const X = { get on() { return on; }, bar, set(v) { if (v === on) return; on = v; bar.hidden = !v; ui.classList.toggle('dv-tune', v); if (v) { before = Q.snap(); show(); } else { flush(); off(); document.activeElement?.blur?.(); page.draw(null); } onset(v); } };
  return X;
}

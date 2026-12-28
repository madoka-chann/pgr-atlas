// 画质面板：底部一条，画面露在外面，边看边调（Alan 2026-12-28 选的 B）。从右上角“设置”打开。
//   上面一排五档；选了“自定义”，下面才出现一项一项的。开着的时候照样能看四周、能走。
//   “按住看原来的”：按着时换回打开面板之前的样子，松手回到现在的，好比较。
import { el, btn, icon, tr } from '../shared/shell.mjs';
import { ITEMS, RANGE } from './quality.mjs';
const TIER = { auto: ['自动', '照这台设备来。太卡会自己降一点，稳住了再升回去'], smooth: ['流畅', '画面软一点，省电、少发热'], clear: ['清晰', '细节都在，转动时也稳'], max: ['极致', '全部拉满，很费显卡，手机会发热'], own: ['自定义', ''] };
const ITEM = { scale: ['精细度', '一个画面画多少个点。调高更细，最费显卡'], aa: ['抗锯齿', '多帧最稳，转动时细边和小灯不闪；单帧省一点'], sharp: ['锐化', '细节更分明。太高会显得生硬'], tex: ['贴图', '斜着看地面和墙时清不清楚'], mirror: ['倒影', '水面和地面照出来的东西'], fps: ['帧率', '限低一点省电，不限最顺'], view: ['视野', '一眼能看多宽。容易晕的可以调大一点'], drop: ['太卡时', '画不动时自己降一点，好了再升回去'] };
const SAY = { aa: { none: '关', fxaa: '单帧', taa: '多帧' }, tex: { 2: '普通', 8: '高', 16: '最高' }, mirror: { 0: '关', 1: '普通', 2: '高' }, fps: { 30: '30', 60: '60', 0: '不限' }, drop: { false: '不降', true: '自动降' } };
// onset(v)：开了还是关了
export function tune({ ui, Q, onset }) {
  let on = false, at = 'scale', before = null, beat = 0, late = 0, due = null, held = false;
  const tiers = el('div', 'seg'), rate = el('small', 'dv-rate'), why = el('p', 'dv-why'), row = el('div', 'dv-item'), tabs = el('div', 'dv-tabs'), old = btn('dv-old', '', null, '按住看原来的'), bar = el('div', 'dv-tunebar sheet', el('div', 'dv-top', tiers, rate, btn('x', '关掉画质', () => X.set(false), icon('x'))), el('div', 'dv-mid', el('div', 'dv-what', row, why), old), tabs); bar.hidden = true; bar.setAttribute('role', 'dialog'); bar.setAttribute('aria-label', tr('画质')); ui.append(bar);
  const cell = (list, now, name, pick) => list.map(v => { const b = btn('', '', () => pick(v), name(v)); b.setAttribute('aria-pressed', v === now); return b; });
  // 重画以后把键盘焦点放回原来那一格
  const fill = (box, kids) => { const i = [...box.children].indexOf(document.activeElement); box.replaceChildren(...kids); if (i >= 0) box.children[i]?.focus({ preventScroll: true }); };
  const val = (k, v) => k === 'view' ? v + '°' : k === 'scale' ? v + '%' : String(v);
  const item = () => { const now = Q.now, [name, note] = ITEM[at], flat = at === 'mirror' && !Q.hasMirror, off = at === 'sharp' && now.aa !== 'taa'; why.textContent = tr(flat ? '这里没有会照出倒影的地方' : off ? '要先把抗锯齿设成多帧' : note);
    if (RANGE.has(at)) { const [lo, hi, step] = ITEMS[at], top = at === 'scale' ? Q.most : hi, r = el('input'), out = el('output', '', val(at, Math.min(now[at], top))), k = at; Object.assign(r, { type: 'range', min: lo, max: top, step }); r.value = now[at]; r.disabled = off; r.setAttribute('aria-label', tr(name)); const paint = () => { r.style.setProperty('--at', (r.value - lo) / (top - lo) * 100 + '%'); out.textContent = val(k, +r.value); r.setAttribute('aria-valuetext', out.textContent); }; paint();
      // 换大小要重新分配画布，拖着的时候别每动一下都换
      r.oninput = () => { paint(); clearTimeout(late); due = () => Q.change(k, +r.value); late = setTimeout(flush, k === 'scale' ? 120 : 0); }; row.replaceChildren(el('b', '', name), out, r); }
    else { const s = el('div', 'seg'), list = ITEMS[at], k = at; const draw = () => { fill(s, cell(list, Q.now[k], v => SAY[k][v], v => { Q.change(k, v); draw(); })); for (const b of s.children) b.disabled = flat; }; draw(); row.replaceChildren(el('b', '', name), s); } };
  const show = () => { const t = Q.tier, own = t === 'own'; fill(tiers, cell(Object.keys(TIER), t, v => TIER[v][0], v => { drop(); Q.pick(v); show(); })); bar.classList.toggle('dv-own', own); row.hidden = tabs.hidden = !own; if (!own) { why.textContent = tr(TIER[t][1]); return; }
    fill(tabs, [...cell(Object.keys(ITEM), at, k => ITEM[k][0], k => { flush(); at = k; show(); }), btn('dv-reset', '', () => { drop(); Q.back(); show(); }, '恢复默认')]); item(); };
  // 拖完马上换到别的项：先把没生效的那一下用上
  const flush = () => { clearTimeout(late); const f = due; due = null; f?.(); }, drop = () => { clearTimeout(late); due = null; };
  const hold = v => { if (v === held) return; if (v) flush(); held = v; old.classList.toggle('on', v); Q.peek(v ? before : null); };
  old.addEventListener('pointerdown', e => { if (e.button) return; try { old.setPointerCapture(e.pointerId); } catch {} hold(true); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) old.addEventListener(n, () => hold(false)); old.oncontextmenu = e => e.preventDefault();
  old.addEventListener('keydown', e => { if (/^(Enter|Space)$/.test(e.code)) { e.preventDefault(); hold(true); } }); old.addEventListener('keyup', () => hold(false)); addEventListener('blur', () => hold(false));
  const X = { get on() { return on; }, bar, set(v) { if (v === on) return; on = v; bar.hidden = !v; ui.classList.toggle('dv-tune', v); clearInterval(beat); if (v) { before = Q.snap(); show(); const tick = () => { rate.textContent = Q.fps ? tr`${Q.fps} 帧` : ''; }; tick(); beat = setInterval(tick, 500); } else { flush(); hold(false); document.activeElement?.blur?.(); } onset(v); } };
  return X;
}

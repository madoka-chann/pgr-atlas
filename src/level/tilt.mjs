// 手机竖着走进场景时，提一句“旋转屏幕，获得最佳体验”。4 秒后自己消失（Alan 2026-12-27 定的），转过来马上消失，点一下提示也消失，按过叉的以后不再出现。
//   能一键全屏又能锁方向的（安卓的 Chrome 一类），点这一条就直接全屏转过去；苹果手机的浏览器不给锁，只提示。
//   它走了才轮到“怎么全屏”那一条，两条不会叠着。
import { el, btn, icon, full, tr } from '../shared/shell.mjs';
const OFF = 'pgr-level-tilt-off', WAIT = 4000, upright = matchMedia('(max-width:600px) and (orientation:portrait)'), can = () => full.can && !!screen.orientation?.lock;
export function tilt(ui) {
  let timer = 0, then = null, locked = false, never = false;
  const word = '旋转屏幕，获得最佳体验', turn = async () => { hide(false); if (!full.on && !await full.enter()) { next(); return; } try { await screen.orientation.lock('landscape'); locked = true; } catch { /* 这台不给锁，全屏了也好，自己转 */ } next(); };
  const box = el('div', 'dv-tilt'), next = () => { const f = then; then = null; f?.(); }, hide = (go = true) => { clearTimeout(timer); box.classList.remove('on'); if (go) next(); };
  const x = btn('dv-tilt-x', '关掉', () => { never = true; try { localStorage.setItem(OFF, 1); } catch { /* 存不了就只管这一次 */ } hide(); }, icon('x')); box.setAttribute('role', 'status'); ui.append(box);
  upright.addEventListener('change', () => { if (!upright.matches && box.classList.contains('on')) hide(); });
  box.addEventListener('click', e => { if (!e.target.closest('button')) hide(); });
  return {
    // 出现了返回 true，等它走了再叫 f；不用出现返回 false
    show(f) { let off = never; try { off ||= !!localStorage.getItem(OFF); } catch { /* 同上 */ } if (off || !upright.matches) return false; then = f; box.replaceChildren(can() ? btn('dv-tilt-go', '', turn, icon('device-rotate'), word) : el('span', 'dv-tilt-go', icon('device-rotate'), tr(word)), x); box.style.setProperty('--wait', WAIT + 'ms'); box.classList.add('on'); timer = setTimeout(hide, WAIT); return true; },
    // 离开场景
    stop() { then = null; hide(); if (locked) { locked = false; try { screen.orientation.unlock(); } catch { /* 没锁成 */ } } },
  };
}

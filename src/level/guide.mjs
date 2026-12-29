// 走进关卡时的引导。一个浏览器只在第一次进入内部时出现，没做完就走也算出现过，再看从“操作”里点“重看引导”（Alan 2026-12-27 定的）。
//   一步出现后一直留着，只有点“下一步”或“跳过”才变；照着做到了只打个勾，不换步。电脑、手机、地图都一样，写死了（Alan 2026-12-28 定的，见 shared/point.mjs）。
//   不挡走路、转视角、跳和飞，好边看边试。电脑上锁着鼠标点不到按钮，按 Enter 是下一步。
//   步骤顺序固定；要指的按键不在屏幕上的那一步跳过，总数跟着少。
const SEEN = 'pgr-level-guide-2', /* 出现过没有，电脑和手机合用 */ OLD = 'pgr-level-guide-pc', /* 以前电脑上单独记的，有就算看过 */ GONE = 1; // GONE：要指的按键不见了几秒就跳过
const TALE = ['tale', 'book-open', '走近浮着的标记，看这里发生过什么'], STEPS = {
  // 手机上每件多一份 { to: 指着谁（data-guide 的名字）, act: 怎么演, short: 按键旁边的短话 }
  touch: [['look', 'hand-swipe-right', '拖动画面看四周', { act: 'swipe', short: '拖动画面，看四周' }], ['walk', 'person-simple-walk', '左下摇杆走，推到头是跑', { to: 'stick', act: 'push', short: ['推一点，走', '推到头，跑'] }], ['jump', 'arrow-fat-line-up', '点一下跳跃键，跳', { to: 'hop', act: 'tap', short: '点一下，跳' }], ['fly', 'bird', '连点两下跳跃键，飞起来', { to: 'hop', act: 'twice', short: '连点两下，飞' }], ['rise', 'caret-double-up', '按住上升键，升高', { to: 'hop', act: 'hold', short: '按住，上升' }], ['sink', 'caret-double-down', '按住下降键，降低', { to: 'sink', act: 'hold', short: '按住，下降' }], ['land', 'arrow-line-down', '连点两下上升键，落地', { to: 'hop', act: 'twice', short: '连点两下，落地' }], [...TALE, { to: 'mark', short: '走过去看看' }]],
  pc: [['lock', 'cursor-click', '点击鼠标，锁定视角'], ['walk', 'person-simple-walk', '按 WASD 走动'], ['run', 'person-simple-run', '走的时候按住 Shift，加速'], ['jump', 'arrow-fat-line-up', '按空格跳一下'], ['fly', 'bird', '连按两下空格，飞起来'], ['rise', 'caret-double-up', '按住 E，上升'], ['sink', 'caret-double-down', '按住 Q，下降'], ['land', 'arrow-line-down', '再连按两下空格，落地'], TALE],
};
const HOLD = { walk: .6, run: .8, rise: .8, sink: .3 }, OK = { lock: '鼠标锁定了，按 L 或 Esc 松开' }; // HOLD：要按住几秒才算做到；OK：做到以后换成的话
const seen = () => { try { return !!(localStorage.getItem(SEEN) || localStorage.getItem(OLD)); } catch { return false; } }, met = () => { try { localStorage.setItem(SEEN, 1); } catch { /* 存不了就下次还出 */ } };
// show(这一步, 第几步, 是不是最后一步)、ok(换成的话)、hide() 画在屏幕上；here(名字) 说要指的按键在不在
export function guide({ show, ok, hide, here }) {
  let on = false, way = 'pc', list = [], i = 0, n = 0, done = false, held = 0, moved = 0, turned = 0, last = null, fly = false, gone = 0, lost = false;
  const can = s => !s[3]?.to || s[3].to === 'mark' || here(s[3].to), rest = () => list.slice(i + 1).filter(can).length;
  const draw = () => { done = lost = false; held = moved = turned = gone = 0; last = null; n++; show(list[i], `${n}/${n + rest()}`, !rest()); }, stop = () => { if (on) { on = false; hide(); } };
  const R = {
    get on() { return on; }, get due() { return !seen(); }, stop,
    next() { if (!on) return; do i++; while (list[i] && !can(list[i])); if (list[i]) draw(); else stop(); },
    // 要指的按键不在，每帧叫一次。转屏幕时会闪一下，所以等一等
    lost() { lost = true; },
    // skip：这里做不了的几步；again：从“操作”里点了重看
    start(w, skip = [], again = false) { if (on || !again && seen()) return false; way = w; list = STEPS[w].filter(s => !skip.includes(s[0])); i = -1; n = 0; on = true; met(); R.next(); return on; },
    // 中途换了手指或鼠标：换成那一套里的同一步，没有就从头
    swap(w, skip) { if (!on || w === way) return; const name = list[i][0]; way = w; list = STEPS[w].filter(s => !skip.includes(s[0])); i = list.findIndex(s => s[0] === name) - 1; if (i < -1) i = -1; n = list.slice(0, i + 1).filter(can).length; R.next(); },
    did(name) { if (!on || done || list[i][0] !== name) return; done = true; ok(way === 'pc' ? OK[name] : ''); },
    // 每帧看一眼转了多少、走了多远；keys 是正按着什么
    frame(dt, eye, yaw, pitch, flying, keys) { if (!on) return; if (fly && !flying) R.did('land'); /* 降到地面也算落地 */ fly = flying; const name = list[i][0];
      if (lost) { lost = false; if ((gone += dt) > GONE) return R.next(); } else gone = 0;
      if (way === 'touch' && (name === 'look' || name === 'walk')) { if (last) { const go = Math.hypot(eye.x - last[0], eye.z - last[1]); if (go < 3) moved += go; turned += Math.abs(yaw - last[2]) + Math.abs(pitch - last[3]); } last = [eye.x, eye.z, yaw, pitch]; if (turned > .3) R.did('look'); if (moved > 1.5) R.did('walk'); }
      else if (HOLD[name] && keys[name] && (held += dt) > HOLD[name]) R.did(name); },
  };
  return R;
}

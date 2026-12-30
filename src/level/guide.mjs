// 走进关卡时的动作驱动按键引导（边做边学）：
//   一个浏览器只在第一次进入内部时出现，没做完就走也算出现过，再看从“操作”里点“重看引导”。
//   不阻塞操作、不用点“下一步”：直接做出动作就亮起进度条、打勾并自动切下一步；随时可以点“跳过”或按 Esc（未锁鼠标时）收起。
//   提前做过后面某步的，轮到时自动跳过；飞着但当前步需要落地、或落地了但当前步需要飞时，动态切回前置动作提示，状态恢复后自动回到原步骤。
const SEEN = 'pgr-level-guide-2', OLD = 'pgr-level-guide-pc', GONE = 1, GAP = .9, LOCK_GAP = 1.4;
const TALE = ['tale', 'book-open', '走近浮着的标记，看这里发生过什么'];
const FLY_PC = ['fly', 'bird', '连按两下空格，飞起来', null, ['Space', '×2']];
const LAND_PC = ['land', 'arrow-line-down', '再连按两下空格，落地', null, ['Space', '×2']];
const STEPS = {
  // 手机上每件多一份 { to: 指着谁（data-guide 的名字）, act: 怎么演, short: 按键旁边的短话 }
  touch: [
    ['look', 'hand-swipe-right', '拖动画面看四周', { act: 'swipe', short: '拖动画面，看四周' }],
    ['walk', 'person-simple-walk', '左下摇杆走，推到头是跑', { to: 'stick', act: 'push', short: ['推一点，走', '推到头，跑'] }],
    ['jump', 'arrow-fat-line-up', '点一下跳跃键，跳', { to: 'hop', act: 'tap', short: '点一下，跳' }],
    ['fly', 'bird', '连点两下跳跃键，飞起来', { to: 'hop', act: 'twice', short: '连点两下，飞' }],
    ['rise', 'caret-double-up', '按住上升键，升高', { to: 'hop', act: 'hold', short: '按住，上升' }],
    ['sink', 'caret-double-down', '按住下降键，降低', { to: 'sink', act: 'hold', short: '按住，下降' }],
    ['land', 'arrow-line-down', '连点两下上升键，落地', { to: 'hop', act: 'twice', short: '连点两下，落地' }],
    [...TALE, { to: 'mark', short: '走过去看看' }],
  ],
  // 电脑上第 5 项为键帽数组，用于 HUD 实时高亮
  pc: [
    ['lock', 'cursor-click', '点击鼠标，锁定视角', null, []],
    ['walk', 'person-simple-walk', '按 WASD 走动', null, ['W', 'A', 'S', 'D']],
    ['run', 'person-simple-run', '走的时候按住 Shift，加速', null, ['Shift']],
    ['jump', 'arrow-fat-line-up', '按空格跳一下', null, ['Space']],
    FLY_PC,
    ['rise', 'caret-double-up', '按住 E，上升', null, ['E']],
    ['sink', 'caret-double-down', '按住 Q，下降', null, ['Q']],
    LAND_PC,
    [...TALE, null, []],
  ],
};
const HOLD = { walk: .55, run: .7, rise: .65, sink: .3 }, OK = { lock: '鼠标锁定了，按 L 或 Esc 松开' };
const NEED_BAR = new Set(['walk', 'run', 'rise', 'sink', 'look']);
const seen = () => { try { return !!(localStorage.getItem(SEEN) || localStorage.getItem(OLD)); } catch { return false; } };
const met = () => { try { localStorage.setItem(SEEN, 1); } catch { /* 存不了就下次还出 */ } };

// show(步骤, 计数, 是否带进度条)、ok(完成文案)、prog(0..1, 正在按)、hide()；here(名字) 查按键在不在
export function guide({ show, ok, prog = () => {}, hide, here }) {
  let on = false, way = 'pc', list = [], i = 0, n = 0, done = new Set(), held = {}, moved = 0, turned = 0, last = null, fly = false, gone = 0, lost = false, tick = 0, rest = false, shown = null;
  const can = s => !s[3]?.to || s[3].to === 'mark' || here(s[3].to);
  const remain = () => list.slice(i + 1).filter(s => !done.has(s[0]) && can(s)).length;
  // 状态前置兜底：要求升降/落地但当前没在飞，就先提示起飞；电脑上要求跳但当前正在飞，就先提示落地
  const target = () => {
    const s = list[i]; if (!s) return null;
    if (['rise', 'sink', 'land'].includes(s[0]) && !fly) return way === 'pc' ? FLY_PC : STEPS.touch.find(q => q[0] === 'fly');
    if (way === 'pc' && s[0] === 'jump' && fly) return LAND_PC;
    return s;
  };
  const draw = () => {
    if (rest) return;
    const s = shown = target(); if (!s) return stop();
    const total = n + remain();
    show(s, `${n}/${total}`, NEED_BAR.has(s[0]));
  };
  const stop = () => { if (!on) return; on = rest = false; tick = 0; shown = null; hide(); };
  const advance = () => {
    if (!on) return;
    tick = 0; gone = 0; lost = false; moved = turned = 0; last = null;
    do i++; while (list[i] && (done.has(list[i][0]) || !can(list[i])));
    if (!list[i]) return stop();
    n++; draw();
  };
  const R = {
    get on() { return on; }, get due() { return !seen(); }, stop,
    next: advance,
    lost() { lost = true; },
    pause(v) { if (!on || rest === v) return; rest = v; if (v) hide(); else if (tick <= 0) draw(); },
    start(w, skip = [], again = false) {
      if (on || !again && seen()) return false;
      way = w; list = STEPS[w].filter(s => !skip.includes(s[0]));
      i = -1; n = 0; done = new Set(); held = {}; moved = turned = gone = tick = 0; last = null; lost = rest = false; shown = null;
      if (!list.length) return false;
      on = true; met(); advance(); return on;
    },
    swap(w, skip = []) {
      if (!on || w === way) return;
      const cur = list[i]?.[0]; way = w; list = STEPS[w].filter(s => !skip.includes(s[0]));
      const idx = list.findIndex(s => s[0] === cur);
      i = idx >= 0 ? idx - 1 : -1; n = Math.max(0, list.slice(0, i + 1).filter(s => !done.has(s[0]) && can(s)).length);
      advance();
    },
    did(name) {
      if (!on) return;
      done.add(name);
      const cur = list[i]?.[0];
      if (cur !== name || tick > 0) return;
      tick = name === 'lock' && way === 'pc' ? LOCK_GAP : GAP;
      if (!rest) ok(way === 'pc' ? OK[name] : '');
    },
    frame(dt, eye, yaw, pitch, flying, keys) {
      if (!on || rest) return;
      if (fly && !flying) R.did('land');
      fly = flying;
      if (tick > 0) { if ((tick -= dt) <= 0) advance(); return; }
      const s = list[i]; if (!s) return stop();
      if (lost) { lost = false; if ((gone += dt) > GONE) return advance(); } else gone = 0;
      const cur = target();
      if (cur !== shown) draw();
      const name = cur[0];
      // 记录所有可提前完成的按住类动作，并对当前步输出实时进度
      for (const k in HOLD) {
        if (keys[k] && !done.has(k)) {
          held[k] = (held[k] || 0) + dt;
          if (held[k] >= HOLD[k]) R.did(k);
        }
      }
      if (way === 'touch' && (name === 'look' || name === 'walk')) {
        if (last) {
          const go = Math.hypot(eye.x - last[0], eye.z - last[1]);
          if (go < 3) moved += go;
          turned += Math.abs(yaw - last[2]) + Math.abs(pitch - last[3]);
        }
        last = [eye.x, eye.z, yaw, pitch];
        if (name === 'look') { prog(turned / .3, turned > 0); if (turned > .3) R.did('look'); }
        if (name === 'walk') { prog(moved / 1.5, !!keys.walk); if (moved > 1.5) R.did('walk'); }
      } else if (HOLD[name]) {
        prog((held[name] || 0) / HOLD[name], !!keys[name]);
      }
    },
  };
  return R;
}

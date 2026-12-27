// 第一次走进关卡时的引导。一次只提一件事，不挡操作，也不用点掉。
//   电脑：照着做到了，提示才换下一条，不会自己过去（Alan 2026-12-26 定的）。第一件锁定视角放大摆在画面中间，浏览器说锁上了才算，拖动、按键、锁失败都不算。先做到后面那件的，轮到时不再提。没做完就走的，下次进来接着没做的。
//   手机：做到了打个勾换下一件，没做几秒后也过去；连着两件没理会就停。
//   都做完就记在这台设备上，以后不再出来；想看随时有“操作”。
const SEEN = 'pgr-level-guide-2', PC = 'pgr-level-guide-pc', LAST = 8, GAP = 1.2; // LAST：会自己过去的，每件最多留几秒；GAP：打勾后隔几秒换下一件
const TALE = ['tale', 'book-open', '走近浮着的标记，看这里发生过什么'], FLY = ['fly', 'bird', '连按两下空格，飞起来'], LAND = ['land', 'arrow-line-down', '再连按两下空格，落地'], STEPS = {
  touch: [['look', 'hand-swipe-right', '拖动画面看四周'], ['walk', 'person-simple-walk', '左下摇杆走，推到头是跑', '.stick'], ['jump', 'arrow-fat-line-up', '跳', '.hop'], ['fly', 'bird', '飞', '.soar'], TALE],
  pc: [['lock', 'cursor-click', '点击鼠标，锁定视角'], ['walk', 'person-simple-walk', '按 WASD 走动'], ['run', 'person-simple-run', '走的时候按住 Shift，加速'], ['jump', 'arrow-fat-line-up', '按空格跳一下'], FLY, ['rise', 'caret-double-up', '按住 E，上升'], ['sink', 'caret-double-down', '按住 Q，下降'], LAND, TALE],
};
const MUST = STEPS.pc.filter(s => s !== TALE).map(s => s[0]), HOLD = { walk: .6, run: .8, rise: .8, sink: .3 }, OK = { lock: '鼠标锁定了，按 L 或 Esc 松开' }; // HOLD：要按住几秒才算做到；OK：做到以后换成的话
const get = k => { try { return localStorage.getItem(k); } catch { return null; } }, put = (k, v) => { try { localStorage.setItem(k, v); } catch {} }, had = () => (get(PC) || '').split(',').filter(Boolean);
// show(图标, 文字, 做到了没有, 第几件, 放不放大)、hide() 画在屏幕上；ui 是关卡层，用来让对应的按键轻轻亮一下
export function guide({ ui, show, hide }) {
  let on = false, way = 'pc', i = 0, t = 0, done = new Set(), kept = new Set(), skipped = 0, tick = 0, moved = 0, turned = 0, last = null, rest = false, wait = 0, fly = false, shown = null, held = {}; const spot = v => { ui.querySelector('.point')?.classList.remove('point'); if (v) ui.querySelector(v)?.classList.add('point'); };
  const must = () => way === 'pc' && MUST.includes(STEPS.pc[i]?.[0]);
  // 降到地上了就先请人飞起来，飞着就先请人落下，不然提示的事做不了
  const now = () => { const s = STEPS[way][i]; return way !== 'pc' ? s : ['rise', 'sink', 'land'].includes(s[0]) && !fly ? FLY : s[0] === 'jump' && fly ? LAND : s; };
  const draw = () => { if (rest || wait > 0) return; const s = shown = now(); show(s[1], s[2], false, must() ? `${i + 1}/${MUST.length}` : '', s[0] === 'lock'); spot(s[3]); }, stop = () => { if (!on) return; on = rest = false; wait = 0; spot(); hide(); };
  const save = n => { if (way !== 'pc') return; kept.add(n); put(PC, [...kept].join()); };
  const next = () => { do i++; while (STEPS[way][i] && done.has(STEPS[way][i][0])); t = tick = 0; if (!STEPS[way][i] || skipped > 1) { if (way === 'touch') put(SEEN, 1); stop(); } else draw(); };
  const R = {
    get on() { return on; }, get must() { return on && must(); }, stop,
    // 电脑上还有没做过的
    get due() { const h = had(); return MUST.some(n => !h.includes(n)); },
    start(w, skip = []) { way = w; t = tick = skipped = moved = turned = wait = 0; i = -1; last = null; rest = false; held = {}; kept = new Set(w === 'pc' ? had() : []); done = new Set([...skip, ...kept]); if (w === 'touch' ? get(SEEN) : STEPS.pc.every(s => done.has(s[0]))) return false; on = true; next(); return true; },
    swap(w, skip) { if (on && w !== way) { stop(); R.start(w, skip); } },
    // 开着操作说明、拍照时先收起来，回来接着；别的提示要说几秒时先让开
    pause(v) { if (!on || rest === v) return; rest = v; if (v) { spot(); hide(); } else draw(); }, yield(s) { wait = s; },
    did(n) { if (!on || done.has(n)) return; done.add(n); save(n); const s = STEPS[way][i]; if (s?.[0] === n) { skipped = 0; tick = GAP; wait = 0; spot(); if (!rest) show('check', OK[n] && way === 'pc' ? OK[n] : s[2], true, must() ? `${i + 1}/${MUST.length}` : ''); } },
    // 每帧看一眼转了多少、走了多远；keys 是电脑上正按着什么
    frame(dt, eye, yaw, pitch, flying, keys) { if (!on || rest) return; fly = flying;
      if (way === 'pc') { for (const n in HOLD) if (keys[n] && !done.has(n) && (held[n] = (held[n] || 0) + dt) > HOLD[n]) R.did(n); }
      else { if (last) { const go = Math.hypot(eye.x - last[0], eye.z - last[1]); if (go < 3) moved += go; turned += Math.abs(yaw - last[2]) + Math.abs(pitch - last[3]); } last = [eye.x, eye.z, yaw, pitch]; if (turned > .3) R.did('look'); if (moved > 1.5) R.did('walk'); }
      if (tick) { if ((tick -= dt) <= 0) next(); return; } if (wait > 0) { if ((wait -= dt) <= 0) draw(); return; }
      if (must()) { if (now() !== shown) draw(); } else if ((t += dt) > LAST) { skipped++; if (way === 'pc') save(STEPS.pc[i][0]); next(); } },
  };
  return R;
}

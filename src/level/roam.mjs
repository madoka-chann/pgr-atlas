// 关卡层：镜头落地以后的一切操作都在这里，和地图无关。
//   每个键做什么写在 shared/keys.mjs；“操作说明”面板也从那里来。
//   电脑：点一下画面锁定鼠标看四周，不想锁的按住拖动也能看。引导做完以后，每次进来底下淡淡出现一行“点击鼠标，沉浸式查看”，几秒后或一操作就消失，松开鼠标不再弹（Alan 定的，要少打扰）；L 和右上角的锁也能锁。滚轮和 C 放大缩小，只改镜头，不会退出关卡。
//   第一次进来的引导在 guide.mjs，手机上怎么指在 shared/point.mjs，剧情点在 story.mjs，拍照在 photo.mjs。手指还是鼠标，跟着最近一次用的走（shell.mjs 的 input）。
//   触屏：左边摇杆走，右边拖动看，双指张合放大缩小，右下角两个大键：上面是跳，飞起来换成升；下面是降。
//   触屏的做法照成熟手游，不是自己定的：
//     按键摆在哪、摇杆多大：战双空中花园探索界面 UiBigWorldExplorationControl，按 1080 高的画布换算到手机。
//     按下就算、手指滑出去也不断：Roblox 公开的 PlayerScripts（TouchJump）。
//     手指往哪划，视角就往哪转，左右上下都是，和 Roblox 的 CameraInput、BaseCamera 一样。原来反着（景物跟着手指走），用户说不习惯；习惯那种的在“操作”里能换。
//     手指划多少，景物就走多少，横竖一样快；甩得快才多转一点。照搬过 Roblox 的快慢，那是给第三人称用的，第一人称会晕，别改回去。
//     摇杆：左边一大片都能按，横屏是左边四成五，竖屏是左半边的下面一半。按在哪，圆圈就出现在哪，然后锁住不动，松手才归位；和 nipplejs 的 dynamic（follow 关着）一样。
//     圆钮整个留在圆圈里，手指滑出去停在边上，方向照跟。按住以后只认那根手指，别的手指抢不走；只有两根手指挨着、几乎同时落下，才当成双指缩放（左右拇指离得远，不会误认）。Alan 2026-12-27 定的，别改回圆圈跟着手指走。别处划都是看四周。
//     按键只画图标，按下发亮，用得上的才出现（Apple 的游戏操控指南）。形状跟着三套样子走，和进关卡的进度环一样。
//     飞照手机版《我的世界》（minecraft.wiki 的 Controls 触屏表）：右下一直是两个大键；连点两下上面的跳起飞，跳变成升，下面的降不变；按住升降，松手停在原高度；连点两下升或降、降到地面都不飞了。没有单独的“飞”“落下”键。Alan 2026-12-27 定的。
//   空格：点一下跳，350 毫秒（我的世界的 7 刻）内再点一下就飞。飞的时候照《我的世界》：方向键和摇杆只管水平，抬头低头不影响高低，高低只由升、降管。
import { Vector3, Quaternion, Euler } from 'three';
import { steady } from './steady.mjs';
import { Body, EYE } from './body.mjs';
import { guide } from './guide.mjs';
import { point } from '../shared/point.mjs';
import { story } from './story.mjs';
import { photo } from './photo.mjs';
import { tilt } from './tilt.mjs';
import { layout } from './layout.mjs';
import { tune } from './tune.mjs';
import { tuneTour } from './tune-tour.mjs';
import { wide, fovOf, SHAPE, half } from './view.mjs';
import { createElement } from 'react';
import { mount } from '../shared/ui.jsx';
import { full, el, icon, input, tr } from '../shared/shell.mjs';
import { Say, Big, Gauge, Keys, Door, Ghost } from './panel.jsx';
import { WALK as MOVE, ACT } from '../shared/keys.mjs';
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), WALK = 3.6, RUN = 8.5, SOAR = 2.5, DOUBLE = 350, SWIPE = 1.15, FLICK = 1.7, LOOK = 1.553, STICK = 44, KNOB = 30, RIM = 74, NEAR = 5, GLASS = 2.6, REST = 3500; // SOAR：飞比走快几倍；DOUBLE：两下隔多久以内算连按；SWIPE：景物比手指多走一点；FLICK：甩得最快时再多转几倍；STICK：手指推多远算推满；KNOB：圆钮最多离圆心多远，再远就出圆圈了；RIM：圆心离屏幕边至少多远；NEAR：最多放大几倍；GLASS：按住 C 再放大几倍；REST：几毫秒没动，角落的按钮变淡
export function roam({ c, ui, Q, tools, height, exit, sheet: onsheet = () => {}, name = () => '' }) {
  ui.insertAdjacentHTML('beforeend', `<p class="tip"></p><div class="stick" hidden>${SHAPE}<i></i></div><div class="lift" hidden></div>`);
  // 每个键里两种图标都放着，走和飞各露一个
  const key = (c, ...icons) => { const b = el('button', c, ...icons.map(n => icon(n))); b.insertAdjacentHTML('afterbegin', SHAPE); return b; };
  const gauge = el('div', 'gauge'), keys = el('div', 'keys sheet'), page = { gauge: mount(gauge), keys: mount(keys) }; gauge.hidden = keys.hidden = true; keys.setAttribute('role', 'dialog'); keys.setAttribute('aria-label', tr('操作说明')); ui.append(gauge, keys); // gauge：放大几倍、正在飞，只在变的时候冒一下
  const tip = ui.querySelector('.tip'), stick = ui.querySelector('.stick'), knob = stick.lastChild, lift = ui.querySelector('.lift'), hop = key('hop', 'arrow-fat-line-up', 'caret-double-up'), sink = key('sink', 'caret-double-down'), q = new Quaternion(), E = new Euler(0, 0, 0, 'YXZ'), wish = new Vector3(), spot = new Vector3();
  knob.append(icon('person-simple-walk'), icon('person-simple-run')); hop.insertAdjacentHTML('afterbegin', half(true)); sink.insertAdjacentHTML('afterbegin', half(false)); lift.append(hop, sink); stick.dataset.guide = 'stick'; hop.dataset.guide = 'hop'; sink.dataset.guide = 'sink'; sink.setAttribute('aria-label', tr('下降'));
  const R = { on: false, body: null, yaw: 0, pitch: 0, fov: 55, zoom: 1, q, held: new Set(), lifts: 0, get eye() { return R.body.eye; }, get dip() { return dip; }, get touring() { return tour.on; }, get tale() { return tale; }, get shot() { return shot; }, get open() { return open; }, get fingers() { return pads.size; }, get locked() { return document.pointerLockElement === c; } };
  let pads = new Map(), walk = null, pinch = null, z = 1, open = false, back = false, tipT = 0, tapped = 0, unlocked = -1e9, told = false, stuck = 0, hinted = -1e9, wheelT = 0, carry = true, stir = 0, hopAt = -1e9, sinkAt = -1e9, flew = null, taught = false, dip = 0, sank = 0, fell = 0, locks = 0;
  page.tip = mount(tip);
  // 关卡内引导：边做边学 HUD，不阻塞操作、不要求点“下一步”。手机指着真实按键演示，电脑第一步居中、其余贴底，带键帽与实时进度条
  const spanOf = s => { const e = ui.querySelector(s); return e?.checkVisibility() ? e.getBoundingClientRect() : null; }, hand = point({ box: ui, walls: '.hop, .sink, .stick, .back, .corner, .dv-tale, .dv-ghost, .tip.on, .fh-bar', edge: () => ({ left: spanOf('.back')?.left, right: spanOf('.corner')?.right }), miss: () => tour.lost(),
    area() { const top = spanOf('.corner')?.bottom ?? 0, low = Math.min(innerHeight, ...['.hop', '.sink', '.stick'].map(s => spanOf(s)?.top ?? innerHeight)), w = innerWidth * .36, y = low - top > 90 ? (top + low) / 2 + 16 : innerHeight * .4; return { left: innerWidth / 2 - w / 2, right: innerWidth / 2 + w / 2, top: y - 23, bottom: y + 23, width: w, height: 46 }; } });
  const tour = guide({ here: to => !!spanOf(`[data-guide="${to}"]`), ok: hand.ok, prog: hand.prog, hide: hand.hide, show: (s, count, bar) => hand.show({ ...s[3] || { spot: s[0] === 'lock' ? 'mid' : 'low', sign: s[1], short: s[2], caps: s[4] }, or: s[3]?.to === 'mark' ? 'low' : '', count, bar, skip: () => tour.stop() }) });
  // 仅画质设置单步指引显示时拦截角落按钮；关卡按键引导期间不锁死任何面板快捷键
  const led = () => aim.on ? aim : null;
  ui.addEventListener('click', e => { if (!R.on || !e.target.closest('.corner, .dv-tale') || !led()) return; e.stopImmediatePropagation(); e.preventDefault(); led().nudge(); }, true);
  // 进来时的提示：出现一下就走。收起以后才接着引导，两条不会叠在一起
  const big = el('div', 'dv-call'); mount(big).draw(createElement(Big, { sign: 'cursor-click', text: '点击鼠标，沉浸式查看' })); big.setAttribute('role', 'status'); ui.append(big); let bigT = 0, after = null;
  const call = (s = 5, then = null) => { clearTimeout(bigT); after = then; big.classList.add('on'); bigT = setTimeout(uncall, s * 1000); }, uncall = () => { clearTimeout(bigT); if (!big.classList.contains('on')) return; big.classList.remove('on'); const f = after; after = null; if (R.on) f?.(); };
  const tale = story({ ui, onopen: () => { buzz(8); tour.did('tale'); onsheet(true); } });
  // 可开关的门与升降台：中远距离在 3D 场景里浮现战双风格菱形机关标（同屏最多 6 个、隔墙变淡），走近锁定高亮并弹出 F 交互胶囊
  const mechLayer = el('div', 'dv-marks dv-mmarks'); mechLayer.hidden = true; ui.prepend(mechLayer); let mechMarks = [], mechTurn = 0; const mp = new Vector3(), md = new Vector3(), mq = new Quaternion();
  const plantMechs = s => { for (const m of mechMarks) m.e.remove(); mechMarks = []; const add = (item, lift) => { const g = item.box, e = el('div', 'dv-mmark' + (lift ? ' dv-mlift' : ''), icon(lift ? 'caret-double-up' : 'lock-simple-open')); e.insertAdjacentHTML('afterbegin', SHAPE); e.hidden = true; mechLayer.append(e); mechMarks.push({ item, lift, e, cx: (g[0] + g[1]) * .5, cy: lift ? item.top + 1.25 : Math.max(g[2] + 1.35, (g[2] + g[3]) * .5), cz: (g[4] + g[5]) * .5, seen: true }); }; for (const d of s?.doors || []) add(d, false); for (const l of s?.lifts || []) add(l, true); mechLayer.hidden = !mechMarks.length; };
  const drawMechs = (eye, quat, fov, w, h, s) => { const on = !!(mechMarks.length && R.on && !open && !shot.on && !fit.on && !tour.on); if (mechLayer.hidden === on) mechLayer.hidden = !on; if (!on) return; mq.copy(quat).invert(); const f = h / 2 / Math.tan(fov * Math.PI / 360), shown = []; for (const m of mechMarks) { const mv = m.item.move; mp.set(m.cx + (mv?.x || 0), m.cy + (mv?.y || 0), m.cz + (mv?.z || 0)); const r = mp.distanceTo(eye), lock = m.item === nearDoor; if (!lock && r > 24) { if (!m.e.hidden) m.e.hidden = true; continue; } mp.sub(eye).applyQuaternion(mq); const z = -mp.z, x = w / 2 + mp.x / z * f, y = h / 2 - mp.y / z * f; if (z <= .3 || x < -40 || x > w + 40 || y < -40 || y > h + 40) { if (!m.e.hidden) m.e.hidden = true; continue; } shown.push({ m, r, x, y, lock }); } shown.sort((a, b) => (b.lock - a.lock) || (a.r - b.r)); const keep = new Set(shown.slice(0, 6).map(v => v.m)); for (const m of mechMarks) if (!keep.has(m) && !m.e.hidden) m.e.hidden = true; const vis = shown.slice(0, 6); if (vis.length) { const c = vis[mechTurn++ % vis.length].m, mv = c.item.move; md.set(c.cx + (mv?.x || 0) - eye.x, c.cy + (mv?.y || 0) - eye.y, c.cz + (mv?.z || 0) - eye.z); const l = md.length(); c.seen = l < 1.2 || !s.hit(eye, md.divideScalar(l), l - .6); } for (const { m, r, x, y, lock } of vis) { if (m.e.hidden) m.e.hidden = false; const k = clamp(10 / Math.max(r, 1), .58, lock ? 1.15 : 1), fade = lock ? 1 : clamp((24 - r) / 8, .25, 1), busy = m.item.p > .01 && m.item.p < .99; m.e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${k.toFixed(3)})`; m.e.style.setProperty('--fade', fade.toFixed(2)); m.e.classList.toggle('dv-lock', lock); m.e.classList.toggle('dv-dim', !lock && !m.seen); m.e.classList.toggle('dv-open', !lock && !!m.item.open && !busy); m.e.classList.toggle('dv-busy', busy); } };
  const doorBtn = el('button', 'dv-door'); doorBtn.hidden = true; ui.append(doorBtn); page.door = mount(doorBtn); let nearDoor = null, doorShown = '', doorPulse = 0;
  const doorHit = eye => {
    const s = R.body?.solid; if (!s) return null;
    const fx = -Math.sin(R.yaw), fz = -Math.cos(R.yaw);
    let best = null, bs = 4.2;
    const pick = (item, g, mx, my, mz, yTopPad) => {
      const nx = clamp(eye.x, g[0] + mx, g[1] + mx), nz = clamp(eye.z, g[4] + mz, g[5] + mz);
      const dist = Math.hypot(nx - eye.x, nz - eye.z);
      if (dist >= 3.8 || eye.y <= g[2] + my - 1.5 || eye.y >= g[3] + my + yTopPad) return;
      const cx = (g[0] + g[1]) * .5 + mx - eye.x, cz = (g[4] + g[5]) * .5 + mz - eye.z, cl = Math.hypot(cx, cz) || 1;
      const aim = Math.max(0, (cx * fx + cz * fz) / cl);
      const score = dist - aim * 1.1 - (item === nearDoor ? .25 : 0);
      if (score < bs) { bs = score; best = item; }
    };
    for (const d of s.doors || []) pick(d, d.box, 0, 0, 0, 1.2);
    for (const l of s.lifts || []) pick(l, l.box, l.move.x, l.move.y, l.move.z, 3);
    return best;
  };
  const drawDoor = () => {
    const show = !!(nearDoor && R.on && !open && !shot.on && !fit.on && !tour.on);
    if (doorBtn.hidden === show) doorBtn.hidden = !show;
    if (!show) return;
    const lift = 'top' in nearDoor, moving = nearDoor.p > .01 && nearDoor.p < .99;
    doorBtn.style.setProperty('--p', nearDoor.p.toFixed(3));
    doorBtn.classList.toggle('busy', moving);
    doorBtn.classList.toggle('open', !!nearDoor.open);
    const key = `${+lift}|${+nearDoor.open}|${+input.touch}`;
    if (key === doorShown) return;
    doorShown = key;
    page.door.draw(createElement(Door, { open: nearDoor.open, touch: input.touch, lift }));
  };
  const toggleDoor = () => {
    const d = nearDoor; if (!d) return;
    if (!('top' in d) && d.open) { const e = R.body.eye, g = d.box; if (e.x > g[0] - .35 && e.x < g[1] + .35 && e.z > g[4] - .35 && e.z < g[5] + .35 && e.y > g[2] - .5 && e.y < g[3] + .5) { say('请先离开门口再关门', 2); return; } }
    d.open = !d.open; buzz(10);
    doorBtn.classList.remove('hit'); void doorBtn.offsetWidth; doorBtn.classList.add('hit');
    clearTimeout(doorPulse); doorPulse = setTimeout(() => doorBtn.classList.remove('hit'), 180);
    drawDoor();
  };
  doorBtn.addEventListener('click', e => { e.stopPropagation(); toggleDoor(); });
  // 飞行状态与穿墙开关：飞起来时停在顶部状态区，按 G 或点一下切换
  const ghostBtn = el('button', 'dv-ghost'); ghostBtn.hidden = true; ui.append(ghostBtn); page.ghost = mount(ghostBtn); let ghostShown = '';
  const drawGhost = () => { const b = R.body, show = !!(b?.fly && R.on && !open && !shot.on && !fit.on && !tour.on); if (ghostBtn.hidden === show) ghostBtn.hidden = !show; if (!show) return; const on = !!b.ghost; ghostBtn.classList.toggle('on', on); ghostBtn.setAttribute('aria-pressed', String(on)); const key = `${+on}|${+input.touch}`; if (key === ghostShown) return; ghostShown = key; page.ghost.draw(createElement(Ghost, { on, touch: input.touch })); };
  const toggleGhost = () => { const b = R.body; if (!b) return; if (!b.fly) fly(true); b.ghost = !b.ghost; buzz(10); drawGhost(); dress(); };
  ghostBtn.addEventListener('click', e => { e.stopPropagation(); toggleGhost(); });
  let span = 1; const base = () => wide(c.clientWidth / c.clientHeight) * span; // span：画质面板里调的视野，慢慢变过去
  const say = (t, s = 6) => { tip.classList.remove('ok'); page.tip.draw(createElement(Say, { parts: [t].flat().map(q => Array.isArray(q) ? q : [null, q]) })); tip.classList.add('on'); clearTimeout(tipT); tipT = setTimeout(() => tip.classList.remove('on'), s * 1000); }, hush = () => { clearTimeout(tipT); tip.classList.remove('on'); };
  // 最小缩到多小看屏幕形状：横着看最多 120 度，再大就变形了
  const least = () => { const v = Math.min(92 * Math.PI / 360, Math.atan(Math.tan(Math.PI / 3) / (c.clientWidth / c.clientHeight))); return base() / Math.max(base(), Math.tan(v)); }, zoomBy = k => { const a = least(), v = clamp(R.zoom * k, a, NEAR); if (k < 1 && R.zoom <= a * 1.001) say(input.touch ? '已经缩到最小了' : '已经缩到最小了，回地图按 Esc', 2); if (v !== R.zoom && !shot.on) read('magnifying-glass', v.toFixed(1) + '×', .9); R.zoom = v; };
  // 按着方向却走不动：说清楚是到边了，还是被挡住了、怎么过去。看半秒里一共挪了多远，贴着墙时原地的细微抖动不算在走
  const nudge = (b, dt, l, rise) => { const want = l > .5 || rise && b.fly; if (!want || b.air || b.eye.distanceTo(spot) > .35) { spot.copy(b.eye); stuck = 0; return; } stuck += dt; if (stuck < .6 || performance.now() - hinted < 6000) return; stuck = 0; hinted = performance.now(); told = true; const up = input.touch ? '升' : '空格', go = input.touch ? '连点两下跳跃键' : '连按两下空格';
    say(b.edge ? '到这一关的边上了' : !b.fly ? tr`前面走不过去，${tr(go)}飞过去` : rise > 0 ? '头顶有东西挡着，往后退一点再升' : tr`前面有东西挡着，按住${up}再高一点，或换个方向`, 4); };
  // 右上角的按钮。锁鼠标的只给电脑；锁着时换成合上的锁。每帧都会来看一眼，变了才重画
  const act = { lock: () => R.locked ? unlock() : lock(), shoot: () => shot.set(true), help: () => sheet(!open), tune() { if (look.on) { look.set(false); return; } shot.set(false); sheet(false, false); look.set(true); } }; let topped = '';
  const tops = () => { const s = { latch: !!(R.on && input.mouse && c.requestPointerLock), locked: R.locked, open, tuning: look.on }, k = Object.values(s).join(); if (k === topped) return; topped = k; tools({ ...s, ...act }); };
  const beckon = () => { tops(); const g = R.on && input.mouse && !R.locked ? [...pads.values()].some(p => !p.touch) ? 'grabbing' : 'grab' : ''; if (c.style.cursor !== g) c.style.cursor = g; };
  // 冒一下就走的小读数
  let gaugeT = 0; const read = (i, t, s = 1) => { page.gauge.draw(createElement(Gauge, { sign: i, text: t })); gauge.hidden = false; gauge.classList.add('on'); clearTimeout(gaugeT); if (s) gaugeT = setTimeout(() => gauge.classList.remove('on'), s * 1000); };
  // 拍照时松开鼠标，好点快门；拍完接着锁上，期间暂停引导
  let held = false; const shot = photo({ ui, name, zoom: () => ({ v: R.zoom, a: least(), b: NEAR }), onzoom: v => { R.zoom = v; }, told: (i, t) => read(i, tr(t), 2), onset: v => { if (!R.on) return; tour.pause(v); if (v) { after = null; uncall(); held = R.locked; look.set(false); sheet(false, false); hush(); unlock(); } else if (held) lock(); if (R.body.fly && !v) { flew = null; } else gauge.classList.remove('on'); for (const k of [...R.held]) if (ACT.get(k) === 'photo') R.held.delete(k); beckon(); } });
  // 角落里的几个按钮：几秒没动就变淡，动鼠标、点屏幕、用键盘选到时恢复。鼠标锁着时在转视角，点不到按钮，不算在内；开着操作说明时不变淡
  const wake = () => { if (R.on && !R.locked) stir = performance.now(); }, fade = () => ui.classList.toggle('calm', R.on && !open && !aim.on && performance.now() - stir > REST); for (const n of ['pointermove', 'pointerdown', 'focusin']) addEventListener(n, e => { if (n !== 'pointermove' || e.pointerType === 'mouse') wake(); }, { capture: true, passive: true });
  // 自定义键位：开着时不能走动，引导先收起来
  const fit = layout({ ui, c, lift, keys: { hop, sink }, onset: v => { if (!R.on) return; tour.pause(v); release(); if (v) hush(); } });
  // 画质：从右上角“设置”开关。开着时照样能走、能看，别的按钮先收起来，只留“设置”
  const look = tune({ ui, Q, onset: v => { tops(); if (!R.on) return; tour.pause(v); release(); if (v) hush(); } });
  // 指一下“设置”在哪。别的提示、面板都没有了才轮到它
  const aim = tuneTour({ ui, locked: () => R.locked, mouse: () => input.mouse, busy: () => tour.on || open || shot.on || look.on || fit.on || big.classList.contains('on') || !!ui.querySelector('.dv-tilt.on, .fh :is(.fh-bar, .fh-steps):not([hidden]), .dv-tale:not([hidden])') });
  // 松开所有按住的东西。切到后台、失焦、退出时都走这里
  const release = () => { R.held.clear(); pads.clear(); walk = pinch = null; R.lifts = 0; idle(); for (const b of lift.children) b.classList.remove('on'); }, unlock = () => { if (R.locked) document.exitPointerLock(); };
  // 摇杆没按的时候停在老地方，淡淡的，让人知道按哪里
  const idle = () => { stick.hidden = !(R.on && input.touch); stick.className = 'stick idle'; stick.style.left = stick.style.top = knob.style.transform = ''; };
  // 跳和起飞。连按两下，第一下照样马上跳起来，不等第二下
  const fly = v => { const b = R.body; if (!b.soar(v)) { if (!v) tour.did('land'); say('下面没有能落脚的地方', 3); hop.classList.remove('no'); void hop.offsetWidth; hop.classList.add('no'); } else { buzz(18); if (v) { tour.did('jump'); tour.did('fly'); } else tour.did('land'); if (tour.on || input.touch) taught = told = true; else if (!v) { if (taught) hush(); } else if (!taught) { taught = told = true; say('空格上升，Q 下降，再连按两下空格落下', 5); } else hush(); } }, calm = matchMedia('(prefers-reduced-motion: reduce)'), buzz = n => { try { navigator.vibrate?.(n); } catch {} }, leap = () => { const now = performance.now(); if (now - hopAt < DOUBLE) { hopAt = -1e9; fly(!R.body.fly); } else { hopAt = now; R.body.jump(); tour.did('jump'); } };
  // 手机上滑动的方向，只记在这台设备上。电脑不受影响
  const BACK = 'pgr-level-look-back'; let reversed = false; try { reversed = !!localStorage.getItem(BACK); } catch {} const flip = () => { reversed = !reversed; try { reversed ? localStorage.setItem(BACK, 1) : localStorage.removeItem(BACK); } catch {} };
  const swipe = (p, dx, dy, t) => { const v = Math.hypot(dx, dy) / clamp(t - (p.at ?? t - 16), 8, 50); p.at = t; p.v = p.v === undefined ? v : p.v + (v - p.v) * .4; turn(dx, dy, SWIPE * clamp(1 + (p.v - 1.2) * .5, 1, FLICK) * (reversed ? 1 : -1)); };
  const under = (x, y) => { const w = c.clientWidth, h = c.clientHeight; return x < w * (w > h ? .45 : .5) && y > (w > h ? 64 : h * .5); };
  const turn = (dx, dy, k = 1) => { const f = 2 * Math.tan(R.fov * Math.PI / 360) / height() * k; R.yaw += dx * f; R.pitch = clamp(R.pitch + dy * f, -LOOK, LOOK); };
  const eat = e => { e.stopImmediatePropagation(); if (e.cancelable) e.preventDefault(); }, on = (t, n, f, o = {}) => t.addEventListener(n, e => { if (R.on) f(e); }, { capture: true, ...o });
  // carry：飞进来的路上就一直在滚的，那一下不算数；停过一下再滚就算
  on(c, 'wheel', e => { eat(e); const now = performance.now(); if (now - wheelT > 200) carry = false; wheelT = now; const pad = e.ctrlKey && Math.abs(e.deltaY) < 50 ? 6 : 1; /* 触控板双指张合，浏览器报成带 Ctrl 的小滚轮 */ if (!carry && !open) zoomBy(Math.exp(-clamp(e.deltaY * (e.deltaMode ? 32 : 1) * pad, -240, 240) * .0016)); }, { passive: false });
  on(c, 'dblclick', eat);
  // 屏幕上只有这一根手指时，之前没收到抬手的（来电、切走、系统手势）都清掉，不然会一直当成两根手指，走不动也转不了
  const fresh = () => { for (const [k, p] of pads) if (p.touch) pads.delete(k); walk = pinch = null; R.lifts = 0; for (const b of lift.children) b.classList.remove('on'); idle(); };
  // 画布上的触摸全归这里，苹果手机的双击放大、放大镜都不出来
  for (const n of ['touchstart', 'touchend']) on(c, n, e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  on(document, 'touchend', e => { if (!e.touches.length) setTimeout(() => { if (R.on && !fingers) fresh(); }); }); let fingers = 0; for (const n of ['touchstart', 'touchend', 'touchcancel']) document.addEventListener(n, e => { fingers = e.touches.length; }, { capture: true, passive: true });
  on(c, 'pointerdown', e => { eat(e); if (R.locked) return; if (e.isPrimary && e.pointerType === 'touch') fresh(); try { c.setPointerCapture(e.pointerId); } catch {} const p = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), far: 0, touch: e.pointerType === 'touch', dead: false }; pads.set(e.pointerId, p); if (open) { sheet(false, false); p.dead = p.touch; } if (fit.on) p.dead = true; if (!p.touch) return; lift.hidden = false; if (p.dead || pinch) { p.dead = true; return; } hushSoon();
    const all = [...pads].filter(([, a]) => a.touch && !a.dead); if (all.length === 2 && !pinch) { const [[, a], [, b]] = all, both = !walk && !under(p.x, p.y), quick = p.t - Math.min(a.t, b.t) < 120 && a.far + b.far < 12 && Math.hypot(a.x - b.x, a.y - b.y) < Math.max(innerWidth, innerHeight) * .45; if (both || quick) { pinch = { ids: all.map(x => x[0]), d: Math.max(24, Math.hypot(a.x - b.x, a.y - b.y)) }; walk = null; idle(); return; } }
    if (!walk && under(p.x, p.y)) { walk = { id: e.pointerId, x: 0, y: 0, run: false }; p.x0 = clamp(p.x, RIM, c.clientWidth); p.y0 = clamp(p.y, RIM, c.clientHeight - RIM); stick.className = 'stick'; seat(p); push(p); stick.hidden = false; } });
  const seat = p => { stick.style.left = p.x0 + 'px'; stick.style.top = p.y0 + 'px'; };
  // 推到头是跑，松回来一点才变回走，免得在边上来回跳
  const push = p => { const x = p.x - p.x0, y = p.y - p.y0, l = Math.hypot(x, y), k = l > KNOB ? KNOB / l : 1; walk.run = l > STICK * (walk.run ? .95 : 1.12); stick.classList.toggle('run', walk.run); knob.style.transform = `translate(${x * k}px,${y * k}px)`; const a = clamp((l - 4) / (STICK * .85 - 4), 0, 1); walk.x = l ? x / l * a : 0; walk.y = l ? -y / l * a : 0; };
  const hushSoon = () => { if (told || tour.on) return; told = true; clearTimeout(tipT); tipT = setTimeout(hush, 2500); };
  on(c, 'pointermove', e => { eat(e); if (R.locked) return; const p = pads.get(e.pointerId); if (!p || p.dead) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; p.far += Math.abs(dx) + Math.abs(dy);
    if (pinch?.ids.includes(e.pointerId)) { const [a, b] = pinch.ids.map(i => pads.get(i)), d = Math.max(24, Math.hypot(a.x - b.x, a.y - b.y)); zoomBy(d / pinch.d); pinch.d = d; return; }
    if (walk?.id === e.pointerId) { push(p); return; }
    if (p.touch) swipe(p, dx, dy, e.timeStamp); else { turn(dx, dy, 1.15); if (p.far > 40) uncall(); } });
  // 松手的事件照样传给地图：手指可能是在地图上按下的，地图要知道它抬起来了
  const up = e => { const p = pads.get(e.pointerId); pads.delete(e.pointerId); if (walk?.id === e.pointerId) { walk = null; idle(); } /* 双指总有一根先抬起来，剩下那根不能接着转视角 */ if (pinch?.ids.includes(e.pointerId)) { pinch = null; for (const o of pads.values()) o.dead = true; } if (e.type === 'pointerup' && p && !p.touch && e.button === 0 && p.far < 6 && !input.touch && !shot.on && !look.on) lock(); };
  on(c, 'pointerup', up); on(c, 'pointercancel', up); on(c, 'lostpointercapture', up);
  // 刚松开鼠标的一秒左右，浏览器不让再锁
  const lock = () => { const no = () => R.on && !R.locked && say('刚松开鼠标，等一下再点', 2); try { c.requestPointerLock()?.catch?.(no); } catch { no(); } };
  // 操作说明：打开时松开鼠标、停住；关掉时，原来锁着鼠标的接着锁上（按 Esc 关的浏览器不让锁，点一下就行）
  const list = () => page.keys.draw(createElement(Keys, { touch: input.touch, tale: tales.length ? !tale.off : null, reversed, act: { close: () => sheet(false), tale() { tale.toggle(); list(); }, flip() { flip(); list(); }, fit() { shot.set(false); sheet(false); fit.set(true); }, again() { sheet(false); aim.again(); tour.stop(); tour.start(input.touch ? 'touch' : 'pc', untold(), true); } } }));
  // 中途换了手指或鼠标：提示、升降按钮、操作说明一起换
  input.on(() => { if (!R.on) return; if (input.touch) { uncall(); unlock(); } else fit.set(false); lift.hidden = !input.touch; if (!walk) idle(); if (open) list(); else { tour.swap(input.touch ? 'touch' : 'pc', untold()); hush(); } beckon(); });
  const sheet = (v, relock = true) => { if (v === open) return; if (v) { fit.set(false); look.set(false); } open = v; onsheet(v); tour.pause(v); if (v) { after = null; uncall(); back = R.locked; release(); hush(); list(); unlock(); } keys.hidden = !v; document.activeElement?.blur?.(); if (!v && back && relock) lock(); beckon(); };
  const mouse = steady((x, y) => turn(-clamp(x, -400, 400), -clamp(y, -400, 400), 1.15)); on(document, 'mousemove', e => { if (R.locked) mouse.move(e.movementX, e.movementY, e.timeStamp); });
  document.addEventListener('pointerlockchange', () => { mouse.clear(); if (R.locked) { pads.clear(); uncall(); tour.did('lock'); if (!tour.on && !locks++) say([['lock-simple', '鼠标锁定了，按 L 或 Esc 松开']], 2.5); } else if (R.on) { unlocked = performance.now(); hush(); } beckon(); });
  addEventListener('keydown', e => { if (!R.on || e.metaKey || e.ctrlKey || e.altKey) return; const k = e.code, own = document.activeElement?.closest?.('#dive button');
    if (look.on && look.bar.contains(document.activeElement) && /^(Arrow|Home|End|Page|Enter|Space)/.test(k)) { e.stopImmediatePropagation(); return; } if (k === 'Tab' || /^F\d/.test(k) || own && (k === 'Enter' || k === 'Space')) { e.stopImmediatePropagation(); return; } eat(e); if (e.repeat) return;
    const act = ACT.get(k), g = led(); if (g && (k === 'Enter' || k === 'NumpadEnter')) { g.next(); return; } if (g && act === 'esc' && !R.locked) { if (performance.now() - unlocked > 250) g.skip(); return; } if (g && /^(help|photo|snap|read|door|ghost|full)$/.test(act)) { g.nudge(); return; }
    if (act === 'esc') { if (fit.on) fit.set(false); else if (look.on) look.set(false); else if (shot.on) shot.set(false); else if (open) sheet(false, false); else if (R.locked) unlock(); else if (tour.on && performance.now() - unlocked > 250) tour.stop(); else if (performance.now() - unlocked > 250) exit(); } else if (act === 'help') { shot.set(false); sheet(!open); } else if (act === 'photo') shot.set(!shot.on); else if (act === 'snap') shot.snap(); else if (act === 'read') tale.read(); else if (act === 'door') toggleDoor(); else if (act === 'ghost') toggleGhost(); else if (act === 'lock') { if (R.locked) unlock(); else if (input.mouse && !open && !shot.on && !look.on) lock(); } else if (act === 'full') { if (full.can) full.toggle(); } else if (act && !open && !fit.on) { uncall(); R.held.add(k); if (act === 'jump') leap(); } }, { capture: true });
  addEventListener('keyup', e => { R.held.delete(e.code); if (ACT.get(e.code) === 'run') for (const k of [...R.held]) if (ACT.get(k) === 'run') R.held.delete(k); if (R.on) e.stopImmediatePropagation(); }, { capture: true });
  // 屏幕横竖一换，按着的位置都不作数了，全部松开。浏览器的顶栏收起、出来不算
  let flat = null, was = ''; const turned = () => { const n = c.clientWidth + ',' + c.clientHeight; if (n === was) return; was = n; fit.apply(); const f = c.clientWidth > c.clientHeight; if (f === flat) return; if (flat !== null) { for (const p of pads.values()) p.dead = true; walk = pinch = null; idle(); } flat = f; };
  addEventListener('blur', release); addEventListener('pagehide', release); document.addEventListener('visibilitychange', () => { if (document.hidden) release(); });
  // 按下就算，不等抬手。按着的时候手指滑动照样转视角，不用抬起来换地方
  for (const b of lift.children) { let at = null; const off = () => { at = null; hop.classList.remove('on'); sink.classList.remove('on'); R.lifts = 0; };
    b.addEventListener('pointerdown', e => { e.preventDefault(); if (!R.on || open || fit.on || at && !e.isPrimary) return; if (e.isPrimary && e.pointerType === 'touch') fresh(); at = { id: e.pointerId, x: e.clientX, y: e.clientY }; buzz(8); try { b.setPointerCapture(e.pointerId); } catch {} b.classList.add('on'); hushSoon(); if (b === sink && !R.body.fly) say('飞起来以后，按住这里下降', 2); else if (b === sink) { R.lifts = -1; const now = performance.now(); if (now - sinkAt < DOUBLE) { sinkAt = -1e9; R.lifts = 0; fly(false); } else sinkAt = now; } /* 连点两下升、连点两下降都落下，和《我的世界》一样 */ else { leap(); R.lifts = R.body.fly ? 1 : 0; } });
    b.addEventListener('pointermove', e => { if (at?.id !== e.pointerId) return; swipe(at, e.clientX - at.x, e.clientY - at.y, e.timeStamp); at.x = e.clientX; at.y = e.clientY;
      // 飞着的时候，手指从一个键滑到另一个，跟着换成那个；滑到缝里和外面不变。按的是手指真的在哪，切开的按键也认得准
      if (R.body.fly && R.lifts) { const o = document.elementFromPoint(at.x, at.y)?.closest('.lift button'); if (o && !o.classList.contains('on')) { hop.classList.toggle('on', o === hop); sink.classList.toggle('on', o === sink); R.lifts = o === hop ? 1 : -1; buzz(8); } } });
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, e => { if (at?.id === e.pointerId) off(); }); b.oncontextmenu = e => e.preventDefault(); }
  // 右边一直是这两个键。竖着是上下两个，横着是一个大按键斜着切成两半，右上是跳，左下是降。起飞、落地只有跳那个变成升，降不变（Alan 2026-12-27 画图定的）
  const dress = () => { const b = R.body, f = b.fly, g = b.ghost, s = `${+f}|${+g}`; if (s === flew) return; flew = s; lift.classList.toggle('fly', f); hop.setAttribute('aria-label', tr(f ? '上升' : '跳')); };
  const turn90 = tilt(ui); // 手机上先提转屏幕，收起以后才开始引导，再做 f
  R.tilt = f => { const go = () => { if (!R.on) return; if (!tour.on) lead(); f(); }; if (!(input.touch && turn90.show(go))) go(); };
  const lead = () => tour.start(input.touch ? 'touch' : 'pc', untold());
  let tales = []; const untold = () => [...tales.length && !tale.off ? [] : ['tale'], ...c.requestPointerLock ? [] : ['lock']];
  // list：这里发生过的事，给剧情点用
  R.start = (solid, at, yaw, pitch, spec, list = []) => { release(); shot.set(false); tales = list; tale.start(list, new Body(solid, spec).put(at.x, at.y, at.z), yaw); plantMechs(solid); R.on = true; stir = performance.now(); wheelT = spec.wheel ?? -1e9; carry = true; told = false; open = back = false; keys.hidden = true; stuck = 0; hinted = -1e9; R.body = new Body(solid, spec); R.body.put(at.x, at.y, at.z); R.yaw = yaw; R.pitch = pitch; R.fov = fovOf(c.clientWidth / c.clientHeight); R.zoom = z = 1; span = 1; hopAt = sinkAt = -1e9; flew = null; taught = false; dress(); if (Q.fell) say('上次画质调得太高，这台设备没撑住，已经换回自动', 6); idle(); lift.hidden = !input.touch; document.activeElement?.blur?.(); dip = sank = fell = 0; if (!input.touch) { if (tour.due) lead(); else call(4); } beckon(); };
  R.stop = () => { aim.hide(); fit.set(false); look.set(false); turn90.stop(); tour.stop(); R.on = open = false; uncall(); shot.set(false); tale.stop(); plantMechs(null); nearDoor = null; doorShown = ''; doorBtn.hidden = true; ghostShown = ''; ghostBtn.hidden = true; held = false; gauge.hidden = true; c.style.cursor = ''; keys.hidden = true; fade(); release(); hush(); unlock(); beckon(); lift.hidden = stick.hidden = true; };
  const holds = n => [...R.held].some(k => ACT.get(k) === n);
  R.frame = dt => { turned(); beckon(); fade(); const b = R.body; let x = 0, y = 0, rise = R.lifts > 0 && !b.fly ? 0 : R.lifts, fast = false, glass = 1; for (const k of R.held) { const a = ACT.get(k); if (a === 'walk') { x += MOVE[k][0]; y += MOVE[k][1]; } else if (a === 'rise' || a === 'jump' && b.fly) rise++; else if (a === 'sink') rise--; else if (a === 'run') fast = true; else if (a === 'zoom') glass = GLASS; } const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } if (walk) { x += walk.x; y += walk.y; fast ||= walk.run; }
    span += (Q.wide - span) * (1 - Math.exp(-dt * 7)); const s = (fast ? RUN : WALK) * (b.fly ? SOAR : 1), sn = Math.sin(R.yaw), cs = Math.cos(R.yaw); wish.set((x * cs - y * sn) * s, 0, (-x * sn - y * cs) * s); b.fast = fast;
    q.setFromEuler(E.set(R.pitch, R.yaw, 0));
    const air = b.air, vy = b.v.y; b.step(dt, wish, clamp(rise, -1, 1)); if (!b.fly && b.ghost) b.ghost = false; fell = air ? Math.min(fell, vy) : 0; if (air && !b.air && !b.fly && fell < -3) { sank = calm.matches ? 0 : Math.min(.09, -fell * .009); buzz(10); fell = 0; } sank *= Math.exp(-dt * 9); dip += (sank - dip) * (1 - Math.exp(-dt * 30)); aim.frame(dt); tour.frame(dt, b.eye, R.yaw, R.pitch, b.fly, { walk: x || y, run: fast && (x || y), rise: b.fly && (holds('rise') || holds('jump') || R.lifts > 0), sink: b.fly && (holds('sink') || R.lifts < 0) }); hand.frame(); if (dt > 0) nudge(b, dt, wish.length(), rise); z *= Math.pow(Math.max(least(), Math.min(R.zoom * glass, NEAR * 1.6)) / z, 1 - Math.exp(-dt * 14)); R.fov = Math.atan(base() / z) * 360 / Math.PI; dress(); tale.frame(b.eye, q, R.fov, c.clientWidth, c.clientHeight, b.solid); nearDoor = doorHit(b.eye); drawMechs(b.eye, q, R.fov, c.clientWidth, c.clientHeight, b.solid); drawDoor(); drawGhost(); shot.frame(); };
  tops(); return R;
}
export { EYE };

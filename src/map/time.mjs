// 拖时间：底下一条横着的时间，一拨人一条线，走到一处的线并到一起。拖到哪，地图上几拨人就一起走到那时候在的地方。
//   网址是 #follow-章~第几站t。打开就自动往后放；一碰时间条就停下，归人拖。镜头只在打开时把整章放进画面，之后不动，地图随便拖、缩放。
//   一件事占一格，不按真的日子排，原作多半没写日子。人在下一件事快到时才动身，所以线和人是同时动的。
import { el, btn, icon, face, small, tall, tr } from '../shared/shell.mjs';
import { clamp } from './engine.mjs';
import { stage, soft, mix } from './stage.mjs';
import { plates } from './nick.mjs';
const STAY = 4.4, HEAD = 42, TAIL = 26, CELLS = 240; // 自动放时一件事停几秒；时间条左边留给头像、右边留的空；并线算多细

// ui：faces 头像；share() 复制链接；stop() 不看了；moved() 重新算画面让出多少；at() 换了一站
export function timeline({ m, line, ui }) {
  const box = document.body.appendChild(el('section', '')), Z = stage({ m, line }); box.id = 'time'; box.hidden = true; box.setAttribute('aria-label', tr('拖时间'));
  // G 是每拨人；E 是所有的站，按剧情先后；t 是讲到第几件事，可以是小数
  let G = [], E = [], N = 0, on = false, t = 0, told = -1, playing = false, drag = false, all = [], men = [], tags = [], cap, bar, cv, pp, tools, W = 0, H = 0, R = 0, k = 1, rows = [], pics = [], since = 0, aside = 0, nick = null;
  const now = () => E[clamp(Math.floor(t + .12), 0, N - 1)];
  // 讲到 t 时这拨人走到第几步，还没出场是 -1。到下一站前的一会儿才动身
  const step = (g, t) => { const S = g.stops; if (t < S[0].r) return -1; let n = 0; while (S[n + 1] && S[n + 1].r <= t) n++; const next = S[n + 1]; if (!next) return n; const a = Math.max(S[n].r + .45, next.r - 1.3); return t <= a ? n : n + soft((t - a) / (next.r - a)); };
  // 头像：挤在一处就并排站开，次序固定，换谁讲都不换位置
  const crowd = (list, dt) => { const spots = [], out = []; for (const p of list) { const { man, q } = p; if (!q?.ok) { man.style.opacity = 0; man.side = null; continue; } const near = spots.find(s => Math.hypot(s[0].q.x - q.x, s[0].q.y - q.y) < 30); near ? near.push(p) : spots.push([p]); }
    for (const s of spots) { const half = p => p.big ? 26 : 19; let X = -s.reduce((a, p) => a + half(p), 0); for (const p of s) { const { man, q } = p, to = X + half(p), z = p.big ? 1.12 : .8, e = 1 - Math.exp(-dt * 8); X += 2 * half(p); if (man.side == null) { man.side = to; man.k = z; } man.side += (to - man.side) * e; man.k += (z - man.k) * e; const x = q.x + man.side; man.style.opacity = 1; man.style.zIndex = p.big ? 3 : 1; man.style.transform = `translate(${(x - 22).toFixed(1)}px,${(q.y - 54).toFixed(1)}px) scale(${man.k.toFixed(3)})`; out.push({ i: p.i, live: p.big, r: [x - 22 * man.k, q.y - 10 - 44 * man.k, x + 22 * man.k, q.y - 6] }); } } return out; };

  // 底下那条时间
  const xOf = r => HEAD + r * (W - HEAD - TAIL) / Math.max(1, N - 1), yOf = i => (small ? 9 : 15) + R / 2 + i * R, Y = (i, r) => { const q = clamp(r / Math.max(1, N - 1), 0, 1) * CELLS, a = Math.floor(q); return mix(rows[i][a], rows[i][Math.min(CELLS, a + 1)], q - a); };
  // 在一处的几拨人，线并到一起；分开走，线就分开
  const weave = () => { rows = G.map(() => []); for (let j = 0; j <= CELLS; j++) { const r = j / CELLS * (N - 1), at = G.map(g => { const f = step(g, r + .02); return f < 0 ? null : g.stops[Math.round(f)].p; }); G.forEach((g, i) => { if (!at[i]) { rows[i].push(yOf(i)); return; } const S = G.map(o => o.i).filter(q => at[q] === at[i]); rows[i].push(S.reduce((a, q) => a + yOf(q), 0) / S.length + (S.indexOf(i) - (S.length - 1) / 2) * 6.5); }); } for (let n = 0; n < 5; n++) for (const r of rows) for (let j = 1; j < CELLS; j++) r[j] = (r[j - 1] + r[j] * 2 + r[j + 1]) / 4; };
  const strip = () => { const x = cv.getContext('2d'), ink = getComputedStyle(cv).color, bg = getComputedStyle(bar).backgroundColor; x.setTransform(k, 0, 0, k, 0, 0); x.clearRect(0, 0, W, H); x.lineCap = 'round';
    G.forEach((g, i) => { const a = g.stops[0].r, z = Math.min(N - 1, g.stops.at(-1).r + .6), path = (p, q) => { x.beginPath(); for (let r = p; ; r = Math.min(q, r + .05)) { r === p ? x.moveTo(xOf(r), Y(i, r)) : x.lineTo(xOf(r), Y(i, r)); if (r >= q) break; } x.stroke(); }; x.strokeStyle = g.c; x.globalAlpha = .3; x.lineWidth = 4; path(a, z); x.globalAlpha = 1; if (t > a) path(a, Math.min(z, t)); x.lineWidth = 1.6; for (const s of g.stops) { x.beginPath(); x.arc(xOf(s.r), Y(i, s.r), 4, 0, 7); x.fillStyle = s.r <= t + .05 ? g.c : bg; x.fill(); x.stroke(); }
      const im = pics[i], y = yOf(i), r = small ? 7 : 9.5; x.save(); x.beginPath(); x.arc(15, y, r, 0, 7); x.fillStyle = g.c; x.fill(); x.clip(); if (im?.complete && im.naturalWidth) { const s = Math.min(im.naturalWidth, im.naturalHeight); x.drawImage(im, (im.naturalWidth - s) / 2, 0, s, s, 15 - r, y - r, r * 2, r * 2); } else { x.fillStyle = '#fff'; x.font = '11px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(tr(g.who)[0], 15, y); } x.restore(); x.beginPath(); x.arc(15, y, r, 0, 7); x.lineWidth = 1.5; x.stroke(); });
    const h = xOf(Math.min(t, N - 1)); x.strokeStyle = x.fillStyle = ink; x.lineWidth = 2; x.beginPath(); x.moveTo(h, 3); x.lineTo(h, H - 3); x.stroke(); x.beginPath(); x.roundRect(h - 6, 1, 12, small ? 7 : 11, 3); x.fill(); };

  // 讲到哪一件：字幕、朗读用的说明、网址一起换。拖着的时候网址先不改，松手再改（有的浏览器嫌改得太勤会报错）
  const tell = () => { const e = now(); if (told === e.r) return; told = e.r; cap.style.setProperty('--c', e.g.c); cap.replaceChildren(el('p', '', el('i', 'dot'), el('b', '', e.name), el('span', '', e.g.who), ui.door(e.p), ui.note(all[e.j])), el('p', 'text', e.say)); cv.setAttribute('aria-valuenow', e.r + 1); cv.setAttribute('aria-valuetext', `${tr(e.g.who)} ${tr(e.name)}`); const o = tags.find(o => o.p === e.p); if (o.name !== e.name) { o.e.textContent = tr(o.name = e.name); o.w = o.h = 0; } if (!drag) ui.at(); };
  const lit = () => { pp.replaceChildren(icon(playing ? 'pause' : 'play')); pp.title = tr(playing ? '暂停' : '自动播放'); pp.setAttribute('aria-label', pp.title); }, pause = () => { if (on && playing) { playing = false; lit(); } }, play = () => { if (t >= N - 1) t = 0; playing = true; lit(); }, seek = r => { pause(); t = clamp(r, 0, N - 1); tell(); };
  const room = () => on ? Math.max(0, innerHeight - cap.getBoundingClientRect().top) : 0;
  // 大小跟着屏幕走，转屏、改窗口时重排。电脑上开着左边的面板时，时间条窄一点
  const side = () => document.body.classList.contains('panelled') ? 340 : 0, size = () => { const hand = small || tall; aside = side(); R = small ? 15 : 21; H = G.length * R + (small ? 14 : 24); W = Math.min(780, innerWidth - (hand ? 72 : 430 + aside)); k = Math.min(2, devicePixelRatio || 1); Object.assign(cv.style, { width: W + 'px', height: H + 'px' }); cv.width = W * k; cv.height = H * k; box.style.setProperty('--strip', Math.max(46, H) + 'px'); (hand ? box : bar).append(tools); /* 手机上收到右上角，和走路线时一样 */ Z.fresh(); weave(); };
  const name = () => { tags.forEach(o => o.e.remove()); tags = Z.places(E).map(p => { const n = E.find(e => e.p === p).name; return { p, name: n, e: box.insertBefore(el('div', 'lb' + (p.spare ? ' guess' : ''), n), box.firstChild) }; }); };
  addEventListener('resize', () => { if (on) { size(); ui.moved(); } });

  return { get on() { return on; }, get playing() { return playing; }, get at() { return t; }, get n() { return on ? now().r + 1 : 0; }, get now() { return on ? all[now().j] : null; }, get mark() { return on ? '~' + (now().r + 1) + 't' : ''; }, room, seek, play, pause, go: d => seek(now().r + d),
    // 地图上点了一个地方：是这一章去过的，就跳到下一次有人到那里的时候
    tap(p) { if (now().p === p) return false; /* 已经在这里了，再点就开它的卡片 */ const e = E.find(e => e.p === p && e.r > t + .1) || E.find(e => e.p === p); if (e) seek(e.r); return !!e; },
    // n 从第几站开始（1 是头一站）；hold 是先停着不放
    start(gs, list, seq, n = 1, hold = false) { this.stop(); all = list; ({ groups: G, events: E } = Z.load(gs, all, seq, ui.faces)); N = E.length; t = clamp(n - 1, 0, N - 1); told = -1; playing = !hold;
      men = G.map(g => { const e = el('div', 'man', face(g.pic || g.who, ui.faces[g.pic])); e.title = tr(g.who); e.style.setProperty('--c', g.c); return e; }); pics = G.map(g => g.pic && Object.assign(new Image(), { src: ui.faces[g.pic] })); cap = el('div', 'cap'); cap.setAttribute('aria-live', 'polite'); cv = el('canvas'); pp = btn('play', '自动播放', () => playing ? pause() : play()); tools = el('div', 'tools', btn('', '复制这一站的链接', () => { pause(); ui.share(); }, icon('link-simple')), btn('', '不走了', ui.stop, icon('x'))); bar = el('div', 'bar sheet', pp, cv); box.replaceChildren(...men, cap, bar); nick = plates(box, gs, ui.faces, G.map(g => g.c)); lit();
      cv.tabIndex = 0; for (const [a, v] of [['role', 'slider'], ['aria-label', tr('拖时间')], ['aria-valuemin', 1], ['aria-valuemax', N]]) cv.setAttribute(a, v); const at = e => seek((e.clientX - cv.getBoundingClientRect().left - HEAD) / (W - HEAD - TAIL) * (N - 1));
      cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); drag = true; at(e); }; cv.onpointermove = e => { if (drag) at(e); }; cv.onpointerup = cv.onpointercancel = () => { if (!drag) return; drag = false; ui.at(); }; cv.onkeydown = e => { const r = { ArrowLeft: now().r - 1, ArrowRight: now().r + 1, Home: 0, End: N - 1 }[e.key]; if (r == null || e.ctrlKey || e.metaKey || e.altKey) return; e.preventDefault(); e.stopPropagation(); seek(r); };
      on = true; box.hidden = false; document.body.classList.add('walking', 'timing'); m.far = tall ? 4300 : 0; name(); size(); tell(); ui.moved(); Z.see(Z.places(E), 520, room()); },
    stop() { if (!on) return; on = playing = drag = false; box.hidden = true; box.replaceChildren(); tags = []; document.body.classList.remove('walking', 'timing'); m.far = 0; },
    // 左边的面板开了、关了
    lay() { if (on && aside !== side()) size(); },
    draw(x, dt) { if (playing && !document.hidden && !drag) { t = Math.min(N - 1, t + Math.min(dt, .1) / STAY); if (t >= N - 1) pause(); } tell(); if ((since += dt) > .5) { since = 0; if (Z.seat(E)) { name(); weave(); told = -1; } } const ev = now(), at = G.map(g => step(g, t)), seen = new Map(); x.save();
      for (const g of G) { Z.stroke(x, Z.curve(g, Math.max(0, at[g.i]), g.stops.length - 1), g.c, 1.6, .35, [2, 7]); if (at[g.i] > 0) Z.stroke(x, Z.curve(g, 0, at[g.i]), g.c, 4.5, .9); } for (const e of E) if (e.r <= t + .1) seen.set(e.p, e.g.c); for (const { p } of tags) Z.dot(x, p, seen.get(p) || '#8a9599', p === ev.p ? 8 : 4.5, seen.has(p)); x.restore();
      const walls = Z.solid([bar, cap, tools]), heads = crowd(G.map(g => ({ i: g.i, man: men[g.i], q: at[g.i] < 0 ? null : Z.on(g, at[g.i]), big: g === ev.g })), dt), boxes = [...heads.map(h => h.r), ...nick(heads)(walls)], here = new Set(at.map((f, i) => f >= 0 && G[i].stops[Math.round(f)].p)), rank = o => o.p === ev.p ? 0 : here.has(o.p) ? 1 : 2; for (const o of tags) o.e.classList.toggle('on', o.p === ev.p); Z.lay([...tags].sort((a, b) => rank(a) - rank(b)), [...walls, ...boxes]); strip(); } };
}

// 沿着路线走。几个人的头像像棋子一样立在同一张图上，按剧情里的先后一个一个往前走；点一个人，就只跟着他走。
//   打开就自动播放；点了上一站、下一站、头像、小图，就停下来由人自己点。
//   自己拖、缩放了地图，镜头就归他：播放停着等，字幕上面出一个钮（#rejoin）。点了镜头回到这一站，刚才在播的接着播；点下一站也会跟回去。人先走，走到了再出那里发生的事；走到一半再点一下，就直接走到。
//   地图一直占满屏幕。文字是底下的一两行字幕（#tale），没有底板；电脑上操作条（#walk）在字幕下面，手机上缩在右上角。
//   图上没有的地方，在空海面上暂放一处（near.mjs），虚线接过去，底下挂一张小图（#dock）。人和镜头照样走过去，和有位置的站一个走法。
//   小图互相挡着时，只露眼下用得着的，别的只剩一个点。
// 分镜：打开时先看整章的线，然后一段路一个镜头。先把这段路的两头都让进画面，人再动身，镜头跟着往他要去的地方慢慢挪；两头本来就看得清，镜头就不先动。
//   不用走路的也要看得出换了人：新出场的从上面落下来，本来就在的跳一下，脚下荡开一圈再出字；镜头挪过去，本来就对着这里的就再推近一截，推到头了退回来。
//   飞的弧线见 engine.mjs 的 arc（van Wijk 和 Nuij），快慢两头加减速、中间匀速。
import { el, btn, icon, face, small, tall, tr } from '../shared/shell.mjs';
import { COLORS } from './trail.mjs';
import { clamp } from './engine.mjs';
const mix = (a, b, t) => a + (b - a) * t, soft = t => t * t * (3 - 2 * t), glide = t => { const r = .22, v = 1 / (1 - r); return t < r ? v * t * t / 2 / r : t > 1 - r ? 1 - v * (1 - t) ** 2 / 2 / r : v * (t - r / 2); };
const FAR = 2600, WALK = [3, 6], ACT = .6; // 镜头最远退到哪；一段路走几秒；落下来、跳一下用几秒

// ui：faces 头像；shot(s) 小图；where(s) 不在图上时怎么说；peek(s, close) 点小图开的卡片里放什么；whole() 看整章；next() 下一章；stop() 不走了；moved() 重新算画面让出多少；pic(s) 这一站的剧情画面；share() 复制这一站的链接；at() 换了一站；label(s) 小图上的地名
export function walk({ m, line, ui }) {
  const body = document.body, put = (t, id, c = '') => { const e = body.appendChild(el(t, c)); e.id = id; e.hidden = true; return e; }, box = put('section', 'walk', 'sheet'), tale = put('div', 'tale'), dock = put('div', 'dock'), peek = put('aside', 'peek', 'sheet'), join = put('button', 'rejoin', 'sheet'), all4 = [box, tale, dock, peek, join]; box.setAttribute('aria-label', tr('沿路线走')); tale.setAttribute('aria-live', 'polite'); peek.setAttribute('role', 'dialog');
  // stations 是所有的站，一拨人挨着一拨人；order 是按剧情先后排的次序；list 是现在这种看法要走的站；only 是只跟着第几拨，null 是一起看；T 是每一拨走到了第几步
  let groups = [], stations = [], order = [], list = [], only = null, at = -1, T = [], playing = false, timer = 0, moving = false, tiles = new Map(), shown = new Set(), sites = [], adrift = 0, loose = false, held = false, back = false, run = 0, names = new Set();
  const hand = () => small || tall, main = s => line.seat(s.stops[0]) || s.stops.map(line.seat).find(Boolean) || null, spots = s => s.stops.map(line.seat).filter(Boolean), lost = s => s.stops.filter(q => !line.placed(q)), key = q => line.keyOf(q), of = (i, k) => stations.find(s => s.i === i && s.k === k);
  const rest = () => { clearTimeout(timer); timer = 0; };
  // 自动播放：走到了，留够读完这段字的时间再走
  const again = ms => { rest(); if (playing && !moving) timer = setTimeout(() => { if (document.hidden || !peek.hidden || body.classList.contains('open')) again(); else if (at < list.length - 1) go(at + 1); else pause(); }, ms || 3600 + Math.min(8000, list[at].text.length * 150)); };
  // 自己动了地图（loose）：held 是动之前在不在播。回来时那段字多半读过了，少等一会儿
  const settled = () => { loose = held = false; join.hidden = true; }, rejoin = play => { const read = !moving; close(); settled(); if (moving) m.land(); playing = play; draw(); const to = still(); if (to) m.fly(to, { least: 1.2 }); seat(true); adrift = .3; again(read ? 3000 : 0); };

  // 镜头
  const edge = () => { const [l, r] = m.sides(); const pad = tiles.size && !tall ? 90 : 60; return { l: l + pad, r: innerWidth - r - pad, t: hand() ? 110 : 150, b: innerHeight - room() - (tiles.size ? hand() ? 80 : 110 : 30) /* 点底下挂着小图 */ }; }, xy = p => m.project(p.x, p.mesh ? p.y : Math.max(0, m.ground(p.x, p.z)) + 1, p.z);
  const seen = p => { const [x, y, z] = xy(p), e = edge(); return z < 1 && x > e.l && x < e.r && y > e.t && y < e.b; };
  // 把几处一起放进画面，不比 least 更近。over 是最远也装不下时差几倍
  const frame = (ps, least, most = FAR) => { const f = k => { const v = ps.map(p => p[k]); return [Math.min(...v), Math.max(...v)]; }, [x0, x1] = f('x'), [z0, z1] = f('z'), e = edge(), w = Math.max(160, e.r - e.l), h = Math.max(120, e.b - e.t), far = Math.max(x1 - x0, z1 - z0), pol = far > 900 ? .55 : .75, need = Math.max(least, (x1 - x0) * innerHeight / (.689 * w), (z1 - z0) * innerHeight / (.689 * h)) * 1.1; return { x: (x0 + x1) / 2, z: (z0 + z1) / 2, dist: Math.min(most, need), pol, az: 0, up: 0, over: need / most }; };
  const base = p => /region|sea/.test(p.kind) ? 560 : Math.max(380, (p.r || 13) * 10), one = ps => ps.length > 1 ? frame(ps, 380) : { x: ps[0].x, z: ps[0].z, dist: base(ps[0]), pol: .8, az: 0, up: 0 };
  const whole = () => { const ps = list.flatMap(spots); if (!ps.length) return null; const c = frame(ps, 520, m.far); return tall && c.over <= 1 ? { ...c, dist: Math.min(m.far, c.dist * 1.15) } : c; /* 竖屏窄，靠下的地方近大远小，会挤出边 */ };
  // 这一站走的是哪段路：从哪到哪。没挪地方、有一头不在图上就是 null
  const legOf = s => { const a = s.k > 0 && main(of(s.i, s.k - 1)), b = main(s); return a && b && a !== b ? [a, b] : null; };
  // 这段路的画面。线弯出去的那一截也装下；近处不凑太近，前后几段看着才连得上
  const scene = s => { const l = legOf(s); if (!l) return spots(s).length ? near(s) : null; const way = line.bend(...l, s.i, s.k); return frame([...l, ...[.25, .5, .75].map(t => { const [x, , z] = way(t); return { x, z }; })], Math.max(420, base(l[1]) * .9)); };
  // 从小图上下来、刚出场：没有来路可看，就推近他到的这一带
  const near = s => { const ps = spots(s); return ps.length > 1 ? one(ps) : { ...one(ps), dist: Math.max(800, base(ps[0]) * 1.8), pol: .75 }; };
  // 停下来看这一站时的镜头：从头打开是整章，别处是这一段路走完的样子
  const still = () => { const s = list[at]; if (at) return settle(scene(s), s); const c = whole(); return c?.over > 1 ? { ...settle({ ...c, over: 0 }, s), over: c.over } : c; /* 整章装不下，先保住第一站 */ }, settle = (c, s) => { const b = main(s); if (!c || !b) return c; const k = c.over > 1 ? 1 : .3; return { ...c, x: mix(c.x, b.x, k), z: mix(c.z, b.z, k) }; };
  const wide = d => d * .689 * Math.min(1.5, m.vw.w / m.vw.h), V = () => (tall ? .9 : .68) * .6;
  // 一段路怎么拍：先去 from（t0 秒），人在 lag 秒动身，走 go 秒，镜头同时从 from 挪到 to。to 是 null 就是镜头不动
  const film = s => { const l = legOf(s), now = { ...m.cur }, b = main(s), a = s.k > 0 ? main(of(s.i, s.k - 1)) : null; let from = null, to = null, go = 0;
    if (l) { const c = scene(s), k = now.dist / c.dist, ok = l.every(seen) && k > .62 && k < 1.6 && c.over <= 1; from = c.over > 1 ? { ...c, x: l[0].x, z: l[0].z } : ok ? now : c; to = c.over > 1 ? { ...c, x: l[1].x, z: l[1].z } : settle({ ...from, over: 0 }, s); go = clamp(Math.hypot(l[1].x - l[0].x, l[1].z - l[0].z) / wide(from.dist) / .1, ...WALK); }
    else { let c = b ? near(s) : a && one([a]); if (c && b) { const D = c.dist, off = Math.hypot(c.x - now.x, c.z - now.z) / wide(now.dist), far = d => Math.abs(Math.log(now.dist / d)); c.dist = clamp(now.dist, D * .7, D * 1.35); if (off < .15 && far(c.dist) < .2) c.dist = [.78, .6, 1.1].map(k => D * k).find(d => d < now.dist && far(d) > .2) || D * 1.1; } if (c && (b || !seen(a))) from = to = c; go = s.k > 0 && a !== b ? WALK[0] : 0; }
    const act = b && !go ? s.k > 0 && a === b || line.stood(s.i) ? 'hop' : 'in' : '';
    const arc = from && from !== now ? m.arc(now, from) : null, S = arc ? arc.S * 1.42 : 0, t0 = S < .02 ? 0 : clamp(S / V(), 1, 3.4), lag = go ? t0 * .75 : act ? Math.max(.15, t0 - .75) : 0, sec = Math.max(t0, lag + (go || (act ? ACT : 0)), .6);
    const trip = t => { const e = glide(t), [u, z] = arc.at(e); return { x: mix(now.x, from.x, u), z: mix(now.z, from.z, u), dist: now.dist * z, pol: mix(now.pol, from.pol, e), az: mix(now.az, from.az, e), up: 0 }; };
    const track = t => { const q = t * sec, u = go ? soft(clamp((q - lag) / go, 0, 1)) : 1, c = q < t0 ? trip(q / t0) : from; return go && from ? { ...c, x: c.x + (to.x - from.x) * u, z: c.z + (to.z - from.z) * u, up: 0 } : c; };
    return { to, sec, track: to && track, act, who: t => go ? soft(clamp((t * sec - lag) / go, 0, 1)) : act ? clamp((t * sec - lag) / ACT, 0, 1) : 1 }; };
  const aim = () => { if (at < 0 || moving) return; const to = still(); if (to) m.fly(to); };

  // 小图：挂在暂放的那一点底下，跟着地图走
  const thumb = q => { const src = ui.shot(q); if (!src) return el('div', 'shot none', icon('question')); const i = el('img', 'shot'); i.src = src; i.alt = ''; i.onerror = () => i.replaceWith(icon('cube')); return i; }, high = p => p.mesh ? p.y : Math.max(0, m.ground(p.x, p.z)) + 1, box4 = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const where = () => list.flatMap(s => s.stops.map(line.seat)), lay = () => { sites = where(); names = new Set(list.flatMap(s => s.stops.flatMap(q => [q.id, q.at])).filter(Boolean)); tiles = new Map(); shown = new Set(); for (const s of list) for (const q of lost(s)) if (!q.none && !tiles.has(key(q))) { const b = btn('tile', tr(ui.label(q)) + tr('，') + tr(ui.where(q)), () => open(q), thumb(q), el('span', '', ui.label(q))); b.p = line.seat(q); tiles.set(key(q), b); } dock.replaceChildren(...tiles.values()); dock.hidden = !tiles.size; body.classList.toggle('docked', tiles.size > 0); for (const b of tiles.values()) { b.w = b.offsetWidth; b.h = b.offsetHeight; b.hidden = true; } };
  // 先后次序：正讲的、刚离开的、每个人现在在的，再是接下来要去的，最后是走过的
  const first = () => { const out = new Set(), add = s => { for (const q of s ? lost(s) : []) if (!q.none) out.add(key(q)); }, s = list[at]; add(s); add(of(s.i, s.k - 1)); groups.forEach((g, i) => { if (only == null || only === i) add(of(i, Math.max(0, T[i]))); }); for (let j = at + 1; j < list.length; j++) add(list[j]); for (let j = at - 1; j >= 0; j--) add(list[j]); return out; };
  // 按镜头停下来以后的画面，看哪几张摆得开。正讲的那张总在
  const DROP = () => hand() ? 9 : 12, seat = flying => { if (at < 0 || !tiles.size) return; adrift = 0; const see = m.foresee(m.goal), g = document.createRange(), nc = document.querySelector('#compass'), now = new Set(lost(list[at]).map(key)); g.selectNodeContents(document.querySelector('#head h1')); const taken = [box4(g), ...[box, tale.querySelector('.words'), nc, join, document.querySelector('#views')].filter(e => e?.checkVisibility()).map(box4)]; const men = new Map(); T.forEach((t, i) => { const p = (only == null || only === i) && main(of(i, Math.max(0, t))); if (p) men.set(p, (men.get(p) || 0) + 1); }); for (const [p, n] of men) { const [x, y, z] = see(p.x, high(p), p.z), side = 24 + Math.ceil((n - 1) / 2) * 40; /* 几个人在一处，是并排站的 */ if (z < 1) taken.push([x - side, y - 62, x + side, y]); } const had = shown; shown = new Set();
    for (const k of first()) { const b = tiles.get(k); if (!b || flying && !now.has(k) && !had.has(k)) continue; /* 还在飞：只留原来就在的和正要去的，别的等停下再出来，免得半路挤成一堆 */ const [x, y, z] = see(b.p.x, high(b.p), b.p.z), r = [x - b.w / 2, y + DROP(), x + b.w / 2, y + DROP() + b.h]; if (z < 1 && (at && now.has(k) /* 开头看整章时地方挤，不硬塞 */ || r[0] > m.sides()[0] && r[2] < innerWidth && r[1] > 0 && r[3] < innerHeight /* 被屏幕边切掉的也收起来 */ && !taken.some(t => r[0] < t[2] + 6 && r[2] > t[0] - 6 && r[1] < t[3] + 6 && r[3] > t[1] - 6))) { shown.add(k); taken.push(r, [x - 9, y - 9, x + 9, y + 9]); } } for (const [k, b] of tiles) b.classList.toggle('off', !shown.has(k)); ride(0); };
  const ride = dt => { if (at < 0 || !tiles.size) return; if (adrift && !m.flying && (adrift += dt) > .5) { seat(); return; } for (const b of tiles.values()) { const [x, y, z] = m.project(b.p.x, high(b.p), b.p.z); b.hidden = z >= 1 || x < -b.w || x > innerWidth + b.w || y < -b.h - 20 || y > innerHeight + 20; if (!b.hidden) b.style.transform = `translate(${(x - b.w / 2).toFixed(1)}px,${(y + DROP()).toFixed(1)}px)`; } };
  const light = s => { const on = new Set(lost(s).map(key)); for (const [k, b] of tiles) b.classList.toggle('now', on.has(k)); };

  // 文字和按钮。去哪里先写出来，发生了什么等人走到再出
  const pic = i => { const g = groups[i], n = g.chars?.find(n => ui.faces[n]) || g.who; return face(n, ui.faces[n]); };
  const draw = () => { const s = list[at]; if (!s) return; const c = COLORS[s.i % 4], end = at === list.length - 1, q = s.stops[0], off = !line.placed(q), note = off ? q.none ? '' : ui.where(q) : ui.mine(s), more = s.stops.slice(1); for (const e of all4) { e.style.setProperty('--c', c); e.style.setProperty('--p', (at + 1) / list.length); }
    const k = (c, label, ico, run, ...w) => btn(c, label, run, icon(ico), ...w), prev = k('prev', '上一站', 'caret-left', () => step(-1)); prev.disabled = at < 1;
    const [label, ico, act] = !end ? ['下一站', 'caret-right', () => step(1)] : ui.next() && only == null ? ['下一章', 'caret-double-right', ui.next()] : groups.length > 1 ? ['回到一起看', 'users-three', () => view(null)] : ['从头再走', 'arrow-counter-clockwise', () => { playing = true; go(0, true); }], next = k('main', label, ico, act, el('span', '', label));
    const words = el('div', 'words', el('p', 'at', el('i', 'dot'), q.none ? el('b', 'name', s.name) : btn('name', '', () => open(q), s.name), el('span', 'who', s.who), ui.door(q), note ? btn('note', '', () => open(q), icon('map-pin'), note) : '', ...more.map(q => btn('note', '', () => open(q), icon('map-pin'), tr`还有${ui.label(q)}`))), el('p', 'text', s.text));
    const people = groups.length > 1 ? el('div', 'who', k('together', '大家一起看', 'users-three', () => view(null)), ...groups.map((g, i) => { const b = btn('', tr`只跟着${g.who}`, () => view(i), pic(i)); b.style.setProperty('--c', COLORS[i % 4]); b.setAttribute('aria-pressed', i === only); return b; })) : ''; people && people.firstChild.setAttribute('aria-pressed', only == null);
    const auto = playing ? k('auto', '暂停', 'pause', () => pause(), el('span', '', '暂停')) : k('auto', '自动播放', 'play', play, el('span', '', '自动播放')), tools = [k('', '复制这一站的链接', 'link-simple', () => { pause(); ui.share(); }), k('', ui.name(), 'list-dashes', ui.whole), k('', '不走了', 'x', ui.stop)], was = document.activeElement?.title;
    if (hand()) { box.replaceChildren(people, auto, ...tools); tale.replaceChildren(prev, words, next); } else { box.replaceChildren(people, auto, prev, next, ...tools); tale.replaceChildren(words); } body.classList.toggle('hand', hand()); body.style.setProperty('--say', tale.offsetHeight + 'px'); { const t = tale.querySelector('.text'); t.classList.toggle('long', t.scrollHeight > t.clientHeight + 2); } light(s);
    if (was && document.activeElement === body) [...box.querySelectorAll('button'), ...tale.querySelectorAll('button')].find(b => b.title === was && !b.disabled)?.focus({ preventScroll: true }); }; // 按钮每换一站重做一次，键盘的焦点留在同一个按钮上

  // 点地名或小图：这是哪里，这一站的剧情画面也放在这里，不点就不出来
  const scenery = (q, s) => { const src = s?.stops.includes(q) && ui.pic(s); if (!src) return ''; const i = el('img', 'scene'); i.src = src; i.alt = ''; i.onerror = () => i.remove(); return i; };
  const open = (q, s = list[at]) => { pause(); peek.replaceChildren(btn('x', '关闭', close, icon('x')), scenery(q, s), ...ui.peek(q, close)); peek.hidden = false; body.classList.add('peeking'); peek.querySelector('button')?.focus({ preventScroll: true }); }, close = () => { peek.hidden = true; body.classList.remove('peeking'); };
  const steps = k => groups.map((_, i) => { let t = -1; for (let j = 0; j <= k; j++) if (list[j].i === i) t = list[j].k; return t; });
  const go = (k, cut) => { const s = list[k]; if (!s) return; close(); rest(); settled(); const me = ++run, ahead = !cut && k === at + 1; m.land(); at = k; T = steps(k); line.pose(only, T, s); draw(); ui.moved(); ui.at();
    const done = () => { if (me !== run) return; moving = false; T[s.i] = s.k; tale.classList.remove('away'); seat(); again(); };
    if (cut === 'still') { const to = still(); if (to) m.go(to); m.settle(); done(); seat(); return; }
    if (!ahead) { done(); if (!cut) line.land(s.i); const to = still(); if (to) m.fly(to, { least: 1.4 }); seat(true); adrift = .3; /* 停稳了再排一次，那时字幕多高才定下来 */ return; }
    const f = film(s); moving = true; let down = false; const move = u => { if (f.act) { line.act(s.i, f.act, u); T[s.i] = f.act === 'in' && u <= 0 ? -1 : s.k; } else if (s.k > 0) T[s.i] = s.k - 1 + u; if (u >= 1 && !down) { down = true; line.land(s.i); } }; move(0); tale.classList.add('away'); m.fly(f.to, { sec: f.sec, track: f.track || (() => ({})), each: (t, end) => { if (me !== run) return; move(end ? 1 : f.who(t)); if (end) done(); } }); seat(true); };
  // 往前往后一站。人还在走时再点“下一站”，就直接走到
  const step = d => { pause(); if (d > 0 && moving) loose ? rejoin(false) : m.land(); else go(at + d); };
  // 换看法：i 是只跟着第几拨，null 是一起看。尽量停在同一站
  const view = (i, n) => { pause(); const s = n ?? list[at]; only = i; list = i == null ? order.map(j => stations[j]) : stations.filter(s => s.i === i); at = -1; T = groups.map(() => -1); lay(); let k = list.indexOf(s); if (k < 0) { const seenAt = order.indexOf(stations.indexOf(s)); k = Math.max(0, list.findLastIndex(q => order.indexOf(stations.indexOf(q)) <= seenAt)); } go(k, true); };
  const pause = () => { if (!playing) return; playing = false; rest(); draw(); }, play = () => { if (loose) { rejoin(true); return; } playing = true; if (moving) draw(); else if (at === list.length - 1) go(0, true); else go(at + 1); };
  join.onclick = () => rejoin(held); tale.onclick = e => { if (hand() && !e.target.closest('button')) tale.querySelector('.main').click(); }; addEventListener('resize', () => { if (at >= 0) { draw(); for (const b of tiles.values()) { const h = b.hidden; b.hidden = false; b.w = b.offsetWidth; b.h = b.offsetHeight; b.hidden = h; } ui.moved(); seat(); } });
  m.pickPawn = i => { if (at < 0) return; view(only === i && groups.length > 1 ? null : i); };
  const room = () => tale.offsetHeight + (hand() ? 0 : box.offsetHeight + 20);
  return { get on() { return at >= 0; }, get playing() { return playing; }, get moving() { return moving; }, get now() { return list[at]; }, get at() { return at; }, get only() { return only; }, get count() { return list.length; }, get places() { return at < 0 ? null : names; }, get peeking() { return !peek.hidden; }, go, step, view, play, pause, open, close, redraw: draw, aim, room, seat, ride,
    // 现在停在第几站：mark 写进网址，一起看是“~第几个”，只跟一拨人是“@第几站”，编号都从 1 开始
    get mark() { return at < 0 ? '' : only == null ? at ? '~' + (at + 1) : '' : '@' + (stations.indexOf(list[at]) + 1); },
    // gs：[{who, chars, stops}]，all：每一站 {i 第几拨, k 第几步, stops 这一站的几个地方, who, name, text}，seq：按剧情先后的次序，mark：从哪一站开始
    start(gs, all, seq, mark = '', fixed = false) { groups = gs; stations = all; order = seq || all.map((_, i) => i); moving = false; if (!all.length) return; for (const e of [box, tale]) e.hidden = false; body.classList.add('walking'); const [, kind, n] = /^([@~])(\d+)$/.exec(mark) || [], j = clamp(+n - 1 || 0, 0, all.length - 1), first = kind === '@' || gs.length < 2 ? all[j] : all[order[j]]; only = kind === '@' || gs.length < 2 ? first.i : null; /* 不管从哪里进来都自动播放；只有标完位置回到原来那一站时停着，让人看看标的地方 */ playing = !fixed && !back; back = false; list = only == null ? order.map(i => all[i]) : all.filter(s => s.i === only); at = -1; T = gs.map(() => -1); lay(); m.far = tall ? 4300 : 0; /* 竖屏窄，横跨半个地球的几章要退得比平时更远才装得下 */ go(list.indexOf(first), fixed ? 'still' : true); },
    // 标完位置，马上要回到路线
    back() { back = true; },
    stop() { run++; rest(); m.land(); at = -1; list = []; playing = moving = false; settled(); m.far = 0; for (const e of all4) e.hidden = true; tale.classList.remove('away'); body.classList.remove('walking', 'docked', 'peeking', 'hand'); },
    // 走着走着，大家标的位置才下载完，或者有人改了：有了位置的就从暂放的地方搬过去
    refit() { if (at < 0) return; const now = where(); if (now.length === sites.length && now.every((p, i) => p === sites[i])) return; line.settle(); lay(); draw(); if (moving) m.land(); const to = !loose && still(); if (to) m.fly(to, { least: 1.4 }); seat(true); adrift = .3; },
    // 自己动了地图：自动播放停下，镜头交给他，人照样走完
    free() { if (at < 0) return; if (!loose) { held = playing; pause(); loose = true; join.replaceChildren(icon('person-simple-walk'), el('span', '', held ? '接着走' : '回到这一站')); join.hidden = false; } adrift = 1e-3; } };
}

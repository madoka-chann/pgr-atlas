// 分幕：一章分成两到四幕，一幕一张图。这一幕谁去了哪、做了什么，同时写在地图上，不用等播放。
//   网址是 #follow-章~第几站m，那一站在哪一幕就开哪一幕。每幕差不多一样多的事；上几幕走过的线留个淡的。
//   字写在各自的地方旁边，摆不开的收进底下那一排，左右滑着看，一条也不藏。
import { el, btn, icon, face, small, tall, tr } from '../shared/shell.mjs';
import { clamp } from './engine.mjs';
import { stage, soft } from './stage.mjs';
import { nicks } from './nick.mjs';
const NAMES = [, ['整章'], ['前半', '后半'], ['开头', '中段', '结尾'], ['开头', '展开', '转折', '结尾']];

// ui 同 time.mjs
export function chapters({ m, line, ui }) {
  const box = document.body.appendChild(el('section', '')), Z = stage({ m, line }); box.id = 'acts'; box.hidden = true; box.setAttribute('aria-label', tr('分幕'));
  // acts 是每一幕的事；a 是第几幕，n 是第几站（从 0 数）；cards 是写在图上的；T 是线画出来几成
  let E = [], acts = [], all = [], on = false, a = 0, n = 0, cards = [], tags = [], bar, more, tools, segs = [], prev, next, T = 1, since = 0, aside = 0, tried = 0, who = [], press = false; // press：手指正按在说明上，先别挪它，免得点不中
  box.addEventListener('pointerdown', () => { press = true; }); for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => setTimeout(() => { press = false; }, 60));
  const room = () => on ? Math.max(0, innerHeight - (more.hidden ? bar : more).getBoundingClientRect().top) : 0, side = () => document.body.classList.contains('panelled');
  const mug = e => { const f = face(e.g.pic || e.g.who, ui.faces[e.g.pic]); f.style.setProperty('--c', e.g.c); f.title = tr(e.g.who); return f; };
  // 说明本来就从这个人的名字说起的，不再写一遍
  const says = v => { const e = el('span', ''), n = who[v.g.i], s = tr(v.say), own = s.startsWith(n), em = el('em', own ? 'own' : ''); em.textContent = n; e.append(em, own ? s.slice(n.length) : s); return e; };
  const card = (p, es) => { const e = el('div', 'co', el('div', 'top', el('b', '', es[0].name), ui.door(p)), ui.note(all[es[0].j]) || (p.spare ? el('div', 'guess', '原作没写在哪') : ''), es.map(v => el('div', 'row', mug(v), says(v)))); e.style.setProperty('--c', es[0].g.c); e.querySelectorAll('.row').forEach((r, i) => r.style.setProperty('--c', es[i].g.c)); return e; };
  const see = () => { const ps = new Set(acts[a].flatMap(e => [e.p, e.g.stops[e.k - 1]?.p].filter(Boolean))); Z.see([...ps], 700, room()); };
  // 摆这一幕的字。down 是全放到底下那一排
  const write = down => { cards.forEach(o => o.e.remove()); const by = new Map(); for (const e of acts[a]) by.set(e.p, [...by.get(e.p) || [], e]); const list = [...by].map(([p, es]) => ({ p, c: es[0].g.c, far: true, e: card(p, es) })); more.hidden = !down; more.replaceChildren(...down ? list.map(o => o.e) : []); more.scrollLeft = 0; cards = down ? [] : list; if (!down) box.prepend(...list.map(o => o.e)); tried = 0; Z.fresh(); };
  const pick = (j, s) => { a = clamp(j, 0, acts.length - 1); n = s ?? acts[a][0].r; T = 0; segs.forEach((b, q) => b.setAttribute('aria-pressed', q === a)); prev.disabled = !a; next.disabled = a === acts.length - 1; write(false); ui.moved(); see(); ui.at(); };
  const name = () => { tags.forEach(o => o.e.remove()); tags = Z.places(E).map(p => ({ p, e: box.insertBefore(el('div', 'lb' + (p.spare ? ' guess' : ''), E.find(e => e.p === p).name), box.firstChild) })); };
  const size = () => { aside = side(); (small || tall ? box : bar).append(tools); Z.fresh(); };
  addEventListener('resize', () => { if (on) { size(); write(false); ui.moved(); see(); } });

  return { get on() { return on; }, get n() { return on ? n + 1 : 0; }, get a() { return a; }, get now() { return on ? all[E[n].j] : null; }, get mark() { return on ? '~' + (n + 1) + 'm' : ''; }, room, go: d => pick(a + d), pause() {},
    tap(p) { const has = es => es.some(e => e.p === p); if (has(acts[a])) return false; /* 这一幕里就有，点它是开它的卡片 */ const later = acts.findIndex((es, j) => j > a && has(es)), j = later < 0 ? acts.findIndex(has) : later; if (j >= 0) pick(j); return j >= 0; },
    start(gs, list, seq, from = 1) { this.stop(); all = list; E = Z.load(gs, all, seq, ui.faces).events; who = nicks(gs, ui.faces); const N = E.length, c = Math.min(N, clamp(Math.round(N / 4), 2, 4)); acts = Array.from({ length: c }, (_, j) => E.slice(Math.round(j * N / c), Math.round((j + 1) * N / c))); n = clamp(from - 1, 0, N - 1);
      prev = btn('', '上一幕', () => pick(a - 1), icon('caret-left')); next = btn('', '下一幕', () => pick(a + 1), icon('caret-right')); segs = acts.map((es, j) => btn('seg', '', () => pick(j), NAMES[c][j])); tools = el('div', 'tools', btn('', '复制这一站的链接', () => ui.share(), icon('link-simple')), btn('', '不走了', ui.stop, icon('x'))); bar = el('div', 'bar sheet', prev, ...segs, next); more = el('div', 'more'); more.hidden = true; box.replaceChildren(more, bar);
      on = true; box.hidden = false; document.body.classList.add('walking', 'acting'); m.far = tall ? 4300 : 0; name(); size(); pick(acts.findIndex(es => es.some(e => e.r === n)), n); },
    stop() { if (!on) return; on = false; box.hidden = true; box.replaceChildren(); cards = []; tags = []; document.body.classList.remove('walking', 'acting'); m.far = 0; },
    lay() { if (on && aside !== side()) size(); },
    draw(x, dt) { T = Math.min(1, T + Math.min(dt, .1) / 1.6); if ((since += dt) > .5) { since = 0; if (Z.seat(E)) { name(); write(!more.hidden); } } const now = new Set(acts[a]), last = acts[a].at(-1).r, roads = []; x.save();
      for (const e of E) { const from = e.g.stops[e.k - 1]; if (!from || e.r > last || from.p === e.p) continue; const cur = now.has(e), qs = Z.curve(e.g, e.k - 1, e.k - 1 + (cur ? Math.max(.02, soft(T)) : 1)); if (cur) roads.push(...qs); Z.stroke(x, qs, e.g.c, cur ? 6 : 2, cur ? 1 : .3); if (cur && T > .6) Z.arrow(x, qs, e.g.c, 11); }
      const been = new Set(E.filter(e => e.r <= last).map(e => e.p)), lit = new Map(acts[a].map(e => [e.p, e.g.c])); for (const p of been) Z.dot(x, p, lit.get(p) || '#8a9599', lit.has(p) ? 7 : 4);
      const used = Z.solid([bar, tools, more.hidden ? null : more]), men = [...lit.keys()].map(p => Z.at(p)).filter(q => q.ok).map(q => [q.x - 6, q.y - 6, q.x + 6, q.y + 6]); for (const o of tags) { const show = been.has(o.p) && !cards.some(c => c.p === o.p); o.e.classList.toggle('on', show && lit.has(o.p)); if (!show) o.e.style.opacity = 0; }
      Z.lay(cards, [...used, ...men], T < 1 ? [] : roads); Z.lay(tags.filter(o => been.has(o.p) && !cards.some(c => c.p === o.p)).sort((p, q) => lit.has(q.p) - lit.has(p.p)), [...used, ...men, ...cards.map(o => o.r).filter(Boolean)]); for (const o of cards) Z.lead(x, o, o.c); x.restore();
      // 镜头停稳了还有摆不下的，就全收到底下那一排
      if (cards.length && !press && !m.flying && T >= 1 && ++tried === 2 && cards.some(o => !o.r)) { write(true); ui.moved(); see(); } } };
}

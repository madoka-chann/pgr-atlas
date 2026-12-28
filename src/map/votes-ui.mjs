// 平时每个地点只有票最多的那一处。点开一个地点，大家标的每一处在地图上冒出气泡，卡片里列出同样编号的各处，投哪边都一样，再点一次撤掉。
// 平时点什么都只是看：点列表里的一行，镜头过去；点地图上的气泡，卡片翻到那一行。只有按“标到地图上”“另标一处”才进到标的状态，投给别人的用那一行的“同意”。
// 标的时候：地图管选，底下那条说在标哪里、选了哪里。在地图上点只是选，点“确认”才算投，模型才移过去；没确认就关掉，等于没标。选的是自己已经投的那处，“确认”换成“撤掉”。
// 卡片里的“同意”本身就是一个写明了的按钮，点了就算。自己新标一处，确认后卡片里自动展开写原因的框，可以不写，直接走开就行；投给别人标的不展开。
// 连着标：从“标注”面板进来，标完一个自动到下一个，那条上多一对前后箭头，写原因的框不自动展开。没标的、跳过的都不会丢，下次接着来。
// 换到别的图标，用顶上原来那排地图名。写原因在卡片里自己投的那一行下面。电脑和手机一样：开始标，卡片就收起，把地图让出来，确认或取消了再打开。
import { createElement } from 'react';
import { flushSync } from 'react-dom';
import { el, tr, say, input, copy } from '../shared/shell.mjs';
import { mount } from '../shared/ui.jsx';
import { Bar, Polls } from './votes-ui.jsx';
import { Station } from './marks.jsx';
import { MAPS, MARKED, bid } from '../shared/maps.mjs';
import { on as mapOf, near, apart, pin, inside, km, tidy, advert } from './marks-text.mjs';
import { INK, FONT, spotter, ripples, strings, sparks, split, bunch, PIN, TIP, PERSON } from './votes.mjs';
const FEW = 3 /* 平时露几处，和 votes-ui.jsx 的一样 */, NEXT = 4; // NEXT：新标的一处，离已有的一处在“算同一处”的几倍以内，就问一声要不要投给它
export function voting({ m, hand, people, all, spot, dark, ui, mine, placing, leaf, fit, calm }) {
  document.documentElement.style.setProperty('--me', INK.me); document.documentElement.style.setProperty('--me-on', INK.on);
  const S = spotter(m), waves = ripples(S), fire = sparks(S), lead = s => s.c.find(c => c.id === s.lead), here = at => !!at && mapOf(at) === bid; let now = null, draft = null, wait = false, hits = [], hot = 0, node = null, open = false; const side = new Map();
  // 正亮着气泡的地点：在标的那个，或者卡片开着、已经有人标过的那个。走路线时不亮
  const at = () => { if (now || people.off) return now; const id = !placing() && !ui.quiet() && ui.picked()?.id; return id && all.has(id) && !dark(id) && people.of(id)?.c.length ? id : null; };
  const bar = document.body.appendChild(el('div', 'sheet')); bar.id = 'polling'; bar.hidden = true; bar.setAttribute('role', 'region'); const foot = mount(bar), press = s => bar.querySelector(s);
  // 手机上点了一下以后，这一条可能正好出现在手指底下，浏览器随后补发的那一下点击就落在它上面。不是从这条上按下去的，都不算
  { let own = false; addEventListener('pointerdown', e => { own = bar.contains(e.target); }, true); for (const k of ['mousedown', 'click']) bar.addEventListener(k, e => { if (own || k === 'click' && !e.detail) return; e.preventDefault(); e.stopPropagation(); }, true); }
  // 这个地点在这张图上的各处。刚标下去、那边还没数进来的，自己先看得到
  const spots = id => { const s = people.of(id) || { n: 0, keep: 0, c: [] }, me = people.my(id), old = spot(id), out = s.c.map((c, i) => [c, i + 1]).filter(([c]) => here(c.at)).map(([c, no]) => ({ key: c.id, no, at: c.at, n: c.n, top: c.id === s.lead, mine: me?.to === c.id })); if (here(old)) out.push({ key: 'keep', at: old, n: s.keep, old: true, mine: me?.to === 'keep' }); if (me && !me.to && here(me.at)) out.push({ key: 'new', at: me.at, n: 1, mine: true }); return out; };
  // 点了还没确认的那处：draft 是 { at, key }，key 是原来就有的那一处，点在空地上是 'draft'。票随时在变，每次用都重新对一遍
  const chosen = () => { if (!now || !draft) return null; const o = spots(now).find(o => o.key === draft.key); return o ? o.mine || o.old ? o : { ...o, at: draft.at } : { key: 'draft', at: draft.at }; };
  // 新标的那处旁边已经有人标了，票往一起走才够得上。离得很近的本来就算同一处，点下去就是投给它
  const beside = () => { if (!draft || draft.key !== 'draft') return null; const lot = mapOf(draft.at) === 'earth' ? 150 : 14; return spots(now).filter(o => !o.old && !o.mine && apart(o.at, draft.at) < lot * NEXT).sort((a, b) => apart(a.at, draft.at) - apart(b.at, draft.at))[0] || null; }, xy = at => { const [x, z] = S.xz(at); return { x, z }; };
  // 图钉旁边写票数，钉尖就是那一处。先放右边，挤着了放左边，再挤就把图钉抬高、用竖线连下来，还放不下就只留图钉。上次放哪边这次先试哪边，免得来回跳
  const Z = .85, /* 图钉画多大，1 是圆头 28 宽 */ R = 14 * Z, FACE = R + TIP * Z, CHIP = Math.round(6 + 16 * Z), TYPE = `${Math.max(12, Math.round(14 * Z))}px ${FONT}`, NUM = `${Math.max(11, 14 * Z) / Z}px ${FONT}`, said_ = (o, all) => all.length > 1 ? tr`${all.length} 处` + ' · ' + tr`${all.reduce((n, o) => n + o.n, 0)} 票` : (o.old && !o.mine ? tr('原位置') + ' · ' : '') + tr`${o.n} 票`, WAYS = [[0, 1], [0, -1], [34, 1], [34, -1], [0, 0], [68, 1], [68, -1], [34, 0], [68, 0]], STUCK = 4;
  const lay = (x, list) => { const W = m.vw.w, H = m.vw.h, { left, top, right, bottom } = bar.getBoundingClientRect(), used = [[left, top, right, bottom], ...[...document.querySelectorAll('#card.in,#head h1,#head .sub,#head .seg,#head .maps,#compass,#tools')].map(e => e.getBoundingClientRect()).filter(r => r.width).map(r => [r.left, r.top, r.right, r.bottom])]; x.font = TYPE; hits = [];
    for (const { o, p, all, ps } of bunch([...list].sort((a, b) => !!b.top - !!a.top || !!b.mine - !!a.mine || b.n - a.n), S, o => o.old || o.mine || o.key === draft?.key)) { if (p[0] < 0 || p[0] > W || p[1] < 0 || p[1] > H) continue; const text = said_(o, all), w = x.measureText(text).width + 10 + R, [u, v] = p;
      const box = ([up, d]) => [u - (d < 0 ? w + 6 : R + 1), v - FACE - up, u + (d > 0 ? w + 6 : R + 1), v - up], free = i => { const r = box(WAYS[i]); return r[0] > 4 && r[2] < W - 4 && r[1] > 4 && used.every(b => r[2] + 2 < b[0] || r[0] - 2 > b[2] || r[3] + 2 < b[1] || r[1] - 2 > b[3]); }, i = [side.get(o.key) ?? 0, ...WAYS.keys()].find(free) ?? STUCK; if (i < 2) side.set(o.key, i); /* 只记左右，抬高、省掉票数是一时挤的 */ const r = box(WAYS[i]); used.push(r); hits.push({ o, p, r, i, w, text, all, ps }); } };
  const shape = new Path2D(PIN), person = new Path2D(PERSON), lit = o => o.key === hot || o.key === close || glow.has(o.key);
  const nail = (x, { o, p, r, i, w, text, all }) => { const many = all.length > 1, mine = o.mine && !many, [up, d] = WAYS[i], [u] = p, v = r[1] + R, bold = mine || o.top, tint = mine ? INK.me : INK.a, big = all.some(lit) || draft?.key === o.key;
    if (up) { x.beginPath(); x.moveTo(...p); x.lineTo(u, r[3]); x.strokeStyle = INK.halo; x.lineWidth = 4; x.stroke(); x.strokeStyle = tint; x.lineWidth = 1.5; x.stroke(); }
    if (d) { x.beginPath(); x.roundRect(d > 0 ? u : u - w - 4, v - CHIP / 2, w + 4, CHIP, 3); x.fillStyle = INK.bg; x.fill(); x.strokeStyle = tint; x.lineWidth = big ? 2.5 : 1; x.stroke(); x.fillStyle = INK.ink; x.font = TYPE; x.fillText(text, u + d * ((w + R) / 2 + 2), v + .5); }
    if (many) { x.save(); x.translate(u + 4 * Z, v - 4 * Z); x.scale(Z, Z); x.fillStyle = INK.bg; x.fill(shape); x.strokeStyle = INK.a; x.lineWidth = 1.2; x.stroke(shape); x.restore(); }
    x.save(); x.translate(u, v); x.scale(Z, Z); if (big) { x.strokeStyle = INK.halo; x.lineWidth = 9; x.stroke(shape); x.strokeStyle = tint; x.lineWidth = 6; x.stroke(shape); } x.fillStyle = bold ? tint : INK.bg; x.fill(shape); x.strokeStyle = bold ? INK.halo : INK.a; x.lineWidth = 1.4; x.stroke(shape); x.fillStyle = bold ? INK.on : INK.ink; if (mine) x.fill(person); else if (o.old) { x.beginPath(); x.arc(0, 0, 4, 0, 7); x.fill(); } else { x.font = NUM; x.fillText(many ? all.length : o.no, 0, .5); } x.restore(); };
  const paint = x => { if (now && ui.quiet()) quit(); meet(); if (people.off) return; x.save(); const id = at();
    if (!id) hits = [];
    else { const list = spots(id), hub = list.find(o => o.old) || list.find(o => o.top) || list[0]; lay(x, list); if (hub) strings(x, S, hub.at, [...list.filter(o => o !== hub).slice(0, 12), ...now && hand.now ? [{ at: hand.now }] : draft?.key === 'draft' ? [draft] : []].map(o => o.at));
      x.textAlign = 'center'; x.textBaseline = 'middle'; const rank = h => h.all.some(lit) * 2 + !!h.o.mine; const busy = hand.id && !hand.placed; /* 手里拿着一座时退后，指着的除外 */ for (const h of [...hits].reverse().sort((a, b) => rank(a) - rank(b))) { x.globalAlpha = busy && !h.all.some(lit) ? .5 : 1; nail(x, h); } x.globalAlpha = 1; }
    waves.draw(x); fire.draw(x); x.restore(); };
  // 手里那座挪到了已有的一处旁边、近到算同一处：那处的图钉亮起来，底下那条说清楚。只提示，不把建筑吸过去，点下去才落到那处
  let close = 0; const meet = () => { const at = now && !draft && hand.now, o = at && joined(at), k = o ? o.key : 0; if (k !== close) { close = k; if (now) fill(); } };
  // 指着地图上的一处，卡片里那一行也亮，藏在滚动的列表里就滚出来；合在一起的几行一起亮
  let glow = new Set(); const shine = keys => { if (keys.length === glow.size && keys.every(k => glow.has(k))) return; glow = new Set(keys); tick(); const roll = part()?.querySelector('.roll'), first = roll?.querySelector('.lit'); if (first) { const a = first.getBoundingClientRect(), b = roll.getBoundingClientRect(); if (a.top < b.top || a.bottom > b.bottom - 24) roll.scrollTop += a.top - b.top - (b.height - a.height) / 3; } };
  const under = (a, b, big) => { let best = null, d = Infinity; for (const h of hits) { const [x0, y0, x1, y1] = h.r, px = Math.max(0, (big - x1 + x0) / 2), py = (big - y1 + y0) / 2, k = Math.hypot(a - (x0 + x1) / 2, (b - (y0 + y1) / 2) * 2); if ((a > x0 - px && a < x1 + px && b > y0 - Math.max(0, py) && b < y1 + Math.max(0, py) || now && Math.hypot(a - h.p[0], b - h.p[1]) < big / 4) && k < d) { d = k; best = h; } } return best; };
  addEventListener('pointermove', e => { if (e.pointerType === 'touch' || e.buttons) return; const h = hits.length && e.target.tagName === 'CANVAS' && under(e.clientX, e.clientY, 0); shine(h ? h.all.map(o => o.key) : []); });

  // 在标的时候，做了什么写在底下那条里，不另外弹字盖住地图；卡片里那一行变了就看得出来，也不弹
  let word = '', gone = 0; const note = t => { if (!now) return; word = t; clearTimeout(gone); gone = setTimeout(() => { word = ''; if (now) fill(); }, 4000); fill(); }, warn = t => now ? note(t) : say(t);
  const can = () => { if (people.closed) warn('投票暂时停了，已经投的还在'); return !people.closed; };
  // 改自己的一票。改到别处，原来写的那句先留着，再写的时候填好，不自动带过去
  const cast = (id, at) => { const old = people.my(id)?.why; if (old) lost.set(id, old); if (writing === id) writing = null; mine.set(id, at); people.vote(id, at); }, lost = new Map(); let writing = null;
  // 投给这一处；已经投了它，就是撤掉。投完：连着标就到下一个，不然收起底下那条；自己新标的一处才展开写原因的框，投给已经有的不展开
  const give = (id, o, typing) => { if (!can()) return; ui.clear(); const draft_ = draft?.from; draft = null; cast(id, o.mine ? null : o.old ? 'keep' : o.at); if (open && !o.mine) requestAnimationFrame(() => part()?.querySelector('.poll.on')?.scrollIntoView({ block: 'nearest' })); if (now === id && !o.mine) hand.release(true); if (o.mine) { note('撤掉了'); return; } const put = now === id && (draft_ === 'drop' || o.key === 'draft'); if (put) cheer(id, o.at, o.old ? 0 : o.n); else if (!o.old) nod(id, o.at); if (run && now) { onward(id); return; } leave(); if (o.key === 'draft') write(id, typing); if (put) see(o.at); };
  // 票真的送到了才说别人看得到；没送到时 crowd.mjs 会说先记下、连上以后补，补上那一刻再说这句。连着标时这句只说第一次，后面只放烟花
  let owe = null, told = false; const cheer = (id, at, mates = 0) => { owe = { id, at, big: true, run: !!run, mates }; pay(); }, nod = (id, at) => { owe = { id, at }; pay(); };
  const pay = () => { const v = owe && people.my(owe.id); if (!owe || v && !v.sent) return; const { at, big, run, mates } = owe; owe = null; if (!v || v.idle) return; if (here(at)) (big ? fire.add(at) : waves.add('nod', at)); if (!big) say('已同意，别人马上能看到'); else if (!run || !told) { say(mates ? tr`恭喜，你和另外 ${mates} 人标了同一处，别人马上能看到！` : '恭喜，现在别人能实时看到你标注的位置！', 4500); told = !!run; } };
  // 刚标的那处被卡片盖住、或者在画面外面，就把它挪出来，不然看不到落在哪、也看不到烟花
  const see = at => { const p = here(at) && S.on(at), r = document.querySelector('#card.in')?.getBoundingClientRect(); if (!p || p[0] < 30 || p[0] > m.vw.w - 30 || p[1] < 110 || p[1] > m.vw.h - 90 || r && p[0] > r.left - 30 && p[1] > r.top - 20) if (here(at)) { ui.room(); m.go(xy(at)); } };
  const sure = () => { const o = chosen(); if (o) give(now, o, input.keys || matchMedia('(hover: hover)').matches); }, choose = (at, key, from) => { draft = { at, key, from }; word = ''; if (key !== 'draft') ui.clear(); fill(); if (input.keys) press('.main').focus({ preventScroll: true }); };
  // 连着标。ids 是这一轮的次序，i 是到了哪个；换到别的图要跳网页，所以记在这个标签页里。跳过的记在浏览器里，下次排到最后
  const RUN = 'pgr-map-run', SKIP = 'pgr-map-skip', got = (box, k, d) => { try { return JSON.parse(box().getItem(k)) ?? d; } catch { return d; } }, put = (box, k, v) => { try { v == null ? box().removeItem(k) : box().setItem(k, JSON.stringify(v)); } catch { /* 存不了就只管这一次 */ } }, tabbed = () => sessionStorage, kept = () => localStorage;
  let run = null; const bare = id => !spot(id) && !dark(id) && !people.my(id) && !mine.has(id), left = () => [...all.keys()].filter(bare);
  const start = () => { if (!can()) return; const skip = new Set(got(kept, SKIP, [])), rank = id => { const e = all.get(id), at = people.of(id) && lead(people.of(id))?.at, k = at ? mapOf(at) : e.near || bid; return (skip.has(id) ? 1e4 : 0) + (e.from ? 1e3 : 0) + (k === bid ? 0 : 1 + MARKED.indexOf(k)); }, ids = left().map(id => [rank(id), id]).sort((a, b) => a[0] - b[0]).map(a => a[1]); if (!ids.length) return; run = { ids, i: 0 }; turn(0); };
  const turn = i => { run.i = i; put(tabbed, RUN, run); now = draft = null; word = ''; ui.clear(); visit(run.ids[i]); };
  const step = d => { if (!run) return; const id = run.ids[run.i], i = run.i + d; if (d > 0 && !people.my(id)) put(kept, SKIP, [...new Set([...got(kept, SKIP, []), id])]); if (i < 0) return; if (i >= run.ids.length) finish(); else turn(i); };
  const onward = id => { put(kept, SKIP, got(kept, SKIP, []).filter(k => k !== id)); const i = run.ids.findIndex((k, i) => i > run.i && !people.my(k)); if (i < 0) { finish(); return; } turn(i); note('上一个标好了，点 ‹ 能改'); };
  const finish = () => { leave(); say(left().length ? '这一轮到头了，跳过的下次还在' : '都标完了，谢谢你'); };
  const joined = at => spots(now).filter(o => near(o.at, at)).sort((p, q) => !!q.old - !!p.old || !!q.mine - !!p.mine || apart(p.at, at) - apart(q.at, at))[0], drop = (at, a, b) => { m.halt(); /* 刚进来时镜头可能还在飞，放下了图就别再动 */ const o = joined(at); choose(o ? o.at : at, o?.key || 'draft', 'drop'); const p = o ? S.on(o.at) : [a, b]; if (p && !o?.old && !o?.mine) ui.pin(...p); };
  // 写原因的框，见 votes-ui.jsx 的 Pen。typed 是正在打的字
  let typed = ''; const said = id => people.my(id)?.why || '', form = () => part()?.querySelector('.reason'), pen = () => part()?.querySelector('.reason input');
  const back = () => { writing = null; relist(); part()?.querySelector('.mine')?.focus({ preventScroll: true }); }, write = (id, typing = true) => { writing = id; typed = said(id) || lost.get(id) || ''; relist(); if (typing) pen()?.focus({ preventScroll: true }); form()?.scrollIntoView({ block: 'nearest' }); };
  const tell = () => { const id = writing, me = id && people.my(id), why = tidy(typed); if (!me || me.at === 'keep') return; if (why === said(id)) { back(); return; } if (!can()) return; if (advert(why)) { say('原因里不能写链接和联系方式'); return; } lost.delete(id); people.vote(id, me.at, why); back(); };
  // 输入框原来看得见，周围多出一行字以后也得看得见；人自己翻到别处去了就不拽回来
  const inView = box => { const e = writing != null && form(); if (!e) return false; const f = e.getBoundingClientRect(), r = box.getBoundingClientRect(); return f.top < r.bottom && f.bottom > r.top; };
  // 手机弹出键盘时，卡片挪到键盘上面
  const vv = window.visualViewport, lift = () => { const root = document.documentElement, k = vv && document.activeElement && document.activeElement === pen() ? innerHeight - vv.height - vv.offsetTop : 0, up = k > 120; root.classList.toggle('typing', up); if (!up) return; root.style.setProperty('--typing', k + 'px'); root.style.setProperty('--left', vv.height + 'px'); form().scrollIntoView({ block: 'nearest' }); }; for (const k of ['resize', 'scroll']) vv?.addEventListener(k, lift);
  const unfold = on => { open = on; relist(); const e = part(), roll = e?.querySelector('.roll'); if (on) { roll?.focus({ preventScroll: true }); roll?.scrollIntoView({ block: 'nearest' }); } else e?.querySelector('.rest button')?.focus({ preventScroll: true }); e?.querySelector('h3')?.scrollIntoView({ block: 'nearest' }); };
  // 顶上那排地图名：在标的时候接着标同一个地点，写上那张图有几处；“位置不详”没地方可标，收起来
  const tabs = () => { const s = now && people.of(now); ui.tabs(now || '', k => s && k !== bid ? s.c.filter(c => mapOf(c.at) === k).length : 0); document.body.classList.toggle('polling', !!now); };
  const near_ = () => { const o = spots(now).find(o => o.key === close); return !o ? '' : o.old ? '点下去就是原来的位置' : o.mine ? '这里就是你投的那处' : o.no ? tr`这里和第 ${o.no} 处算同一处` : ''; };
  const fill = () => { const id = now, me = people.my(id), o = chosen(); if (people.closed) hand.release(); else if (hand.id === id) hand.put(o?.at || null); const pick = o && (o.mine ? '你已经投给这里了' : o.old ? '原来的位置就对' : o.no ? tr`投给第 ${o.no} 处，现在 ${o.n} 票` : spell(o.at).filter(Boolean).join(' ')), t = people.closed ? '投票暂时停了，已经投的还在' : word || (!people.live ? '现在连不上，看到的是上次的' : pick || (me && !me.sent ? '正在发出去' : close ? near_() : run ? spots(id).length ? '点气泡或另标' : '点地图标位置' : spots(id).length ? '点气泡，或点一下放下' : '点一下放下，再确认')), text = (run && !word ? `${run.i + 1}/${run.ids.length} · ` : '') + tr(t); bar.classList.toggle('run', !!run); const by = people.closed ? null : beside(); foot.draw(createElement(Bar, { run: !!run, first: !run?.i, name: tr(all.get(id).data.name), hint: text, join: by && tr`旁边有人标过，${by.n} 票，投给那处`, can: !!o && !people.closed, undo: !!o?.mine, off: leave, back: () => step(-1), next: () => step(1), sure, joined: () => { const o = beside(); if (o) { choose(o.at, o.key); m.go(xy(o.at)); } } })); bar.setAttribute('aria-label', tr('投票')); tabs(); };
  const quit = () => { if (!now) return false; hand.release(); now = draft = null; ui.clear(); word = ''; run = null; put(tabbed, RUN, null); tabs(); hits = []; bar.hidden = true; document.body.classList.remove('placing'); calm(); relist(); return true; }, leave = () => { const id = now; if (!quit()) return; show(id); (part()?.querySelector('.poll.on') || part())?.scrollIntoView({ block: 'center' }); }; // 回到卡片，停在自己那一行
  // 把几处都放进画面。从链接直接打开时票还没收到，等收到了再放一次
  const frame = () => { const ps = spots(now).map(o => { const [x, z] = S.xz(o.at); return { x, z, r: 40, lm: true }; }); if (ps.length) fit(ps); };
  const enter = (id, still) => { if (people.off || dark(id)) return; if (!run) { const r = got(tabbed, RUN, null); if (r?.ids?.[r.i] === id) run = { ids: r.ids.filter((k, i) => all.has(k) || i === r.i), i: 0 }, run.i = run.ids.indexOf(id); } const s = people.of(id), again = now === id; if (!again) { ui.closed(); ui.fold(); } if (!again) draft = null; now = id; if (!still) side.clear(); relist(); people.ready(); document.body.classList.add('placing'); bar.hidden = false; if (!people.closed) hand.take(id); fill(); calm(); ui.hash('votes-' + id); if (input.keys && !bar.contains(document.activeElement)) press('.no').focus({ preventScroll: true }); if (!again && !still) { wait = !people.live && !people.of(id); /* 已经连上了还没人标，就不再等，免得别人刚标一处镜头就跳走 */ frame(); } };
  // 从卡片、面板进来：这张图上一处也没有，就去有的那张
  const visit = id => { if (dark(id)) return; const e = all.get(id), s = people.of(id), my = people.my(id)?.at, at = Array.isArray(my) && my || s && lead(s)?.at || s?.c[0]?.at || spot(id), k = at ? mapOf(at) : e.near || bid; if (k !== bid && !spots(id).length) leaf(k, 'votes-' + id); else enter(id); };
  // 点合在一起的气泡：放大到分得开
  const closer = all => { const ps = all.map(o => ({ ...xy(o.at), r: 12, lm: true })); fit(ps, 0.6 * m.goal.dist > 300 ? 300 : Math.max(140, .6 * m.goal.dist)); };
  // 卡片里的那一块。票数一变就地换掉，不动卡片别的部分
  const go = (id, c) => { hot = c.id; const [x, z] = S.xz(c.at); ui.room(); /* 别停在卡片底下 */ m.go({ x, z, dist: Math.min(m.goal.dist, 420), pol: Math.max(m.goal.pol, .6) }); };
  // 点了地图上的气泡：卡片翻到那一行，折着的先展开
  const turnTo = key => { const id = node?.id, s = people.of(id), i = s?.c.findIndex(c => c.id === key) ?? -1; if (!part()) return; hot = key; if (i >= FEW && key !== people.my(id)?.to) open = true; relist(); part().closest('details')?.setAttribute('open', ''); shine([key]); (part().querySelector(`.poll[data-k="${key}"]`) || part()).scrollIntoView({ block: 'center' }); };
  // 只看，不标。从别的图点过来的：打开卡片，镜头停在那一处，不进到“标”的状态。票可能还没收到，收到了再过去
  let seek = null; const look = (id, key) => { if (dark(id)) return; show(id); seek = key ? { id, key } : null; find(); }, find = () => { const c = seek && people.of(seek.id)?.c.find(c => c.id === seek.key); if (!c) return; const { id } = seek; seek = null; if (!now && ui.picked()?.id === id && here(c.at)) go(id, c); };
  const way = (v, a, b) => tr`${v < 0 ? b : a} ${Math.abs(v).toFixed(1)}°`;
  // 一行里写：在哪国或哪片海、经纬度；第二行是票数、占几成、离哪里多远。原来就有位置的写离原位置多远，没有的写离最近的地标多远
  const spell = at => mapOf(at) === 'earth' ? [ui.name(...at, () => { relist(); if (now) fill(); }), way(at[0], '北纬', '南纬') + ' ' + way(at[1], '东经', '西经')] : [tr(MAPS[mapOf(at)][0]), tr`横 ${Math.round(at[0])}，纵 ${Math.round(at[1])}`];
  const nearest = (id, at) => { const old = spot(id); return !old ? nearby(id, at) : mapOf(old) === 'earth' && mapOf(at) === 'earth' ? [tr('原位置'), Math.round(km(old, at))] : null; }, nearby = (id, at) => { if (mapOf(at) !== 'earth' || bid !== 'earth') return null; let best = null, d = Infinity; for (const p of m.places) { if (p.id === id || p.guess || p.dark || p.lat == null || !p.lm) continue; const k = km([p.lat, p.lon], at); if (k < d) { d = k; best = p; } } return best && [tr(best.name), Math.round(d)]; };
  // 自己投的那一处现在怎样了。原来没位置的一票就立，不说“等大家确认”；票够了还没立上的，是只有一个网络投过
  const state = id => { const s = people.of(id), me = people.my(id), c = me?.at !== 'keep' && me?.to && s?.c.find(c => c.id === me.to); if (!c) return ''; const old = spot(id), up = c.id === s.lead; if (!old && !s.stand && split(s)) return '意见不一，票最多的有好几处'; return up ? s.stand ? '已采纳，大家都看到这里' : c.n < 3 ? tr`等大家确认，${c.n}/3 票` : '票够了，还要别的网络也有人投' : !s.lead ? old ? '原来的位置票更多或一样多' : '' : s.stand ? '别处票更多，大家看到的是那里' : '别处票更多，也还在等大家确认'; };
  // 卡片里的那一块，见 votes-ui.jsx 的 Polls。tick 是照现在的样子重画一遍
  const wide = new Set(), run_ = new Set(); let turns = 0; const tick = () => { turns++; flushSync(() => { for (const f of run_) f(); }); };
  const view = { people, spot, here, spell, nearest, state, leaf, go, give, enter, said, write, tell, back, unfold, lift, wide, widen: k => { wide.delete(k) || wide.add(k); relist(); }, hot: k => { hot = k; }, on: f => { run_.add(f); return () => run_.delete(f); }, turn: () => turns, get glow() { return glow; }, get open() { return open; }, get writing() { return writing; }, get now() { return now; }, get typed() { return typed; }, set typed(v) { typed = v; } };
  const card = document.querySelector('#card'), part = () => node && card.querySelector('#polls'), make = id => { node = { id }; return createElement(Polls, { key: id, x: view, id }); };
  // 票数一变周围重画，滚到哪儿、焦点在哪儿、打到一半的字都不动
  const relist = () => { const e = part(); if (!e || people.off) return; const act = e.contains(document.activeElement) ? [...e.querySelectorAll('button')].indexOf(document.activeElement) : -1, box = card.querySelector('.in-card') || card, was = box.scrollTop, seen = inView(box); tick(); box.scrollTop = was; if (seen) form()?.scrollIntoView({ block: 'nearest' }); if (act >= 0 && !e.contains(document.activeElement)) e.querySelectorAll('button')[act]?.focus({ preventScroll: true }); };
  // 开卡片，不进到“标”的状态
  const show = id => { const p = m.byId.get(id) || m.other.get(id); if (p) ui.place(p); else { const e = all.get(id); ui.put({ id, name: e.data.name }, '路线里的一站', createElement(Station, { text: e.from ? tr`在“${e.from}”。` : e.data.desc || '' }, make(id)), () => copy(location.origin + location.pathname + '#spot-' + id)); ui.hash('spot-' + id); } part()?.closest('details')?.setAttribute('open', ''); /* 位置那一行收着的，先展开 */ part()?.scrollIntoView({ block: 'nearest' }); };
  return { paint, state, drop, view, inCard: id => { hot = 0; if (node?.id !== id) { open = false; writing = null; } return make(id); }, visit, start, left: () => left().length, quit, show: id => { if (!dark(id)) show(id); }, look, pick: (id, at, stay) => { at || stay ? enter(id) : visit(id); }, close: () => { if (!now) return false; leave(); return true; }, get on() { return now; }, get at() { return at(); },
    // 地名让开气泡
    boxes: () => at() ? hits.map(h => h.r) : [],
    fresh(id) { if (dark(id) || ui.shy() && at() !== id) return; const s = people.of(id), c = s && (at() === id ? s.c.reduce((a, c) => c.id > (a?.id || 0) ? c : a, null) : lead(s)); if (c && here(c.at)) waves.add(id, c.at); },
    cheer, redraw(ids) { pay(); find(); if (now && people.off) { quit(); say('投票停了'); return; } if (now) { fill(); if (wait && ids.has(now) && people.of(now)) { wait = false; frame(); } } if (node && ids.has(node.id)) relist(); },
    // 没在标的时候，点气泡是看那一处；在标的时候是选那一处，点别处是选那里
    tap(a, b, kind) { const id = at(); if (!id) return false; const big = kind === 'touch' ? 44 : 30; const best = under(a, b, big); if (best?.all.length > 1) { closer(best.all); return true; } if (best && !now) { turnTo(best.o.key); return true; } if (best) { if (!can()) return true; choose(best.o.at, best.o.key); return true; } if (!now) return false; if (!can() || hand.hit(a, b)) return true;
      const g = m.board ? m.aim(a, b, 0) : m.pick(a, b), to = g && pin(...bid === 'earth' ? m.back(...g) : g, bid); if (!to || !inside(to)) note(bid === 'earth' ? '点在地图里面才行' : '离得太远了，靠近中间一点'); else drop(to, a, b); return true; } };
}

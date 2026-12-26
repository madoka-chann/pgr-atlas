// 原作没写在哪的地方，先在地图上找个空处暂放：人物和镜头照样一站一站走过去，不会停在原地干等。只在走路线时有，位置是排出来的，不是猜它真的在那里，所以线是虚的，标着“地点未知，请你来标”。
// 知道在谁旁边的（数据里的 by）挨着那处放；前后去过的地方在图上的，挨着前后放；整章都没有位置的，放到南大西洋的空海面上。
// 找空处照外部标注的通行办法（Bekos、Niedermann、Nöllenburg 的综述，2019，arXiv 1902.01454）：在相连的地方周围列一圈候选，每处算一个代价，挑最省的。
// 代价里引线要短、不交叉、不压东西，几乎每篇都这么算。一章只排一次，位置跟着地图走，看多久都不变。
const DIRS = Array.from({ length: 16 }, (_, i) => [Math.cos(i * Math.PI / 8), Math.sin(i * Math.PI / 8)]), GAPS = [14, 34, 64, 104, 160], clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const gap = (r, x, y) => Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - y, 0, y - r[3])); // 一点到方块边上多远，在里面是 0
const over = (a, b, pad) => { const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]) + pad, h = Math.min(a[3], b[3]) - Math.max(a[1], b[1]) + pad; return w > 0 && h > 0 ? w * h : 0; };
const crosses = (a, b, c, d) => { const f = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return f(a, b, c) * f(a, b, d) < 0 && f(c, d, a) * f(c, d, b) < 0; };
// 从方块中心往外走，几步出边
const out = (it, dx, dy) => Math.min(it.w / 2 / Math.max(1e-6, Math.abs(dx)), it.h / 2 / Math.max(1e-6, Math.abs(dy)));
// items：[{key, w, h, links: [{x, y, r, w, from}|{key, w, from}], up}]，x、y 都是中心；links 是它连着的地方，或者另一处没位置的，from 是从那里过来的；up 是天上的，放在上面
// box：放得下的范围 [左, 上, 右, 下]；things：地标，[{x, y, r}]；lines：地图上的路线，一串点；mid：谁都不挨着时放在哪；rough(x, y)：这里是不是陆地。返回 key → [x, y]
export function place(items, { box, things = [], lines = [], mid, rough }) {
  const at = new Map(), rect = (it, [x, y]) => [x - it.w / 2, y - it.h / 2, x + it.w / 2, y + it.h / 2], fit = (it, x, y) => [clamp(x, box[0] + it.w / 2, Math.max(box[0] + it.w / 2, box[2] - it.w / 2)), clamp(y, box[1] + it.h / 2, Math.max(box[1] + it.h / 2, box[3] - it.h / 2))];
  const by = new Map(items.map(it => [it.key, it])), pts = lines.flat(), ends = it => it.links.map(l => { if (l.key == null) return { ...l, x: clamp(l.x, box[0], box[2]), y: clamp(l.y, box[1], box[3]) }; const p = at.get(l.key); return p && { x: p[0], y: p[1], r: Math.min(by.get(l.key).w, by.get(l.key).h) / 2, w: l.w, key: l.key, from: l.from }; }).filter(Boolean);
  const cost = (it, p, es, most = Infinity) => { const r = rect(it, p), area = it.w * it.h; let c = 0;
    for (const e of es) c += Math.max(0, gap(r, e.x, e.y) - (e.key == null ? 0 : e.r)) * .01 * e.w; if (c >= most) return c; // 已经比挑好的贵了，后面不用再算
    if (rough(...p)) c += 1.6; for (const [k, q] of at) if (k !== it.key) c += over(r, rect(by.get(k), q), 14) / area * 24; if (c >= most) return c;
    for (const o of things) { const d = gap(r, o.x, o.y); if (d < o.r) c += (1 - d / o.r) * 6; } let n = 0; for (const [x, y] of pts) if (gap(r, x, y) < 5) n++; c += Math.min(2.5, n * .14); if (c >= most) return c;
    for (const e of es) { const d = Math.max(0, gap(r, e.x, e.y) - (e.key == null ? 0 : e.r)); if (e.from != null) c += Math.max(0, (e.from ? e.x - p[0] : p[0] - e.x) + 60) * .003; /* 尽量从左往右走，看着顺 */ if (it.up && p[1] > e.y - 20) c += .5 + (p[1] - e.y + 20) * .004;
      const m = Math.ceil(d / 14); for (let j = 1; j < m; j++) { const x = p[0] + (e.x - p[0]) * j / m, y = p[1] + (e.y - p[1]) * j / m; if (gap(r, x, y)) for (const o of things) if (Math.hypot(o.x - x, o.y - y) < o.r * .8 && Math.hypot(o.x - e.x, o.y - e.y) > 3) c += .05; for (const [k, q] of at) if (k !== it.key && k !== e.key && !gap(rect(by.get(k), q), x, y)) c += .12; }
      for (const [k, q] of at) if (k !== it.key) for (const f of ends(by.get(k))) if (k !== e.key && f.key !== it.key && Math.hypot(e.x - f.x, e.y - f.y) > 4 && crosses(p, [e.x, e.y], q, [f.x, f.y])) c += .35; }
    return c; };
  // 先放连得最紧的；连着的都是小图时，等那张放好了再挨着它放
  const order = [...items].sort((a, b) => b.links.reduce((s, l) => s + (l.key == null ? l.w : 0), 0) - a.links.reduce((s, l) => s + (l.key == null ? l.w : 0), 0));
  const settle = it => { let es = ends(it); if (!es.length) es = [mid]; const round = es.length > 1 ? [...es, { x: es.reduce((s, e) => s + e.x, 0) / es.length, y: es.reduce((s, e) => s + e.y, 0) / es.length, r: 0 }] : es, tries = []; if (es[0] === mid) tries.push(fit(it, mid.x, mid.y));
    for (const e of round) for (const [dx, dy] of DIRS) for (const g of GAPS) { const d = out(it, dx, dy) + (e.key == null ? e.r : e.r * 1.3) + g; tries.push(fit(it, e.x + dx * d, e.y + dy * d)); }
    for (let i = 0; i < 8; i++) for (let j = 0; j < 6; j++) tries.push(fit(it, box[0] + (box[2] - box[0]) * i / 7, box[1] + (box[3] - box[1]) * j / 5));
    let best = null, low = Infinity; for (const p of tries) { const c = cost(it, p, es, low); if (c < low - 1e-9) { low = c; best = p; } } at.set(it.key, best); return low; };
  let left = [...order]; while (left.length) { const it = left.find(i => i.links.some(l => l.key == null || at.has(l.key))) || left[0]; settle(it); left = left.filter(i => i !== it); }
  for (let n = 0; n < 2; n++) for (const it of order) settle(it);
  return at;
}

// groups：[{stops}]；placed(s) 真的位置，没有就是 null；keyOf(s) 哪一处；by(s) 知道挨着的那处；sky(s) 是不是在天上；places 地标；land(x, z) 是不是陆地；span 地图多大；sea 空海面 [x, z]
// U：镜头停下来看一站时，屏幕上一点大约合地图上多少；格子留出图片、地名和站在上面的人。返回 key → {x, z, r, spare}
const U = .8, W = 156, H = 150, TOP = 62;
export function park(groups, { placed, keyOf, by, sky, places, land, span, sea }) {
  const items = new Map(), pt = p => ({ x: p.x / U, y: p.z / U }), lines = [], none = s => !s || s.none;
  for (const g of groups) for (const s of g.stops.flatMap(s => [s, ...s.more || []])) if (!none(s) && !placed(s) && !items.has(keyOf(s))) { const p = by(s); items.set(keyOf(s), { key: keyOf(s), w: W, h: H, up: sky(s), links: p ? [{ ...pt(p), r: p.r / U, w: 3 }] : [] }); }
  if (!items.size) return items;
  for (const g of groups) g.stops.forEach((s, k) => { const p = placed(s), it = !p && items.get(keyOf(s)); if (it && s.at !== it.key && items.has(s.at)) it.links.push({ key: s.at, w: 1.4 }); for (const o of s.more || []) { const it = items.get(keyOf(o)); if (it && !placed(o) && it.key !== keyOf(s)) it.links.push(p ? { ...pt(p), r: p.r / U || 10, w: 1 } : { key: keyOf(s), w: 1.2 }); } /* 一件事去了几处，放在一起 */ for (const [q, from] of [[g.stops[k - 1], true], [g.stops[k + 1], false]]) { if (none(q)) continue; const o = placed(q); if (it) { if (o) it.links.push({ ...pt(o), r: o.r / U || 10, w: 1, from }); else if (keyOf(q) !== it.key) it.links.push({ key: keyOf(q), w: 1.2, from }); } else if (p && o && p !== o && from) lines.push(Array.from({ length: 33 }, (_, j) => [(o.x + (p.x - o.x) * j / 32) / U, (o.z + (p.z - o.z) * j / 32) / U])); } });
  // 几处连成一串，却谁都没接到图上的：接到这一章在图上的第一处；没有就接到知道挨着谁的那一串，再没有就接到第一串
  const all = [...items.values()], seen = new Set(), home = groups.flatMap(g => g.stops).map(s => !none(s) && placed(s)).find(Boolean), runs = []; for (const it of all) { if (seen.has(it.key)) continue; const run = [it.key]; let on = false; for (const k of run) { if (seen.has(k)) continue; seen.add(k); for (const l of items.get(k).links) l.key == null ? on = true : run.push(l.key); } runs.push({ it, on }); }
  const root = runs.find(r => r.on) || runs[0]; for (const r of runs) if (!r.on && (home || r !== root)) r.it.links.push(home ? { ...pt(home), r: home.r / U || 10, w: .8 } : { key: root.it.key, w: .8 });
  const got = place(all, { box: [-span[0] / 2 + 60, -span[1] / 2 + 190, span[0] / 2 - 60, span[1] / 2 - 160].map(v => v / U), things: places.map(p => ({ ...pt(p), r: p.r * 1.6 / U + 20 })), lines, mid: { x: sea[0] / U, y: sea[1] / U, r: 0, w: .4 }, rough: (x, y) => [[0, TOP - H / 2], [-50, 40], [50, 40]].some(([a, b]) => land((x + a) * U, (y + b) * U)) });
  return new Map([...got].map(([k, [x, y]]) => [k, { x: x * U, z: (y - H / 2 + TOP) * U, r: 13, spare: true }]));
}

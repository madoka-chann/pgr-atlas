// “拖时间”（time.mjs）和“分幕”（acts.mjs）共用的：把一章的几拨人排成一件件事，在地图上画线、点，给地名和说明找空地方摆。
import { small, tall } from '../shared/shell.mjs';
import { COLORS } from './trail.mjs';
import { clamp } from './engine.mjs';
export const soft = t => t * t * (3 - 2 * t), mix = (a, b, t) => a + (b - a) * t;

export function stage({ m, line }) {
  const high = p => p.mesh ? p.y : Math.max(0, m.ground(p.x, p.z)) + 1, at = p => { const [x, y, z] = m.project(p.x, high(p), p.z); return { x, y, ok: z < 1 }; };
  let halo = '#fff'; // 线和字外面那一圈底色
  // gs、all、seq 同 walk.mjs 的 start。groups 是每拨人，events 是所有的站，按剧情先后，r 是第几件（从 0 数）
  const load = (gs, all, seq, faces) => { const rank = new Map((seq || all.map((_, i) => i)).map((j, r) => [j, r])), groups = gs.map((g, i) => ({ i, who: g.who, c: COLORS[i % 4], pic: g.chars?.find(n => faces[n]), stops: [] })); all.forEach((s, j) => { const g = groups[s.i]; g.stops.push({ g, k: g.stops.length, j, r: rank.get(j), q: s.stops[0], p: null, name: s.name, say: s.text }); }); halo = getComputedStyle(document.body).getPropertyValue('--bg') || '#fff'; const events = groups.flatMap(g => g.stops).sort((a, b) => a.r - b.r); seat(events); return { groups, events }; };
  // 每一站在图上哪里。大家标的位置后来才下载完，或者有人改了，就要重找；挪了地方返回 true
  const seat = events => { let moved = false; for (const e of events) { const p = line.seat(e.q) || e.p; /* 刚标完、新的那座还没立好时会有一瞬间没有位置，先留在原处 */ if (p !== e.p) { e.p = p; moved = true; } } return moved; }, places = events => [...new Set(events.map(e => e.p))];
  // 这拨人走到第 f 步（可以是小数）时在屏幕上哪里
  const on = (g, f) => { const S = g.stops, n = clamp(Math.floor(f + 1e-6), 0, S.length - 1), u = clamp(f - n, 0, 1), a = S[n].p, b = S[n + 1]?.p; if (!b || u < 1e-3 || a === b) return at(a); const [x, y, z] = m.project(...line.bend(a, b, g.i, n + 1)(u)); return { x, y, ok: z < 1 }; };
  const curve = (g, a, b) => { const qs = []; for (let n = Math.floor(a); n < b; n++) { const u0 = Math.max(a, n), u1 = Math.min(b, n + .9999); for (let j = 0; j <= 26; j++) qs.push(on(g, mix(u0, u1, j / 26))); } return qs; };
  const stroke = (x, qs, c, w, a, core = true) => { x.lineCap = x.lineJoin = 'round'; const run = () => { x.beginPath(); let pen = false; for (const q of qs) { if (q.ok) pen ? x.lineTo(q.x, q.y) : x.moveTo(q.x, q.y); pen = q.ok; } x.stroke(); }; x.globalAlpha = a * .75; x.strokeStyle = halo; x.lineWidth = w + 3; run(); if (core) { x.globalAlpha = a; x.strokeStyle = c; x.lineWidth = w; run(); } x.globalAlpha = 1; };
  // 从第 f 步往后还没走的路：细点，钉在地面上（trail.mjs 的 bits）
  const ahead = (x, g, f, c, w, a) => { const S = g.stops, last = S.length - 1; stroke(x, curve(g, f, last), c, w, a, false); x.lineCap = 'round'; x.strokeStyle = c; x.lineWidth = w; x.globalAlpha = a; for (let n = Math.floor(f); n < last; n++) if (S[n].p !== S[n + 1].p) x.stroke(line.dotted(S[n].p, S[n + 1].p, g.i, n + 1, clamp(f - n, 0, 1), false)); x.globalAlpha = 1; };
  const arrow = (x, qs, c, s) => { const q = qs.filter(q => q.ok), b = q.at(-1), l = b && q.findLast(a => Math.hypot(a.x - b.x, a.y - b.y) > s + 8); if (!l) return; const d = Math.atan2(b.y - l.y, b.x - l.x), X = b.x - Math.cos(d) * 7, Y = b.y - Math.sin(d) * 7, wing = o => x.lineTo(X - Math.cos(d + o) * s * 1.6, Y - Math.sin(d + o) * s * 1.6); x.fillStyle = c; x.strokeStyle = halo; x.lineWidth = 2; x.beginPath(); x.moveTo(X, Y); wing(-.45); wing(.45); x.closePath(); x.stroke(); x.fill(); };
  // 没有位置、暂放在空处的，圈是虚的
  const dot = (x, p, c, r, full = true) => { const q = at(p); if (!q.ok) return; x.beginPath(); x.arc(q.x, q.y, r, 0, 7); x.lineWidth = 4; x.strokeStyle = halo; x.stroke(); x.fillStyle = full ? c : halo; x.fill(); x.lineWidth = 2; if (p.spare) x.setLineDash([3, 3]); x.strokeStyle = c; x.stroke(); x.setLineDash([]); };
  // 摆得远的，用一条细线连着自己的点
  const lead = (x, o, c) => { if (!o.r) return; const X = clamp(o.x, o.r[0], o.r[2]), Y = clamp(o.y, o.r[1], o.r[3]); if (Math.hypot(X - o.x, Y - o.y) < 10) return; x.beginPath(); x.moveTo(o.x, o.y); x.lineTo(X, Y); x.lineWidth = 3.5; x.strokeStyle = halo; x.globalAlpha = .8; x.stroke(); x.globalAlpha = 1; x.lineWidth = 1.4; x.strokeStyle = c; x.stroke(); };
  const left = () => tall ? 4 : (document.querySelector('#rail')?.offsetWidth || 0) + 6, top = () => tall ? 96 : small ? 56 : 60;
  // 把一块块字摆在各自的点 p 旁边，互相不压，也不压 used（屏幕上已经占着的）。按次序放，放不下的藏起来；上次放哪边这次先试哪边，免得跳来跳去。
  // far 的可以放远一点，尽量不压着 roads 上的线
  const NEAR = [[0, 1, 9], [0, -1, 9], [1, 0, 11], [-1, 0, 11]], FAR = [22, 60, 110, 170, 240].flatMap(d => [[1, 0], [-1, 0], [1, -1], [-1, -1], [1, 1], [-1, 1], [0, -1], [0, 1]].map(([a, b]) => [a, b, d]));
  const lay = (list, used, roads = []) => { const U = [...used], L = left(), hit = r => U.some(u => r[0] < u[2] + 3 && r[2] > u[0] - 3 && r[1] < u[3] + 3 && r[3] > u[1] - 3), over = r => roads.some(q => q.x > r[0] - 4 && q.x < r[2] + 4 && q.y > r[1] - 4 && q.y < r[3] + 4);
    for (const o of list) { const { e } = o; Object.assign(o, at(o.p)); o.w ||= e.offsetWidth; o.h ||= e.offsetHeight; const { w, h } = o, C = o.far ? FAR : NEAR, side = (v, s, d) => v > 0 ? d : v < 0 ? -s - d : -s / 2, fits = i => { let x = o.x + side(C[i][0], w, C[i][2]), y = o.y + side(C[i][1], h, C[i][2]); if (o.far) { x = clamp(x, L + 2, innerWidth - w - 6); y = clamp(y, top(), innerHeight - h - 6); } const r = [x, y, x + w, y + h]; return x > L && r[2] < innerWidth - 4 && y > 8 && r[3] < innerHeight - 4 && !hit(r) ? r : null; };
      let r = null, spare = null; if (o.ok) for (const i of [o.at || 0, ...C.keys()]) { const q = fits(i); if (!q) continue; if (!roads.length || !over(q)) { r = q; o.at = i; break; } spare ||= [q, i]; } if (!r && spare) [r, o.at] = spare; o.r = r; e.style.opacity = r ? 1 : 0; if (r) { U.push(r); e.style.transform = `translate(${r[0].toFixed(1)}px,${r[1].toFixed(1)}px)`; } } };
  // 屏幕上已经占着的地方。量一次不便宜，隔一会儿才重量
  let walls = [], when = 0; const solid = es => { if (performance.now() - when > 400) { when = performance.now(); walls = [...es, ...document.querySelectorAll('#head h1,#compass,#views>div')].filter(e => e?.checkVisibility()).map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }); } return walls; };
  // 把几处一起放进画面。below 是底下被占去多高
  const see = (ps, least, below, lower = 0 /* 整体往下挪几像素，给站在点上面的头像留地方 */) => { const xs = ps.map(p => p.x), zs = ps.map(p => p.z), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs), [l, r] = m.sides(), w = Math.max(160, innerWidth - l - r - (tall ? 90 : 340)), h = Math.max(120, innerHeight - below - (tall ? 190 : 170)), dist = Math.min(m.far, Math.max(least, (x1 - x0) * innerHeight / (.689 * w), (z1 - z0) * innerHeight / (.689 * h)) * 1.12); m.fly({ x: (x0 + x1) / 2, z: (z0 + z1) / 2 - lower * dist * .689 / innerHeight, dist, pol: Math.max(x1 - x0, z1 - z0) > 900 ? .5 : .7, az: 0, up: 0 }, { least: 1.3 }); };
  return { at, load, seat, places, on, curve, stroke, ahead, arrow, dot, lead, lay, solid, fresh() { when = 0; }, see };
}

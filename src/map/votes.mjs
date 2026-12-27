// 大家一起标位置、投票时地图上画的东西：平时只有票最多的那一处，选中一个地点才亮出别人标的各处，编上号、用细虚线连着。怎么投写在下面的 ui 里。
import { el, btn, icon, say, look, small, tall, tr, input } from '../shared/shell.mjs';
import { MAPS, bid } from '../shared/maps.mjs';
import { on as mapOf, km, near } from './marks-text.mjs';
export const INK = { night: { a: '#ffd83a', on: '#10142a', bg: 'rgba(9,13,30,.86)', ink: '#ffeaa0', halo: 'rgba(5,9,22,.8)', me: '#5fe3a1' }, sand: { a: '#36c5c0', on: '#06201f', bg: 'rgba(14,24,27,.88)', ink: '#f4f8f8', halo: 'rgba(9,24,26,.75)', me: '#9be37c' }, paper: { a: '#0a0b0d', on: '#fff', bg: 'rgba(255,255,255,.95)', ink: '#0a0b0d', halo: 'rgba(255,255,255,.95)', me: '#08756d' } }[look];
export const FONT = '"PGR Mid","PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif', calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
// 这一张图上的一处在屏幕哪里
export const spotter = m => { const xz = at => bid === 'earth' ? m.at(at[0], at[1]) : [at[0], at[1]], high = (x, z) => m.board ? 1.5 : Math.max(0, m.ground(x, z)) * m.U.uRise.value + 1.5; return { xz, on(at) { if (mapOf(at) !== bid) return null; const [x, z] = xz(at), [a, b, d] = m.project(x, high(x, z), z); return d < 1 ? [a, b] : null; },
  // 从一处到另一处，贴着地面走
  line(from, to) { const [x0, z0] = xz(from), [x1, z1] = xz(to), n = Math.min(40, Math.max(2, Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 25))), out = []; for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, z = z0 + (z1 - z0) * i / n, [a, b, d] = m.project(x, high(x, z), z); if (d >= 1) return []; out.push([a, b]); } return out; } }; };
// 刚推来的那一处，圆圈散开一次，看得出是有人刚标的
// 图钉：圆头里写序号，自己投的是一个小人。圆心在 0,0，钉尖在 0,25。地图上和卡片的列表里画的是同一个
export const TIP = 25, PIN = 'M-11.8 7.5A14 14 0 1 1 11.8 7.5Q7 13 0 25Q-7 13-11.8 7.5Z', PERSON = 'M-3.3-3.8a3.3 3.3 0 1 1 6.6 0a3.3 3.3 0 1 1-6.6 0zM-6.2 7a6.2 6.2 0 0 1 12.4 0z';
export const ripples = S => { const now = new Map(); return { add(id, at) { if (!calm) now.set(id, { at, t: performance.now() }); }, draw(x) { for (const [id, r] of now) { const k = (performance.now() - r.t) / 1400, p = S.on(r.at); if (k >= 1) { now.delete(id); continue; } if (!p) continue; x.globalAlpha = (1 - k) * .7; x.strokeStyle = INK.a; x.lineWidth = 2; x.beginPath(); x.ellipse(p[0], p[1], 5 + 26 * k, (5 + 26 * k) * .72, 0, 0, 7); x.stroke(); } x.globalAlpha = 1; } }; };
// 标好了放一小段烟花：三朵先后开在那一处上面，一秒多就完，只画在地图上，不挡点击。系统设了减少动态效果就不放
const HUES = ['#ffd83a', '#ff6b5e', '#36c5c0', '#7aa7ff', '#f4f8f8'], BLOOM = [[0, 0, -74, 1], [180, -46, -48, .75], [340, 44, -58, .85]], LAST = 1100, RAYS = 22;
export const sparks = S => { const now = []; return { add(at) { if (!calm) now.push({ at, t: performance.now() }); }, draw(x) { for (let i = now.length; i--;) if (performance.now() - now[i].t > LAST + 340) now.splice(i, 1); if (!now.length) return; x.save(); x.lineCap = 'round'; for (const f of now) { const p = S.on(f.at); if (!p) continue; BLOOM.forEach(([wait, dx, dy, size], b) => { const k = (performance.now() - f.t - wait) / LAST; if (k <= 0 || k >= 1) return; const out = 1 - (1 - k) ** 3, cx = p[0] + dx, cy = p[1] + dy;
  for (let i = 0; i < RAYS; i++) { const a = i / RAYS * Math.PI * 2 + b, far = (i % 2 ? 50 : 34) * size, at = r => [cx + Math.cos(a) * far * r, cy + Math.sin(a) * far * r + 26 * k * k]; x.beginPath(); x.moveTo(...at(Math.max(0, out - .28 * (1 - k)))); x.lineTo(...at(out)); x.globalAlpha = Math.min(1, (1 - k) * 1.8); x.strokeStyle = INK.halo; x.lineWidth = 4; x.stroke(); x.strokeStyle = look === 'paper' && HUES[(i + b) % 5] === '#f4f8f8' ? '#0a0b0d' : HUES[(i + b) % 5]; x.lineWidth = 2.2; x.stroke(); } }); } x.restore(); } }; };
// 谁也不领先：没有一处够票，最多的又有好几处一样多。够了票的照样留着，平票不换
export const split = s => { if (!s || s.stand || s.c.length < 2) return false; const top = Math.max(...s.c.map(c => c.n)); return s.c.filter(c => c.n === top).length > 1; };
// 挤在一起的气泡合成一个：从票多的开始，离它 NEAR 像素以内的都归它（多的时候合得更狠）。和 Leaflet.markercluster、supercluster 一个办法，只是这里最多几十处，每帧直接算。
// 原来的位置、自己投的、正选着的不合并，免得找不到
export const bunch = (list, S, alone) => { const NEAR = list.length > 12 ? 74 : 46,  heads = [], out = []; for (const o of list) { const p = S.on(o.at); if (!p) continue; const g = !alone(o) && heads.find(g => Math.hypot(g.p[0] - p[0], g.p[1] - p[1]) < NEAR); if (g) { g.all.push(o); g.ps.push(p); continue; } const h = { o, p, all: [o], ps: [p] }; out.push(h); if (!alone(o)) heads.push(h); } return out; };
// 细虚线：从原来的位置，没有就从票最多的那处，连到其余各处
export const strings = (x, S, hub, ats) => { x.save(); x.setLineDash([2, 5]); x.lineCap = 'round'; for (const at of ats) { const ps = S.line(hub, at); if (!ps.length) continue; x.beginPath(); ps.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](...p)); x.globalAlpha = .5; x.strokeStyle = INK.halo; x.lineWidth = 4; x.stroke(); x.globalAlpha = .75; x.strokeStyle = INK.a; x.lineWidth = 1.4; x.stroke(); } x.restore(); };

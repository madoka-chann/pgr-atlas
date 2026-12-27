// 标地点时拿在手里的那座：一按下“标”它就在鼠标底下，每一帧都跟着，点一下落地，再确认。拿着时画实的，离得再远也不小于一眼能看到的大小，落地才缩回真的大小；底下一圈和名字是另画的，模型没下来、本来没有模型时也看得到。一按下卡片就收起，鼠标底下马上是地图；鼠标移到底下那条、顶上的按钮上时，它留在离开地图的那一点等着，不跟到按钮底下去，也不跳。手机没有鼠标，它停在画面中间，拖地图就换地方，点哪里落哪里；落下以后按住它能再拖。
// 原来那座先收起来，只在地上留一圈虚线；确认或取消以后才收掉。
// 做法参考了几处成熟的代码，都没有照搬：跟着指针落在地面上，见 three.js 的 webgl_interactive_voxelpainter；按下时记住指针和模型差多少，拖起来不会跳，见 MapLibre 的 Marker；拖到屏幕边上地图自己跟着走，见 Leaflet 的 Marker.Drag。
import { on as mapOf } from './marks-text.mjs';
import { bid } from '../shared/maps.mjs';
import { input } from '../shared/shell.mjs';
import { INK, FONT, calm } from './votes.mjs';
const EDGE = 44, FALL = 220, LEAST = 40, /* 拿着时在屏幕上至少多大（半径） */ same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1];
// mould(id) 给出要拿起来的那座；old(id) 是现在立在图上的几座；ready(id) 说确认以后新的那座立好了没有；spot(x, z) 是那里写成的位置，放不了就是 null；moving 是开始拖了
export function carrier({ m, c, S, mould, name, old, ready, spot, moving }) {
  let g = null, mouse = null, was = [], last = 0; const left = new Set(), body = document.body.classList;
  // 鼠标在哪里一直记着，不只在地图上时：按钮在卡片里，按下那一刻就要知道
  for (const k of ['pointermove', 'pointerdown']) addEventListener(k, e => { mouse = e.pointerType === 'touch' ? null : [e.clientX, e.clientY]; }, { capture: true, passive: true });
  // 鼠标下面是不是地图。按钮刚按下、卡片正收起时鼠标没动，所以不能只看上一次移动时指着什么
  const over = () => document.elementFromPoint(mouse[0], mouse[1]) === c;
  // 模型在屏幕上的半径
  const wide = () => { const o = foot(); if (!o) return 0; const ca = Math.cos(m.cur.az), sa = Math.sin(m.cur.az), [a, b] = m.project(g.x + ca * g.p.r, m.board ? 1 : Math.max(0, m.ground(g.x, g.z)) + 1, g.z - sa * g.p.r); return Math.hypot(a - o[0], b - o[1]); };
  const pick = (x, y) => m.board ? m.aim(x, y, 0) : m.pick(x, y), foot = () => { const [a, b, d] = m.project(g.x, m.board ? 1 : Math.max(0, m.ground(g.x, g.z)) + 1, g.z); return d < 1 ? [a, b] : null; };
  const around = () => Math.min(120, Math.max(LEAST, wide())) * 1.12;
  const show = () => { body.toggle('carry', !!g && !g.at); body.toggle('carry-no', !!g && !g.at && !g.ok); body.toggle('carry-drag', !!g?.drag); };
  // 放到 x、z。不能放的地方变红
  const to = (x, z) => { const at = spot(x, z), ok = !!at; if (at) g.now = at; if (x !== g.x || z !== g.z) { g.x = x; g.z = z; m.shift(g.p, x, z); } if (ok !== g.ok) { g.ok = ok; m.tint(g.p, !ok); show(); } };
  // 占的地方在屏幕上多大：手指至少给 44，放得很大时也不把整个画面都占了
  const box = () => { const o = g && foot(); if (!o) return null; const r = g.p.mesh ? g.p.mesh.scale.x : g.p.r * .6, ca = Math.cos(m.cur.az), sa = Math.sin(m.cur.az), w = Math.min(110, Math.max(input.touch ? 26 : 16, Math.abs(m.project(g.x + ca * r, g.p.y, g.z - sa * r)[0] - o[0]) * .8)), top = g.p.mesh ? m.project(g.x, g.p.top, g.z)[1] : o[1]; return [o[0] - w, Math.min(top, o[1] - w * .5), o[0] + w, o[1] + w * .5]; };
  const drop = p => { left.delete(p); m.remove(p); };
  const step = () => { const t = performance.now(), dt = Math.min(.05, (t - last) / 1000); last = t; for (const p of left) if (ready(p.id) || performance.now() > p.until) drop(p);
    if (g) { if (g.drag) { const [x, y] = g.drag, { w, h } = m.vw, v = (a, n) => a < EDGE ? (a - EDGE) / EDGE : a > n - EDGE ? (a - n + EDGE) / EDGE : 0, s = m.goal.dist * .7 * dt, u = v(x, w) * s, f = v(y, h) * s; if (u || f) { const ca = Math.cos(m.goal.az), sa = Math.sin(m.goal.az); m.goal.x += u * ca + f * sa; m.goal.z += f * ca - u * sa; m.move(9); }
        const q = pick(x + g.off[0], y + g.off[1]); if (q) to(...q); else if (g.ok) { g.ok = false; m.tint(g.p, true); show(); } }
      else if (!g.at && !(mouse && g.met && !over())) { const q = mouse ? pick(...mouse) : [m.cur.x, m.cur.z]; g.met = true; if (q) to(...q); else if (g.ok) { g.ok = false; m.tint(g.p, true); show(); } }
      // 拿着时离地一点，放下就落地
      const up = g.at && !g.drag ? 1 - Math.min(1, (performance.now() - g.t) / FALL) : 1; m.raise(g.p, calm ? 0 : g.p.r * .22 * up * up); g.p.least = LEAST / Math.max(wide(), 1) * (calm ? +!!up : up * up); }
    // 手里这座的模型下好了，原来那座才收起来
    const now = g?.p.mesh ? old(g.id) : []; for (const p of was) if (!now.includes(p) && !p.gone) for (const k of [p.mesh, p.base]) if (k) k.visible = p.show !== false; for (const p of now) for (const k of [p.mesh, p.base]) if (k) k.visible = false; was = now; };
  return { step, get id() { return g?.id || null; }, get placed() { return !!g?.at; }, /* 这会儿在哪里 */ get now() { return g?.ok && g.now || null; }, get p() { return g?.p; }, /* 底下那一圈在屏幕上多大，旁边的字要让开；没拿着是 0 */ get ring() { return g && (!g.at || g.drag) ? around() : 0; }, fading: id => [...left].some(p => p.id === id),
    take(id) { if (g?.id === id) return; this.release(false); if (input.keys) mouse = null; /* 用键盘按的，鼠标可能还停在很远的地方 */ const p = mould(id, [m.cur.x, m.cur.z]); g = { id, p, x: p.x, z: p.z, at: null, ok: true, t: 0, drag: null, off: null }; const mine = g; m.carry(p).then(() => { if (g === mine) { if (g.at) m.solid(p); if (!g.ok) m.tint(p, true); } }).catch(() => {}); show(); },
    // at 是选定的地方，没有就是还拿在手里
    put(at) { if (!g || g.drag || same(g.at, at) || !g.at && !at) return; if (at && mapOf(at) !== bid) return; const had = g.at; g.at = at ? [...at] : null; if (at) { const [x, z] = S.xz(at); to(x, z); if (!had) { g.t = performance.now(); m.solid(g.p); } } show(); },
    // stay：确认了。新立的那座还在下载时手里这座先不走，免得闪一下
    release(stay) { if (!g) return; const p = g.p; p.least = 0; p.id = g.id; g = null; show(); if (stay && p.mesh && !ready(p.id)) { p.until = performance.now() + 5000; m.raise(p, 0); left.add(p); } else m.remove(p); },
    hit(x, y) { const r = g?.at && box(); return !!r && x > r[0] && x < r[2] && y > r[1] && y < r[3]; },
    grab(x, y) { if (!this.hit(x, y)) return false; const o = foot(); g.off = [o[0] - x, o[1] - y]; return true; },
    haul(x, y) { if (!g?.off) return; if (!g.drag) moving(); g.drag = [x, y]; show(); },
    // 松手：返回落在屏幕哪里，没拖过就是 null。拖到放不了的地方，回到拖之前那处
    land() { if (!g?.drag) { if (g) g.off = null; return null; } g.drag = g.off = null; const ok = g.ok; if (!ok) to(...S.xz(g.at)); g.t = performance.now(); show(); return ok ? { x: g.x, z: g.z, on: foot() } : null; },
    // 地上那圈虚线，和模型还没下来、本来就没有模型时跟着走的圆点
    paint(x) { if (!g) return; x.save(); x.lineCap = 'round'; for (const p of old(g.id)) { const r = p.mesh ? p.mesh.scale.x : p.r, pts = []; for (let i = 0; i <= 40; i++) { const a = i * Math.PI / 20, X = p.x + Math.cos(a) * r, Z = p.z + Math.sin(a) * r, [u, v, d] = m.project(X, m.board ? .5 : Math.max(0, m.ground(X, Z)) * m.U.uRise.value + 1, Z); if (d >= 1) { pts.length = 0; break; } pts.push([u, v]); } if (!pts.length) continue; const o = new Path2D(); pts.forEach((q, i) => o[i ? 'lineTo' : 'moveTo'](...q)); x.globalAlpha = .12; x.fillStyle = INK.a; x.fill(o); x.setLineDash([5, 6]); x.globalAlpha = .7; x.strokeStyle = INK.halo; x.lineWidth = 4; x.stroke(o); x.globalAlpha = .95; x.strokeStyle = INK.a; x.lineWidth = 1.8; x.stroke(o); x.setLineDash([]); }
      // 鼠标尖对着的那一点、地上一圈、名字
      const o = foot(), held = !g.at || g.drag, ink = g.ok ? INK.me : '#e5484d'; if (o && (held || !g.p.mesh)) { const r = around(), flat = Math.max(.35, Math.cos(m.cur.pol)); x.globalAlpha = 1; x.beginPath(); x.ellipse(o[0], o[1], r, r * flat, 0, 0, 7); if (!g.p.mesh) { x.globalAlpha = .25; x.fillStyle = ink; x.fill(); x.globalAlpha = 1; } x.strokeStyle = INK.halo; x.lineWidth = 6; x.stroke(); x.strokeStyle = ink; x.lineWidth = 3; x.stroke(); x.beginPath(); x.arc(...o, 5, 0, 7); x.fillStyle = ink; x.fill(); x.strokeStyle = INK.halo; x.lineWidth = 2; x.stroke();
        x.font = `14px ${FONT}`; x.textAlign = 'center'; x.textBaseline = 'middle'; const w = x.measureText(name(g.id)).width + 14, y = o[1] + r * flat + 17; x.fillStyle = ink; x.fillRect(o[0] - w / 2, y - 11, w, 22); x.fillStyle = g.ok ? INK.on : '#fff'; x.fillText(name(g.id), o[0], y + .5); } x.restore(); } };
}

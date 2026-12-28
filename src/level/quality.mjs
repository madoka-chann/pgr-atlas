// 关卡里的画质：五档、自定义、自动升降。界面在 tune.mjs，画面怎么画在 post.mjs、level.mjs。
//   自动：照这台设备能做到的最好来。太卡很快就降，稳住一阵才慢慢升回去，升了又卡就等更久再试。
//   流畅、清晰、极致是固定的三档；自定义每一项都能自己调。选了什么存在这台设备上。
//   上次选得太高、网页崩了，这次自动换回“自动”。
const KEY = 'pgr-level-quality', BUSY = 'pgr-level-quality-busy', clamp = (v, a, b) => Math.max(a, Math.min(b, v)), SHARP = .16, LOW = .67; // LOW：多帧抗锯齿最低画到几成，再少就补不回来了
// 每一项的范围：[最小, 最大, 一格] 是拉条，其余是几个选项
export const ITEMS = { scale: [50, 200, 5], aa: ['none', 'fxaa', 'taa'], sharp: [0, 100, 5], tex: [2, 8, 16], mirror: [0, 1, 2], fps: [30, 60, 0], view: [45, 75, 1], drop: [false, true] };
export const TIERS = ['auto', 'smooth', 'clear', 'max', 'own'], RANGE = new Set(['scale', 'sharp', 'view']);
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* 存不了就只管这一次 */ } } };
// m：地图引擎，用它的画布大小和清晰度
export function quality(m) {
  const base = { scale: 100, aa: 'taa', sharp: 80, tex: m.small ? 2 : 8, mirror: m.small ? 1 : 2, fps: 0, view: 55, drop: true };
  // 最多画多少个点：再多，手机浏览器会被系统关掉，电脑的显存也放不下
  const most = () => { const n = m.vw.w * m.vw.h * m.gl.getPixelRatio() ** 2, side = m.gl.capabilities.maxTextureSize / (Math.max(m.vw.w, m.vw.h) * m.gl.getPixelRatio()); return clamp(Math.floor(Math.min(Math.sqrt((m.small ? 3.6e6 : 17e6) / n), side) * 20) * 5, 100, 200); };
  const tier = n => ({ auto: base, smooth: { ...base, scale: 70, tex: 2, mirror: Math.min(1, base.mirror), fps: 60 }, clear: { ...base, tex: 8, drop: false }, max: { ...base, scale: most(), tex: 16, mirror: 2, drop: false } })[n];
  const good = d => { const o = { ...base }; if (d && typeof d === 'object') for (const k in ITEMS) { const v = d[k], a = ITEMS[k]; if (RANGE.has(k) ? Number.isFinite(v) && v >= a[0] && v <= a[1] : a.includes(v)) o[k] = v; } return o; };
  let saved = {}; try { saved = JSON.parse(store.get(KEY)) || {}; } catch { /* 存坏了，用默认 */ }
  let name = TIERS.includes(saved.tier) ? saved.tier : 'auto', own = saved.own ? good(saved.own) : null, peek = null, lv = null, fell = false; if (name === 'own' && !own) name = 'auto';
  if (store.get(BUSY) && name !== 'auto') { name = 'auto'; fell = true; } store.set(BUSY, null);
  const want = () => peek || (name === 'own' ? own : tier(name)), save = () => store.set(KEY, name === 'auto' && !own ? null : JSON.stringify({ tier: name, own }));
  // cut：在选定的精细度上再降到几成；aa：太慢时换成单帧抗锯齿
  const auto = { cut: 1, aa: null, t: 0, n: 0, slow: 0, age: 0, calm: 0, wait: 12, rose: 1e9, cap: 0, full: 0 }, reset = () => Object.assign(auto, { cut: 1, aa: null, t: 0, n: 0, slow: 0, age: 0, calm: 0, wait: 12, rose: 1e9, cap: 0, full: 0 });
  const put = () => { if (!lv) return; const w = want(); lv.post.set(auto.aa && w.aa === 'taa' ? auto.aa : w.aa, w.sharp / 80 * SHARP); lv.finer(w.tex); lv.mir.fine = w.mirror; };
  const Q = { get tier() { return name; }, get now() { return want(); }, get most() { return most(); }, get hasMirror() { return lv?.mir.y != null; }, get fell() { const f = fell; fell = false; return f; }, get auto() { return auto; }, fps: 0,
    // 这一帧按屏幕大小的几成画
    get cut() { return Math.min(want().scale, most()) / 100 * auto.cut; }, get aa() { return auto.aa || want().aa; },
    // 视野：镜头的张开程度乘几倍，55 度是原来的
    get wide() { return Math.tan(want().view * Math.PI / 360) / Math.tan(55 * Math.PI / 360); },
    attach(l) { lv = l; put(); Q.busy(true); }, leave() { lv = null; store.set(BUSY, null); }, busy(v) { store.set(BUSY, v && name !== 'auto' ? 1 : null); },
    pick(n) { if (n === 'own') own ||= { ...want(), scale: Math.round(Math.min(want().scale, most()) / 5) * 5 }; name = n; reset(); save(); put(); Q.busy(true); },
    // 改一项就算自定义，其余几项照现在这一档
    change(k, v) { if (name !== 'own') { own = { ...want() }; name = 'own'; } own = good({ ...own, [k]: v }); reset(); save(); put(); Q.busy(true); },
    back() { own = null; Q.pick('auto'); },
    snap: () => ({ ...want() }), peek(v) { peek = v; put(); },
    // 限帧：还没到下一帧的时候就跳过。留一点余量，不然 60 帧的屏幕限 60 会变成 30
    hold(now) { const f = want().fps; if (!f) return false; const gap = 1000 / f; if (now < Q.next - Math.min(4, gap * .25)) return true; Q.next = Math.max((Q.next || now) + gap, now); return false; }, next: 0,
    // 每画一帧叫一次。数帧用真的钟，不用引擎里封了顶的 dt
    frame(still) { const now = performance.now(), d = now - (Q.last || now); Q.last = now; if (d > 1000) return; Q.sum = (Q.sum || 0) + d; Q.num = (Q.num || 0) + 1; if (Q.sum >= 500) { Q.fps = Math.round(Q.num * 1000 / Q.sum); Q.sum = Q.num = 0; }
      if (still || peek || !want().drop || (auto.age += d / 1000) < 3) return; auto.t += d; auto.n++; if (auto.t < 1000) return; const ms = auto.t / auto.n, lim = want().fps ? 1000 / want().fps : 0, line = Math.max(24, lim * 1.2, auto.cap * 1.15); auto.t = auto.n = 0; auto.rose++;
      if (ms > line) { auto.calm = 0; if (++auto.slow < 2) return; auto.slow = 0; if (auto.rose < 10) auto.wait = Math.min(120, auto.wait * 3); auto.rose = 1e9; auto.full ||= ms;
        if (want().aa === 'taa' && !auto.aa) { const at = Q.cut; if (at > LOW + .001) auto.cut *= Math.max(LOW / at, clamp(Math.sqrt(18 / ms), .7, .88));
          // 少画了一大半，每帧还是同样的 33 毫秒：不是画不动，是系统限了 30 帧（苹果手机的省电模式）。降了也白降，恢复清晰
          else if (!auto.cap && Math.abs(ms - 33.4) < 1.5 && Math.abs(auto.full - ms) < 2) { auto.cap = 33.4; auto.cut = 1; } else { auto.aa = 'fxaa'; put(); } }
        else { const at = Q.cut, low = ms > 36 ? .3 : .5; if (at > low) auto.cut *= Math.max(low / at, clamp(Math.sqrt(18 / ms), .7, .88)); } return; }
      auto.slow = 0; if (ms > Math.max(18.5, lim * 1.08) || auto.cut === 1 && !auto.aa) { auto.calm = 0; return; } if (++auto.calm < auto.wait) return; auto.calm = 0; auto.rose = 0; if (auto.aa && Q.cut >= LOW - .01) { auto.aa = null; put(); } else auto.cut = Math.min(1, auto.cut * 1.18); } };
  addEventListener('pagehide', () => store.set(BUSY, null)); document.addEventListener('visibilitychange', () => { if (lv) Q.busy(!document.hidden); }); return Q;
}

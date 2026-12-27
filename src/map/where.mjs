// 鼠标指到哪里，旁边淡淡地写出那是哪国、哪片海和经纬度；手指点一下，就在点的那里写，留一个小圈。数据由 scripts/where.mjs 做出来，第一次用到才下载。
import { el, tr, lang } from '../shared/shell.mjs';
import { grab } from '../shared/net.mjs';
const W = 3600, H = 1800;
const load = async () => { const [d, b] = await Promise.all([grab(BASE + 'data/where.json'), grab(BASE + 'geo/where.bin.gz', 'blob')]), a = new Uint8Array(await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), g = new Uint16Array(W * H); let i = 0, o = 0; const num = () => { let v = 0, k = 0, c; do { c = a[i++]; v |= (c & 127) << k; k += 7; } while (c > 127); return v; }; while (i < a.length) { const n = num(); g.fill(num(), o, o += n); }
  return (la, lo) => d[lang][g[Math.max(0, Math.min(H - 1, Math.floor((90 - la) * 10))) * W + Math.max(0, Math.min(W - 1, Math.floor((lo + 180) * 10)))]]; };
// on：画地图的那一层。at(x, y)：屏幕上这一点落在地图的哪里 [横, 纵]，不在地图上就是 null。where(横, 纵)：{ geo 经纬度, name 名字, spot 位置 }，地面那张图给 geo，别的图给 name。
// to(横, 纵)：画到屏幕哪里。hush()：这会儿该不该收起来，busy()：正在拖，taken()：这几块地方已经有字，让开，gap()：鼠标上拿着东西，字离它多远
export function pointer(on, { at, where, to, hush, busy, taken, gap }) {
  const box = document.body.appendChild(el('p', '')), ring = document.body.appendChild(el('i', '')); box.id = 'point'; ring.id = 'point-at'; box.hidden = ring.hidden = true; box.setAttribute('aria-hidden', 'true'); let find = null, want = null, told = null, xy = null, pin = null, was = '';
  const need = () => { want ??= load().then(f => { find = f; told?.(); }).catch(() => { setTimeout(() => want = null, 30000); }); };
  const draw = () => { const off = hush(), dot = pin && !off && to(...pin.g), away = xy && !off && !busy() && !(dot && Math.hypot(dot[0] - xy[0], dot[1] - xy[1]) < 26) && !taken().some(r => xy[0] > r[0] && xy[0] < r[2] && xy[1] > r[1] && xy[1] < r[3]) && at(...xy), g = away || dot && pin.g, p = away ? xy : dot; /* 选好一处以后圈留在那里，鼠标挪开了照样写鼠标指着哪里 */ box.hidden = !p; ring.hidden = !dot; if (dot) ring.style.transform = `translate(${dot[0]}px,${dot[1]}px)`; if (!p) return; box.classList.toggle('pin', !away); const { geo, name = geo && find?.(...geo) || '', spot } = where(...g), tip = !away && pin.tip || ''; if (was !== name + spot + tip) { was = name + spot + tip; box.replaceChildren(...name ? [el('b', '', name)] : [], el('span', '', spot), ...tip ? [el('em', '', tip)] : []); }
    const w = box.offsetWidth, h = box.offsetHeight, [x, y] = p, used = taken(), far = away ? gap() : 0, R = far || 18, L = far || 14, low = y + (away && !far ? 20 : -h / 2), all = [[x + R, low], [x - L - w, low], [x + R, y - 12 - h], [x - L - w, y - 12 - h], [x + R, y + 20], [x - L - w, y + 20]].filter(([a, b]) => a > 7 && a + w < innerWidth - 7 && b > 7 && b + h < innerHeight - 7), [a, b] = all.find(([a, b]) => used.every(r => a + w + 4 < r[0] || a - 4 > r[2] || b + h + 4 < r[1] || b - 4 > r[3])) || all[0] || [x + 18, low]; box.style.transform = `translate(${Math.round(a)}px,${Math.round(b)}px)`; };
  on.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; if (!pin?.tip) pin = null; xy = [e.clientX, e.clientY]; if (at(...xy)) need(); });
  on.addEventListener('pointerleave', () => { xy = null; });
  return { draw,
    // 这一处叫什么；名单还没下来先给空的，下来了叫一声 then
    name(la, lo, then) { if (!find) { told = then; need(); } return find?.(la, lo) || ''; },
    // 手指点一下：写出那里是哪。不在地图上就收起来。tap 是平时点的，点回同一处就收
    show(x, y, tip = '') { const g = at(x, y); xy = null; pin = g && { g, tip }; if (g) need(); return !!g; }, hide() { pin = null; }, tap(x, y) { const p = pin && to(...pin.g); if (p && Math.hypot(p[0] - x, p[1] - y) < 26) pin = null; else this.show(x, y); },
    // 带着 tip 的是标地点时选的那处，鼠标动了也不收
    get asking() { return !!pin?.tip; } };
}

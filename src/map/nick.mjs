// 头像旁边的名字牌：写头像上这个人是谁。先放右边，再试左边、头顶；正在讲的那位先放，哪边都挤不下的先不写，不压别的头像和字幕。
import { el, tall, tr } from '../shared/shell.mjs';
const bare = s => tr(s).replace(/\s*[（(].*?[）)]/g, ''); // 外文版的说法也去掉括号里的
// 每拨人的头像是谁，已经是眼下这种语言的写法。同一章里两拨人用了同一张脸的，改写那拨人的叫法
export const nicks = (gs, faces) => { const ns = gs.map(g => { const n = g.chars?.find(n => faces[n]); return n ? tr(n) : bare(g.who); }); return ns.map((n, i) => ns.indexOf(n) === ns.lastIndexOf(n) ? n : bare(gs[i].who)); };
export function plates(box, gs, faces, colors) {
  const tags = nicks(gs, faces).map((n, i) => { const e = el('div', 'nick'); e.textContent = n; e.style.setProperty('--c', colors[i % 4]); e.style.opacity = 0; box.append(e); return { e, side: 0, w: 0, h: 0 }; });
  // men：这一帧看得见的头像，i 是第几拨，r 是头像占的框，live 是正在讲的。walls 是不能压的。返回写出来的名字各占哪里
  return men => { const put = [], shown = new Set(), left = tall ? 4 : (document.querySelector('#rail')?.offsetWidth || 0) + 4; const draw = walls => { for (const p of [...men].sort((a, b) => !!b.live - !!a.live)) { const o = tags[p.i]; o.w ||= o.e.offsetWidth; o.h ||= o.e.offsetHeight; const { w, h } = o, [x0, y0, x1, y1] = p.r, y = (y0 + y1 - h) / 2, at = [[x1 + 4, y], [x0 - 4 - w, y], [(x0 + x1 - w) / 2, y0 - 5 - h]];
      const free = j => { const [x, y] = at[j], r = [x, y, x + w, y + h], hit = q => r[0] < q[2] + 2 && r[2] > q[0] - 2 && r[1] < q[3] + 2 && r[3] > q[1] - 2; return x > left && r[2] < innerWidth - 4 && y > 6 && r[3] < innerHeight - 4 && !men.some(q => q !== p && hit(q.r)) && !put.some(hit) && !walls.some(hit) ? r : null; };
      for (const j of [o.side, 0, 1, 2]) { const r = free(j); if (!r) continue; o.side = j; put.push(r); shown.add(o); o.e.style.transform = `translate(${r[0].toFixed(1)}px,${r[1].toFixed(1)}px)`; break; } }
    for (const o of tags) o.e.style.opacity = shown.has(o) ? 1 : 0; return put; }; return draw; };
}

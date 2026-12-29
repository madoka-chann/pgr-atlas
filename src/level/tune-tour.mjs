// 告诉人画质在哪调：右上角“设置”旁边指一下，只有这一句，点“完成”或“跳过”才走（Alan 2026-12-28 定的：引导只做指这个按钮，面板里面不讲；按钮的规矩见 shared/point.mjs）。
//   一个浏览器只提一次，从“操作”里点“重看引导”能再看。不暗屏，照样能走能看。
//   先让别的说完：操作指引、操作说明、拍照、剧情小卡、转屏幕、怎么全屏，哪个开着都等，全都没了再过 WAIT 秒才出来。出来以后就一直在。
import { tr } from '../shared/shell.mjs';
import { point } from '../shared/point.mjs';
const SEEN = 'pgr-level-tune-tour', WAIT = 3, GONE = 1; // GONE：按钮不见了几秒就收起
// busy()：现在有没有别的东西开着；locked()：鼠标锁着没有，锁着点不到按钮，要先说怎么松开；mouse()：是不是用鼠标
export function tuneTour({ ui, busy, locked, mouse }) {
  let t = 0, gone = 0, drawn = null, lost = false, seen = false; try { seen = !!localStorage.getItem(SEEN); } catch { /* 读不了就这次打开网页只提一次 */ }
  const tip = point({ box: ui, ring: true, walls: '.back, .corner, .stick, .hop, .sink, .dv-tale, .tip.on', miss: () => { lost = true; } }), hide = () => { t = gone = 0; drawn = null; tip.hide(); };
  return {
    get on() { return tip.on; }, hide, next: tip.next, skip: tip.skip, nudge: tip.nudge, again() { hide(); seen = false; },
    frame(dt) { if (!tip.on) { if (seen) return; if (busy()) { t = 0; return; } if ((t += dt) <= WAIT) return; seen = true; try { localStorage.setItem(SEEN, 1); } catch { /* 同上 */ } }
      if (lost) { lost = false; if ((gone += dt) > GONE) return hide(); } else gone = 0;
      const k = locked(); if (k !== drawn) { drawn = k; tip.show({ to: 'tune', short: '点这里，调画质', note: k ? tr('先按 L 或 Esc 松开鼠标') : '', count: '1/1', last: true, enter: mouse(), next: hide, skip: hide }); } else tip.frame(); },
  };
}

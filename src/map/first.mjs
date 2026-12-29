// 第一次进地图的引导。按钮自己亮，旁边一句短话和“下一步”“跳过”。
//   一步出现后一直留着，只有点“下一步”或“跳过”才变；这时点别处、拖地图、按快捷键都不管用，提示闪一下。不压暗。和关卡里的引导同一套规矩，写死了（Alan 2026-12-28 定的，见 shared/point.mjs）。
//   一个浏览器只自己出现一次，出现过就算，菜单里能重看。按钮不在、看不见，那一步就跳过，总步数跟着少。
//   按钮按 data-guide 上的名字找，提示在 shared/point.mjs。
import { say } from '../shared/shell.mjs'; import { point } from '../shared/point.mjs'; import { lineOf } from '../shared/rail.jsx';
const KEY = 'pgr-map-tour', GONE = 1, TICK = 100, CALM = 600, LOAD = 6000; // 按钮不见了几秒就跳过；多少毫秒看一次；什么都没开着多少毫秒以后出来；第一座模型最多等多少毫秒
const seen = () => { try { return !!localStorage.getItem(KEY); } catch { return true; /* 存不了就别每次都来 */ } }, met = () => { try { localStorage.setItem(KEY, '1'); } catch { /* 同上 */ } }, wait = ms => new Promise(f => setTimeout(f, ms));

// m 地图，at(x, y) 说屏幕上这一点能点开哪个地点，named(p) 说这个地点的名字画在哪，votes 能不能投票，clear 把开着的东西都收起来，idle 现在是不是什么都没开
export function first({ m, at, named, votes, clear, idle }) {
  let on = false, tip = null;
  // 地点画在画布上，没有元素可指：找一座露在外面、点得到、离画面中间近的，跟着它走，转出画面了换一座。不写名字，免得剧透
  const edge = () => { const e = document.querySelector('#rail').getBoundingClientRect(), side = e.width < e.height; return { x0: side ? e.right : 0, y1: side ? innerHeight : e.top }; };
  const frame = p => { if (!p.mesh || p.show === false || p.dark || p.faint) return null; const { x0, y1 } = edge(), [x, y, z] = m.project(p.x, p.y, p.z), top = Math.min(m.project(p.x, p.top ?? p.y, p.z)[1], y - 22), r = Math.max(22, Math.abs(m.project(p.x + p.mesh.scale.x, p.y, p.z)[0] - x));
    return z >= 1 || x - r < x0 + 20 || x + r > innerWidth - 20 || top < 100 || y + 22 > y1 - 90 ? null : new DOMRect(x - r, top, 2 * r, y + 10 - top); };
  let chosen = null; const place = () => { const now = chosen && frame(chosen); if (now) return now; chosen = null; const { x0, y1 } = edge(), X = (x0 + innerWidth) / 2, Y = (90 + y1) / 2; let near = 1e9, best = null;
    for (const p of m.places) { const f = frame(p); if (!f) continue; const x = f.x + f.width / 2, y = f.bottom - 10, d = Math.hypot(x - X, f.y + f.height / 2 - Y) + 90 * m.places.filter(o => o !== p && o.show !== false && o.x != null && Math.hypot(...m.project(o.x, o.y, o.z).slice(0, 2).map((v, i) => v - (i ? y : x))) < f.width / 2 + 34).length /* 挤在一起的靠后，亮的那块里只有它 */; if (d < near && at(x, y) === p && at(x, f.y + f.height / 2) === p /* 点圈的正中也得是它，别的地名压在上面的不要 */) { near = d; best = f; chosen = p; } }
    return best; };

  const find = n => [...document.querySelectorAll(`[data-guide="${n}"]`)].find(e => e.offsetWidth && e.checkVisibility({ visibilityProperty: true }));
  async function start() {
    if (on) return false; const app = find('app')?.closest('.app-pin'), it = { place };
    const steps = [['place', '点一个地点，看这里发生过什么'], ['route', '点这里，按剧情一站一站看'], ['marks', votes() ? '觉得位置不对？点这里，大家一起投' : '觉得位置不对？点这里标出来'], ['chat', '点这里和大家聊天，不用注册'],
      app && !app.dataset.inside ? ['app', app.dataset.full ? '点这里添加成 App，全屏看地图' : '点这里添加成 App，以后一点就进来'] : ['menu', '其他都在菜单里，也能重看引导']].map(([name, short]) => ({ name, short, to: it[name] || name, here: () => it[name] ? !!it[name]() : !!find(name) }));
    if (!steps.some(s => s.here())) return false; on = true; met(); try { return await run(steps); } finally { on = false; chosen = null; }
  }
  const run = steps => new Promise(over => {
    tip ||= point({ box: document.body, ring: true, modal: true, walls: '#rail, #tools, .chat-open, .app-pin, .maps' });
    let i = 0, shown = 0, gone = 0, was = performance.now(), frame = 0;
    const next = () => { tip.hide(); gone = 0; do i++; while (steps[i] && !steps[i].here()); /* 不在的马上跳过，中间不空着 */ look(); }, end = left => { i = steps.length; tip.hide(); clearInterval(timer); cancelAnimationFrame(frame); if (left) say('想再看，到“菜单”里点“重看引导”'); over(true); };
    // 眼前这件之后还剩几件看得见的，按钮不在的不算
    const left = () => steps.slice(i + 1).filter(s => s.here()).length, follow = () => { if (!tip.on) return; tip.frame(); frame = requestAnimationFrame(follow); };
    const look = () => { const now = performance.now(), dt = Math.min(1, (now - was) / 1000); /* 画面慢的机器上隔很久才轮到一次，按真的时间算 */ was = now; if (document.hidden) return; const s = steps[i]; if (!s) return end(false); if (!idle()) return tip.hide(); // 按浏览器的后退、前进打开了别的，让开，关了接着来
      if (!s.here()) { if ((gone += dt) >= GONE) next(); return; } gone = 0;
      if (!tip.on) { s.no ||= ++shown; const n = left(); tip.show({ to: s.to, short: s.short, ...s.name === 'place' && { under: true, dodge: () => chosen && named(chosen) } /* 别压住地点的名字 */, count: `${s.no}/${s.no + n}`, last: !n, next, skip: () => end(true) }); follow(); } };
    const timer = setInterval(look, TICK); look(); });
  return { get on() { return on; }, seen,
    // 第一次来：等到什么都没开着、第一座模型也下载好了就出。这段时间里点开了别的，等它关掉再出，不会就此不出
    async greet() { for (let calm = 0, load = 0; calm < CALM || load < LOAD && !place(); calm = idle() && !document.hidden ? calm + TICK : 0, load += TICK) await wait(TICK); return seen() ? false : start(); },
    row: (close, before) => lineOf({ id: 'again', name: '引导', text: '重看引导', async run() { close(); before(); clear(); await wait(400); start(); } }) };
}

// 首页“走进战双的关卡”那张卡片：图、地名和链接一起在几处能走进去的关卡之间轮换。
// 图到要换的时候才下载，下好了才换；网断了就停在原来那张。
import { $, el, btn, icon, tr, pageUrl } from './shared/shell.mjs';
import { WALKS } from './walks-list.mjs';
const STAY = 6000; // 一处停多久，毫秒
const src = w => `${BASE}looks/in-${w[0]}.webp`, to = w => `${BASE}${w[2]}/#in-${w[0]}`;

export function walks(lead, title, text) {
  let now = WALKS[0];
  const tile = lead(to(now), 'in-' + now[0], 'person-simple-walk', title, text, ''), a = tile.querySelector('.to'), shot = tile.querySelector('.shot'), names = el('span', 'opens'); a.querySelector('.open').replaceWith(names);
  // 几个名字叠在同一格里，只露出一个：长短不一也不会把下面的内容顶上顶下
  const write = () => names.replaceChildren(...WALKS.map(w => el('span', w === now ? 'open' : 'open off', tr`去${w[1]}走走`, icon('arrow-right'))));

  const calm = matchMedia('(prefers-reduced-motion:reduce)'); let stop = calm.matches || !!navigator.connection?.saveData, over = false, seen = false, timer = 0, turn = 0;
  const free = () => !stop && !over && seen && !document.hidden && !tile.querySelector(':focus-visible');
  const wait = () => { clearTimeout(timer); const on = free(); names.setAttribute('aria-live', on ? 'off' : 'polite'); if (on) timer = setTimeout(() => show(1, true), STAY); };
  const show = async (step, auto) => { const my = ++turn, w = WALKS[(WALKS.indexOf(now) + step + WALKS.length) % WALKS.length], i = el('img'); clearTimeout(timer); i.alt = ''; i.src = src(w);
    const ok = await i.decode().then(() => true, () => false); if (my !== turn) return; if (auto && (!ok || !free())) return wait(); // 等图的时候鼠标移上来了，就先不换
    now = w; a.href = pageUrl(to(w)); write(); const old = [...shot.children]; if (ok) { shot.append(i); setTimeout(() => old.forEach(o => o.remove()), 700); } else shot.replaceChildren(); wait(); };

  const hold = btn('', '暂停', () => { stop = !stop; label(); wait(); }), label = () => { const t = tr(stop ? '自动播放' : '暂停'); hold.title = t; hold.setAttribute('aria-label', t); hold.replaceChildren(icon(stop ? 'play' : 'pause')); }; label();
  const bar = el('span', 'turns', btn('', '上一站', () => show(-1), icon('caret-left')), hold, btn('', '下一站', () => show(1), icon('caret-right'))); tile.append(bar); write();
  tile.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { over = true; wait(); } }); tile.addEventListener('pointerleave', () => { over = false; wait(); });
  tile.addEventListener('focusin', wait); tile.addEventListener('focusout', () => setTimeout(wait)); document.addEventListener('visibilitychange', wait); calm.addEventListener('change', () => { stop = calm.matches; label(); wait(); });
  new IntersectionObserver(e => { seen = e.at(-1).isIntersecting; wait(); }, { threshold: .4 }).observe(tile);
  // 手机上左右划图也能换
  let x = 0, y = 0; shot.addEventListener('touchstart', e => { x = e.touches[0].clientX; y = e.touches[0].clientY; }, { passive: true }); shot.addEventListener('touchend', e => { const t = e.changedTouches[0], dx = t.clientX - x; if (Math.abs(dx) > 40 && Math.abs(dx) > 2 * Math.abs(t.clientY - y)) { e.preventDefault(); show(dx < 0 ? 1 : -1); } });
  return tile;
}

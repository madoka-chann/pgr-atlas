// 地点卡片的先后和轻重。剧情是主角，直接摊开；位置和投票收成一行，点开才展开；模型的话合成一小块，放最底下。
// 位置不详、正等人标的地点（lost）反过来：位置放最前，直接摊开。零件都由 map.mjs 做好传进来，这里只排。
import { el, btn, icon, tr } from '../shared/shell.mjs';
const FEW = 4, has = n => n && n !== '', some = a => a.filter(has);
// 展开过的，投完票卡片重做时还开着；换一个地点就从头来
let whose = '', kept = {}; const keep = id => { if (whose !== id) { whose = id; kept = {}; } return kept; };
// 一长串只先列几条，其余的点一下全列出来
const few = (st, key, list, word) => { const box = el('div', ''), fill = () => { const all = st[key] || list.length <= FEW + 1; box.replaceChildren(...all ? list : list.slice(0, FEW), ...all ? [] : [btn('all', '', () => { st[key] = true; fill(); (list[FEW].querySelector('button') || list[FEW]).focus({ preventScroll: true }); }, word(list.length - FEW), icon('caret-right'))]); }; fill(); return box; };
const told = s => { if (has(s)) s.classList.add('told'); return s; }, group = (title, side, box) => told(el('section', 'more', el('h3', '', title, side && el('span', '', side)), box));
// 投票那块的标题里有“1 处 · 7 票”，抄到外面那一行，票数变了跟着变
const tally = (polls, put) => { const read = () => put(polls?.querySelector('h3 span')?.textContent || ''); read(); if (polls) new MutationObserver(read).observe(polls, { childList: true }); };
export function lay({ id, lost, views, scene, body, sure, why, guess, polls, shot, events, chapters, first, cut, made }) {
  const st = keep(id), said = el(lost ? 'p' : 'span', 'sure', sure); let place;
  if (lost) { place = el('section', 'spot lost', said, why, guess); if (polls) tally(polls, t => { said.hidden = !t; }); } // 还没人标时，投票那块的标题就是“正文没写在哪里”，不说两遍
  else { const n = el('em', ''), box = some([why, guess]), head = [icon('map-pin'), el('div', '', said, n)]; tally(polls, t => { n.textContent = t && tr`大家标了 ${t}`; });
    if (!box.length) place = el('div', 'spot', el('p', 'line', ...head)); else { place = el('details', 'spot', el('summary', 'line', ...head, icon('caret-right')), el('div', '', ...box)); place.open = !!st.place; place.ontoggle = () => { st.place = place.open; }; } }
  const about = some([cut, made]);
  return some([views, scene, body, place, told(shot), events.length ? group('在这里发生的事', '', few(st, 'events', events, n => tr`还有 ${n} 件`)) : '', chapters.length ? group('来过这里的章节', '点章节名跟着走', few(st, 'chapters', chapters, n => tr`还有 ${n} 章`)) : '', told(first), about.length ? el('footer', 'about', el('h3', '', '关于模型'), ...about) : '']);
}

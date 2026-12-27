// 公告。发一条新的：在 LIST 最前面加一条，再补四种语言的译文（docs/多语言.md），别的都不用动。
//   day 哪天发的；title、text 照常写中文；links 是 [名字, 网址]，网页上只显示名字，可以不写；国内的放前面，别的语言里倒过来排。
// 每次进网站，最新的一条自己弹出来一次，这次浏览里换页、刷新都不再弹（shell.mjs 的 greeted）。以前的都在菜单的“公告”里。
// 更新公告不写在这里，在 data/updates.json，写法见 docs/更新公告.md。弹窗底下只带一行最新的，不会把公告顶掉；一条都没有时，不分两栏，也没有那一行。
import { el, btn, icon, off, get, crew, discord, GROUP, lang, tr, TAGS } from './shell.mjs';
const LIST = [
  { day: '2026-12-27', title: '请查收介绍视频', text: '花了很多时间，终于在7周年之际完成了这个项目，请查收介绍视频，如果能点赞投币就感激不尽了！',
    links: [['哔哩哔哩', 'https://www.bilibili.com/video/BV1RE2Vz8EoB/'], ['YouTube', 'https://www.youtube.com/watch?v=TqSdsU_C9TE']] },
];
const date = d => new Intl.DateTimeFormat(TAGS[lang], { dateStyle: 'long', timeZone: 'UTC' }).format(new Date(d));
const item = n => el('article', '', el('time', '', date(n.day)), el('h2', '', n.title), el('p', '', n.text), n.links ? el('div', 'go', (lang === 'zh' ? n.links : n.links.toReversed()).map(([name, url]) => off('', url, icon('play-circle'), el('span', '', name), icon('arrow-square-out')))) : '');
// 联系方式，接在公告后面。复制成没成写在按钮上，不用 copy 的提示条，那个会被弹窗挡在后面
const contact = () => { const say = el('span', '', 'QQ 群'), b = btn('', '复制 QQ 群号', async () => { const done = await navigator.clipboard?.writeText(GROUP).then(() => 1, () => 0); say.textContent = tr(done ? '群号已复制' : '没能复制'); clearTimeout(b.t); b.t = setTimeout(() => say.textContent = tr('QQ 群'), 2600); }, say, el('b', '', GROUP), icon('copy')); say.setAttribute('role', 'status'); return el('div', 'join', el('div', '', b), crew(1), discord(1, '找作者')); };
let css; const styled = () => css ||= new Promise((ok, no) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = BASE + 'shared/news.css'; l.onload = ok; l.onerror = () => { l.remove(); css = null; no(Error('没下来：news.css')); }; document.head.append(l); });

const KINDS = [['add', '新增'], ['change', '改进'], ['fix', '修复']], day = u => el('article', '', el('h2', '', date(u.day)), KINDS.filter(([k]) => u[k]).map(([k, name]) => [el('h3', '', name), el('ul', '', u[k].map(s => el('li', '', s)))]).flat());

// tab：从菜单打开，news 是公告，updates 是更新，能来回切；不写就是进站弹窗，只有最新的一条公告。关掉了才算完。点关闭、点外面、按 Esc 都能关
export async function show(tab) { const [ups] = await Promise.all([get('updates').catch(() => []), styled()]); if (document.getElementById('news')) return;
  const list = el('div', 'list'), box = el('dialog', 'sheet', btn('x', '关闭', () => box.close(), icon('x'))); box.id = 'news'; box.tabIndex = -1; box.setAttribute('aria-label', tr('公告'));
  const tabs = [['news', '公告'], ['updates', '更新']].map(([k, name]) => { const b = btn('', '', () => board(k), name); b.dataset.t = k; return b; }), seg = el('div', 'seg', tabs);
  function board(k) { if (ups.length) { box.classList.add('board'); if (!seg.parentNode) box.prepend(seg); } for (const b of tabs) b.setAttribute('aria-pressed', b.dataset.t === k); list.replaceChildren(...(k === 'news' ? [...LIST.map(item), contact()] : ups.map(day))); list.scrollTop = 0; }
  const last = ups[0] && KINDS.flatMap(([k]) => ups[0][k] || [])[0]; box.append(list); if (tab) board(tab); else { list.append(item(LIST[0]), contact()); if (last) box.append(btn('last', '', () => { box.querySelector('.last').remove(); board('updates'); box.focus(); }, el('b', '', '最近更新'), el('span', '', last), icon('arrow-right'))); }
  // 后面的地图也听键盘和滚轮，开着时不传过去
  for (const n of ['keydown', 'wheel']) box.addEventListener(n, e => e.stopPropagation()); let out = false; box.addEventListener('pointerdown', e => { out = e.target === box; }); box.addEventListener('click', e => { if (out && e.target === box) box.close(); });
  document.body.append(box); box.showModal(); box.focus(); /* 不然关闭键一出来就带着框 */ await new Promise(f => box.addEventListener('close', f)); box.remove(); }

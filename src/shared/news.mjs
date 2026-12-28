// 公告。发一条新的：在 LIST 最前面加一条，再补四种语言的译文，别的都不用动。
//   day 哪天发的；title、text 照常写中文；links 是 [名字, 网址]，网页上只显示名字，可以不写；国内的放前面，别的语言里倒过来排。
// 每次进网站，公告自己弹出来一次，这次浏览里换页、刷新都不再弹（shell.mjs 的 greeted）。菜单的“公告”打开的也是它，以前的接在最新的下面。
// 更新公告不写在这里，在 data/updates.json。进站弹出来的和菜单里打开的是同一个框，先看到公告，旁边一栏是更新；一条更新都没有时，不分两栏。
// 这里只有内容，样子在 news.jsx。
import { get, styles } from './shell.mjs'; import { board } from './news.jsx';
const LIST = [
  { day: '2026-12-27', title: '请查收介绍视频', text: '花了很多时间，终于在7周年之际完成了这个项目，请查收介绍视频，如果能点赞投币就感激不尽了！',
    links: [['哔哩哔哩', 'https://www.bilibili.com/video/BV1RE2Vz8EoB/'], ['YouTube', 'https://www.youtube.com/watch?v=TqSdsU_C9TE']] },
];

// tab：先看哪一栏，news 是公告（不写也是它），updates 是更新，能来回切。关掉了才算完
let busy = false; // 正开着，或者正在下载，不再开第二个
export async function show(tab) { if (busy) return; busy = true; try { const [ups] = await Promise.all([get('updates').catch(() => []), styles('news')]); await board({ list: LIST, ups, start: tab }); } finally { busy = false; } }

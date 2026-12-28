// 每页共用：小零件、换主题、剧情数据、读到哪里。左栏和总菜单在 rail.jsx。
import { MORE } from './icons.mjs'; import { grab } from './net.mjs';
import { en, lang, away, TAGS, NAMES, tr, joined, joinDots, num, finds, pageUrl, setLang, wordsFor } from './lang.mjs';
export { en, lang, away, TAGS, NAMES, tr, joined, joinDots, num, finds, pageUrl } from './lang.mjs';
const tr1 = x => tr(x); // 收到的字按现在的语言显示
export const el = (t, c, ...k) => { const n = document.createElement(t); if (c) n.className = c; n.append(...k.flat().filter(x => x != null && x !== false).map(tr1)); return n; };
export const $ = s => document.querySelector(s), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const look = document.documentElement.dataset.look;
// small：手机横着拿；tall：手机竖着拿。转动手机时会跟着变。
const upright = matchMedia('(max-width:600px) and (orientation:portrait)'); export let small = innerHeight < 560, tall = upright.matches; addEventListener('resize', () => { tall = upright.matches; small = !tall && innerHeight < 560; });
export const LOOKS = [['paper', '白图'], ['night', '夜图'], ['sand', '沙盘']];
export const get = async n => (await Promise.all([grab(`${BASE}data/${n}.json`), wordsFor(n)]))[0];
// 用到才加载的样式表，同一张只加载一次。没下来的话报错，下次再试
const sheets = {}; export const styles = n => sheets[n] ||= new Promise((ok, no) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = `${BASE}shared/${n}.css`; l.onload = ok; l.onerror = () => { l.remove(); delete sheets[n]; no(Error(`没下来：${n}.css`)); }; document.head.append(l); });
const icons = { ...await get('icons'), ...MORE };
export const pic = (src, c = '') => { if (!src) return ''; const i = el('img', c); i.src = src; i.alt = ''; i.loading = 'lazy'; i.onerror = () => i.remove(); return i; };
export const icon = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 256 256'); s.setAttribute('fill', 'currentColor'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = icons[n]; return s; };
export const btn = (c, label, run, ...k) => { const b = el('button', c, ...k); b.type = 'button'; if (label) { b.title = tr(label); b.setAttribute('aria-label', b.title); } b.onclick = run; return b; };
// 搜名字：完全一样的排最前，其次是名字开头对得上的，再次是名字里有的，最后才是别名。
export const rank = (p, v) => Math.min(...[p.name, tr(p.name)].map(s => { const n = s.toLowerCase(); return n === v ? 0 : n.startsWith(v) ? 1 : n.includes(v) ? 2 : 3; }));
// 剧情站里这一章的封面。没对上的章节返回空，页面上就不放链接；整张表没下来也一样。别的语言带上 lang=，那边就用同一种语言打开
const inReader = await get('read').catch(() => ({})); export const readUrl = n => READER && inReader[n?.id] ? `${READER}/book/${inReader[n.id]}?view=cover${away ? '&lang=' + lang : ''}` : null;
// 反过来，剧情站的编号是这里的哪一章
export const chapterOf = no => Object.keys(inReader).find(k => inReader[k] === no);
// 去剧情站要留着 opener：那边的“返回世界地图”关掉自己那一页，露出这一页。这一页要是已经关了，就按 map 里写的地址重新打开，所以点的那一刻才写上现在看到哪里
export const stationHref = u => u + '&map=' + encodeURIComponent(location.pathname.slice(BASE.length) + location.hash);
export const READER_HOME = READER && READER + (away ? '/?lang=' + lang : '/');

// 现在用的是手指还是鼠标，跟着最近一次用的走，全站只问这里。有的手机浏览器自称是鼠标设备，光看 (pointer: coarse) 会认错。
// 既像能触屏又像有鼠标、还没动过的，两边都不算：touch 和 mouse 都是 false，只给鼠标用的提示先不出现
export const input = (() => { const KEY = 'pgr-map-input', run = new Set(); let kind = '', at = -1e9, keys = false; addEventListener('keydown', e => { keys = !/^(Shift|Control|Alt|Meta)/.test(e.key) || keys; }, true); addEventListener('pointerdown', () => { keys = false; }, true); try { kind = sessionStorage.getItem(KEY) || ''; } catch { /* 存不了就重新认 */ }
  kind ||= matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 0 && !matchMedia('(any-pointer: fine)').matches ? 'touch' : navigator.maxTouchPoints > 0 ? '' : 'mouse';
  const to = k => { if (k === kind) return; kind = k; try { sessionStorage.setItem(KEY, k); } catch { /* 同上 */ } for (const f of run) f(); };
  const see = e => { if (e.pointerType === 'touch') { at = e.timeStamp; to('touch'); } /* 手指点过以后，浏览器会补发一次假的鼠标事件，一秒内的不算 */ else if ((e.type === 'wheel' || e.pointerType === 'mouse') && e.timeStamp - at > 1000) to('mouse'); };
  for (const n of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel', 'wheel']) addEventListener(n, see, { capture: true, passive: true });
  return { get touch() { return kind === 'touch'; }, get mouse() { return kind === 'mouse'; }, /* 最近一下按的是键盘 */ get keys() { return keys; }, on(f) { run.add(f); } }; })();
// 地图和关卡里不让网页本身被放大。安卓认网页开头的 user-scalable=no，苹果不认，光写 touch-action 有的版本也拦不住（webkit.org/b/218015），所以再拦一道：
//   很快点第二下时拦住这一下，是按钮或链接就替它按，连点照样算；输入框不管，双击选字照常。画布上由地图和关卡自己管。
//   万一还是放大了，马上缩回来；正在打字时等打完。
export const noZoom = () => { let last = [-1e9, 0, 0], from = null; const own = t => t.closest('input,textarea,select,label,video,iframe,#ink');
  for (const n of ['gesturestart', 'gesturechange']) document.addEventListener(n, e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  document.addEventListener('touchstart', e => { const t = e.changedTouches[0]; from = e.touches.length === 1 ? [t.clientX, t.clientY] : null; }, { capture: true, passive: true });
  document.addEventListener('touchend', e => { const t = e.changedTouches[0], x = t.clientX, y = t.clientY, tap = from && !e.touches.length && Math.hypot(x - from[0], y - from[1]) < 10; if (!tap) { last = [-1e9, 0, 0]; return; } const twice = e.timeStamp - last[0] < 400 && Math.hypot(x - last[1], y - last[2]) < 50; last = [e.timeStamp, x, y];
    if (!twice || !e.cancelable || !(e.target instanceof Element) || own(e.target)) return; e.preventDefault(); const b = e.target.closest('button,a,summary,[role=button]'); if (b && !b.disabled) b.click(); }, { capture: true, passive: false });
  const v = visualViewport, meta = document.querySelector('meta[name=viewport]'), want = meta?.content; if (!v || !meta) return; let busy = 0;
  const back = () => { if (v.scale < 1.02 || busy || /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName)) return; const root = document.documentElement.style, put = (text, w) => { meta.content = text; root.width = w; /* 要重新排一次版，浏览器才按新的来 */ }; busy = setTimeout(() => { put(want, ''); busy = 0; back(); }, 300); put('width=device-width,initial-scale=1,minimum-scale=1,maximum-scale=1,viewport-fit=cover', 'calc(100% - 1px)'); scrollTo(0, 0); }; v.addEventListener('resize', back); document.addEventListener('focusout', () => setTimeout(back, 300)); };
// 手机上长按：画布、按钮、地名、卡片都不弹系统菜单；能选中的正文照常。电脑右键不管。
addEventListener('contextmenu', e => { if (e.pointerType !== 'mouse' && e.target instanceof Element && input.touch && !/INPUT|TEXTAREA/.test(e.target.tagName) && getComputedStyle(e.target).userSelect !== 'text') e.preventDefault(); });

let snack; export const say = (text, ms = 2600) => { snack ||= document.body.appendChild(el('div', '')); snack.id = 'snack'; snack.setAttribute('role', 'status'); snack.textContent = tr(text); snack.hidden = false; clearTimeout(say.t); say.t = setTimeout(() => snack.hidden = true, ms); };
export const copy = (url, text = '链接已复制') => navigator.clipboard?.writeText(url).then(() => say(text), () => say('没能复制'));
// 去别的网站的链接都走这里：新标签页打开，不告诉对方从哪里来。只有剧情站例外，见 toReader
export const REPO = REPO_AT, LOTR = 'https://lotrproject.com/', STATION = 'https://pgr-story-931206.bolt.host/', AUTHOR = '1691914478', GROUP = '731668751';
// 作者的 Discord，链接要用数字用户 ID，用户名 atri828 打不开
export const DISCORD = 'https://discord.com/users/591918337727004693', CREW = 'https://discord.gg/24hawEmBMs';

// 全屏。苹果手机的浏览器不支持网页全屏，按钮在 parts.jsx 的 Full。
// 全屏时请浏览器把 Esc 交给网页（只有 Edge、Chrome 一类支持），先后就由网页定：先松开鼠标，再回地图，再关卡片和面板，都没有了才退出全屏。不支持的浏览器按一下 Esc 会先退出全屏并松开鼠标。
const root = document.documentElement, ask = root.requestFullscreen || root.webkitRequestFullscreen, quit = document.exitFullscreen || document.webkitExitFullscreen;
export const full = { can: !!ask && !!(document.fullscreenEnabled || document.webkitFullscreenEnabled), get on() { return !!(document.fullscreenElement || document.webkitFullscreenElement); },
  // 真的进去了才算。有的浏览器请求了不报错也不进去，等一秒半还没有就当没成
  async enter() { try { await ask.call(root); for (let i = 0; i < 15 && !full.on; i++) await new Promise(f => setTimeout(f, 100)); if (full.on) navigator.keyboard?.lock?.(['Escape'])?.catch(() => {}); } catch { /* 没让 */ } return full.on; },
  async toggle() { if (full.on) await Promise.resolve(quit.call(document)).catch(() => {}); else if (!await full.enter()) full.fail ? full.fail() : say('这个浏览器没让全屏'); } };


// 换主题要重搭地图，所以重新打开这一页；离开前由各页把位置记下。
export const leave = [];
export function setLook(v) { if (v === look) return; for (const f of leave) f(); try { localStorage.setItem('pgr-map-look', v); } catch { /* 只影响这一次 */ } const u = new URL(location); u.searchParams.delete('look'); u.searchParams.delete('still'); history.replaceState(null, '', u); location.reload(); }

// 换语言：每种语言有自己的网址，换过去还是这一页、这一处。名字用各自的文字写，看不懂现在这种的人才认得出来
export const switchLang = v => { if (v === lang) return; for (const f of leave) f(); setLang(v); };

export async function story() {
  const raw = await get('story'); for (const n of raw.nodes) if (n.cover) n.cover = BASE + n.cover; for (const n in raw.faces) raw.faces[n] = BASE + raw.faces[n];
  const nodes = new Map(raw.nodes.map(n => [n.id, n])), eraOf = new Map(raw.eras.map(e => [e.id, e])), run = new Set();
  const events = raw.events.map((e, i) => ({ ...e, i, era: eraOf.get(e.era), now: e.now.map(id => nodes.get(id)), from: e.from.map(id => nodes.get(id)) }));
  let choice = 'all', upto = Infinity, picked = false; const set = v => { choice = v; upto = v === 'all' ? Infinity : v === 'none' ? -1 : nodes.get(v)?.order ?? -1; }; try { const v = localStorage.getItem('pgr-samples-read'); picked = !!v; set(v || 'all'); } catch { /* 同上 */ }
  // 剧透规则和年表一致：读过相关的一章才显示标题，全读过才显示经过。
  const done = n => upto === Infinity || n?.order != null && n.order <= upto, src = e => [...e.now, ...e.from], told = e => src(e).some(done), whole = e => src(e).every(done);
  const names = Object.keys(raw.faces).filter(n => n.length > 1 && n !== '修女'), named = new Map(events.map(e => [e, names.filter(n => e.text.includes(n) && !names.some(m => m !== n && m.includes(n) && e.text.includes(m)))]));
  const cast = e => [...new Set([...e.now.filter(done).flatMap(n => n.cast), ...whole(e) ? [...e.who, ...named.get(e)] : []])];
  return { eras: raw.eras, events, nodes, faces: raw.faces, main: raw.nodes.filter(n => n.main && n.order != null).sort((a, b) => a.order - b.order), all: raw.nodes, done, told, whole, cast, src,
    get choice() { return choice; }, /* 自己选过没有 */ get picked() { return picked; }, read(v) { picked = true; set(v); try { localStorage.setItem('pgr-samples-read', v); } catch { /* 同上 */ } for (const f of run) f(); }, onRead(f) { run.add(f); return () => run.delete(f); },
    text: e => whole(e) ? e.text : told(e) ? '还有章节没读完，经过先收起。' : '还没读到。',
    chapter: e => e.now.filter(done).find(n => n.main) || e.now.find(done) || e.from.find(done) || null,
    people() { const c = new Map(); for (const e of events) if (told(e)) for (const n of cast(e)) c.set(n, (c.get(n) || 0) + 1); return [...c].sort((a, b) => b[1] - a[1]).map(([name, n]) => ({ name, n, face: raw.faces[name] })); } };
}
export function face(name, src, c = '') { const b = el('span', 'face ' + c); if (src) { const i = el('img'); i.src = src; i.alt = ''; i.loading = 'lazy'; i.onerror = () => { i.remove(); b.textContent = tr(name)[0]; }; b.append(i); } else b.textContent = tr(name)[0]; return b; }

export const PAGES = [['home', '首页', 'house', BASE], ['map', '地图', 'map-trifold', BASE + 'map/'], ['time', '年表', 'clock-counter-clockwise', BASE + 'time/'], ['follow', '跟着读', 'book-open', BASE + 'map/#follow'], ['kin', '关系', 'tree-structure', BASE + 'kin/'], ['people', '人物', 'users-three', BASE + 'people/'], ['stat', '统计', 'chart-bar', BASE + 'stat/'], ['words', '台词', 'quotes', BASE + 'words/'], ['six', '几步之内', 'share-network', BASE + 'six/'], ['table', '元素表', 'hexagon', BASE + 'table/'], ['today', '今天', 'calendar-dots', BASE + 'today/']];
export const READY = new Set(PAGES.map(p => p[0]));
// 公告：每次进网站弹一次最新的，内容和怎么发见 news.mjs。greeted 等到它关掉（不用弹就马上好），会自己动、自己弹的都排在它后面。
// 等这一页打开了才去下载，不拖慢打开；“进来一次”按 sessionStorage 算，存不了的不弹，不然换一页弹一次。拍图用的 ?still 和搜索引擎也不弹
export const news = tab => import('./news.mjs').then(m => m.show(tab)).catch(e => console.error(e)); // 没下来就算了
const fresh = () => { const KEY = 'pgr-map-news'; if (new URLSearchParams(location.search).has('still') || /bot|crawl|spider|slurp/i.test(navigator.userAgent)) return false; try { if (sessionStorage.getItem(KEY)) return false; sessionStorage.setItem(KEY, '1'); return true; } catch { return false; } };
export const greeted = !fresh() ? Promise.resolve() : new Promise(f => { if ('ready' in root.dataset) return f(); const o = new MutationObserver(() => { if ('ready' in root.dataset) { o.disconnect(); f(); } }); o.observe(root, { attributes: true, attributeFilter: ['data-ready'] }); }).then(() => new Promise(f => setTimeout(f, 600))).then(() => news());

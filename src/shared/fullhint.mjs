// 手机上怎么全屏、怎么添加成 App。手机：上方一条细提示，几秒后收成小按钮，点开是步骤。电脑：不主动出现，只从菜单里打开。已经全屏、从桌面图标打开的，都不出现。
// 认浏览器和每种浏览器的步骤在 browsers.mjs，这里只管显示。
//
// 怎么用（样式在 fullhint.css，第一次用到时自己加载，不用在网页里引）：
//   import { fullHint } from '../shared/fullhint.mjs';
//   const hint = fullHint({ host, at: 'level', button });
//   hint.show();     出现那一条。按过关闭的不再出现；已经收起过的直接是小按钮。电脑上什么都不做
//   hint.tuck();     马上收起，例如打开操作说明时。步骤开着也一起收
//   hint.open();     打开怎么全屏；能一键全屏的就直接全屏
//   hint.app();      添加成 App：浏览器给了安装框就弹安装框，没给就打开步骤
//   hint.destroy();  拆掉，例如离开关卡时。可以重复调用
//   hint.nudge();    看完一处场景、走完路线时叫：这一次还没提醒过才出现
//   hint.later();    这一次先不提醒（刚走完引导），等 nudge。开在微信这类应用里的照样出现
//   menuRows(hint, close)  菜单里的“全屏”和“添加成 App”两行
//   appPin(hint, to)       一直看得见的“添加成 App”按钮，放进 to。按叉缩成小图标；不要它，删掉调用的那一行就行
// 按叉以后 30 天不再出现那一条，按过两次就再也不出现。为什么这样定，见 docs/代码结构.md
// 参数：
//   host    挂在哪个元素里，默认 body。整层只有这一条、小按钮和步骤接手指，其余地方碰得到后面
//   at      'map'（默认）在标题和分图下面；'level' 给关卡：横屏顶上中间，竖屏离顶 70px 加安全区，收起后什么都不留，这一次打开浏览器里只出现一次
//   button  页面上已有的全屏按钮。给了就只说“点右上角”并把它圈出来，不再放一个；没有这个按钮（空字符串）也能直接传进来
//   wait    几毫秒后自己收起，默认 8000
// 不需要提示的设备上照样返回这几个方法，只是什么都不做，调用的地方不用判断。
import { el, btn, icon, say, full, copy, tr } from './shell.mjs';
import { browser, WAYS, LOOSE, PIC } from './browsers.mjs';

const { kind, os, phone, inside } = browser(navigator.userAgent, navigator.maxTouchPoints, Math.min(screen.width, screen.height)), ios = os === 'iphone' || os === 'ipad';
const app = () => navigator.standalone === true || ['standalone', 'fullscreen', 'minimal-ui'].some(m => matchMedia(`(display-mode: ${m})`).matches) && !full.on, opened = app();
// how：null 不用提示；tap 点一下就能全屏；steps 只能照步骤来。先看能不能，再看是什么系统
export const how = !phone || opened ? null : full.can ? 'tap' : 'steps';
// 浏览器愿意装的时候会给一个安装框，look.js 最早接住，放在 window.pgrInstall。用一次就没了；取消以后只留步骤，不再追着弹
const KEY = 'pgr-map-full', IN = 'pgr-map-app-in', SMALL = 'pgr-map-app-small', LATER = 'pgr-map-full-later', has = (s, k) => { try { return !!s.getItem(k); } catch { return false; } }, put = (s, k, v = '1') => { try { s.setItem(k, v); } catch { /* 存不了就下次再提示 */ } };
// 装好了记一笔，以后在浏览器里也不再提。浏览器又给安装框，说明删掉了，重新算没装
let done = has(localStorage, IN) && !window.pgrInstall; addEventListener('pgr-install', () => { if (window.pgrInstall) { done = false; try { localStorage.removeItem(IN); } catch { /* 同上 */ } } });
const canAdd = () => !opened && !done && !!(kind || window.pgrInstall), draw = n => { const s = icon('x'); s.innerHTML = PIC[n]; return s; };
addEventListener('appinstalled', () => { done = true; put(localStorage, IN); window.pgrInstall = null; dispatchEvent(new Event('pgr-install')); say('添加好了，以后从图标打开'); });

// 按过叉没有。存的是“几次,哪天”；只存着 1 的是以前按的“不再提示”，照旧不再出现
const shut = () => { let v = ''; try { v = localStorage.getItem(KEY) || ''; } catch { /* 当作没按过 */ } const [n, at] = v.split(','); return !!v && (!at || +n > 1 || Date.now() - at < 30 * 864e5); }, close1 = () => { let n = 0; try { n = parseInt(localStorage.getItem(KEY)) || 0; } catch { /* 同上 */ } put(localStorage, KEY, `${n + 1},${Date.now()}`); };
// 好处：只写真有的，第一句是 Alan 的原话。电脑装好是一个窗口，所以跟着说怎么铺满（Windows 的 Edge、Chrome 装好以后按 F11 实测过，Mac 照苹果写的快捷键，没试过）。能真的装成应用的才说全屏，只能放快捷方式、没核实的只说一点就开
const real = () => !!window.pgrInstall || ios || ['chrome', 'samsung'].includes(kind), whole = () => !inside && (phone ? real() : kind !== 'pcFirefox' && (!!window.pgrInstall || kind !== 'pcOther')), good = () => inside ? ['在浏览器里打开，才能全屏看、添加成 App。'] : phone ? whole() ? ['还是这个网站，但能带给你全屏的体验。', '没有地址栏，以后桌面上点一下就进来。', os === 'iphone' && how === 'steps' && 'iPhone 上只有这样才能全屏看。'].filter(Boolean) : ['以后桌面上点一下，就打开这个网站。']
  : kind === 'pcFirefox' ? ['以后任务栏上点一下，就打开这个网站。'] : whole() ? ['还是这个网站，但能带给你全屏的体验。', os === 'mac' ? '按 Control+Command+F 铺满整个屏幕。' : '按 F11 铺满整个屏幕。'] : ['以后桌面上点一下，就打开这个网站。'];
let css; const styled = () => css ||= new Promise(ok => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = BASE + 'shared/fullhint.css'; l.onload = l.onerror = ok; document.head.append(l); });
const live = [], idle = { show() {}, later() {}, nudge() {}, tuck() {}, open() {}, app() {}, destroy() {} }, FULL = ['fullscreenchange', 'webkitfullscreenchange'];
// 请求了全屏却没进去：不能点了没反应，改成给步骤
if (how) full.fail = () => (live.find(h => h.level === document.body.classList.contains('dive')) || live[0])?.open(true); // 在关卡里就用关卡那一条

export function fullHint({ host = document.body, at = 'map', button = null, wait = 8000 } = {}) {
  if (opened || !how && !kind && !('onbeforeinstallprompt' in window)) return idle;
  const level = at === 'level', SEEN = `${KEY}-${at}`, box = el('div', `fh fh-${at}`), point = how === 'tap' && button; let showing = 'full', mode = 'off', timer = 0, from = null, put1 = false, gone = false;
  const enter = () => { if (how === 'tap') full.toggle(); else self.app(true); };
  // 能一键全屏的，安装是同一条里的第二个选择；苹果手机全屏就得添加，两件事是同一套步骤，只放一个
  const more = how === 'tap' && !inside ? btn('fh-app', '', () => self.app(true), '添加成 App') : ''; if (more) more.hidden = !canAdd();
  const bar = el('div', 'fh-bar', icon('corners-out'), el('span', '', point ? '点右上角这个图标，全屏看' : inside ? '用浏览器打开，才能全屏' : how === 'tap' ? !canAdd() ? '全屏看，画面更大' : real() ? '装成 App，全屏看' : '放到桌面，一点就开' : real() ? '添加成 App，没有地址栏' : '放到桌面，一点就开'),
    more, point ? '' : btn('fh-go', '', enter, how === 'tap' ? '全屏' : '怎么做'), btn('fh-x', '关闭', () => { close1(); set('off'); say('收起了，菜单里还能找到'); }, icon('x')));
  const mini = btn('fh-mini', '全屏', enter, icon('corners-out')), card = el('section', 'fh-steps sheet'); if (how === 'tap') box.classList.add('fh-tap');
  card.setAttribute('role', 'dialog'); bar.setAttribute('role', 'status'); box.append(bar, mini, card);
  // what：full 怎么全屏，app 怎么添加成 App
  const fill = what => { const name = inside ? '用浏览器打开' : what === 'app' ? '添加成 App' : '怎么全屏', steps = WAYS[kind] || WAYS.plain, note = [what === 'full' && !inside && (ios ? '苹果手机的浏览器不能让网页全屏，添加到主屏幕再打开就没有地址栏' : '这个浏览器没让全屏，可以添加到桌面再打开'), ...what === 'app' || inside ? good() : []].filter(Boolean); showing = what;
    card.setAttribute('aria-label', tr(name)); card.replaceChildren(...[el('h2', '', name), btn('x', '关闭', () => set(from), icon('x')), ...note.map(t => el('p', 'why', t)), window.pgrInstall ? btn('fh-put', '', () => self.app(true), '安装') : el('ol', '', steps.map(([p, t]) => el('li', '', draw(p), el('span', '', t)))),
      inside ? btn('fh-put', '', () => copy(location.href, '网址复制好了，到浏览器里粘贴'), '复制网址') : '', LOOSE.has(kind) && !window.pgrInstall ? el('p', '', '这样加的可能只是快捷方式，打开后也许还有地址栏。') : '', ios && !inside ? el('p', '', '从图标进来，要重新选一次读到哪里。') : ''].filter(Boolean)); };
  function set(m, what = 'full') { clearTimeout(timer); if (m !== 'off' && !put1) { put1 = true; styled().then(() => { if (!gone) host.append(box); }); } // 用到了才放进页面
    if (m === 'steps') { fill(what); if (mode !== 'steps') from = mode === 'bar' ? 'mini' : mode; } mode = m; const out = full.on; bar.hidden = out || m !== 'bar'; mini.hidden = out || m !== 'mini' || level; card.hidden = m !== 'steps'; if (point) button.classList.toggle('fh-point', !bar.hidden);
    if (m === 'bar') { put(sessionStorage, SEEN); timer = setTimeout(() => set('mini'), wait); } }
  const change = () => { if (full.on && how) from = 'mini'; set(full.on || mode !== 'steps' ? mode === 'off' || !how ? 'off' : 'mini' : mode); }, away = e => { if (mode === 'steps' && !card.contains(e.target)) set(from); }, esc = e => { if (e.key === 'Escape' && mode === 'steps') { set(from); e.stopImmediatePropagation(); } }, news = () => { if (more) { more.hidden = !canAdd(); more.textContent = tr(window.pgrInstall ? '安装 App' : '添加成 App'); } if (mode === 'steps') { if (done) set(from); else fill(showing); } };
  for (const n of FULL) document.addEventListener(n, change); addEventListener('pointerdown', away, true); addEventListener('keydown', esc, true); addEventListener('pgr-install', news);
  const self = { level, show() { if (how && mode === 'off' && !shut() && (inside || level || !has(sessionStorage, LATER))) set(has(sessionStorage, SEEN) ? 'mini' : 'bar'); },
    later() { put(sessionStorage, LATER); }, nudge() { if (how && mode === 'off' && !shut() && !has(sessionStorage, SEEN) && !has(sessionStorage, `${KEY}-level`)) set('bar'); }, tuck() { if (mode === 'steps') set(from); if (mode === 'bar') set('mini'); }, open(failed) { if (failed || how === 'steps') set('steps'); else full.toggle(); },
    // now：旁边已经写着好处，直接弹安装框；从小按钮、菜单来的先看好处
    async app(now) { const e = now && window.pgrInstall; if (!e) return set('steps', 'app'); window.pgrInstall = null; if (mode === 'steps') set(from); if (mode === 'bar') set('mini'); try { await e.prompt(); await e.userChoice; } catch { set('steps', 'app'); } dispatchEvent(new Event('pgr-install')); },
    destroy() { if (gone) return; gone = true; set('off'); box.remove(); live.splice(live.indexOf(self), 1); for (const n of FULL) document.removeEventListener(n, change); removeEventListener('pointerdown', away, true); removeEventListener('keydown', esc, true); removeEventListener('pgr-install', news); } };
  set('off'); live.push(self); return self;
}

// 菜单里的两行：提示关掉以后，从这里还能打开。不需要的设备少一行或都没有
const row = (name, b, key = '') => { const k = el('kbd'); k.textContent = key; return el('div', 'row', el('span', '', name, key ? k : ''), el('div', 'seg', b)); };
export const fullRow = (hint, close) => { if (opened || !how && !full.can) return ''; const b = btn('', '', () => { close(); hint.open(); }), name = () => { b.textContent = tr(how === 'steps' ? '怎么做' : full.on ? '退出全屏' : '进入全屏'); }; b.setAttribute('aria-pressed', 'false'); name(); for (const n of FULL) document.addEventListener(n, name);
  if (!how) b.onclick = () => { close(); full.toggle(); }; return row('全屏', b, phone ? '' : os === 'mac' ? 'Control+Command+F' : 'F11'); };
export const appRow = (hint, close) => { if (opened) return ''; const b = btn('', '', () => { close(); hint.app(); }), r = row('添加成 App', b), news = () => { b.textContent = tr(window.pgrInstall ? '安装' : '怎么做'); r.hidden = !canAdd(); }; b.setAttribute('aria-pressed', 'false'); news(); addEventListener('pgr-install', news); return r; };
export const menuRows = (hint, close) => [fullRow(hint, close), appRow(hint, close)].filter(Boolean);

// 一直看得见的“添加成 App”。第一次来就有，不是弹出来的；装好了、从桌面图标打开的没有
export function appPin(hint, to) { if (opened) return null; const box = el('div', 'app-pin'); if (inside) box.dataset.inside = 1; if (whole()) box.dataset.full = 1; const go = btn('go', '', () => hint.app(), draw(inside ? 'out' : 'install'), el('span', '', inside ? '用浏览器打开' : '添加成 App')), small = v => { box.classList.toggle('small', v); go.title = v ? tr(inside ? '用浏览器打开' : '添加成 App') : ''; };
  box.append(go, btn('x', '收起', () => { put(localStorage, SMALL); small(true); }, icon('x'))); small(has(localStorage, SMALL)); const news = () => { box.hidden = !canAdd(); }; news(); addEventListener('pgr-install', news); box.style.visibility = 'hidden'; styled().then(() => { box.style.visibility = ''; }); to.append(box); return box; }

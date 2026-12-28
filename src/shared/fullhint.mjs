// 手机上怎么全屏、怎么添加成 App。手机：上方一条细提示，几秒后自己收起，点开是步骤。电脑：不主动出现，只从菜单里打开。已经全屏、从桌面图标打开的，都不出现。
// 认浏览器和每种浏览器的步骤在 browsers.mjs。那一条和步骤画在 fullhint.jsx，第一次用到才下载；这里管什么时候出现、按了做什么。
//
// 怎么用（样式在 fullhint.css，第一次用到时自己加载，不用在网页里引）：
//   import { fullHint } from '../shared/fullhint.mjs';
//   const hint = fullHint({ host, at: 'level', button });
//   hint.show();     出现那一条，一次浏览只出一回。按过叉的不再出现。电脑上什么都不做
//   hint.tuck();     马上收起，例如打开操作说明时。步骤开着也一起收
//   hint.open();     打开怎么全屏；能一键全屏的就直接全屏
//   hint.app();      添加成 App：浏览器给了安装框就弹安装框，没给就打开步骤
//   hint.destroy();  拆掉，例如离开关卡时。可以重复调用
//   hint.nudge();    看完一处场景、走完路线时叫：这一次还没提醒过才出现
//   hint.later();    这一次先不提醒（刚走完引导），等 nudge。开在微信这类应用里的照样出现
// 菜单里的“全屏”“添加成 App”两行（menuRows）、一直看得见的“添加成 App”按钮（appPin）在 install.jsx，不要按钮就删掉调用的那一行
// 那一条和按钮，按哪个的叉都一样：两样一起消失，这台设备上以后不再自己出现，只留菜单里那一行（Alan 2026-12-27 定的，原来只缩成小图标，关不掉）
// 不加 service worker：电脑上的 Chrome、Edge 159 不加也给安装框，加了怕旧缓存。安卓真机没试过。
// 参数：
//   host    挂在哪个元素里，默认 body。整层只有这一条和步骤接手指，其余地方碰得到后面
//   at      'map'（默认）在标题和分图下面；'level' 给关卡：横屏顶上中间，竖屏离顶 70px 加安全区
//   button  页面上已有的全屏按钮。给了就只说“点右上角”并把它圈出来，不再放一个；没有这个按钮（空字符串）也能直接传进来
//   wait    几毫秒后自己收起，默认 8000
// 不需要提示的设备上照样返回这几个方法，只是什么都不做，调用的地方不用判断。
import { el, say, full, copy, styles } from './shell.mjs';
import { browser } from './browsers.mjs';

const { kind, os, phone, inside } = browser(navigator.userAgent, navigator.maxTouchPoints, Math.min(screen.width, screen.height)), ios = os === 'iphone' || os === 'ipad';
const own = () => navigator.standalone === true || ['standalone', 'fullscreen', 'minimal-ui'].some(m => matchMedia(`(display-mode: ${m})`).matches) && !full.on, opened = own();
// how：null 不用提示；tap 点一下就能全屏；steps 只能照步骤来。先看能不能，再看是什么系统
export const how = !phone || opened ? null : full.can ? 'tap' : 'steps';
// 浏览器愿意装的时候会给一个安装框，look.js 最早接住，放在 window.pgrInstall。用一次就没了；取消以后只留步骤，不再追着弹
const KEY = 'pgr-map-full', IN = 'pgr-map-app-in', SMALL = 'pgr-map-app-small', LATER = 'pgr-map-full-later', has = (s, k) => { try { return !!s.getItem(k); } catch { return false; } }, put = (s, k, v = '1') => { try { s.setItem(k, v); } catch { /* 存不了就下次再提示 */ } };
// 装好了记一笔，以后在浏览器里也不再提。浏览器又给安装框，说明删掉了，重新算没装
let done = has(localStorage, IN) && !window.pgrInstall; addEventListener('pgr-install', () => { if (window.pgrInstall) { done = false; try { localStorage.removeItem(IN); } catch { /* 同上 */ } } });
const canAdd = () => !opened && !done && !!(kind || window.pgrInstall);
addEventListener('appinstalled', () => { done = true; put(localStorage, IN); window.pgrInstall = null; dispatchEvent(new Event('pgr-install')); say('添加好了，以后从图标打开'); });

// 按过叉没有。以前存的“几次,哪天”、缩成小图标的，都算已经关掉
let shutNow = false; /* 存不了的浏览器，至少这一页不再来 */ const shut = () => shutNow || has(localStorage, KEY) || has(localStorage, SMALL), close1 = () => { shutNow = true; put(localStorage, KEY); for (const h of [...live]) h.off(); dispatchEvent(new Event('pgr-app-shut')); say('关掉了，以后不再出现。要用就到菜单里找'); };
// 好处：只写真有的，第一句是 Alan 的原话。电脑装好是一个窗口，所以跟着说怎么铺满（Windows 的 Edge、Chrome 装好以后按 F11 实测过，Mac 照苹果写的快捷键，没试过）。能真的装成应用的才说全屏，只能放快捷方式、没核实的只说一点就开
const real = () => !!window.pgrInstall || ios || ['chrome', 'samsung'].includes(kind), whole = () => !inside && (phone ? real() : kind !== 'pcFirefox' && (!!window.pgrInstall || kind !== 'pcOther')), good = () => inside ? ['在浏览器里打开，才能全屏看、添加成 App。'] : phone ? whole() ? ['还是这个网站，但能带给你全屏的体验。', '没有地址栏，以后桌面上点一下就进来。', os === 'iphone' && how === 'steps' && 'iPhone 上只有这样才能全屏看。'].filter(Boolean) : ['以后桌面上点一下，就打开这个网站。']
  : kind === 'pcFirefox' ? ['以后任务栏上点一下，就打开这个网站。'] : whole() ? ['还是这个网站，但能带给你全屏的体验。', os === 'mac' ? '按 Control+Command+F 铺满整个屏幕。' : '按 F11 铺满整个屏幕。'] : ['以后桌面上点一下，就打开这个网站。'];
const styled = () => styles('fullhint').catch(() => {});
// 菜单里那两行和地图上的按钮（install.jsx）要问的
export const app = { opened, phone, os, inside, can: canAdd, whole, shut, close: close1, styled };
const live = [], idle = { show() {}, later() {}, nudge() {}, tuck() {}, open() {}, app() {}, destroy() {} }, FULL = ['fullscreenchange', 'webkitfullscreenchange'];
// 请求了全屏却没进去：不能点了没反应，改成给步骤
if (how) full.fail = () => (live.find(h => h.level === document.body.classList.contains('dive')) || live[0])?.open(true); // 在关卡里就用关卡那一条

export function fullHint({ host = document.body, at = 'map', button = null, wait = 8000 } = {}) {
  if (opened || !how && !kind && !('onbeforeinstallprompt' in window)) return idle;
  const level = at === 'level', SEEN = `${KEY}-${at}`, box = el('div', `fh fh-${at}`), point = how === 'tap' && !!button; if (how === 'tap') box.classList.add('fh-tap');
  let showing = 'full', mode = 'off', timer = 0, view = null, loading = null, gone = false; const card = () => box.querySelector('.fh-steps');
  const act = { enter() { if (how === 'tap') full.toggle(); else self.app(true); }, app: now => self.app(now), off: () => set('off'), shut: close1, copy: () => copy(location.href, '网址复制好了，到浏览器里粘贴') };
  // 能一键全屏的，安装是同一条里的第二个选择；苹果手机全屏就得添加，两件事是同一套步骤，只放一个
  const draw = () => { if (view) view.draw({ how, kind, ios, inside, point, act, what: showing, bar: mode === 'bar' && !full.on, steps: mode === 'steps', add: canAdd(), real: real(), good: good() }); };
  // 用到了才下载、放进页面。没下来的，自己出来的那条就算了，点了要看步骤的说一声，再点会重新下
  const load = () => loading ||= Promise.all([import('./fullhint.jsx'), styled()]).then(([m]) => { if (gone) return; view = m.view(box); draw(); host.append(box); wake(); }).catch(e => { console.error(e); loading = null; if (mode === 'steps') say('没下来，再点一次试试'); set('off'); });
  const wake = () => { clearTimeout(timer); if (view && mode === 'bar') timer = setTimeout(() => set('off'), wait); }; // 看得见了才开始算时间
  function set(m, what = 'full') { if (m === 'steps') showing = what; mode = m; if (point) button.classList.toggle('fh-point', m === 'bar' && !full.on); if (m === 'bar') put(sessionStorage, SEEN); if (m !== 'off' && !view) load(); draw(); wake(); }
  const change = () => { if (full.on || mode !== 'steps') set('off'); }, away = e => { if (mode === 'steps' && !card()?.contains(e.target)) set('off'); }, esc = e => { if (e.key === 'Escape' && mode === 'steps') { set('off'); e.stopImmediatePropagation(); } }, news = () => { if (mode === 'steps' && done) set('off'); else draw(); };
  for (const n of FULL) document.addEventListener(n, change); addEventListener('pointerdown', away, true); addEventListener('keydown', esc, true); addEventListener('pgr-install', news);
  const self = { level, off() { set('off'); }, show() { if (how && mode === 'off' && !shut() && (inside || level || !has(sessionStorage, LATER)) && !has(sessionStorage, SEEN)) set('bar'); },
    later() { put(sessionStorage, LATER); }, nudge() { if (how && mode === 'off' && !shut() && !has(sessionStorage, SEEN) && !has(sessionStorage, `${KEY}-level`)) set('bar'); }, tuck() { set('off'); }, open(failed) { if (failed || how === 'steps') set('steps'); else full.toggle(); },
    // now：旁边已经写着好处，直接弹安装框；从地图上那个按钮、菜单来的先看好处
    async app(now) { const e = now && window.pgrInstall; if (!e) return set('steps', 'app'); window.pgrInstall = null; set('off'); try { await e.prompt(); await e.userChoice; } catch { set('steps', 'app'); } dispatchEvent(new Event('pgr-install')); },
    destroy() { if (gone) return; set('off'); gone = true; view?.end(); box.remove(); live.splice(live.indexOf(self), 1); for (const n of FULL) document.removeEventListener(n, change); removeEventListener('pointerdown', away, true); removeEventListener('keydown', esc, true); removeEventListener('pgr-install', news); } };
  set('off'); live.push(self); return self;
}


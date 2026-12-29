// 菜单里“全屏”和“添加成 App”两行，和地图上一直看得见的“添加成 App”按钮，用 React 写。能不能、点了做什么在 fullhint.mjs。
import { useEffect, useState } from 'react';
import { el, full, tr } from './shell.mjs';
import { app, how } from './fullhint.mjs';
import { PIC } from './browsers.mjs';
import { Btn, Icon, Seg, mount } from './ui.jsx';
import { Row } from './rail.jsx';

const useNews = (...names) => { const [, redraw] = useState(0); useEffect(() => { const f = () => redraw(n => n + 1); for (const n of names) { document.addEventListener(n, f); addEventListener(n, f); } return () => { for (const n of names) { document.removeEventListener(n, f); removeEventListener(n, f); } }; }, []); };
const Line = ({ name, sub, run, children, ...rest }) => <Row name={name} sub={sub} {...rest}><Seg><button type="button" aria-pressed="false" onClick={run}>{children}</button></Seg></Row>;

// 提示关掉以后，从这里还能打开。不需要的设备少一行或都没有
function FullLine({ hint, close }) { useNews('fullscreenchange', 'webkitfullscreenchange');
  return <Line name={tr('全屏')} sub={app.phone ? '' : app.os === 'mac' ? 'Control+Command+F' : 'F11'} run={() => { close(); if (how) hint.open(); else full.toggle(); }}>{how === 'steps' ? tr('怎么做') : full.on ? tr('退出全屏') : tr('进入全屏')}</Line>; }
function AppLine({ hint, close }) { useNews('pgr-install'); return <Line name={tr('添加成 App')} hidden={!app.can()} run={() => { close(); hint.app(); }}>{window.pgrInstall ? tr('安装') : tr('怎么做')}</Line>; }
export const menuRows = (hint, close) => app.opened ? null : <>{(how || full.can) && <FullLine hint={hint} close={close} />}<AppLine hint={hint} close={close} /></>;

// 第一次来就有，不是弹出来的；按过叉、装好了、从桌面图标打开的没有
export function appPin(hint, to) { if (app.opened) return; const box = el('div', 'app-pin'), news = () => { box.hidden = app.shut() || !app.can(); }; if (app.inside) box.dataset.inside = 1; if (app.whole()) box.dataset.full = 1;
  mount(box).draw(<><button type="button" className="go" data-guide="app" onClick={() => hint.app()}><Icon art={PIC[app.inside ? 'out' : 'install']} /><span>{app.inside ? tr('用浏览器打开') : tr('添加成 App')}</span></button><Btn className="x" label={tr('关闭')} onClick={app.close}><Icon name="x" /></Btn></>);
  news(); for (const n of ['pgr-install', 'pgr-app-shut', 'pageshow', 'storage']) addEventListener(n, news); // 后两个：退回上一页、别的标签页里关的
  box.style.visibility = 'hidden'; app.styled().then(() => { box.style.visibility = ''; }); to.append(box); }

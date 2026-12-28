// 全屏提示的那一条，和怎么做的步骤，用 React 写。什么时候出现、按了做什么在 fullhint.mjs，样式在 fullhint.css。
// 两块一直都在，不用的写 hidden：样式和别处靠它认现在开着哪一块。
import { tr } from './shell.mjs';
import { WAYS, LOOSE, PIC } from './browsers.mjs';
import { Btn, Icon, mount } from './ui.jsx';

const Main = props => <button type="button" className="fh-put" {...props} />;

function Bar({ how, inside, point, add, real, on, act }) {
  const text = point ? tr('点右上角这个图标，全屏看') : inside ? tr('用浏览器打开，才能全屏') : how === 'tap' && !add ? tr('全屏看，画面更大') : !real ? tr('放到桌面，一点就开') : how === 'tap' ? tr('装成 App，全屏看') : tr('添加成 App，没有地址栏');
  return <div className="fh-bar" role="status" hidden={!on}><Icon name="corners-out" /><span>{text}</span>
    {how === 'tap' && !inside && <button type="button" className="fh-app" hidden={!add} onClick={() => act.app(true)}>{window.pgrInstall ? tr('安装 App') : tr('添加成 App')}</button>}
    {!point && <button type="button" className="fh-go" onClick={act.enter}>{how === 'tap' ? tr('全屏') : tr('怎么做')}</button>}
    <Btn className="fh-x" label={tr('关闭')} onClick={act.shut}><Icon name="x" /></Btn></div>;
}

// what：full 怎么全屏，app 怎么添加成 App
function Steps({ what, kind, ios, inside, good, on, act }) {
  const name = inside ? tr('用浏览器打开') : what === 'app' ? tr('添加成 App') : tr('怎么全屏'), box = window.pgrInstall;
  return <section className="fh-steps sheet" role="dialog" aria-label={name} hidden={!on}>{on && <>
    <h2>{name}</h2><Btn className="x" label={tr('关闭')} onClick={act.off}><Icon name="x" /></Btn>
    {what === 'full' && !inside && <p className="why">{ios ? tr('苹果手机的浏览器不能让网页全屏，添加到主屏幕再打开就没有地址栏') : tr('这个浏览器没让全屏，可以添加到桌面再打开')}</p>}
    {(what === 'app' || inside) && good.map(t => <p className="why" key={t}>{tr(t)}</p>)}
    {box ? <Main onClick={() => act.app(true)}>{tr('安装')}</Main> : <ol>{(WAYS[kind] || WAYS.plain).map(([p, t]) => <li key={t}><Icon art={PIC[p]} /><span>{tr(t)}</span></li>)}</ol>}
    {inside && <Main onClick={act.copy}>{tr('复制网址')}</Main>}
    {LOOSE.has(kind) && !box && <p>{tr('这样加的可能只是快捷方式，打开后也许还有地址栏。')}</p>}
    {ios && !inside && <p>{tr('从图标进来，要重新选一次读到哪里。')}</p>}
  </>}</section>;
}

export const view = box => { const page = mount(box); return { ...page, draw: ({ bar, steps, ...all }) => page.draw(<><Bar {...all} on={bar} /><Steps {...all} on={steps} /></>) }; };

// 和剧情资料有关的共用零件，用 React 写：头像、去剧情站的链接、列表里的一行、操作表、致谢。
import { useEffect, useState } from 'react';
import { full, readUrl, stationHref, LOTR, STATION, READER_HOME, DISCORD, CREW, away, lang, pageUrl, tr } from './shell.mjs';
import { Icon, Off } from './ui.jsx';

// 没有头像、头像没下来的，写名字的第一个字
export function Face({ name, src, className = '' }) { const [bad, fail] = useState(null); return <span className={'face ' + className}>{src && bad !== src ? <img src={src} alt="" loading="lazy" onError={() => fail(src)} /> : tr(name)[0]}</span>; }
export function Pic({ src, ...rest }) { const [bad, fail] = useState(null); return src && bad !== src ? <img src={src} alt="" loading="lazy" onError={() => fail(src)} {...rest} /> : null; }

// 去剧情站要留着 opener，点的那一刻才把现在看到哪里写进网址，见 shell.mjs 的 stationHref
export function Read({ n, className, children }) { const u = readUrl(n); if (!u) return null; const stamp = e => { e.currentTarget.href = stationHref(u); }, title = tr`去读这一章的剧情：${n.name}（剧情站，新标签页打开）`;
  return <a className={className} href={u} target="_blank" rel="opener" title={title} aria-label={title} onClick={stamp} onAuxClick={stamp} onContextMenu={stamp}><Icon name="book-open" />{children || <span>{tr('去读这一章的剧情')}</span>}<Icon name="arrow-square-out" /></a>; }
export const ReadHome = ({ className }) => READER_HOME && <a className={className} href={pageUrl(READER_HOME)} target="_blank" rel="opener"><Icon name="book-open" /><span>{tr('去剧情站读剧情')}</span><Icon name="arrow-square-out" /></a>;

// 列表里的一行：图标或头像，名字，底下一句小字。name、sub 是已经翻好的
export const Lines = ({ name, sub }) => <span><b>{name}</b>{sub != null && <small>{sub}</small>}</span>;
export const Hit = ({ sign, head, name, sub, ...rest }) => <button type="button" className="hit" {...rest}>{sign ? <Icon name={sign} /> : head}<Lines name={name} sub={sub} /></button>;

// 操作表：一行一个键。没有关卡、不支持全屏时，那一行不写
export const KeyList = ({ rows }) => <dl className="keylist">{rows.filter(k => (k.act !== 'full' || full.can) && (k.act !== 'enter' || GAME)).map(k => [<dt key={k.key}>{(k.icons || []).map(n => <Icon key={n} name={n} />)}{tr(k.key)}</dt>, <dd key={k.key + '-'}>{tr(k.text)}</dd>])}</dl>;

export const Thanks = () => <><p>{tr('项目灵感：')}<Off href={LOTR}>LotrProject</Off>{tr('。与它和它的作者无关，没有用它的图片和文字。')}</p><p>{tr('阅读顺序参考了')}<Off href={STATION}>{tr('战双帕弥什剧情小站')}</Off>{tr('（B 站 @冬凌寒冰雪）。几处年份参考了民间年表，卡片上写明了是哪几处。')}</p><p>{tr('《战双帕弥什》及相关内容的权利归原权利人所有。这里是玩家自制，与库洛游戏没有隶属或合作关系。')}</p></>;

// 全屏按钮。苹果手机的浏览器不支持网页全屏，那里什么都不给
export function Full({ className }) {
  const [on, put] = useState(full.on); useEffect(() => { const f = () => { if (!full.on) navigator.keyboard?.unlock?.(); put(full.on); }, ns = ['fullscreenchange', 'webkitfullscreenchange']; for (const n of ns) document.addEventListener(n, f); return () => { for (const n of ns) document.removeEventListener(n, f); }; }, []);
  return full.can && <button type="button" className={className} title={on ? tr('退出全屏') : tr('全屏')} aria-label={on ? tr('退出全屏') : tr('全屏')} aria-pressed={on} onClick={full.toggle}><Icon name={on ? 'corners-in' : 'corners-out'} /></button>;
}

// 页脚里接在别的话后面的 Discord 链接
const sep = away && lang !== 'ja' && lang !== 'tw' ? ' · ' : '　';
export const ThenDiscord = () => <>{sep}<Off href={DISCORD}>Discord</Off></>;
export const ThenCrew = () => <>{sep}<Off href={CREW}>{tr('Discord 群组')}</Off></>;
// 站内链接，会带上现在的语言
export const To = ({ href, children, ...rest }) => <a href={pageUrl(href)} {...rest}>{children}</a>;

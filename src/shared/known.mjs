// 人物介绍按读到哪里分段给。people.json 里 desc、group、aka、also 是这个人刚出场就能看的；later 里每一段写明 from（哪一章才揭晓），读到了才并进来。
// later 的 text 接在介绍后面，aka、also 添上去，group 换掉原来的。显示人物、按名字搜人都先过 known，不要直接用 people.json 里的那一份。
import { lang, tr } from './lang.mjs';
export function known(p, ok) {
  const now = (p.later || []).filter(l => ok(l.from)); if (!now.length) return p;
  const group = now.findLast(l => l.group)?.group || p.group, plus = (k, a = p[k] || []) => [...new Set([...a, ...now.flatMap(l => l[k] || [])])];
  return { ...p, group, aka: plus('aka'), also: plus('also').filter(g => g !== group), told: now.map(l => l.text).filter(Boolean) };
}
// 一个人用过的全部名字，配头像、认台词是谁说的才用；会显示的名字用 known 之后的 aka
export const names = p => [p.name, ...(p.aka || []), ...(p.later || []).flatMap(l => l.aka || [])];
export const about = p => [p.desc, ...(p.told || [])].map(t => tr(t)).join(lang === 'en' || lang === 'ko' ? ' ' : '');

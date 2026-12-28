// 更新记录（public/data/updates.json）的检查，check.mjs 用。Alan 明确说要发才写。
// 一天一条，日期是上线那天（北京时间）。最想让人知道的放第一行，它会出现在弹窗底下。写玩家看得到的变化，要有吸引力，不写怎么做的，不剧透。
export const KINDS = ['add', 'change', 'fix'];
// 格式不对的，一处一句
export function wrongs(list) { const bad = []; let last = '9999'; if (!Array.isArray(list)) return ['updates.json 要是一个列表'];
  for (const u of list) { const t = `updates.json 的 ${u.day}`, day = new Date(u.day + 'T00:00:00Z'); if (!/^\d{4}-\d\d-\d\d$/.test(u.day) || isNaN(day) || day.toISOString().slice(0, 10) !== u.day) bad.push(`${t}：日期写成 2026-12-27 这样`); if (!(u.day < last)) bad.push(`${t}：新的放前面，一天只写一条`); last = u.day;
    for (const k of Object.keys(u)) if (k !== 'day' && !KINDS.includes(k)) bad.push(`${t}：没有 ${k} 这一类，只有 ${KINDS.join('、')}`);
    if (!KINDS.some(k => u[k])) bad.push(`${t}：一行都没写`); for (const k of KINDS) { if (u[k] === undefined) continue; if (!Array.isArray(u[k]) || !u[k].length) { bad.push(`${t}：${k} 没有就整个去掉`); continue; }
      for (const s of u[k]) if (typeof s !== 'string' || !s.trim()) bad.push(`${t}：${k} 里有空的`); else { if ([...s].length > 40) bad.push(`${t}：最多 40 个字：${s}`); if (/。$/.test(s)) bad.push(`${t}：末尾不用句号：${s}`); if (/\b(?=\w*\d)(?=\w*[a-f])[0-9a-f]{7,40}\b|\.(mjs|css|json|html)\b/.test(s)) bad.push(`${t}：不写提交号和文件名：${s}`); } } }
  return bad; }

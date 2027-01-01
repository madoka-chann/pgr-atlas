// 查提交说明和 PR 写得合不合格。
// node scripts/check-pr.mjs --commit <说明文件>   本机的 commit-msg 钩子用
// node scripts/check-pr.mjs --pr                  GitHub 上用，标题和正文从环境变量 PR_TITLE、PR_BODY 读
import fs from 'node:fs';

// 类型和范围的意思只写在这里，写错了会连同意思一起列出来
const T = { feat: '多了功能或内容', fix: '原来不对，改对了', perf: '功能不变，更快', refactor: '功能不变，只整理代码', style: '只动代码的空格、缩进，界面变了用 feat 或 fix', docs: '只改说明文档', test: '只改测试', build: '构建和依赖', ci: 'GitHub 自动检查', chore: '别的杂事', revert: '撤回以前的提交' };
const S = { map: '地图、地名、卡片、图层、搜索', route: '跟着章节或人物走的路线', level: '走进关卡以后', marks: '标地点、投票和计票服务器', models: '地标模型、工具、上传和署名', data: '地点、事件、人物、年表', i18n: '译文', home: '首页', news: '公告和更新记录', guide: '引导、全屏提示、添加成 App', chat: '聊天', site: '全站的样式和菜单、网址、搜索收录、发布' };
const list = o => Object.entries(o).map(([k, v]) => `${k}（${v}）`).join('、');
export function title(t) {
  const bad = [];
  if (!t) return ['标题是空的'];
  const m = /^([a-z]+)(?:\(([^)]*)\))?!?: (?=\S)/.exec(t), said = m ? t.slice(m[0].length) : t;
  if (!m) bad.push('标题开头写“类型(范围): ”，用英文冒号，后面空一格，例如“fix(data): 九龙的位置挪到珠江口”');
  else { if (!Object.hasOwn(T, m[1])) bad.push(`没有“${m[1]}”这个类型，从这些里选：${list(T)}`); if (m[2] !== undefined && !Object.hasOwn(S, m[2])) bad.push(`没有“${m[2]}”这个范围，从这些里选，或者不写：${list(S)}`); }
  // 中文、英文都收。维护者自己写中文，和剧情站一样；外人用哪种顺手就写哪种
  if (m && !/\p{L}/u.test(said)) bad.push('标题没写改了什么，中文、英文都行，例如“fix(data): 九龙的位置挪到珠江口”');
  if ([...t].length > 72) bad.push(`标题最多 72 个字符，现在 ${[...t].length} 个，细节放到正文里`);
  if (/^(update|fix|change|modify|edit|misc|wip)(\s+[\w./-]+)?$/i.test(said) || /^(修改|更新|优化|修复|改了点东西|提交)(一下|代码|文件|数据|内容|问题)?$/.test(said) || /^(更新|修改)\s*[\w./-]+$/.test(said)) bad.push('标题太笼统，看不出改了什么');
  if (/[。.]$/.test(t)) bad.push('标题末尾不用句号');
  return bad;
}
export function commit(text) {
  const lines = text.replace(/\r/g, '').split('\n').filter(l => !l.startsWith('#')), t = (lines[0] || '').trim();
  if (/^(Merge|Revert|fixup!|squash!) ?/.test(t)) return [];
  const bad = title(t), rest = lines.slice(1).join('\n').trim();
  if (rest && lines[1]?.trim()) bad.push('标题和正文之间空一行');
  return bad;
}
const part = (body, name) => body.match(new RegExp(`^#+\\s*${name}[^\\n]*\\n([\\s\\S]*?)(?=^#+\\s|$(?![\\s\\S]))`, 'm'))?.[1].replace(/<!--[\s\S]*?-->/g, '').trim() || '';
export function pull(t, body = '') {
  const bad = title(t.trim()); body = body.replace(/\r/g, '');
  if (!part(body, '改了什么')) bad.push('正文“改了什么、为什么”下面还没写');
  if (!part(body, '验证')) bad.push('正文“验证”下面还没写：跑了什么、在哪里看过、结果如何；没试过就写没试和原因');
  return bad;
}

if (process.argv[1] === import.meta.filename) {
  const [mode, file] = process.argv.slice(2), bad = mode === '--commit' ? commit(fs.readFileSync(file, 'utf8')) : mode === '--pr' ? pull(process.env.PR_TITLE || '', process.env.PR_BODY || '') : ['用法：--commit <文件> 或 --pr'];
  if (bad.length) { console.log((mode === '--pr' ? 'PR' : '提交说明') + '还差几处，改好就行：\n' + bad.map(b => '· ' + b).join('\n')); process.exit(1); }
  console.log('格式没问题');
}

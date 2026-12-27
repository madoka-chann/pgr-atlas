// 查提交说明和 PR 写得合不合格。
// node scripts/check-pr.mjs --commit <说明文件>   本机的 commit-msg 钩子用
// node scripts/check-pr.mjs --pr                  GitHub 上用，标题和正文从环境变量 PR_TITLE、PR_BODY 读
import fs from 'node:fs';

const TYPES = 'feat|fix|perf|refactor|style|docs|test|build|ci|chore|revert', SCOPES = 'map|route|level|marks|models|data|i18n|home|news|guide|chat|site';
export function title(t) {
  const bad = [];
  if (!t) return ['标题是空的'];
  const m = /^([a-z]+)(?:\(([^)]*)\))?!?: (?=\S)/.exec(t), said = m ? t.slice(m[0].length) : t;
  if (!m) bad.push('标题开头写“类型(范围): ”，用英文冒号，后面空一格，例如“fix(data): 九龙的位置挪到珠江口”');
  else { if (!TYPES.split('|').includes(m[1])) bad.push(`没有“${m[1]}”这个类型，从这些里选：${TYPES.replaceAll('|', '、')}`); if (m[2] !== undefined && !SCOPES.split('|').includes(m[2])) bad.push(`没有“${m[2]}”这个范围，从这些里选，或者不写：${SCOPES.replaceAll('|', '、')}`); }
  if (!/\p{Script=Han}/u.test(said)) bad.push('描述用中文写，说清打开网站会看到什么变化，例如“九龙的位置挪到珠江口”');
  if ([...t].length > 60) bad.push(`标题最多 60 个字，现在 ${[...t].length} 个，细节放到正文里`);
  if (/^(update|修改|更新|优化|改了点东西|提交)(一下|代码|文件|数据|内容)?$/i.test(said) || /^(更新|修改)\s*[\w./-]+$/.test(said)) bad.push('标题太笼统，看不出改了什么');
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
  if (bad.length) { console.log((mode === '--pr' ? 'PR' : '提交说明') + '还差几处，改好就行：\n' + bad.map(b => '· ' + b).join('\n') + '\n写法见 CONTRIBUTING.md 的“提交和 PR 怎么写”。'); process.exit(1); }
  console.log('格式没问题');
}

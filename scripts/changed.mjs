// node scripts/changed.mjs [--base=origin/main] [--skip=open] [--list]   只跑改动碰得到的那几组测试，和 main 比。--list 只列出来，不跑。
// npm run check 每次都跑，不在这里。要显卡的 test-browser.mjs 也不在这里，动了界面自己挑一部分跑。
// 新加一组：from 写测试和它另外启动的脚本，顺着 import 碰得到的文件会自己算进去；顺着走不到的（数据、模型）写在 on 里。
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
const root = path.resolve(import.meta.dirname, '..');
const TOOLS = ['npm', 'ci', '--prefix', 'scripts/model', '--no-audit', '--no-fund'];
export const GROUPS = {
  corpus: { name: '剧情资料库', run: [['npm', 'run', 'test:corpus']], from: ['scripts/corpus/test.mjs'], on: [/^scripts\/corpus\//] },
  model: { name: '取出和放回模型', run: [TOOLS, ['npm', 'run', 'test:model']], from: ['scripts/model/test.mjs'], on: [/^scripts\/model\//, /^scripts\/credits\./, /^src\/shared\/where\./] },
  upload: { name: '网页收模型', run: [TOOLS, ['npm', 'run', 'test:upload']], from: ['server/test.mjs', 'server/door.mjs', 'server/work.mjs'], on: [/^scripts\/model\//, /^src\/shared\/where\./] },
  votes: { name: '投票', run: [['npm', 'run', 'test:votes']], from: ['server/test-votes.mjs', 'server/votes.mjs'], on: [] },
  chat: { name: '聊天', run: [['node', 'server/chat/test.mjs'], ['npm', 'run', 'test:chat']], from: ['server/chat/test.mjs', 'server/chat/room.mjs'], on: [/^server\/chat\//, /^src\/shared\/chat/, /^scripts\/test-chat\./] },
  open: { name: '打开网页', run: [['npm', 'run', 'build'], ['npm', 'run', 'test:open']], from: ['scripts/build.mjs', 'scripts/test-open.mjs'], on: [/^src\//, /^public\//] },
};
// 换了依赖、或者改了挑测试的办法，全部跑
const ALL = /^(package(-lock)?\.json|\.nvmrc|scripts\/changed\.mjs|\.github\/workflows\/)/;
// 从几个文件出发，跟着 import 一路走，走到的都算
export function reach(from) {
  const seen = new Set(), go = f => {
    if (seen.has(f)) return; seen.add(f);
    for (const [, a, b] of fs.readFileSync(path.join(root, f), 'utf8').matchAll(/\bfrom\s*['"](\.[^'"]+)['"]|\bimport\(\s*['"](\.[^'"]+)['"]/g)) { const to = path.posix.join(path.posix.dirname(f), a || b); if (fs.existsSync(path.join(root, to))) go(to); }
  };
  from.forEach(go); return seen;
}
export const pick = files => Object.entries(GROUPS).filter(([, g]) => { const near = reach(g.from); return files.some(f => ALL.test(f) || near.has(f) || g.on.some(r => r.test(f))); }).map(([k]) => k);

if (process.argv[1] === import.meta.filename) {
  const arg = (k, d) => process.argv.find(a => a.startsWith(`--${k}=`))?.slice(k.length + 3) ?? d, base = arg('base', 'origin/main') || 'origin/main', skip = arg('skip', '').split(',');
  const git = (...a) => execFileSync('git', a, { cwd: root, stdio: ['ignore', 'pipe', 'ignore'] }).toString().split('\0').filter(Boolean);
  let want; try { want = pick([...git('diff', '--name-only', '--no-renames', '-z', base), ...git('ls-files', '-o', '--exclude-standard', '-z')]); } catch { console.log(`找不到 ${base}，全部跑`); want = Object.keys(GROUPS); }
  want = want.filter(g => !skip.includes(g)); console.log(want.length ? '要跑：' + want.map(g => GROUPS[g].name).join('、') : '没有碰到要另外测的地方');
  if (process.argv.includes('--list')) process.exit();
  const lost = [], done = new Set();
  for (const g of want) for (const [cmd, ...a] of GROUPS[g].run) {
    const key = [cmd, ...a].join(' '); if (done.has(key)) continue; done.add(key); console.log(`\n== ${GROUPS[g].name}：${key}`);
    if (spawnSync(cmd, a, { cwd: root, stdio: 'inherit', shell: process.platform === 'win32' }).status) { lost.push(GROUPS[g].name); break; }
  }
  if (lost.length) { console.error(`\n没过：${lost.join('、')}`); process.exit(1); }
}

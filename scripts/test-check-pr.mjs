// node scripts/test-check-pr.mjs   check-pr.mjs 自己的测试
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { title, commit, pull } from './check-pr.mjs';
const no = (r, w) => assert.ok(r.some(x => x.includes(w)), `应该提示“${w}”，实际是 ${JSON.stringify(r)}`);
assert.deepEqual(title('fix: 九龙的位置挪到珠江口'), []); no(title('fix: Update earth.json'), '中文'); assert.deepEqual(title('fix(data): 九龙的位置挪到珠江口'), []); assert.deepEqual(title('feat(site)!: 旧网址停用'), []); no(title('九龙的位置挪到珠江口'), '类型(范围)'); no(title('fix：九龙的位置挪到珠江口'), '英文冒号'); no(title('fix:九龙的位置挪到珠江口'), '空一格'); no(title('fixed: 九龙的位置挪到珠江口'), '“fixed”这个类型'); no(title('fix(earth): 九龙的位置挪到珠江口'), '“earth”这个范围'); no(title('chore: 更新 earth.json'), '笼统'); no(title('fix: 九龙挪了。'), '句号'); no(title('字'.repeat(61)), '60'); no(title(''), '空');
assert.deepEqual(commit('fix(data): 九龙的位置挪到珠江口\n\n正文写了在珠江口。\n'), []); assert.deepEqual(commit('Merge branch main'), []); assert.deepEqual(commit('fix(data): 九龙的位置挪到珠江口\n'), []); no(commit('fix(data): 九龙的位置挪到珠江口\n正文写了在珠江口。'), '空一行');
const body = (a, b) => `## 改了什么、为什么\n<!-- 提示 -->\n${a}\n\n## 验证\n<!-- 提示 -->\n${b}\n\n## 对照一遍\n- [ ] x\n`;
assert.deepEqual(pull('fix(data): 九龙的位置挪到珠江口', body('正文写了', '跑了 check').replaceAll('\n', '\r\n')), []); no(pull('fix(data): 九龙的位置挪到珠江口', body('', '跑了')), '改了什么'); no(pull('fix(data): 九龙的位置挪到珠江口', body('正文写了', '')), '验证'); no(pull('fix(data): 九龙的位置挪到珠江口', ''), '验证');
const blank = pull('fix(data): 九龙的位置挪到珠江口', fs.readFileSync(new URL('../.github/pull_request_template.md', import.meta.url), 'utf8')); assert.equal(blank.length, 2, '没填的模板应该提示两处');
console.log('check-pr 的测试通过');

// node scripts/test-check-pr.mjs   check-pr.mjs 自己的测试
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { title, commit, pull } from './check-pr.mjs';
const no = (r, w) => assert.ok(r.some(x => x.includes(w)), `应该提示“${w}”，实际是 ${JSON.stringify(r)}`);
assert.deepEqual(title('fix: move kowloon to pearl river estuary'), []); no(title('fix(data): 九龙的位置挪到珠江口'), '英文'); assert.deepEqual(title('fix(data): align 7.0.0 story data and add fate spoiler gates'), []); assert.deepEqual(title('feat(site)!: drop legacy URL redirect'), []); no(title('move kowloon to pearl river estuary'), '类型(范围)'); no(title('fix：move kowloon to pearl river estuary'), '英文冒号'); no(title('fix:move kowloon to pearl river estuary'), '空一格'); no(title('fixed: move kowloon to pearl river estuary'), '“fixed”这个类型'); no(title('fix(earth): move kowloon to pearl river estuary'), '“earth”这个范围'); no(title('chore: update earth.json'), '笼统'); no(title('fix: move kowloon.'), '句号'); no(title('fix: ' + 'a'.repeat(68)), '72'); no(title(''), '空');
assert.deepEqual(commit('fix(data): move kowloon to pearl river estuary\n\nExplain why it moved.\n'), []); assert.deepEqual(commit('Merge branch main'), []); assert.deepEqual(commit('fix(data): move kowloon to pearl river estuary\n'), []); no(commit('fix(data): move kowloon to pearl river estuary\nMissing blank line.'), '空一行');
const body = (a, b) => `## 改了什么、为什么\n<!-- 提示 -->\n${a}\n\n## 验证\n<!-- 提示 -->\n${b}\n\n## 对照一遍\n- [ ] x\n`;
assert.deepEqual(pull('fix(data): move kowloon to pearl river estuary', body('正文写了', '跑了 check').replaceAll('\n', '\r\n')), []); no(pull('fix(data): move kowloon to pearl river estuary', body('', '跑了')), '改了什么'); no(pull('fix(data): move kowloon to pearl river estuary', body('正文写了', '')), '验证'); no(pull('fix(data): move kowloon to pearl river estuary', ''), '验证');
const blank = pull('fix(data): move kowloon to pearl river estuary', fs.readFileSync(new URL('../.github/pull_request_template.md', import.meta.url), 'utf8')); assert.equal(blank.length, 2, '没填的模板应该提示两处');
console.log('check-pr 的测试通过');

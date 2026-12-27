// node scripts/test-updates.mjs   更新记录的检查对不对
import assert from 'node:assert/strict';
import { wrongs } from './updates.mjs';
const good = [{ day: '2026-12-28', fix: ['乙'] }, { day: '2026-12-27', add: ['甲'], change: ['群号 731668751'] }]; assert.deepEqual(wrongs(good), []); assert.deepEqual(wrongs([]), []);
for (const [u, t] of [[[good[1], good[0]], '新的放前面'], [[good[0], good[0]], '一天只写一条'], [[{ day: '2026-02-30', add: ['甲'] }], '日期'], [[{ day: '2026-12-27' }], '一行都没写'], [[{ day: '2026-12-27', add: [] }], '整个去掉'], [[{ day: '2026-12-27', new: ['甲'], add: ['甲'] }], '没有 new'], [[{ day: '2026-12-27', add: ['甲'.repeat(41)] }], '40'], [[{ day: '2026-12-27', add: ['甲。'] }], '句号'], [[{ day: '2026-12-27', add: ['合入 c582a9d'] }], '提交号'], [[{ day: '2026-12-27', add: ['改 map.mjs'] }], '文件名']]) assert.match(wrongs(u).join(), new RegExp(t), t);
console.log('更新记录的检查测试通过');

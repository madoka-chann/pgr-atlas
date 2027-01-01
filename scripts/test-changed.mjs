// node scripts/test-changed.mjs   改了什么就跑哪几组，挑得对不对
import assert from 'node:assert/strict';
import { pick, GROUPS } from './changed.mjs';
const all = Object.keys(GROUPS), has = (f, ...g) => { for (const k of g) assert(pick([f]).includes(k), `改了 ${f} 要跑“${GROUPS[k].name}”`); };
assert.deepEqual(pick([]), []); assert.deepEqual(pick(['README.md', 'docs/模型.md']), []);
assert.deepEqual(pick(['src/map/map.mjs']), ['open']); assert.deepEqual(pick(['public/data/earth.json']), ['open']); assert.deepEqual(pick(['server/votes.mjs']), ['votes']);
assert.deepEqual(pick(['package-lock.json']), all); assert.deepEqual(pick(['.github/workflows/check.yml']), all);
has('src/map/marks-text.mjs', 'votes', 'open'); has('scripts/model/take.mjs', 'model', 'upload'); has('src/shared/chat-rules.mjs', 'chat', 'open'); has('scripts/check-pr.mjs', 'upload'); has('scripts/credits.mjs', 'model', 'upload');
console.log('挑测试的检查通过');

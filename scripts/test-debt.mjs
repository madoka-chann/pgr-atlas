// node scripts/test-debt.mjs   旧问题“只许少不许多”算得对不对
import assert from 'node:assert/strict';
import { compare, fresh } from './debt.mjs';
const hit = (f, n) => Array.from({ length: n }, (_, i) => [f, i + 1, 'TS1: x']);
assert.deepEqual(compare({ 'a.mjs': 2 }, hit('a.mjs', 2), '问题'), { bad: [], next: { 'a.mjs': 2 } });
assert.deepEqual(compare({ 'a.mjs': 2 }, hit('a.mjs', 1), '问题'), { bad: [], next: { 'a.mjs': 1 } });
assert.deepEqual(compare({ 'a.mjs': 2 }, [], '问题'), { bad: [], next: {} });
{ const r = compare({ 'a.mjs': 2 }, hit('a.mjs', 3), '问题'); assert.equal(r.bad.length, 1); assert.deepEqual(r.next, { 'a.mjs': 2 }, '多出来的不会被记进去'); }
{ const r = compare({}, hit('b.ts', 1), '问题'); assert.match(r.bad[0], /一处都不能有/); assert.deepEqual(r.next, {}); }
assert.deepEqual(fresh(['src/a.mjs'], ['src/a.mjs', 'src/b.ts', 'src/c.css']), []); assert.match(fresh([], ['src/d.jsx'])[0], /写成 \.tsx/);
console.log('旧问题的检查测试通过');

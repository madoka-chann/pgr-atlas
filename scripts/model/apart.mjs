// 两层面贴在一起（水面和广场、地砖和路、坡上叠的两层壳），显卡分不出谁在前，镜头一动就抢着闪。
// 找出来，把小的那片朝它面对的方向挪两格（模型大小的一万多分之一，看不出来）。
// 新做的模型由 lm2.mjs 在写文件时直接挪好；已经有的不重写，挪多少记在 public/lm/apart.bin，网页读精细版时照着挪。
// 换过旧模型、或改了这里的算法，重算一遍：node scripts/model/apart.mjs
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { pathToFileURL } from 'node:url';
const CELL = 11, STEP = 2; // 格子边长 2048；一格是取整后的最小单位，两层各有半格误差，挪两格才分得开
// P 每点 4 个数，前三个是位置，直接改；返回挪了几片
export function apart(P, I) {
  let moved = 0; const n = I.length / 3, N = new Float32Array(n * 4), ax = new Int8Array(n).fill(-1), part = new Int32Array(n), first = new Int32Array(P.length / 4).fill(-1);
  const top = i => { while (part[i] !== i) i = part[i] = part[part[i]]; return i; };
  // 每个面的朝向、最平的那个轴；共用点又几乎同向的面算一片
  for (let i = 0; i < n; i++) { part[i] = i; const a = I[i * 3] * 4, b = I[i * 3 + 1] * 4, c = I[i * 3 + 2] * 4, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z); if (!l) continue;
    N[i * 4] = x / l; N[i * 4 + 1] = y / l; N[i * 4 + 2] = z / l; N[i * 4 + 3] = l; const X = Math.abs(x), Y = Math.abs(y), Z = Math.abs(z); ax[i] = Y >= X && Y >= Z ? 1 : X >= Z ? 0 : 2;
    for (let j = 0; j < 3; j++) { const p = I[i * 3 + j], q = first[p]; if (q < 0) first[p] = i; else if (ax[q] === ax[i] && N[q * 4] * N[i * 4] + N[q * 4 + 1] * N[i * 4 + 1] + N[q * 4 + 2] * N[i * 4 + 2] > .995) part[top(i)] = top(q); } }
  let size; const weigh = () => { size = new Float64Array(n); for (let i = 0; i < n; i++) size[top(i)] += N[i * 4 + 3]; }; weigh();
  const flat = (a, b, x, z) => { // 顺着轴看过去，两个三角形真的盖住了吗；只碰到边不算
    for (let s = 0; s < 2; s++) { const T = s ? b : a; for (let e = 0; e < 3; e++) { const p = I[T * 3 + e] * 4, q = I[T * 3 + (e + 1) % 3] * 4, nx = P[q + z] - P[p + z], nz = P[p + x] - P[q + x], l = Math.hypot(nx, nz); if (!l) return false; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
      for (let j = 0; j < 3; j++) { const m = I[a * 3 + j] * 4, k = I[b * 3 + j] * 4, d = P[m + x] * nx + P[m + z] * nz, f = P[k + x] * nx + P[k + z] * nz; if (d < a0) a0 = d; if (d > a1) a1 = d; if (f < b0) b0 = f; if (f > b1) b1 = f; } if (Math.min(a1, b1) - Math.max(a0, b0) < l * 3) return false; } } return true; };
  const close = (a, b) => { if (N[a * 4 + 3] > N[b * 4 + 3]) [a, b] = [b, a]; const o = I[b * 3] * 4; for (let j = 0; j < 3; j++) { const p = I[a * 3 + j] * 4; if (Math.abs((P[p] - P[o]) * N[b * 4] + (P[p + 1] - P[o + 1]) * N[b * 4 + 1] + (P[p + 2] - P[o + 2]) * N[b * 4 + 2]) > 1.2) return false; } return true; };
  // 一片自己折成两层的（台阶做了两遍又连在一起）：拆开重新连，叠着的两个面不许连回同一片
  const unfold = twin => { const bad = new Set([...twin.keys()].map(top)), mine = []; for (let i = 0; i < n; i++) if (ax[i] >= 0 && bad.has(top(i))) mine.push(i); const at = new Map(), foe = new Map(); for (const i of mine) part[i] = i; for (const [i, l] of twin) foe.set(i, l.slice());
    for (const i of mine) for (let j = 0; j < 3; j++) { const p = I[i * 3 + j], l = at.get(p); if (!l) { at.set(p, [i]); continue; } for (const q of l) { const a = top(i), b = top(q); if (a === b || N[q * 4] * N[i * 4] + N[q * 4 + 1] * N[i * 4 + 1] + N[q * 4 + 2] * N[i * 4 + 2] <= .995) continue; const fa = foe.get(a) || [], fb = foe.get(b) || []; if (fa.some(t => top(t) === b) || fb.some(t => top(t) === a)) continue; part[a] = b; if (fa.length) foe.set(b, fb.concat(fa)); } l.push(i); } weigh(); };
  const lo = new Int16Array(n), hi = new Int16Array(n); let hot = null; // 挪完可能又碰上别的面，再看两遍，只看动过的
  for (let round = 0; round < 4 && (!hot || hot.size); round++) { const box = new Map(), hit = new Map(), twin = new Map();
    for (let i = 0; i < n; i++) { const y = ax[i]; if (y < 0) continue; const x = (y + 1) % 3, z = (y + 2) % 3, a = I[i * 3] * 4, b = I[i * 3 + 1] * 4, c = I[i * 3 + 2] * 4, f = v => (v + 32768) >> CELL; lo[i] = Math.min(P[a + y], P[b + y], P[c + y]); hi[i] = Math.max(P[a + y], P[b + y], P[c + y]);
      const x1 = f(Math.max(P[a + x], P[b + x], P[c + x])), z0 = f(Math.min(P[a + z], P[b + z], P[c + z])), z1 = f(Math.max(P[a + z], P[b + z], P[c + z])); for (let u = f(Math.min(P[a + x], P[b + x], P[c + x])); u <= x1; u++) for (let v = z0; v <= z1; v++) { const k = (y * 32 + u) * 32 + v, l = box.get(k); if (l) l.push(i); else box.set(k, [i]); } }
    for (const L of box.values()) { L.sort((a, b) => lo[a] - lo[b]);
      for (let i = 0; i < L.length; i++) { const a = L[i], pa = top(a), y = ax[a];
        for (let j = i + 1; j < L.length; j++) { const b = L[j]; if (lo[b] > hi[a] + 2) break; if (Math.abs(N[a * 4] * N[b * 4] + N[a * 4 + 1] * N[b * 4 + 1] + N[a * 4 + 2] * N[b * 4 + 2]) < .995) continue; const pb = top(b); if (pa === pb && round || hot && !hot.has(pa) && !hot.has(pb) || !close(a, b) || hit.get(pa)?.has(pb) || !flat(a, b, (y + 1) % 3, (y + 2) % 3)) continue; if (pa === pb) { for (const [m, o] of [[a, b], [b, a]]) { const w = twin.get(m); if (w) w.push(o); else twin.set(m, [o]); } continue; }
          for (const [m, o] of [[pa, pb], [pb, pa]]) { const w = hit.get(m); if (w) w.add(o); else hit.set(m, new Set([o])); } } } }
    if (twin.size) { unfold(twin); hot = null; continue; } // 拆完从头再找
    const lv = new Map(); for (const m of [...hit.keys()].sort((a, b) => size[b] - size[a] || a - b)) { let l = 0; for (const o of hit.get(m)) if (lv.has(o)) l = Math.max(l, lv.get(o) + 1); lv.set(m, Math.min(l, 3)); } // 大的在下，小的一层层往上，最多三层
    hot = new Set(); const done = new Set(); for (let i = 0; i < n; i++) { const l = ax[i] < 0 ? 0 : lv.get(top(i)); if (!l) continue; hot.add(top(i)); for (let j = 0; j < 3; j++) { const p = I[i * 3 + j]; if (done.has(p)) continue; done.add(p); const q = p * 4 + ax[i]; P[q] = Math.max(-32767, Math.min(32767, P[q] + (N[i * 4 + ax[i]] > 0 ? l : -l) * STEP)); } } moved += hot.size; }
  return moved;
}
// apart.bin：4 个字节写明 JSON 有多长，JSON 里每座是 [从哪开始, 多长, 有几个点]，后面每座一段 deflate。一段里是一串变长整数，两个一组：(隔几个点) * 3 + 哪个轴，挪几格（单数是往回）
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { LM, readLm2 } = await import('./common.mjs'), at = {}, body = []; let off = 0, n = 0;
  for (const id of fs.readdirSync(LM).filter(f => f.endsWith('.lm2')).map(f => f.slice(0, -4)).sort()) { const m = readLm2(path.join(LM, id + '.lm2')), P = m.pos.slice(); if (!apart(P, m.ix)) continue;
    const out = [], put = v => { while (v > 127) { out.push(v & 127 | 128); v >>>= 7; } out.push(v); }; let last = 0; for (let i = 0; i < m.h.n; i++) for (let a = 0; a < 3; a++) { const d = P[i * 4 + a] - m.pos[i * 4 + a]; if (d) { put((i - last) * 3 + a); put(d > 0 ? d * 2 : 1 - d * 2); last = i; } }
    const z = zlib.deflateRawSync(Buffer.from(out), { level: 9 }); at[id] = [off, z.length, m.h.n]; off += z.length; body.push(z); n++; }
  const j = Buffer.from(JSON.stringify(at)), h = Buffer.alloc(4); h.writeUInt32LE(j.length); fs.writeFileSync(path.join(LM, 'apart.bin'), Buffer.concat([h, j, ...body])); console.log(`${n} 座有贴在一起的面，apart.bin ${off + j.length >> 10} KB`);
}

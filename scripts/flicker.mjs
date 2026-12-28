// 给关卡打分：转视角时画面闪不闪。改了 src/level 里怎么画、或换了关卡文件以后，用它抽查；不在每次必跑的检查里。
//   node scripts/flicker.mjs [--far] [--size=390x844] [--levels=school,casino] [--part=1/3] [--port=4275] [--url=http://127.0.0.1:4173]
// 不写 --levels 就量全部 188 关，约 20 分钟；--part=1/3 只量三分之一，可以同时开两三个，端口写不一样的。
// 已经开着预览（node scripts/serve.mjs）就用 --url 指过去，不再另做一份，省 450 MB 硬盘。
// 量法：时间停住，只转镜头，跟着同一个方向看它的亮度跳不跳。每关在落地点转一整圈（8 个朝向），再在场地边上和高处各看两眼。
// 第一个数是最闪的 1% 平均跳多少级（满分 255 级），第二个是跳得明显的地方占画面多少。正常的关第一个数在 0.5 到 3；超过 4 会在最后列出来。
// --far 改量远处：在场地边上、高处共 16 个位置往远看，不开抗锯齿，镜头只挪 0.1 毫米。画面本来不该变，变了的点就是两层面离远了分不清前后、在抢着显示。
// 报每百万个点里有几个在抢，正常几十到几百（树叶边、栏杆边），超过 2000 会列出来。2026 年 12 月就是只在落地点转镜头，才漏了远处。
// 闪得厉害多半是两份模型叠在同一处，或者深度正好相等，不是抗锯齿不够：轮流出现的场景全画了（一处只留一套）、同一块模型放了两份、天空的深度离 1 太近、细线条的特效贴图没有缩略图。
// 2026-12-28 全部 188 关里剩三关超过 4：塞万提斯的艺术馆、沙漠上的圆盘、最底层的培养大厅。需要先 npm install --no-save playwright
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const arg = (k, d) => process.argv.find(a => a.startsWith(`--${k}=`))?.slice(k.length + 3) ?? d, root = path.resolve(import.meta.dirname, '..'), port = arg('port', 4275);
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url)('playwright');
const LEVELS = JSON.parse(fs.readFileSync(root + '/public/data/levels.json')), [part, parts] = arg('part', '1/1').split('/').map(Number), seen = new Set();
const ids = arg('levels')?.split(',') || Object.keys(LEVELS).filter(k => !seen.has(LEVELS[k].scene) && seen.add(LEVELS[k].scene)).filter((_, i) => i % parts === part - 1);

// 在网页里跑：在一个位置转 8 帧，返回 [最闪的 1%, 跳得明显的占百分之几]
const measure = ({ l, W, H, N, WARM }) => {
  const lv = window.lv, P = lv.post, cam = lv.cam, gl = lv.gl, { V: Vec, Q: Quat, M: Mat, RT } = X, up = new Vec(0, 1, 0), out = {}, U = P.fin.uniforms;
  const mid = new Vec(l.c[0], l.eye[1], l.c[1]), high = l.top - l.eye[1], aim = (from, to) => new Quat().setFromRotationMatrix(new Mat().lookAt(from, to, up)), turn = a => new Quat().setFromAxisAngle(up, a), spots = [];
  for (let k = 0; k < 8; k++) { const e = new Vec(...l.eye); spots.push(['转 ' + k * 45 + '°', e, aim(e, new Vec(...l.look)).premultiply(turn(k * Math.PI / 4))]); }
  for (const [name, k, y] of [['边上一', 0, Math.min(6, high * .3)], ['边上二', 1, Math.min(6, high * .3)], ['边上三', 2, Math.min(6, high * .3)], ['高处', 1, high * .8]]) { const a = k * Math.PI / 2 + .4, e = new Vec(l.c[0] + Math.cos(a) * l.r * .92, l.eye[1] + y, l.c[1] + Math.sin(a) * l.r * .92); spots.push([name, e, aim(e, mid)]); }
  cam.fov = 55; cam.aspect = W / H; cam.view = null; cam.near = .2; cam.far = 6000; lv.time = 5; U.alone.value = 1; P.set('taa', .16); P.size(W, H, W, H);
  const t = Math.tan(cam.fov * Math.PI / 360), step = 5.37 / (H / 2 / t), rt = new RT(W, H, { depthBuffer: false }), px = new Uint8Array(W * H * 4); P.out = rt;
  // 3×3 平均，再在两个像素之间按比例取
  const sample = (L, x, y) => { const x0 = Math.floor(x), y0 = Math.floor(y), u = x - x0, v = y - y0, at = (a, b) => { let s = 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) s += L[(b + j) * W + a + i]; return s / 9; }; return (at(x0, y0) * (1 - u) + at(x0 + 1, y0) * u) * (1 - v) + (at(x0, y0 + 1) * (1 - u) + at(x0 + 1, y0 + 1) * u) * v; };
  for (const [name, eye, q0] of spots) {
    const frames = []; P.taa.reset(); cam.position.copy(eye); cam.updateMatrixWorld(true); lv.look?.step(cam.position); lv.fogD.value = lv.noFogD ?? lv.fogD.value; lv.fogT.value = lv.noFogH ?? lv.fogT.value;
    for (let i = -WARM; i < N; i++) { cam.quaternion.copy(turn((i - N / 2) * step)).multiply(q0); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); lv.render(cam, 1, 0); if (i < 0) continue; gl.readRenderTargetPixels(rt, 0, 0, W, H, px); const L = new Float32Array(W * H); for (let j = 0; j < L.length; j++) L[j] = px[j * 4] * .299 + px[j * 4 + 1] * .587 + px[j * 4 + 2] * .114; frames.push([L, cam.quaternion.clone().invert()]); }
    const all = [], d = new Vec(), c = new Vec();
    for (let Y = 6; Y < H - 6; Y += 4) next: for (let x = 6; x < W - 6; x += 4) { d.set(((x + .5) / W * 2 - 1) * t * W / H, ((Y + .5) / H * 2 - 1) * t, -1).applyQuaternion(q0); const s = []; for (const [L, q] of frames) { c.copy(d).applyQuaternion(q); const a = (-c.x / c.z / t / (W / H) + 1) / 2 * W - .5, b = (-c.y / c.z / t + 1) / 2 * H - .5; if (a < 3 || b < 3 || a > W - 4 || b > H - 4) continue next; s.push(sample(L, a, b)); } let e = 0; for (let i = 1; i < N - 1; i++) e += Math.abs(s[i] - (s[i - 1] + s[i + 1]) / 2); all.push(e / (N - 2)); }
    all.sort((a, b) => a - b); out[name] = [all[Math.floor(all.length * .99)], all.filter(v => v > 4).length / all.length * 100]; }
  P.out = null; rt.dispose(); return out; };

// 远处：同一个位置看四次，只挪 0.1 毫米
const distant = ({ l, W, H }) => {
  const lv = window.lv, P = lv.post, cam = lv.cam, gl = lv.gl, { V: Vec, M: Mat, RT } = X, up = new Vec(0, 1, 0), mid = new Vec(l.c[0], l.eye[1], l.c[1]), high = l.top - l.eye[1], out = {}, rt = new RT(W, H, { depthBuffer: false }), spots = [];
  for (const [name, k] of [['低', .12], ['高', .85]]) for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + .4; spots.push([name + i * 60 + '°', new Vec(l.c[0] + Math.cos(a) * l.r * .92, l.eye[1] + high * k, l.c[1] + Math.sin(a) * l.r * .92), mid]); }
  for (let i = 0; i < 4; i++) { const e = new Vec(l.c[0], l.eye[1] + high * .6, l.c[1]), a = i * Math.PI / 2; spots.push(['中间往外' + i * 90 + '°', e, new Vec(e.x + Math.cos(a) * 50, e.y - 12, e.z + Math.sin(a) * 50)]); }
  cam.fov = 60; cam.aspect = W / H; cam.view = null; cam.near = .17; cam.far = Math.max(1200, lv.reach * 2.5 + 100); cam.updateProjectionMatrix(); lv.time = 5; P.fin.uniforms.alone.value = 1; P.set('none', 0); P.size(W, H, W, H); P.out = rt;
  for (const [name, eye, to] of spots) { const shots = []; cam.quaternion.setFromRotationMatrix(new Mat().lookAt(eye, to, up)); for (const d of [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]]) { cam.position.copy(eye).addScaledVector(new Vec(...d), 1e-4); cam.updateMatrixWorld(true); if (!shots.length) { lv.look?.step(eye); lv.fogD.value = lv.noFogD ?? lv.fogD.value; lv.fogT.value = lv.noFogH ?? lv.fogT.value; lv.render(cam, 1, 0); } lv.render(cam, 1, 0); const px = new Uint8Array(W * H * 4); gl.readRenderTargetPixels(rt, 0, 0, W, H, px); shots.push(px); }
    let n = 0; for (let i = 0; i < W * H * 4; i += 4) { let d = 0; for (let k = 1; k < 4; k++) for (let a = 0; a < 3; a++) d = Math.max(d, Math.abs(shots[0][i + a] - shots[k][i + a])); if (d > 14) n++; } out[name] = Math.round(n / W / H * 1e6); }
  P.out = null; rt.dispose(); return out; };

const far = process.argv.includes('--far'), [W, H] = arg('size', '1280x720').split('x').map(Number), url = arg('url', `http://127.0.0.1:${port}`), srv = !arg('url') && spawn(process.execPath, [root + '/scripts/serve.mjs', '--port=' + port], { cwd: root, stdio: ['ignore', 'pipe', 'inherit'] }); if (srv) await new Promise((r, no) => { srv.stdout.once('data', r); srv.once('exit', () => no(Error('预览没开起来'))); });
const b = await chromium.launch({ channel: 'msedge', args: ['--mute-audio', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }), bad = [];
try {
  const p = await (await b.newContext({ viewport: { width: 640, height: 360 } })).newPage(); await p.addInitScript(() => { localStorage.setItem('pgr-level-guide-pc', 'lock'); localStorage.setItem('pgr-map-tour', '1'); sessionStorage.setItem('pgr-map-news', '1'); });
  // 从正式页面进一关，借它的关卡类，后面直接载入别的关
  await p.goto(url + '/map/#in-kowloon'); await p.waitForFunction(() => window.dive?.S?.walk, null, { timeout: 90000 });
  await p.evaluate(() => { const l = dive.level, c = l.cam; window.X = { C: l.constructor, gl: l.gl, tex: l.texBase, worker: l.worker, url: l.url, V: c.position.constructor, Q: c.quaternion.constructor, M: c.matrix.constructor, RT: l.post.rt.constructor }; dive.draw = () => false; });
  for (const id of ids) { const l = LEVELS[id]; if (!l) { console.log(id, '没有这一关'); process.exitCode = 1; continue; }
    try { await p.evaluate(async l => { window.lv?.dispose(); window.lv = new X.C(X.gl, { url: X.url.replace(/l\/[^/]+$/, `l/${l.scene}.${l.v}.lvl`), tex: X.tex, worker: X.worker, small: false, mid: l.mid }); await lv.load(); }, l);
      if (far) { const [where, n] = Object.entries(await p.evaluate(distant, { l, W, H })).sort((a, b) => b[1] - a[1])[0]; if (n > 2000) bad.push(id); console.log(id.padEnd(22), String(n).padStart(6), where); continue; }
      const r = await p.evaluate(measure, { l, W, H, N: 8, WARM: 10 }), [where, [worst, wide]] = Object.entries(r).sort((a, b) => b[1][0] - a[1][0])[0]; if (worst > 4) bad.push(id); console.log(id.padEnd(22), worst.toFixed(2).padStart(6), wide.toFixed(2).padStart(6) + '%', where);
    } catch (e) { console.log(id, '没量成', e.message.slice(0, 200)); process.exitCode = 1; } }
  console.log(bad.length ? `超过 ${far ? 2000 : 4} 的有 ${bad.length} 关：${bad.join('、')}` : `没有超过 ${far ? 2000 : 4} 的`);
} finally { await b.close(); if (srv) srv.kill(); }

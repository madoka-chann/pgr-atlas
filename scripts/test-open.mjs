// node scripts/test-open.mjs [--dist=dist] [--shots=目录]   发布前把做好的网站真的打开一遍，打不开就不发布。大约半分钟。
// 只看三件事：网页开得起来、脚本没报错、自己的文件没缺。不比画面：GitHub 的机器没有显卡，画面和手感还是在自己电脑上用 test-browser.mjs 测。
// 外面的地址一律拦下，不会连到投票、聊天和关卡网站。用电脑上装好的 Chrome，换别的设 BROWSER_CHANNEL，例如 msedge；设成空的用 Playwright 自带的。
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { chromium } from 'playwright';
const arg = (k, d) => process.argv.find(a => a.startsWith(`--${k}=`))?.slice(k.length + 3) ?? d;
const root = path.resolve(import.meta.dirname, '..'), dist = path.resolve(root, arg('dist', 'dist')), shots = arg('shots', '');
if (!fs.existsSync(path.join(dist, 'index.html'))) { console.error(`${dist} 里没有做好的网站，先跑 npm run build`); process.exit(1); }
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  let file = path.join(dist, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!file.startsWith(dist)) { res.writeHead(403); return res.end(); }
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' }); fs.createReadStream(file).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const home = `http://127.0.0.1:${server.address().port}/`;

const PC = { viewport: { width: 1280, height: 720 } }, PHONE = { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true };
// 每一种入口至少一页：首页、地图、资料页、收模型；手机和别的语言各一页
const PAGES = [['首页', '', PC], ['地图', 'map/', PC], ['手机上的地图', 'map/', PHONE], ['英文地图', 'en/map/', PC], ['人物', 'people/', PC], ['关系图', 'kin/', PC], ['上传模型', 'swap/', PC]];
const browser = await chromium.launch({ channel: (process.env.BROWSER_CHANNEL ?? 'chrome') || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--mute-audio'] });
async function open([name, at, size]) {
  const bad = [], t = Date.now(), c = await browser.newContext({ locale: 'zh-CN', ...size }), p = await c.newPage();
  await p.route(u => !u.href.startsWith(home) && /^https?:/.test(u.protocol), r => r.abort());
  p.on('pageerror', e => bad.push('脚本报错：' + e.message));
  p.on('response', r => { if (r.status() >= 400) bad.push(`${r.status()} ${r.url().slice(home.length)}`); });
  try {
    await p.goto(home + at, { timeout: 30000 });
    await p.waitForSelector('html[data-ready]', { state: 'attached', timeout: 45000 });
    await p.waitForTimeout(1500); // 开好以后马上会跑的那一些，也看有没有报错
    if (shots) { fs.mkdirSync(shots, { recursive: true }); await p.screenshot({ path: path.join(shots, name + '.png'), timeout: 30000 }).catch(() => console.log(`${name} 没拍成`)); }
  } catch (e) { bad.push(e.message.split('\n')[0]); }
  await c.close(); console.log(`${bad.length ? '✗' : '✓'} ${name}，${((Date.now() - t) / 1000).toFixed(1)} 秒`); for (const b of bad.slice(0, 5)) console.log('   ' + b);
  return bad.length;
}
let lost = 0; for (const page of PAGES) lost += await open(page) ? 1 : 0;
await browser.close(); server.close(); console.log(lost ? `${lost} 页有问题，先不要发布` : `${PAGES.length} 页都打得开`); process.exit(lost ? 1 : 0);

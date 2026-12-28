// node scripts/levels.mjs   上线前核对：levels.json 里要用的每一关，关卡网站上都已经有了，而且是同一个版本。
// “走进去看”用的整关模型有几百兆，放在单独的仓库 pgr-story-levels，由它自己的网页发布。要换地方只改下面这一行。
// 加关卡先把文件推到那个仓库，能下载了再合并这边的 levels.json。每关打包整个场景，不裁；只去掉会闪的重复件、一开始就关着的、没有材质的，和 Sceneice00102 天上露切口的一块。
// 引擎自带的方块、平面不在关卡资源包里，在客户端的 unity default resources 里，导出时要另外取。
// 落地点取自游戏的出生点：关卡名 → Share/Fuben/Stage → Share/Fight/Map/Map → Map/Terrain → Map/Info/<场景>/Position；新场景在 Share/Fight/Map3D/MapInfo。
//   Position 的数除以 100 再乘 1.5625 是米，MapInfo 的直接是米，x 都取反，(0, 0) 是空的。整个挪过位置的场景先加上 Map/Info/<场景>/Size 的 OffsetX、OffsetY 再取反。
//   空中花园能走动的两处在 Share/StatusSyncFight/Level/Level。换算是比出来的：140 关的点有 98% 落在行走面上。
//   207 处都用玩家第一次能操作时站的地方：有的关一开场就把人挪走，看 Share/Fight/Behavior 里的 PrefixRoot 和 DoSetPosition，打到一半才挪的不算。
//   站在哪一层看场景的行走面（第 8 层碰撞），不能只看模型。选关先找同名的，再找主线、剧情，最后才用测试关；同名那关站的是看不见的地板、或者关在屋里的，用后一个。
import fs from 'node:fs';
import path from 'node:path';
export const LEVELS = 'https://gray-raven-fan-club.github.io/pgr-story-levels/';
if (process.argv[1] === import.meta.filename) {
  const L = JSON.parse(fs.readFileSync(path.resolve(import.meta.dirname, '../public/data/levels.json'), 'utf8')); let list;
  for (let k = 0; ; k++) { try { const r = await fetch(LEVELS + 'list.json?t=' + Date.now()); if (!r.ok) throw Error(`${r.status} ${LEVELS}list.json`); list = await r.json(); break; } catch (e) { if (k >= 3) throw e; console.log('重试', e.message); await new Promise(r => setTimeout(r, 2000 * 3 ** k)); } }
  const lost = [...new Set(Object.values(L).filter(l => list.l[l.scene] !== l.v).map(l => `${l.scene}.${l.v}`))];
  // 光的数据里另外用到的反射球和调色表也要在
  const looks = JSON.parse(fs.readFileSync(path.resolve(import.meta.dirname, '../public/data/looks.json'), 'utf8')); for (const id of [...Object.keys(looks._c), ...looks._t]) { const r = await fetch(`${LEVELS}t/${id}.avif`, { method: 'HEAD' }); if (!r.ok) lost.push(`t/${id}.avif`); }
  if (lost.length) { console.error(`关卡网站上还没有：${lost.join('、')}\n先把关卡文件推到 pgr-story-levels，等网址能下载了再合并这边`); process.exit(1); }
  console.log(`${new Set(Object.values(L).map(l => l.scene)).size} 关都在 ${LEVELS}`);
}

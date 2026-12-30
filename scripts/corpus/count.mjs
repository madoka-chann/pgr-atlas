// node scripts/corpus/count.mjs [--db <资料库文件或版本号>] [--dry]
// 从本地剧情资料库全量重算 public/data/count.json（人物台词/字数/出场章、主线字数、地点、同场 pairs）。
import fs from 'node:fs';
import path from 'node:path';
import { arg, open, root, which } from './lib.mjs';

const readJson = rel => JSON.parse(fs.readFileSync(path.join(root, rel), 'utf8'));
const charsOf = s => (String(s || '').match(/[\p{L}\p{N}]/gu) || []).length;
const cleanWho = s => String(s || '').trim().replace(/^[“”"']+|["'“”]+$/g, '').trim();

// 明显不是具体人物的说话人标签（不含在 people.json 里登记过的名字）
const GENERIC = /^(?:选项|旁白|系统|广播|通讯|画外音|众人|人群|群众|市民|民众|村民|居民|士兵|警卫|守卫|保安|军官|研究员|工作人员|医生|护士|记者|主持人|店员|老板|服务员|司机|水手|船员|飞行员|构造体|感染体|升格者|机械体|无人机|仿生人|机器人|拾荒者|流民|难民|黑野成员|清道夫|调查员|执行者|指挥官|灰鸦指挥官|【kuroname】|老人|老者|老妇|男人|女人|男子|女子|青年|少年|少女|小孩|孩子|男孩|女孩|父亲|母亲|爸爸|妈妈|哥哥|姐姐|弟弟|妹妹|未知|神秘人|黑衣人|白衣人|声音|低语|回声|高位权限)$/i;
const isGeneric = (w, knownNames) => {
  if (!w || /^[\s\p{P}\p{S}]+$/u.test(w)) return true;
  if (knownNames.has(w)) return false;
  if (/[？?]$/.test(w) || /[A-Z0-9甲乙丙丁]$/.test(w) && w.length <= 5) return true;
  return GENERIC.test(w);
};

export async function buildCount(dbFile) {
  const story = readJson('public/data/story.json');
  const route = readJson('public/data/route.json');
  const peopleJson = readJson('public/data/people.json');
  const earth = readJson('public/data/earth.json');
  const other = readJson('public/data/other.json');

  const nodeOrder = new Map(story.nodes.map((n, i) => [n.id, i]));
  const knownNames = new Set(
    peopleJson.people.flatMap(p => [p.name, ...(p.aka || []), ...(p.later || []).flatMap(l => l.aka || [])])
  );
  // 已录入译名表的非建档说话人（count.json 的名字没有独立词表，需在四语译名表里有译文）
  const translated = new Set(
    fs.readFileSync(path.join(root, 'docs/英文译名.md'), 'utf8')
      .split('\n')
      .map(l => /^\|\s*([^|]+?)\s*\|/.exec(l)?.[1])
      .filter(Boolean)
  );

  const db = await open(dbFile);
  const rows = db.prepare(
    `select l.doc, d.node, l.who, l.text
     from lines l join docs d on d.doc = l.doc
     where d.kind in ('movie', 'drama') and d.node is not null and l.n is not null`
  ).all();
  db.close();

  const nodeChars = new Map();
  const speakerStats = new Map(); // name -> { lines, chars, ch: Set }
  const docSpeakers = new Map();  // doc -> { node, counts: Map<name, lines> }

  for (const r of rows) {
    if (!nodeOrder.has(r.node)) continue;
    const c = charsOf(r.text);
    nodeChars.set(r.node, (nodeChars.get(r.node) || 0) + c);

    const who = cleanWho(r.who);
    if (isGeneric(who, knownNames)) continue;

    let st = speakerStats.get(who);
    if (!st) speakerStats.set(who, st = { lines: 0, chars: 0, ch: new Set() });
    st.lines++;
    st.chars += c;
    st.ch.add(r.node);

    let ds = docSpeakers.get(r.doc);
    if (!ds) docSpeakers.set(r.doc, ds = { node: r.node, counts: new Map() });
    ds.counts.set(who, (ds.counts.get(who) || 0) + 1);
  }

  // 人物：在 people.json 里建档的（有台词即收），或已在译名表里且台词 >= 100 句的说话人
  const keepNames = new Set();
  const people = [];
  for (const [name, st] of speakerStats) {
    if (knownNames.has(name) || (st.lines >= 100 && translated.has(name))) {
      keepNames.add(name);
      people.push({
        name,
        lines: st.lines,
        chars: st.chars,
        ch: [...st.ch].sort((a, b) => nodeOrder.get(a) - nodeOrder.get(b)),
      });
    }
  }
  people.sort((a, b) => b.chars - a.chars || b.lines - a.lines || (a.name < b.name ? -1 : 1));

  // 主线各章字数
  const main = route.map(r => ({ id: r.id, chars: nodeChars.get(r.id) || 0 }));

  // 地点：earth + other（排除大洲/经济体 region），统计主线途经章节与事件
  const chByPlace = new Map();
  for (const r of route) {
    const seen = new Set();
    for (const g of r.groups || []) {
      for (const s of g.stops || []) {
        const pid = typeof s === 'string' ? s : s.id;
        if (pid && !seen.has(pid)) {
          seen.add(pid);
          let arr = chByPlace.get(pid);
          if (!arr) chByPlace.set(pid, arr = []);
          arr.push(r.id);
        }
      }
    }
  }
  const evByPlace = new Map();
  for (const e of story.events || []) {
    for (const pid of e.places || []) {
      let arr = evByPlace.get(pid);
      if (!arr) evByPlace.set(pid, arr = []);
      arr.push(e.id);
    }
  }
  const places = [...earth, ...other]
    .filter(p => p.map !== 'region')
    .map(p => ({ id: p.id, name: p.name, ch: chByPlace.get(p.id) || [], ev: evByPlace.get(p.id) || [] }))
    .filter(p => p.ch.length + p.ev.length >= 2);

  // 同场 pairs：同一份剧本（doc）里两人都至少说过 2 句台词，算同场 1 次
  const pairMap = new Map(); // "a\0b" -> { a, b, n, byNode: Map<node, count> }
  for (const { node, counts } of docSpeakers.values()) {
    const active = [];
    for (const [name, cnt] of counts) {
      if (cnt >= 2 && keepNames.has(name)) active.push(name);
    }
    if (active.length < 2) continue;
    active.sort();
    for (let i = 0; i < active.length; i++) {
      for (let j = i + 1; j < active.length; j++) {
        const a = active[i], b = active[j], k = a + '\0' + b;
        let rec = pairMap.get(k);
        if (!rec) pairMap.set(k, rec = { a, b, n: 0, byNode: new Map() });
        rec.n++;
        rec.byNode.set(node, (rec.byNode.get(node) || 0) + 1);
      }
    }
  }

  const pairs = [];
  for (const { a, b, n, byNode } of pairMap.values()) {
    let first = null, firstOrd = Infinity;
    let most = null, mostCnt = -1, mostOrd = Infinity;
    for (const [node, cnt] of byNode) {
      const ord = nodeOrder.get(node);
      if (ord < firstOrd) { firstOrd = ord; first = node; }
      if (cnt > mostCnt || (cnt === mostCnt && ord < mostOrd)) { mostCnt = cnt; mostOrd = ord; most = node; }
    }
    pairs.push([a, b, n, first, most]);
  }
  pairs.sort((x, y) => y[2] - x[2] || nodeOrder.get(x[3]) - nodeOrder.get(y[3]) || (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : x[1] < y[1] ? -1 : 1));

  return { people, main, places, pairs };
}

export function formatCount(data) {
  const block = (key, arr) => `"${key}": [\n${arr.map(x => JSON.stringify(x)).join(',\n')}\n]`;
  return `{\n${block('people', data.people)},\n${block('main', data.main)},\n${block('places', data.places)},\n${block('pairs', data.pairs)}\n}\n`;
}

if (process.argv[1] === import.meta.filename) {
  const dbFile = which(arg('db'));
  const dry = process.argv.includes('--dry');
  const data = await buildCount(dbFile);
  const out = path.join(root, 'public/data/count.json');
  if (!dry) fs.writeFileSync(out, formatCount(data), 'utf8');
  console.log(`${dry ? '[dry] ' : ''}count.json：人物 ${data.people.length}，主线 ${data.main.length} 章，地点 ${data.places.length}，同场 ${data.pairs.length} 对（来源：${path.basename(dbFile)}）`);
}

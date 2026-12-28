// 聊天室的收发和状态，不管样子。聊天室是 Ergo（server/chat/），用 irc-framework 连。样子在 chat-box.jsx。
// get() 拿现在的状态，每次变都是一个新的对象；on(f) 在变的时候叫一声，返回的函数用来取消。
import './chat-env.mjs'; import IRC from 'irc-framework/dist/browser/static/browser.js';
import { tr, num } from './lang.mjs';
import { ROOM, KEEPER, NAME, neat, nameOf, wrong } from './chat-rules.mjs';

const WAIT = 8000; // 一步等这么久没动静就算没连上。国内到聊天室大约十次有一次握手会卡死，不会自己断，换一条连接多半就好
const KEY = 'pgr-map-chat-name', PAGE = 40, MOST = 400, CAPS = ['draft/message-redaction', 'draft/chathistory'];
const low = s => s.toLowerCase(), raw = s => ({ toString: () => s }); // raw：名字是人起的，不拿去查译文
const keepName = n => { try { localStorage.setItem(KEY, n); } catch { /* 每次换一个 */ } return n; };
const guest = () => nameOf(tr('指挥官')) + (1000 + Math.floor(Math.random() * 9000));
const own = () => { let n = ''; try { n = nameOf(localStorage.getItem(KEY) || ''); } catch { /* 同上 */ } return n || keepName(guest()); };

export function enter({ news }) {
  // list：{ id, who, host, text, t, mine }，早的在前。link：wait 正在连，on 连上了，off 断了等着重连，out 被请出去了
  let now = { link: 'wait', name: own(), boss: false, more: false, count: '', note: null, list: [] }; const run = new Set();
  const set = part => { now = { ...now, ...part }; for (const f of run) f(); };
  let noteT; const note = (text, { stay = false, retry = false } = {}) => { clearTimeout(noteT); set({ note: text ? { text: tr(text), retry } : null }); if (text && !stay) noteT = setTimeout(() => set({ note: null }), 5000); };

  // 收到的话
  const take = e => ({ id: e.tags.msgid, who: e.nick, host: e.hostname, text: neat(e.message, 400), t: +e.time || Date.now(), mine: low(e.nick) === low(now.name) });
  const join = (list, add) => { const have = new Set(list.map(m => m.id)), out = [...list]; for (const m of add) if (m.id && m.text && m.who !== 'HistServ' /* 聊天室自己记的“谁来了、谁改了设置” */ && !have.has(m.id)) { have.add(m.id); out.push(m); } return out.sort((a, b) => a.t - b.t); };

  // 连接
  const c = new IRC.Client(), at = new URL(CHAT, location); c.requestCap(CAPS);
  const old = new Map(); // 历史记录是成批来的，收齐了一起放
  let tries = 0, timer, late, fresh = 0, asking = '', kicked = false;
  const hush = () => { const t = c.connection.transport; t?.removeAllListeners(); if (t?.socket) { const s = t.socket; s.onopen = s.onmessage = s.onerror = s.onclose = null; s.close(); } c.connection.connected = false; }; // 卡住的连接不等它自己断，直接扔掉
  const watch = ms => { clearTimeout(late); late = setTimeout(() => { hush(); lost(); }, ms); };
  const connect = () => { clearTimeout(timer); hush(); set({ link: 'wait' }); watch(WAIT); if (!tries) note('正在连上聊天室…', { stay: true });
    c.connect({ host: at.hostname, port: at.port || (at.protocol === 'https:' ? 443 : 80), tls: at.protocol === 'https:', path: at.pathname, nick: now.name, username: 'web', gecos: 'web', enable_echomessage: true, auto_reconnect: false, version: '' }); };
  const lost = () => { clearTimeout(late); clearTimeout(timer); old.clear(); asking = ''; set({ count: '' });
    if (kicked) { kicked = false; set({ link: 'out' }); return note('你被请出去了，暂时进不来', { stay: true }); }
    set({ link: 'off' }); tries++; note(tries < 3 ? '断开了，正在重新连…' : '还是连不上，会一直重试。换个网络可能会好', { stay: true, retry: true });
    timer = setTimeout(connect, Math.min(3e4, 500 * 2 ** Math.min(tries, 6)) + Math.random() * 1000); };
  const howMany = () => { if (now.link === 'on') c.raw('LIST', ROOM); };

  c.on('raw', e => { if (!e.from_server) return; fresh = Date.now(); if (now.link === 'wait') watch(WAIT); else clearTimeout(late); });
  c.on('registered', e => { set({ name: e.nick }); c.join(ROOM); });
  c.on('join', e => { if (e.nick !== c.user.nick) return; clearTimeout(late); tries = 0; note(''); set({ link: 'on', boss: false }); asking = 'new'; c.raw('CHATHISTORY', 'LATEST', ROOM, '*', String(PAGE)); howMany(); });
  c.on('batch start chathistory', e => { old.set(e.id, []); });
  c.on('batch end chathistory', e => { const got = old.get(e.id) || [], first = asking === 'new'; old.delete(e.id); asking = ''; set({ more: got.length >= PAGE, list: join(first ? [] : now.list, got) }); });
  c.on('message', e => {
    if (e.type === 'notice') { if (e.nick === KEEPER && e.target !== ROOM) note(e.message); return; }
    if (e.type !== 'privmsg' || e.target !== ROOM) return;
    if (e.batch) { const id = e.batch.id; if (!old.has(id)) old.set(id, []); old.get(id).push(take(e)); return; }
    const m = take(e), list = join(now.list, [m]); set(list.length > MOST ? { list: list.slice(-MOST), more: true } : { list }); if (!m.mine) news(); });
  c.on('unknown command', e => {
    if (e.command === 'REDACT') set({ list: now.list.filter(m => m.id !== e.params[1]) });
    if (e.command === '381') { c.raw('SAMODE', ROOM, '+o', now.name); set({ boss: true }); note('可以管理了：每句后面能删、能请人出去'); }
    if (e.command === '491' || e.command === '464') note('密码不对，十秒以后才能再试'); });
  c.on('channel list', a => { const r = a.find(x => x.channel === ROOM); if (r) set({ count: tr`${num(Math.max(1, r.num_users - 1))} 人在线` }); });
  c.on('nick', e => { if (e.nick !== now.name && e.new_nick !== c.user.nick) return; set({ name: keepName(e.new_nick) }); note(tr`好，现在叫 ${raw(now.name)}`); });
  c.on('nick in use', () => { if (now.link === 'on') return note('这个名字有人在用，换一个'); set({ name: now.name.slice(0, NAME - 2).replace(/\d$/, '') + (10 + Math.floor(Math.random() * 90)) }); c.changeNick(now.name); }); // 同一个人开了两页，第二页临时加个尾数
  c.on('nick invalid', () => { if (now.link === 'on') return note('这个名字用不了，换一个'); set({ name: guest() }); c.changeNick(now.name); });
  c.on('kick', e => { if (e.kicked !== c.user.nick) return; kicked = true; c.quit(); });
  c.on('irc error', e => { if (e.error === 'banned_from_channel') { kicked = true; c.quit(); } });
  c.on('close', lost);

  // 手机切出去再回来、网络断了又通：连接可能早就死了却没报断开。没连着就马上连，连着就问一声，没人答应就重连
  const again = () => { tries = 0; connect(); };
  const back = () => { if (document.hidden || now.link === 'out') return; if (now.link === 'off') again(); else if (now.link === 'on' && Date.now() - fresh > 5000) { c.raw('PING', 'back'); watch(WAIT); } };
  document.addEventListener('visibilitychange', back); addEventListener('online', back); connect();

  return {
    get: () => now, on(f) { run.add(f); return () => run.delete(f); }, again, howMany,
    older() { if (!now.more || asking || now.link !== 'on' || !now.list.length) return; asking = 'old'; c.raw('CHATHISTORY', 'BEFORE', ROOM, 'msgid=' + now.list[0].id, String(PAGE)); },
    // 发出去了返回 true，输入框才清空
    tell(words) { const text = neat(words); if (!text) return false; const admin = /^\/admin\s+(\S+)$/.exec(text); if (admin) { c.raw('OPER', 'admin', admin[1]); return true; }
      if (text[0] === '/') { note('不能用斜杠开头'); return false; } // 不然打错的管理密码会发给所有人
      if (now.link !== 'on') { note(now.link === 'out' ? '你被请出去了，暂时进不来' : '还没连上，等一下再发', { stay: true }); return false; }
      const no = wrong(text); if (no) { note(no); return false; } c.say(ROOM, text); return true; },
    // 不用等聊天室答应的（没改、还没连上）返回 true；连着的要等它说行，名字变了才算
    rename(words) { const n = nameOf(words); if (!n) { note('名字里要有字'); return false; } if (n === now.name) return true; if (wrong(n) || low(n) === low(KEEPER)) { note('这个名字用不了，换一个'); return false; }
      if (now.link === 'on') { c.changeNick(n); return false; } set({ name: keepName(n) }); return true; },
    remove(m) { c.raw('REDACT', ROOM, m.id); },
    ban(m) { c.raw('MODE', ROOM, '+b', '*!*@' + m.host); c.raw('KICK', ROOM, m.who); },
  };
}
export const same = (a, b) => low(a.who) === low(b.who);

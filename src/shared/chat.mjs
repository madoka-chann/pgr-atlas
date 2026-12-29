// 右下角的聊天按钮。只有按钮先出现，点开才去下载聊天框（chat-box.jsx）、才连上聊天室；收起以后还连着，有新消息按钮上亮一个点。
// 位置和样子都在 chat.css，不写进各页自己的样式里。服务端见 docs/聊天.md。
import { createElement } from 'react';
import { el, tr, say } from './shell.mjs';
import { Btn, Icon, mount } from './ui.jsx';
const KEY = 'pgr-map-chat';
export async function chat(page) {
  await new Promise(done => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = BASE + 'shared/chat.css'; l.onload = done; l.onerror = done; document.head.append(l); });
  const root = el('div', ''), button = mount(root); root.id = 'chat'; root.dataset.page = page; let box = null, loading = null, on = false, fresh = false;
  const draw = () => { root.classList.toggle('on', on); if (on) fresh = false; button.draw(createElement(Btn, { className: 'chat-open', 'data-guide': 'chat', label: fresh ? tr('聊天，有新消息') : tr('聊天'), 'aria-expanded': on, onClick: () => toggle() }, createElement(Icon, { name: 'chat-circle-dots' }), createElement('i', { className: 'dot', hidden: !fresh }))); };
  async function toggle(v = !on, quiet = false) { on = v; draw(); try { sessionStorage.setItem(KEY, on ? '1' : ''); } catch { /* 换一页就要重新点开 */ }
    if (on && !box) { const slow = setTimeout(() => say('聊天正在打开，等一下'), 1200); loading ||= import('./chat-box.jsx'); try { const m = await loading; box ||= m.make(root, { close() { toggle(false); root.querySelector('.chat-open').focus(); }, news() { if (!on) { fresh = true; draw(); } } }); } catch (e) { console.error(e); loading = null; on = false; draw(); return say('聊天没打开，再点一次试试'); } finally { clearTimeout(slow); } }
    box?.show(on, quiet); }
  draw(); document.body.append(root); let was = ''; try { was = sessionStorage.getItem(KEY); } catch { /* 同上 */ } if (was) toggle(true, true); // 换一页，原来开着的接着开
}

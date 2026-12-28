// 文档各页和关系图共用的零件：一排几个选一个，和搜索框。
import { tr } from '../shared/shell.mjs';
import { Btn } from '../shared/ui.jsx';

// list 是 [编号, 名字]，label 已经翻好
export const Chips = ({ list, now, pick, label }) => <div className="chips" role="group" aria-label={label}>{list.map(([k, n]) => <Btn key={k} aria-pressed={k === now} onClick={() => pick(k)}>{tr(n)}</Btn>)}</div>;
export const Field = ({ label, start = '', run, box }) => <input className="field" type="search" ref={box} placeholder={label} aria-label={label} autoComplete="off" defaultValue={start} onChange={e => run(e.target.value.trim().toLowerCase())} />;

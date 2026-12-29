// 关卡右上角的按钮。和下载进度一起先到，所以不放在 panel.jsx 里（那份走进关卡时才下载）。
import { tr } from '../shared/shell.mjs';
import { Btn, Icon } from '../shared/ui.jsx';
import { Full } from '../shared/parts.jsx';

// 右上角。roam 是落地以后才有的那几个；latch 是能不能锁鼠标
export const Corner = ({ roam }) => <>{roam && <><Btn className="lock" label={tr('锁定鼠标')} hidden={!roam.latch} aria-pressed={roam.locked} onClick={roam.lock}><Icon name={roam.locked ? 'lock-simple' : 'lock-simple-open'} /></Btn><Btn className="snap" label={tr('拍照')} onClick={roam.shoot}><Icon name="camera" /></Btn>
  <Btn className="info" label={tr('操作说明')} aria-expanded={roam.open} onClick={roam.help}><Icon name="info" />{tr('操作')}</Btn><Btn className="gear" data-guide="tune" label={tr('画质设置')} aria-expanded={roam.tuning} onClick={roam.tune}><Icon name="gear-six" />{tr('设置')}</Btn></>}<Full className="full" /></>;

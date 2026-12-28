// 远处也分得清前后：反向深度加 32 位浮点（做法见 Nathan Reed《Depth Precision Visualized》，three.js 的 reversedDepthBuffer 也是这样）。
// 平常的 24 位深度在 300 米外只能分出约 3 厘米，贴在一起的两层会抢着显示，镜头一动就闪。反过来存（近 1、远 0）以后，同样距离能分到毫米以下，几乎不花时间。
// 只在画关卡的那几遍打开，画完关掉，地图和后期照旧。显卡不支持 EXT_clip_control 的，照原来的画。
import * as T from 'three';
export const can = gl => gl.extensions.has('EXT_clip_control');
export const depthMap = (w, h, on) => new T.DepthTexture(w, h, on ? T.FloatType : T.UnsignedIntType);
// 镜头的矩阵不动，着色器最后只按“离镜头多远”（gl_Position.w）重算深度：从矩阵里算出来的 z 在远处已经没有精度了。
// uRz 由 game.mjs 按近、远裁剪面给，天空材质用 sky.mjs 给的那份，落在最远处。_ZOffset 是原版特效往前挪的量，深度反了，符号也反，范围从 2 变 1，所以除以 2
export const FAREST = 1e-6;
export const deepen = vs => { const sky = /\[\d\]\.xyww/.test(vs), off = /uniform\s+float\s+_ZOffset/.test(vs) ? '+_ZOffset*.0005' : ''; return vs.replace('void main(){', 'uniform highp vec2 uRz;\nvoid main_(){') + `\nvoid main(){main_();gl_Position.z=${sky ? `gl_Position.w*${FAREST.toFixed(6)}` : `uRz.x*gl_Position.w+uRz.y${off}`};}`; };
// 在反向深度里做 f：清空和画都要在里面
export function deep(gl, on, cam, f) { if (!on) return f(); const S = gl.state, d = S.buffers.depth, was = cam._reversedDepth, flip = v => { d.setReversed(v); S.setPolygonOffset(true, 0, 0); S.setPolygonOffset(false); /* three 记着上次的偏移量，换了方向要让它重新设 */ }; cam._reversedDepth = true; /* 告诉 three 矩阵不用它改 */ flip(true); try { return f(); } finally { flip(false); cam._reversedDepth = was; } }

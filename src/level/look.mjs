// 每一关的光、雾、调色。底子是关卡自带的场景设置，走进区域（客户端的 XVolume）再往那一区的数上靠。
//   数据是 public/data/looks.json，由 level-walk/tools/look.py 从客户端读出来；没写的关用关卡文件自带的数。
//   l、s 主光的颜色（已是线性）和方向；k 调色表强度，没写是 .5；t 换一张调色表；c 换反射球；g 光影图没有 sRGB 标记，不用再转；_c、_t 用到的反射球和调色表，图要先推到关卡仓库；
//   z 区域：b 盒子，d 过渡多少米，w 权重，o 走进去以后换掉的数。
//   没核实的：区域按镜头还是按人物算、反射球什么时候换，是照 Unity 官方做法推断的。
import * as T from 'three';
const DATA = (typeof BASE === 'undefined' ? '/' : BASE) + 'data/', LUT = { bw2: ['yilWsWRLMOK', 1024, 32, 0, 1, 1, 'x', 1628] };
const lin = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, W1 = [1, 1, 1, 1], clamp = v => Math.min(1, Math.max(0, v));
let all; const looks = () => all ??= fetch(DATA + 'looks.json').then(r => r.ok ? r.json() : Promise.reject(Error('looks.json ' + r.status))).catch(e => { console.error(e); all = null; return {}; });
// 把这一关的数并进关卡头。下不来就照旧画，不挡着人进去
export async function addLook(L) { if (L.bw) return L; const A = await looks(), K = L.look = A[L.scene] || {}; if (K.i) L.info = { ...L.info, ...K.i }; if (K.s) L.sun = K.s; if (K.t) L.tex[L.lut] = LUT[K.t];
  const one = id => { const [b, w, mips] = A._c[id]; return { id, b, w, mips, srgb: 0, rgbm: 1 }; }, ball = id => { const k = L.cube.findIndex(c => c.id === id); return k >= 0 ? k : L.cube.push(one(id)) - 1; };
  if (K.c) { const own = L.mat.some(m => Object.values(m.cube || {}).includes(L.main)) || L.sky === L.main; if (own || L.main < 0) L.main = ball(K.c); else L.cube[L.main] = one(K.c); }
  L.zones = (K.z || []).map(z => ({ ...z, o: z.o.cb ? { ...z.o, cb: ball(z.o.cb) } : z.o })); return L; }
// 光影图：颜色那一份在客户端里带 sRGB 标记，采样时会先转成线性。打包时没转，在这里补上。最暗的地方 alpha 已经到底（7/255），亮度也写在颜色里，一起转
const RAW = 'return vec4(c.rgb*c.rgb,c.a*c.a*c.a);', FIX = 'const float F=.01265;vec3 r=c.rgb*c.rgb;r*=r*(r*.305306+.682171)+.0125229;float a=c.a*c.a*c.a,m=a*uLmMax/F;if(m<1.)a*=m*(m*.305306+.682171)+.0125229;return vec4(r,a);';
export const bake = (L, fs) => L.look && !L.look.g ? fs.replace(RAW, FIX) : fs;
export class Look {
  constructor(level) { const L = level.L, I = L.info || {}, K = L.look || {}, F = I.FogLinear || {}, H = I.FogLinearHeight || {}, c = k => { const x = I[k] || W1; return [x[0], x[1], x[2]]; }; this.level = level; this.zones = L.zones || []; this.last = this.zones.map(() => 0); this.off = I.Fog != null && !I.Fog; /* Fog 是雾的总开关，7 关是关着的 */
    // 主光用关卡里那盏灯的颜色乘强度（looks.json 里已经是线性的）；没有灯的关卡才用场景设置里填的
    const k = I.XGlobalLightIntensity ?? 1; this.base = { l: K.l || c('XGlobalLightColor').map(v => lin(v) * k), fd: I.DistanceFogIntensity ?? 0, fh: I.HeightFogIntensity ?? 1, fi: I.HeightFogDistanceImpact ?? 1, fc: F.LinearFogColor || [0, 0, 0, 0], fs: F.LinearFogStart ?? 0, fe: F.LinearFogEnd ?? 1e6, hc: H.LinearFogColor || [0, 0, 0, 0], hs: H.LinearFogStart ?? 0, he: H.LinearFogEnd ?? 1, ac: c('XGlobalAmbientColor'), ak: I.XGlobalAmbientIntensity ?? 1, ab: I.XGlobalAmbientBlend ?? 0, sc: c('XGlobalSpecularColor'), sk: I.XGlobalSpecularIntensity ?? 1, dc: c('XGlobalDynamicAmbientColor'), dk: I.XGlobalDynamicAmbientIntensity ?? 1, sh: c('XShadowColor'), sa: I.XGlobalShadowAttenuation ?? 0, k: K.k ?? .5, my: L.mirror ?? null, cb: L.main };
    const v3 = () => ({ value: new T.Vector3() }), v4 = () => ({ value: new T.Vector4() }), n = () => ({ value: 0 }); this.thin = {}; this.ball = { value: null };
    this.uniforms = { _XGlobalLightColor: v3(), _XGlobalSpecularColor: v3(), _XGlobalDynamicAmbientColor: v3(), _XGlobalAmbientColor: v4(), _XShadowColor: v4(), _GlobalShadowIntensity: n(), _SceneLinearFogColor: v4(), _SceneLinearHeightFogColor: v4(), _SceneLinearFogParams: v4(), _HeightFogDistanceImpact: n(), _LinearFogColor: v4(), _LinearFogParams: v4(), _CharDistanceFogIntensity: n() }; this.set(this.base); }
  // 有的着色器把同一个量声明成 vec3，给它一份跟着变的
  three(name) { return this.thin[name] ??= { value: new T.Vector3().copy(this.uniforms[name].value) }; }
  set(p) { const U = this.uniforms, col = (u, c, k = 1) => { u.value.x = lin(c[0]) * k; u.value.y = lin(c[1]) * k; u.value.z = lin(c[2]) * k; }, span = (a, b) => Math.abs(b - a) < 1e-4 ? 1e-4 : b - a, f = span(p.fs, p.fe), h = span(p.hs, p.he), L = this.level;
    U._XGlobalLightColor.value.fromArray(p.l); col(U._XGlobalSpecularColor, p.sc, p.sk); col(U._XGlobalDynamicAmbientColor, p.dc, p.dk); col(U._XGlobalAmbientColor, p.ac, p.ak); U._XGlobalAmbientColor.value.w = p.ab; col(U._XShadowColor, p.sh); U._XShadowColor.value.w = 1; U._GlobalShadowIntensity.value = p.sa;
    for (const u of [U._SceneLinearFogColor, U._LinearFogColor]) { col(u, p.fc); u.value.w = p.fc[3]; } col(U._SceneLinearHeightFogColor, p.hc); U._SceneLinearHeightFogColor.value.w = p.hc[3]; U._SceneLinearFogParams.value.set(-1 / f, p.fe / f, 1 / h, -p.hs / h); U._LinearFogParams.value.set(-1 / f, p.fe / f, 0, 0); U._HeightFogDistanceImpact.value = p.fi; U._CharDistanceFogIntensity.value = p.fd;
    L.noFogD = this.off ? 0 : p.fd; L.noFogH = this.off ? 0 : p.fh; L.mir.y = p.my; L.post.fin.uniforms.lutK.value = p.k; if (L.cube[p.cb]) this.ball.value = L.cube[p.cb]; for (const [k, u] of Object.entries(this.thin)) u.value.copy(U[k].value); }
  // 照 Unity 官方 Volume 的算法：离盒子多近就混多少，只看距离、不看时间；几个区域叠着时排在后面的盖住前面的。e 是镜头位置
  step(e) { if (!this.zones.length) return; let same = true; this.zones.forEach((z, i) => { const w = weight(z, e); if (w !== this.last[i]) { this.last[i] = w; same = false; } }); if (same) return;
    const p = { ...this.base }; this.zones.forEach((z, i) => { const t = this.last[i]; if (t > 0) for (const [k, v] of Object.entries(z.o)) p[k] = k === 'cb' ? v : Array.isArray(v) ? v.map((x, j) => p[k][j] + (x - p[k][j]) * t) : p[k] + (v - p[k]) * t; }); this.set(p); }
}
// 点离这个盒子多远，换成 0 到 1。b：中心 3 个数、半边长 3 个数、前两条边的方向 6 个数；d：过渡多少米，-1 是整关都算
export function weight({ b, d, w = 1 }, e) { if (d < 0) return w; const x = e.x - b[0], y = e.y - b[1], z = e.z - b[2], a = x * b[6] + y * b[7] + z * b[8], c = x * b[9] + y * b[10] + z * b[11], q = a * a + c * c, f = Math.sqrt(Math.max(0, x * x + y * y + z * z - q)), o = (v, h) => Math.max(0, Math.abs(v) - h) ** 2, s = o(a, b[3]) + o(c, b[4]) + o(f, b[5]);
  return s > d * d ? 0 : d > 0 ? clamp(1 - s / (d * d)) * w : w; }

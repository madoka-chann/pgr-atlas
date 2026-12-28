// 多帧抗锯齿（TAA）：每帧镜头错开不到一个像素，用深度找到同一处在上一帧的位置，把前几帧叠起来。
// 关卡是不动的，只要深度和前后两帧的镜头就够，不用改关卡的着色器。水面、粒子这些会动的，靠“夹在周围颜色范围里”去掉拖影。
// 在调完色以后做：亮部已经压过，栏杆和灯的边才叠得平。渲染得比屏幕小时，顺便放大到屏幕大小。
import * as T from 'three';
const NEW = .1, STILL = .03; // 每帧混进多少新画面；站住不动时少混一点，画面不抖
const halton = (i, b) => { let f = 1, r = 0; while (i) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
// 颜色在 YCoCg 里比，上一帧用五次取样的双三次插值（Jimenez 2016），免得越叠越糊
const TEXT = `uniform sampler2D a, h, d; uniform mat4 V; uniform vec2 px, lp, jit; uniform float k;
vec3 Y(vec3 c){ return vec3(dot(c, vec3(.25, .5, .25)), dot(c, vec3(.5, 0., -.5)), dot(c, vec3(-.25, .5, -.25))); }
vec3 R(vec3 y){ float t = y.x - y.z; return vec3(t + y.y, y.x + y.z, t - y.y); }
vec3 old(vec2 p){ vec2 q = p / px, c = floor(q - .5) + .5, f = q - c, w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w = w1 + w2, t0 = (c - 1.) * px, t3 = (c + 2.) * px, t = (c + w2 / w) * px;
 vec4 r = vec4(texture(h, vec2(t.x, t0.y)).rgb, 1.) * w.x * w0.y + vec4(texture(h, vec2(t0.x, t.y)).rgb, 1.) * w0.x * w.y + vec4(texture(h, t).rgb, 1.) * w.x * w.y + vec4(texture(h, vec2(t3.x, t.y)).rgb, 1.) * w3.x * w.y + vec4(texture(h, vec2(t.x, t3.y)).rgb, 1.) * w.x * w3.y; return max(r.rgb / r.a, 0.); }
void main(){ vec2 q = u / lp - jit, b = floor(q) + .5, up = lp / px; vec3 m = vec3(0), v = m, c = m; float z = 1., W = 0., near = 0.;
 for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 p = b + vec2(x, y), e = p - q; vec3 n = Y(texture(a, p * lp).rgb); float w = exp(-2.29 * dot(e, e)); m += n; v += n * n; c += n * w; W += w; e *= up; near = max(near, exp(-2.29 * dot(e, e))); z = min(z, texture(d, p * lp).r); }
 c /= W; m /= 9.; v = sqrt(max(v / 9. - m * m, 0.)); vec4 g = V * vec4(vec3(u, z) * 2. - 1., 1.); vec2 s = g.xy / g.w * .5 + .5;
 if (k >= 1. || any(lessThan(s, vec2(0))) || any(greaterThan(s, vec2(1)))) { o = vec4(R(c), 1.); return; }
 vec3 l = Y(old(s)), e = l - m, r = abs(e / max(v * 1.25, vec3(1e-4))); float far = max(r.x, max(r.y, r.z)); if (far > 1.) l = m + e / far;
 o = vec4(R(mix(l, c, up.x > 1.01 ? min(k * near * 1.6 + .01, 1.) : k)), 1.); }`;
// 叠过的画面会软一点，补回来：只在局部的明暗范围里锐化（做法同 AMD CAS），不会出白边
const SHARP = `uniform sampler2D a; uniform vec2 px; uniform float k;
void main(){ vec3 c = texture(a, u).rgb, n = texture(a, u + vec2(0, px.y)).rgb, s = texture(a, u - vec2(0, px.y)).rgb, e = texture(a, u + vec2(px.x, 0)).rgb, w = texture(a, u - vec2(px.x, 0)).rgb, lo = min(c, min(min(n, s), min(e, w))), hi = max(c, max(max(n, s), max(e, w)));
 vec3 A = -k * sqrt(clamp(min(lo, 1. - hi) / max(hi, 1e-4), 0., 1.)); o = vec4((c + (n + s + e + w) * A) / (1. + 4. * A), 1.); }`;
export class Taa {
  constructor(mat, deep) { this.mix = mat(deep ? TEXT.replace('texture(d, p * lp).r', '1. - texture(d, p * lp).r') : TEXT, { a: null, h: null, d: null, V: new T.Matrix4(), px: new T.Vector2(), lp: new T.Vector2(), jit: new T.Vector2(), k: 1 }); this.sharp = mat(SHARP, { a: null, px: new T.Vector2(), k: .16 }); this.j = new T.Vector2(); this.now = new T.Matrix4(); this.was = new T.Matrix4(); this.inv = new T.Matrix4(); this.keep = new T.Matrix4(); this.keepInv = new T.Matrix4(); this.n = this.still = 0; }
  // 换了大小、刚开始、中断过：从头叠
  size(w, h) { if (this.w === w && this.h === h) return; this.free(); this.w = w; this.h = h; }
  reset() { this.n = this.still = 0; }
  // 画之前把镜头错开一点。渲染得小，要多错几个位置才填得满
  nudge(cam, w, h) { const M = cam.projectionMatrix, N = Math.max(8, Math.ceil(8 * this.w * this.h / (w * h))), i = this.n % N + 1; this.now.multiplyMatrices(M, cam.matrixWorldInverse); this.keep.copy(M); this.keepInv.copy(cam.projectionMatrixInverse); this.j.set(halton(i, 2) - .5, halton(i, 3) - .5); M.elements[8] += this.j.x * 2 / w; M.elements[9] += this.j.y * 2 / h; cam.projectionMatrixInverse.copy(M).invert(); }
  back(cam) { cam.projectionMatrix.copy(this.keep); cam.projectionMatrixInverse.copy(this.keepInv); }
  run(post, from, depth, to) { this.rt ??= [0, 1].map(() => new T.WebGLRenderTarget(this.w, this.h, { type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter })); const a = this.now.elements, b = this.was.elements; this.still = this.n && a.every((v, i) => Math.abs(v - b[i]) <= 1e-6 * Math.max(1, Math.abs(v))) ? this.still + 1 : 0;
    const x = this.mix.uniforms, [old, out] = this.n & 1 ? this.rt : [this.rt[1], this.rt[0]]; x.a.value = from.texture; x.h.value = old.texture; x.d.value = depth; /* 两个矩阵先在这里乘好，放到着色器里乘精度不够 */ x.V.value.copy(this.was).multiply(this.inv.copy(this.now).invert()); x.px.value.set(1 / this.w, 1 / this.h); x.lp.value.set(1 / from.width, 1 / from.height); x.jit.value.copy(this.j); x.k.value = this.n ? Math.max(STILL, NEW * .85 ** this.still) : 1;
    post.pass(this.mix, out); this.sharp.uniforms.a.value = out.texture; this.sharp.uniforms.px.value.set(1 / this.w, 1 / this.h); post.pass(this.sharp, to); this.was.copy(this.now); this.n++; }
  free() { this.rt?.forEach(r => r.dispose()); this.rt = null; this.reset(); }
  dispose() { this.free(); this.mix.dispose(); this.sharp.dispose(); }
}

// node tools/fromglb.mjs <你的模型.glb> <lm 编号>   把 Blender 等软件导出的 .glb 做成地标，写到 my/lit/
// 不用填切割参数：整个模型都要，自动居中、贴地、缩放到合适大小；超过约 6 万个三角形会自动精简。
import fs from 'node:fs';import {execFileSync} from 'node:child_process';import {fileURLToPath} from 'node:url';import {dirname,resolve} from 'node:path';
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import sharp from 'sharp';
const KIT=resolve(dirname(fileURLToPath(import.meta.url)),'..')+'/',[file,id]=process.argv.slice(2),die=m=>{console.log(m);process.exit(1)};
if(!file||!/^[a-z0-9-]+$/.test(id||'')||!fs.existsSync(file))die('用法：node tools/fromglb.mjs 我的模型.glb my-temple（编号只用小写字母、数字和短横线）');
const doc=await new NodeIO().registerExtensions(ALL_EXTENSIONS).read(file).catch(e=>die('读不了这个文件：'+e.message+'\n在 Blender 导出时把“压缩”（Draco）关掉再试。'));
const parts=[],views=[],acc=[],mesh=[],nodes=[],mats=[],imgs=[],tex=[],push=b=>{const p=(4-b.length%4)%4,o=parts.reduce((s,x)=>s+x.length,0);parts.push(b,Buffer.alloc(p));views.push({buffer:0,byteOffset:o,byteLength:b.length});return views.length-1};
const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],imgAt=new Map(),matAt=new Map();let tris=0,noUv=0,clear=0;const all=[];
const image=async t=>{if(imgAt.has(t))return imgAt.get(t);const b=await sharp(Buffer.from(t.getImage())).resize(1024,1024,{fit:'inside',withoutEnlargement:true}).png().toBuffer();imgs.push({bufferView:push(b),mimeType:'image/png'});tex.push({source:imgs.length-1});imgAt.set(t,tex.length-1);return tex.length-1};
const material=async m=>{if(matAt.has(m))return matAt.get(m);const t=m?.getBaseColorTexture(),o={name:(m?.getName()||'mat')+'#'+mats.length,extras:{shader:'',color:m?m.getBaseColorFactor():[.8,.8,.8,1]},pbrMetallicRoughness:{}};if(m?.getAlphaMode()==='MASK'){o.alphaMode='MASK';o.extras.cut=m.getAlphaCutoff()}if(m?.getAlphaMode()==='BLEND')clear++;if(t)o.pbrMetallicRoughness.baseColorTexture={index:await image(t)};mats.push(o);matAt.set(m,mats.length-1);return mats.length-1};
const list=[];for(const s of doc.getRoot().listScenes())s.traverse(n=>{if(n.getMesh())list.push(n)});
for(const n of list){const w=n.getWorldMatrix(),flip=w[0]*(w[5]*w[10]-w[6]*w[9])-w[4]*(w[1]*w[10]-w[2]*w[9])+w[8]*(w[1]*w[6]-w[2]*w[5])<0;
 for(const p of n.getMesh().listPrimitives()){if(p.getMode()!==4)continue;const a=p.getAttribute('POSITION'),u=p.getAttribute('TEXCOORD_0'),I=p.getIndices(),N=a.getCount(),P=new Float32Array(N*3),U=new Float32Array(N*2),e=[],a0=[1e9,1e9,1e9],a1=[-1e9,-1e9,-1e9];if(!u&&p.getMaterial()?.getBaseColorTexture())noUv++;
  for(let i=0;i<N;i++){a.getElement(i,e);for(let k=0;k<3;k++){const v=w[k]*e[0]+w[k+4]*e[1]+w[k+8]*e[2]+w[k+12];P[i*3+k]=v;a0[k]=Math.min(a0[k],v);a1[k]=Math.max(a1[k],v)}if(u){u.getElement(i,e);U[i*2]=e[0];U[i*2+1]=e[1]}}
  const J=Uint32Array.from({length:I?I.getCount():N},(_,i)=>I?I.getScalar(i):i);if(flip)for(let i=0;i<J.length;i+=3){const t=J[i];J[i]=J[i+1];J[i+1]=t}tris+=J.length/3;for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],a0[k]);hi[k]=Math.max(hi[k],a1[k])}
  all.push(P);const B=x=>Buffer.from(x.buffer);acc.push({bufferView:push(B(P)),componentType:5126,count:N,type:'VEC3',min:a0,max:a1},{bufferView:push(B(U)),componentType:5126,count:N,type:'VEC2'},{bufferView:push(B(J)),componentType:5125,count:J.length,type:'SCALAR'});
  mesh.push({primitives:[{attributes:{POSITION:acc.length-3,TEXCOORD_0:acc.length-2},indices:acc.length-1,material:await material(p.getMaterial())}]});nodes.push({name:'part'+nodes.length,mesh:mesh.length-1})}}
if(!nodes.length)die('文件里没有找到模型。');if(mats.length>64)die(`用了 ${mats.length} 种材质，网页最多放 64 种。在 Blender 里合并一些再导出。`);
const bin=Buffer.concat(parts),js=Buffer.from(JSON.stringify({asset:{version:'2.0'},scene:0,scenes:[{nodes:nodes.map((_,i)=>i)}],nodes,meshes:mesh,materials:mats,textures:tex,images:imgs,accessors:acc,bufferViews:views,buffers:[{byteLength:bin.length}]})),pad=Buffer.alloc((4-js.length%4)%4,32),head=Buffer.alloc(20),bh=Buffer.alloc(8);
head.write('glTF',0,'latin1');head.writeUInt32LE(2,4);head.writeUInt32LE(28+js.length+pad.length+bin.length,8);head.writeUInt32LE(js.length+pad.length,12);head.write('JSON',16,'latin1');bh.writeUInt32LE(bin.length,0);bh.write('BIN\0',4,'latin1');
const T=KIT+'tmp/glb/';fs.mkdirSync(T,{recursive:true});fs.mkdirSync(KIT+'scenes',{recursive:true});const name='own-'+id;fs.writeFileSync(KIT+'scenes/'+name+'.glb',Buffer.concat([head,js,pad,bh,bin]));
const cx=(lo[0]+hi[0])/2,cz=(lo[2]+hi[2])/2,R=all.reduce((r,P)=>{for(let i=0;i<P.length;i+=3)r=Math.max(r,Math.hypot(P[i]-cx,P[i+2]-cz));return r},(hi[1]-lo[1])/2.2,1e-3)*1.01;
fs.writeFileSync(T+id+'.json',JSON.stringify([{id,scene:name,at:[cx,cz,R],nodef:true,isl:0,min:0,cull:false,tris:60000,floor:lo[1],file:`my/lit/${id}.lm`}]));
console.log(`${file}：${tris} 个三角形，${mats.length} 种材质，长宽高 ${[0,2,1].map(k=>(hi[k]-lo[k]).toFixed(1)).join(' × ')}${noUv?`；有 ${noUv} 块贴了图但没展 UV，颜色会不对`:''}${clear?`；有 ${clear} 种半透明材质，会当成不透明`:''}`);
fs.mkdirSync(KIT+'my/lit',{recursive:true});execFileSync(process.execPath,[KIT+'tools/cut.mjs',id],{stdio:'inherit',env:{...process.env,LM_SPEC:T+id+'.json',LM_OUT:KIT+'my/lit/'}});fs.rmSync(KIT+'my/lit/'+id+'.n.webp',{force:true});

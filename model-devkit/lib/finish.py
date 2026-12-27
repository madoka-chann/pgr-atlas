"""blender --background --python finish.py -- <模型.npz> <输出目录> <名字> [glb] [shots=four|x] [spp=48] [back]
读网格和贴图，建 Blender 场景，导出 .glb、.blend，渲染四角度预览。北 = +y（glTF 里是 -Z）。"""
import bpy,sys,os,json,math,time,numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];src,outd,name=os.path.abspath(A[0]),os.path.abspath(A[1]),A[2];opt={a.split('=')[0]:(a.split('=')+[1])[1] for a in A[3:]}
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
Z=np.load(src);M=json.loads(str(Z['meta']));tex=M['tex'];lo=np.full(3,1e9);hi=-lo;n=0
for i,m in enumerate(M['mats']):
    V,U,F=Z[f'v{i}'],Z[f'u{i}'],Z[f'f{i}'];me=bpy.data.meshes.new(m);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3));me.update(calc_edges=True)
    uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',U[F.ravel()].ravel());me.validate();ob=bpy.data.objects.new(m,me);S.collection.objects.link(ob);n+=len(F);lo=np.minimum(lo,V.min(0));hi=np.maximum(hi,V.max(0))
    mt=bpy.data.materials.new(m);mt.use_nodes=True;nt=mt.node_tree;b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.92;b.inputs['Specular IOR Level'].default_value=.12
    t=nt.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(os.path.join(tex,m+'.png'));t.image=im;im.pack();nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    if m in M.get('cut',[]):
        # 导出成 MASK：透明度先过一道 0.5 的门槛
        c=nt.nodes.new('ShaderNodeMath');c.operation='GREATER_THAN';c.inputs[1].default_value=.45;nt.links.new(t.outputs['Alpha'],c.inputs[0]);nt.links.new(c.outputs[0],b.inputs['Alpha'])
    mt.use_backface_culling=False;me.materials.append(mt)
print('包围盒',lo.round(2),hi.round(2),'三角面',n)
os.makedirs(outd,exist_ok=True)
if 'glb' in opt:
    bpy.ops.export_scene.gltf(filepath=os.path.join(outd,name+'.glb'),export_format='GLB',export_yup=True,export_apply=True,export_draco_mesh_compression_enable=False,export_normals=True,export_image_format='AUTO')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outd,name+'.blend'),compress=True)
if 'back' in opt:
    for mt in bpy.data.materials:
        nt=mt.node_tree;g=nt.nodes.new('ShaderNodeNewGeometry');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0,0,1);x=nt.nodes.new('ShaderNodeMixShader');o=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL');b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(b.outputs[0],x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
# ── 渲染：冷灰底台，柔天光加一盏低太阳，和网站的调子接近 ──
if opt.get('shots','four')!='0':
    # 用显卡；显存不够先等，等不到才用处理器（lib/slot.py 决定）
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import slot;slot.take()
    S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('CPU',9));why='';bad=0
    def use(g):
        """换设备。g=True 用显卡。返回真正用上的。"""
        global on
        if g:
            p.compute_device_type='OPTIX';p.get_devices()
            for d in p.devices:d.use=d.type=='OPTIX'
            g=any(d.use for d in p.devices)
        on=g;S.cycles.device='GPU' if g else 'CPU';S.cycles.denoising_use_gpu=g;return g
    use(slot.device());why='' if on else ('CPU_ONLY 强制' if slot.forced() else f'等了 {slot.WAIT} 秒显存仍不够，空闲 {slot.vram()} MB')
    print('渲染用','显卡' if on else '处理器',why,flush=True);S.cycles.samples=int(opt.get('spp',48));S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=64
    R=max(np.hypot(max(-lo[0],hi[0]),0),max(-lo[1],hi[1]));w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];lp=nt.nodes.new('ShaderNodeLightPath');b2=nt.nodes.new('ShaderNodeBackground');mx=nt.nodes.new('ShaderNodeMixShader');bg.inputs[0].default_value=(.66,.76,.86,1);bg.inputs[1].default_value=.75;b2.inputs[0].default_value=(.74,.78,.8,1);nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);nt.links.new(bg.outputs[0],mx.inputs[1]);nt.links.new(b2.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
    su=bpy.data.lights.new('sun','SUN');su.energy=3.3;su.angle=.05;su.color=(1,.95,.87);so=bpy.data.objects.new('sun',su);S.collection.objects.link(so);so.rotation_euler=(math.radians(52),0,math.radians(float(opt.get('sun',-40))))
    bpy.ops.mesh.primitive_plane_add(size=R*60,location=(0,0,lo[2]-.02));g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True;next(x for x in gm.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.62,.66,.68,1);g.data.materials.append(gm)
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(opt.get('ev',-.1))
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.lens=50;c.clip_end=1e5
    W,Hh=int(opt.get('w',1500)),int(opt.get('h',1100));S.render.resolution_x=W;S.render.resolution_y=Hh;S.render.image_settings.file_format='PNG'
    H=hi[2];views={'s':(180+25,24,1.),'w':(270+30,30,1.),'n':(20,26,1.),'top':(180+45,58,1.)}
    def shot(tag,az,el,at,dist,lens=50):
        a,e=math.radians(az),math.radians(el);v=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));t=Vector(at);co.location=t+v*dist;co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.lens=lens;so.rotation_euler=(math.radians(50),0,math.radians(180-az-58));S.render.filepath=os.path.join(outd,'_shots',f'{tag}.png');draw()
    def draw():
        """每张图之前重新看显存：用着处理器而显存够了就换回显卡；用着显卡而显存快没了就等一会儿，还不行才换处理器。"""
        global why,bad;tag=os.path.basename(S.render.filepath)[:-4]
        if not on and bad<2 and slot.gpu():use(True);why='显存够了，换回显卡';print(why,flush=True)
        elif on and slot.vram()<1200:
            for _ in range(300):
                if slot.vram()>=1200:break
                time.sleep(1)
            if slot.vram()<1200:why=f'显存被别的程序占走了，空闲 {slot.vram()} MB';slot.entered();use(slot.device(wait=0));print('改用处理器：'+why if not on else '等到显存了',flush=True)
        t=time.time();free=slot.vram()
        try:bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            if not on:raise
            bad+=1;why='显卡出图失败 '+str(e)[:80].replace('\n',' ');print('改用处理器：'+why,flush=True);slot.entered()
            while not slot.cpu():time.sleep(1)
            use(False);t=time.time();bpy.ops.render.render(write_still=True)
        slot.entered();s=f'{time.time()-t:.1f}';print(f'{tag}：{"显卡" if on else "处理器"} {s} 秒',flush=True);slot.log(name,tag,'显卡' if on else '处理器',s+' 秒',f'画前空闲 {free} MB',why)
        if on:why=''
    sh=opt.get('shots','four')
    if sh=='four':
        for t,(az,el,k) in views.items():shot(t,az,el,(0,0,H*.3 if t!='top' else H*.2),max(R*3.55,R*2.6+H*1.15))
    else:
        for q in sh.split(';'):t,az,el,x,y,z,d=q.split(',');shot(t,float(az),float(el),(float(x),float(y),float(z)),float(d))

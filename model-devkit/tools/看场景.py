"""站在地面高度看一个游戏场景，用来和剧情画面比对。用法：$BL --background --python tools/看场景.py -- Scene00101a out.jpg [x,y,z 朝向° ; …]
不给机位就先出一张斜俯视加五个自动机位。坐标用 Blender 的：x 东、y 北、z 上。只读游戏文件。"""
import bpy,sys,os,math,re
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];n,out=A[0],os.path.abspath(A[1]);f=next(d+'/'+n+'.glb' for d in os.environ.get('PGR_SCENES','').split(';') if os.path.exists(d+'/'+n+'.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);S=bpy.context.scene;P=[];O=[o for o in S.objects if o.type=='MESH']
for o in O:
    if re.search('sky|planet|tiankong|yun|cloud',o.name+' '.join(m.name for m in o.data.materials if m),re.I):o.hide_render=True;continue
    c=sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8;P.append(c)
med=lambda k,q:sorted(p[k] for p in P)[int(len(P)*q)]
cx,cy=med(0,.5),med(1,.5);z=med(2,.35);R=max(med(0,.85)-med(0,.15),med(1,.85)-med(1,.15))/2;print('中心 %.0f,%.0f 高 %.0f 半径 %.0f 件数 %d'%(cx,cy,z,R,len(P)))
V=[(cx,cy-2.6*R,z+1.6*R,0,-32)]+[(cx-math.sin(a)*R*.55,cy-math.cos(a)*R*.55,z+4,math.degrees(a),2) for a in [k*2*math.pi/5 for k in range(5)]]
if len(A)>2:V=[tuple(float(x) for x in re.split('[, ]+',v.strip()))+(0,) for v in ' '.join(A[2:]).split(';')]
w=bpy.data.worlds.new('w');S.world=w;S.render.engine='BLENDER_WORKBENCH';S.display.shading.light='STUDIO';S.display.shading.color_type='TEXTURE';S.display.shading.show_cavity=True;S.render.resolution_x,S.render.resolution_y=560,316;S.render.image_settings.file_format='PNG';S.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;cam.data.lens=24;cam.data.clip_end=6000;I=[]
for k,v in enumerate(V):
    cam.location=v[:3];cam.rotation_euler=(math.radians(90+v[4]),0,-math.radians(v[3]));S.render.filepath=os.environ['TEMP']+f'/ls_{n}_{k}.png';bpy.ops.render.render(write_still=True);I.append(S.render.filepath)
from PIL import Image
c=3 if len(I)>4 else 2;s=Image.new('RGB',(560*c,316*-(-len(I)//c)))
for k,q in enumerate(I):s.paste(Image.open(q).convert('RGB'),(k%c*560,k//c*316));os.remove(q)
s.save(out,quality=85)

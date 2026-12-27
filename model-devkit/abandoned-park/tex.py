# 半成品：第 2 批，没做完，没有接进地图
# 废弃游乐园：贴图。摩天轮、旋转木马和过山车车厢的贴图来自游戏 Scene03903，压暗做旧
import b4,game
from b4 import *
T=b4.Tex(b4.HERE)
def old(s,m,br):
    def f(i,a):l=(a@np.array([.3,.59,.11],'f4'))[...,None];n=fbm(px=256,seed=i+4,lo=3,hi=60,beta=1.4)[...,None];r=mix((l*(1-s)+a*s)*br+.04,srgb(134,96,72)*(l*.9+.45),smooth(n,.5,.75)*m);return r
    return f
game.tex(T,'w3903',old(.5,.6,1.7));game.tex(T,'m3903',old(.55,.45,1.05));game.tex(T,'g3903',old(.6,.5,1.7))
T.std('rock','rock',(6,6),mean=(126,130,128));T.std('steel','metal',(6,6),mean=(132,138,140),rust=.6);T.std('iron','metal',(6,6),mean=(72,76,78),rust=.5);T.std('rust','rust',(4,4),mean=(126,96,78));T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(92,84,74));T.std('conc','concrete',(12,12),mean=(150,154,150));T.std('corr','corr',(12,12),mean=(132,134,128));T.std('canvas','canvas',(4,4),mean=(126,118,100));T.std('skirt','skirt',(24,12),mean=(106,98,86))
T.ph('wood','weathered_brown_planks',2,4,(124,106,90),.35);T.ph('dwood','dark_wooden_planks',2,4,(84,72,62),.4);T.ph('brick','painted_worn_brick',3,6,(150,144,134),.3);T.ph('roof','rusty_painted_metal',3,6,(112,96,90),.35,1.1)
T.clean('white',(214,216,210),7);T.clean('doll',(196,198,196),4,.3);T.clean('red',(142,62,56),5,.3);T.clean('cream',(196,184,156),6,.3);T.clean('sofa',(112,84,74),8,.3);T.clean('trim',(168,160,144),9,.25);T.clean('water',(92,112,122),10,.12);T.flat('moon',(226,234,244));T.flat('ember',(120,72,54));T.win()
def stripes(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(186,178,158));[d.rectangle((i*w//4,0,i*w//4+w//8,h),fill=(136,62,56)) for i in range(4)];r=np.random.default_rng(3);[d.line((x,0,x+r.integers(-8,8),int(r.integers(40,h))),fill=(110,92,80),width=2) for x in r.integers(0,w,30)]
T.draw('stripe',256,256,stripes);T.reg('spruce',1,lambda:sx.spruce(T.D,0));T.cut.append('spruce')
T.cards('leaf',[(48,66,46),(74,96,62),(108,126,86)],seed=2,stem=(98,88,74));T.cards('hedge',[(42,62,42),(62,84,54),(92,112,72)],seed=3,n=1300,shape='bush');T.cards('ivy',[(48,72,46),(74,102,62),(112,134,86)],seed=5,n=1000)
SZ=T.SZ
if __name__=='__main__':T.run()

import os
from geo import *
from PIL import ImageDraw,ImageFont, PngImagePlugin
from functools import lru_cache
import math,sys
im=Image.fromarray(np.load('work/map.npy'))
D=ImageDraw.Draw(im)
K=3
P=lambda a:round(a*K)
pt=lambda x,y:(P(x),P(y))
ink='#16383a';accent='#ae4329';quiet='#455f5b';paper='#f8f6ee';foam='#f8fcf5'
@lru_cache(None)
def font(f,z,wt):
 path={'roman':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','nums':'/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'}.get(f,os.path.join(os.getenv('TERRAIN_FONTS','fonts'), 'Noto'+f+'SC-VF.ttf'))
 r=ImageFont.truetype(path,P(z))
 if f in ('Sans','Serif'):r.set_variation_by_axes([wt])
 return r
def label(x,y,txt,size,col=ink,wt=550,f='Sans',track=0,rot=0,halo=0,edge=foam,anchor='m'):
 ff=font(f,size,wt)
 ww=[ff.getlength(u) for u in txt]
 width=sum(ww)+P(track)*(len(txt)-1)
 box=ff.getbbox(txt)
 hh=P(size*2)
 layer=Image.new('RGBA',(round(width+hh),2*hh))
 painter=ImageDraw.Draw(layer)
 px=hh/2
 for u,uwidth in zip(txt,ww):
  painter.text((round(px),round(hh-(box[1]+box[3])/2)),u,font=ff,fill=col,stroke_width=P(halo),stroke_fill=edge)
  px+=uwidth+P(track)
 if rot: layer=layer.rotate(rot,Image.Resampling.BICUBIC,expand=1)
 im.paste(layer,(round(x*K-layer.width/2+{'m':0,'l':width/2,'r':-width/2}[anchor]),round(y*K-layer.height/2)),layer)
def line(coords,col=ink,lw=1):
 D.line([pt(x,y) for x,y in coords],fill=col,width=P(lw),joint='curve')
def circle(x,y,r,col=None,edge=None,stroke=1):
 D.ellipse((pt(x-r,y-r),pt(x+r,y+r)),fill=col,outline=edge,width=P(stroke))
def poly(coords,col,ed=None):
 D.polygon([pt(x,y) for x,y in coords],fill=col,outline=ed,width=2)
def title():
 label(197,136,'泉州',110,ink,860,'Serif',6)
 D.rounded_rectangle((pt(325,100),pt(365,176)),radius=P(5),fill=accent)
 D.rounded_rectangle((pt(328,103),pt(362,173)),radius=P(3),outline=paper,width=2)
 for k,t in enumerate('福建'):label(345,121+33*k,t,27,paper,680,'Serif')
 label(227,240,'地形与水系',43,ink,720,'Serif',14)
 label(227,298,'QUANZHOU',17,quiet,500,'roman',5)
 for x1,x2 in [(87,135),(319,367)]:line([(x1,298),(x2,298)],quiet,.9)
def compass(x,y):
 def tip(a,r):return x+math.sin(math.radians(a))*r,y-math.cos(math.radians(a))*r
 circle(x,y,46,None,quiet,.7)
 circle(x,y,39,None,quiet,.5)
 for a in range(0,360,5):
  line([tip(a,39 if a%15==0 else 43),tip(a,46)],quiet,1 if a%15==0 else .6)
 for a in range(45,360,90):
  poly([tip(a,36),tip(a+45,6),(x,y)],quiet)
  poly([tip(a,36),tip(a-45,6),(x,y)],paper,quiet)
 for a in range(0,360,90):
  col=accent if a==0 else ink
  r=66 if a==0 else 57
  poly([tip(a,r),tip(a-45,10),(x,y)],col)
  poly([tip(a,r),tip(a+45,10),(x,y)],paper,col)
 circle(x,y,4,ink,paper,.7)
 label(x,y-82,'N',22,ink,500,'roman')
def key():
 x=88
 label(x,1012,'海拔（米）',19,ink,620,anchor='l')
 width=418
 bar=uint(ramp(np.linspace(0,1856,P(width))))
 im.paste(Image.fromarray(np.tile(bar[None,:,:],(P(16),1,1))),pt(x,1038))
 for i in [0,200,500,900,1300,1856]:
  u=x+width*i/1856
  line([(u,1054),(u,1060)],quiet,.85)
  label(u,1074,str(i),14.5,quiet,500,'nums')
 for px,col,wd,caption in [(x,'#077bc9',4,'主要河流'),(x+168,'#158bca',1.65,'其他河流')]:
  wave=[(px+t,1123+2*math.sin(.17*t)) for t in np.arange(0,42,.25)]
  line(wave,col,wd)
  label(px+54,1123,caption,17,ink,500,anchor='l')
 circle(x+347,1123,5,ink)
 label(x+363,1123,'城镇',17,ink,500,anchor='l')
 r=10000/(step*K)
 t=1190
 for j in range(3):
  D.rectangle((pt(x+j*r,t),pt(x+(j+1)*r,t+6)),outline=ink,fill=paper if j==1 else ink,width=P(1))
 for j in range(4):label(x+j*r,t-14,str(j*10),14,ink,500,'nums')
 label(x+3*r+8,t+2,'千米',14,ink,500,anchor='l')
 label(x,1225,'东西向比例尺    ·    垂直夸张 4.5 倍',15.5,quiet,450,anchor='l')
 label(x,1261,'地形  Copernicus GLO-30      区划参考  阿里云 DataV',12.8,quiet,450,anchor='l')
 label(x,1283,'水系与海岸线  © OpenStreetMap 贡献者   ·   openstreetmap.org/copyright',12.5,quiet,450,anchor='l')
def watername(x,y,t,r=0,size=18,space=2):
 if abs(r)>38:
  dy=size*1.14
  dx=-dy/np.tan(np.radians(r))
  for j,u in enumerate(t):
   k=j-(len(t)-1)/2
   label(x+dx*k,y+dy*k,u,size,'#00457d',645,'Sans',0,0,1.65)
 else:
  label(x,y,t,size,'#00457d',670,'Sans',space,r,1.9)
def town(x,y,name,u,v,main=False):
 circle(x,y,7 if main else 4.7,accent if main else ink,foam,1.65)
 if main: circle(x,y,2.8,foam)
 label(u,v,name,24 if main else 17.5,'#182d29',800 if main else 640,'Sans',1,0,1.65)
title()
compass(1418,185)
key()
# Sea labels
label(1356,1125,'台湾海峡',31,'#235d6b',520,'Serif',24,31)
label(1241,896,'泉州湾',19,'#1c5669',620,'Serif',4,-8)
label(1502,633,'湄洲湾',19,'#2b6474',590,'Serif',5,-17)
label(925,1099,'围头湾',17,'#245568',560,'Serif',4,4)
label(892,1180,'金门岛',17,'#384b40',600,'Sans',2,13,1.3)
# Mountain summit and river junction
for color,wid in [(foam,2.9),('#68371c',1.2)]:line([(654,204),(695,204)],color,wid)
poly([(700,194),(691,209),(709,209)],foam)
poly([(700,197),(694,207),(706,207)],'#763820')
label(613,196,'戴云山',22,'#552f1e',760,'Serif',4,0,2.1)
label(613,222,'1856 m',15,'#552f1e',670,'Sans',.4,0,1.6)
for col,lw in [(foam,3.4),('#005b8f',1.4)]:
 line([(935,219),(995,160),(1039,160)],col,lw)
circle(935,219,4,'#0066a5',foam,1)
watername(1100,159,'大樟溪',0,24,5)
for a in [(750,387,'德化县',750,410),(800,523,'永春县',808,499),(695,722,'安溪县',691,750),(889,796,'南安市',910,815),(1083,834,'泉州',1119,825,True),(1072,909,'晋江市',1041,927),(1122,965,'石狮市',1162,974),(1285,743,'惠安县',1273,716),(1393,670,'泉港区',1354,650)]:town(*a)
for a in [
 (771,111,'涌溪',-4,22,7),(934,279,'浐溪',68,20,6),(662,329,'国宝溪',-77,16.5),(803,242,'双芹溪',-22,16),
 (953,471,'湖洋溪',65,17.5),(722,504,'桃溪',12,21,7),(834,587,'诗溪',-3,18,5),
 (959,717,'东溪',-7,22,6),(950,589,'山美水库',15,15,1),
 (1044,586,'罗溪',25,18,4),
 (1091,758,'洛阳江',-35,20,2),(1079,664,'惠女水库',24,14,1),
 (1226,762,'黄塘溪',61,16),(1341,750,'林辋溪',69,17),
 (1041,783,'晋江',-8,25,8),(1008,859,'九十九溪',-3,17.5,1.5),
 (808,729,'西溪',-9,23,8),(371,423,'西溪上游',-4,17,2),(505,435,'坑仔口溪',67,16.5),
 (467,635,'龙潭溪',-33,18),(484,719,'蓝溪',-7,20,6),(633,792,'龙门溪',67,16),
 (225,521,'福前溪',6,17),(278,811,'龙涓溪',55,17),(812,797,'东田溪',19,15)
 ]:watername(*a)
preview(im,'view',1600)
if '--final' in sys.argv:
 meta=PngImagePlugin.PngInfo()
 meta.add_itxt('Title','泉州地形与水系')
 meta.add_itxt('Copyright','produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30. Hydrography and coast © OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright . 区划参考 阿里云 DataV。')
 im.save('泉州地形与水系.png',dpi=(300,300),pnginfo=meta)

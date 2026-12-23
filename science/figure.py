import os
from relief import *
from offset import correct
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from fontTools.ttLib import TTFont as FontData
from fontTools.pens.basePen import BasePen
from scipy.optimize import brentq
from PIL import PngImagePlugin
import math,sys,pymupdf
from functools import lru_cache
name='泉州地形与水系_科研版'
regional='--regional' in sys.argv
if regional:
 import region_layout as region
 cache=Path('work/full')
 name+='_全幅'
final='--final' in sys.argv
path=name+'.pdf' if final else str(cache/'proof.pdf')
notice='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30. Hydrography and coast © OpenStreetMap contributors, ODbL https://www.openstreetmap.org/copyright . 区划参考 阿里云 DataV。'
W,H=w/3,h/3
L,R,T,B=100,22,23,87
width=W+L+R;height=H+T+B
unit=180*mm/width
C=Canvas(path,pagesize=(width*unit,height*unit),pageCompression=1)
C.setTitle('泉州地形与水系')
C.setSubject(notice)
C.setAuthor('')
C.scale(unit,unit)
C.translate(L,H+B)
C.setLineCap(1);C.setLineJoin(1)
ink='#1d2325';muted='#39444b';blue='#004978';sea='#335d78';white='#ffffff';river='#096daf';stream='#4f9bc4'
@lru_cache(None)
def color(s):return HexColor(s)
def line(points,col=ink,lw=1,fill=None,close=False):
 p=C.beginPath()
 x,y=points[0]
 p.moveTo(x,-y)
 for x,y in points[1:]:p.lineTo(x,-y)
 if close:p.close()
 if col:C.setStrokeColor(color(col));C.setLineWidth(lw)
 if fill:C.setFillColor(color(fill))
 C.drawPath(p,stroke=int(col is not None),fill=int(fill is not None))
def rect(x,y,dx,dy,fill=None,edge=ink,lw=1):
 line([(x,y),(x+dx,y),(x+dx,y+dy),(x,y+dy)],edge,lw,fill,True)
def circle(x,y,r,fill,stroke=None,lw=1):
 C.setFillColor(color(fill))
 if stroke:C.setStrokeColor(color(stroke));C.setLineWidth(lw)
 C.circle(x,-y,r,stroke=int(stroke is not None),fill=1)
class Outline(BasePen):
 def __init__(self,glyphset,p):
  super().__init__(glyphset)
  self.p=p
 def _moveTo(self,a):self.p.moveTo(*a)
 def _lineTo(self,a):self.p.lineTo(*a)
 def _curveToOne(self,a,b,d):self.p.curveTo(*a,*b,*d)
 def _closePath(self):self.p.close()
fonts={}
for key,file in [('S',cache/'NotoSansSC-450.ttf'),('M',cache/'NotoSansSC-600.ttf'),('A',os.path.join(os.getenv('TERRAIN_FONTS','fonts'), 'arial.ttf')),('B',os.path.join(os.getenv('TERRAIN_FONTS','fonts'), 'arialbd.ttf'))]:
 pdfmetrics.registerFont(TTFont(key,str(file)))
 f=FontData(file)
 fonts[key]=(f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm)
def text(x,y,s,z=19,col=ink,font='S',angle=0,halo=0,align='center'):
 size=pdfmetrics.stringWidth(s,font,z)
 xx={'center':-.5*size,'left':0,'right':-size}[align]
 yy=-z*(.358 if font in ('A','B') else .38)
 C.saveState();C.translate(x,-y);C.rotate(angle)
 glyphs,cmap,upm=fonts[font]
 assert all(ord(u) in cmap for u in s),s
 if halo:
  dx=xx
  for a in s:
   C.saveState();C.translate(dx,yy);C.scale(z/upm,z/upm)
   p=C.beginPath();pen=Outline(glyphs,p)
   glyphs[cmap[ord(a)]].draw(pen)
   C.setStrokeColor(color(white));C.setLineWidth(halo*2*upm/z)
   C.drawPath(p,stroke=1,fill=0)
   C.restoreState()
   dx+=pdfmetrics.stringWidth(a,font,z)
 C.setFillColor(color(col));C.setFont(font,z)
 C.drawString(xx,yy,s);C.restoreState()
def geoframe():
 C.setLineCap(0)
 rect(0,0,W,H,None,ink,1.45)
 for a in range(117*12+6,119*12+2):
  lon=a/12
  for base in [0,H]:
   lat=brentq(lambda b:xy(lon,b)[1]/3-base,24,26.5)
   u=xy(lon,lat)[0]/3
   line([(u,base),(u,base+(1 if base else -1)*(9 if a%3==0 else 4.5))],ink,1.3)
   if base and a%3==0:text(u,H+26,f'{a//12}°{(a%12)*5:02}′E',19,ink,'A')
 for a in range(24*12+4,26*12+1):
  lat=a/12
  for side in [0,W]:
   lon=brentq(lambda b:xy(b,lat)[0]/3-side,117,119.5)
   v=xy(lon,lat)[1]/3
   line([(side,v),(side+(1 if side else -1)*(9 if a%3==0 else 4.5),v)],ink,1.3)
   if side==0 and a%3==0:text(-16,v,f'{a//12}°{(a%12)*5:02}′N',19,ink,'A',align='right')
 C.setLineCap(1)
def inset():
 regions=[]
 if regional:region.backdrop(C,rect,white,1160,20,415,390,.84,'#758389')
 else:rect(1160,20,415,390,white,'#758389',1)
 x=1185;y=383
 length=100000/1510
 for j in range(2):rect(x+j*length/2,y,length/2,5,[ink,white][j],ink,1.1)
 text(x,y-15,'0',17,ink,'A')
 text(x+length,y-15,'100',17,ink,'A')
 text(x+length+8,y+2,'km',17,ink,'A',align='left')
 for f in json.load(open('boundary/350000_full.json'))['features']:
  g=sh.transform(correct(shape(f['geometry']).buffer(0)),pr.transform,interleaved=False)
  regions.append((f['properties']['name'],g))
 def draw(g,bg,border,weight):
  for part in sh.get_parts(g.simplify(660)):
   if part.area<1.e6:continue
   coords=[(1375+x/1510,264-y/1510) for x,y in part.exterior.coords]
   line(coords,border,weight,bg,True)
 for t,g in regions:draw(g,'#eff1f1','#909ba1',.9)
 draw(sh.union_all([g for t,g in regions]),None,'#505b61',1.25)
 draw(dict(regions)['泉州市'],'#c36a47','#813a27',1.45)
 text(1333,155,'福建省',21,ink,'M',halo=1.7)
 line([(1395,266),(1468,306),(1488,306)],ink,1.25)
 circle(1395,266,3.8,ink,white,1)
 text(1498,306,'泉州市',20,ink,'M',align='left')
def northscale():
 if regional:return region.scale(C,text,line,rect,ink,white)
 x=85;y=102
 text(x,y-54,'N',23,ink,'B')
 line([(x,y-31),(x-15,y+33),(x,y+23),(x+15,y+33)],ink,1.8,white,True)
 line([(x,y-31),(x-15,y+33),(x,y+23)],ink,1,ink,True)
 x=153;y=117;delta=10000/step/3
 for i in range(3):
  rect(x+i*delta,y,delta,8,white if i%2 else ink,ink,1.35)
 for i in range(4):text(x+i*delta,y-16,str(i*10),19,ink,'A')
 text(x+delta*3+20,y+3,'km',19,ink,'A',align='left')
def legend():
 if regional:return region.key(C,text,line,rect,circle,color,cols,stops,ink,muted,river,stream,white)
 x=62;top=983;dx=455
 text(x,top,'高程 (m)',21,ink,'M',align='left')
 C.saveState()
 p=C.beginPath();p.rect(x,-top-43,dx,21)
 C.clipPath(p,stroke=0)
 C.linearGradient(x,0,x+dx,0,[color('#'+c) for c in cols],positions=[v/stops[-1] for v in stops])
 C.restoreState()
 rect(x,top+22,dx,21,None,muted,.88)
 for t in [0,400,800,1200,1600,1856]:
  u=x+dx*t/stops[-1]
  line([(u,top+43),(u,top+50)],muted,1.2)
  text(u,top+67,str(t),19,ink,'A')
 for x1,t,col,lw in [(x,'主要河流',river,3.7),(x+188,'其他河流',stream,1.65)]:
  line([(x1,1118),(x1+45,1118)],col,lw)
  text(x1+58,1118,t,19,align='left')
 rect(x,1162,45,15,'#479cca',None)
 text(x+58,1169,'内陆水面',19,align='left')
 circle(x+210,1169,5,ink)
 text(x+246,1169,'城镇',19,align='left')
 text(x,1232,'俯角 45°     垂直夸张 4.5 倍',18,muted,align='left')
 text(x,1269,'经纬度与东西向比例尺以海平面为基准',17.5,muted,align='left')
def draw_rivers():
 coords=np.load('work/linecoords.npz')
 levels={p['name']:p['rank'] for p,g in load('rivers/named.geojson')}
 paths=[]
 for t,P in coords.items():
  wid={1:3.65,2:2.5,3:1.55}[levels[t]]
  if t=='晋江':wid=4.9
  if t in ('桃溪','浐溪','涌溪'):wid=2.95
  if regional and t=='大樟溪':
   P=np.load(cache/'dazhang.npy')
   wid=2.45
  g=sh.LineString(P/3).simplify(.34)
  if regional:g=g.intersection(sh.box(2,2,W-2,H-2))
  if g.geom_type!='LineString':
   paths.extend((list(part.coords),wid) for part in sh.get_parts(g) if part.length>0)
   continue
  paths.append((list(g.coords),wid))
 for pts,wid in paths:line(pts,'#ebfafb',wid+1.28)
 for pts,wid in paths:line(pts,'#3986b5' if regional and wid==2.45 else river if wid>2 else '#297fb4',wid)
def rivertext(x,y,t,r=0,z=19):
 f='M' if z>=21 else 'S'
 if abs(r)>44:
  dy=z*1.1
  dx=-dy/np.tan(np.radians(r))
  for j,u in enumerate(t):
   k=j-(len(t)-1)/2
   text(x+dx*k,y+dy*k,u,z,blue,f,0,1.7)
 else:text(x,y,t,z,blue,f,r,1.75)
def annotations():
 for x,y,name,tx,ty in [(750,387,'德化县',750,412),(800,523,'永春县',810,498),(695,722,'安溪县',691,749),(889,796,'南安市',910,815),(1083,834,'泉州',1121,824),(1072,909,'晋江市',1041,927),(1122,965,'石狮市',1163,975),(1285,743,'惠安县',1273,716),(1393,670,'泉港区',1354,650)]:
  main=name=='泉州'
  circle(x,y,6.8 if main else 5.6,ink,white,1.65)
  if main:circle(x,y,2.65,white)
  text(tx,ty,name,23 if main else 18.7,ink,'M' if main else 'S',halo=1.75)
 for a in [
  (771,111,'涌溪',-4,21),(934,279,'浐溪',68,21),(662,329,'国宝溪',-77,18),(803,241,'双芹溪',-22,18),
  (953,471,'湖洋溪',65,19),(722,504,'桃溪',12,21),(834,586,'诗溪',-3,19),
  (959,717,'东溪',-7,22),(950,586,'山美水库',15,17.5),
  (1045,584,'罗溪',25,19),(1091,758,'洛阳江',-35,21),(1077,663,'惠女水库',24,17.5),
  (1226,762,'黄塘溪',61,18),(1341,750,'林辋溪',69,18),
  (1041,783,'晋江',-8,23),(1008,859,'九十九溪',-3,19),
  (808,729,'西溪',-9,22),(371,423,'西溪上游',-4,18),(505,435,'坑仔口溪',67,18),
  (467,635,'龙潭溪',-33,19),(484,719,'蓝溪',-7,20),(633,792,'龙门溪',67,18),
  (225,521,'福前溪',6,18),(278,811,'龙涓溪',55,18),(812,796,'东田溪',19,17.5)]:rivertext(*a)
 if regional:rivertext(1020,148,'大樟溪',14,21)
 else:
  line([(935,219),(997,162),(1036,162)],blue,1.35)
  circle(935,219,3.7,river,white,1)
  rivertext(1079,162,'大樟溪',0,21)
 for col,k in [(white,3.5),(ink,1.1)]:line([(651,204),(697,204)],col,k)
 line([(700,195),(693,208),(707,208)],white,1.7,ink,True)
 text(615,191,'戴云山',21,ink,'M',halo=1.7)
 text(615,216,'1856 m',18,ink,'A',halo=1.6)
 for x,y,t,z,r in [(1350,1120,'台   湾   海   峡',23,30),(1243,896,'泉州湾',19,-6),(1500,631,'湄洲湾',19,-14),(924,1099,'围头湾',18,4)]:
  text(x,y,t,z,sea,'S',r)
 text(892,1180,'金门岛',18,ink,'S',13,1.4)
C.drawImage(str(cache/'relief.png'),0,-H,W,H)
if regional:region.overlays(C,text,line,cache)
draw_rivers();annotations();inset();northscale();legend();geoframe()
text(0,H+63,'WGS 84   /   横轴墨卡托投影',17.5,muted,align='left')
text(W,H+63,'Copernicus GLO-30     ·     © OpenStreetMap 贡献者 (openstreetmap.org/copyright)     ·     阿里云 DataV',17.5,muted,align='right')
C.showPage();C.save()
pdf=pymupdf.open(path);page=pdf[0]
pix=page.get_pixmap(matrix=pymupdf.Matrix(1/unit,1/unit))
pix.save(str(cache/'proof.jpg'),jpg_quality=95)
(cache/'labels.txt').write_text(page.get_text())
if final:
 pix=page.get_pixmap(dpi=600)
 im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
 meta=PngImagePlugin.PngInfo()
 meta.add_itxt('Title','泉州地形与水系')
 meta.add_itxt('Copyright',notice)
 im.save(name+'.png',dpi=(600,600),pnginfo=meta)

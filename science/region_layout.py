"""Layout additions for the regional relief variant only."""
import numpy as np
from pathlib import Path
def backdrop(C,rect,white,x,y,w,h,alpha,edge):
 C.saveState()
 C.setFillColorRGB(1,1,1)
 C.setFillAlpha(alpha-.12)
 C.rect(x,-y-h,w,h,fill=1,stroke=0)
 rect(x,y,w,h,None,edge,1)
 C.restoreState()
def overlays(C,text,line,cache):
 borders=np.load(cache/'edges.npz')
 for coord in borders.values():
  line(coord,'#fffcf4',2.85)
  C.saveState();C.setDash([6,3])
  line(coord,'#524544',1.7)
  C.restoreState()
 for u,v,label in [(358,261,'三 明 市'),(112,412,'龙 岩 市'),(117,724,'漳 州 市'),(666,972,'厦 门 市'),(1255,516,'莆 田 市'),(1090,68,'福 州 市')]:
  text(u,v,label,21,'#545659','S',halo=1.75)
def scale(C,text,line,rect,ink,white):
 x=72;y=96
 text(x,y-53,'N',23,ink,'B',halo=2.0)
 line([(x,y-31),(x-15,y+33),(x,y+23),(x+15,y+33)],white,5,white,True)
 line([(x,y-31),(x-15,y+33),(x,y+23),(x+15,y+33)],ink,1.8,white,True)
 line([(x,y-31),(x-15,y+33),(x,y+23)],ink,1,ink,True)
 x=129;y=105;delta=10000/35/3
 rect(x-2,y-2,3*delta+4,12,white,None)
 for i in range(3):rect(x+i*delta,y,delta,8,white if i%2 else ink,ink,1.35)
 for i in range(4):text(x+i*delta,y-16,str(i*10),19,ink,'A',halo=1.8)
 text(x+delta*3+15,y+3,'km',19,ink,'A',halo=1.8,align='left')
def key(C,text,line,rect,circle,color,cols,stops,ink,muted,river,stream,white):
 backdrop(C,rect,white,25,1013,500,282,.85,'#758389')
 x=52;y=1044;dx=438
 text(x,y,'高程 (m)',20,ink,'M',align='left')
 C.saveState();p=C.beginPath();p.rect(x,-y-39,dx,19)
 C.clipPath(p,stroke=0)
 C.linearGradient(x,0,x+dx,0,[color('#'+c) for c in cols],positions=[v/stops[-1] for v in stops])
 C.restoreState()
 rect(x,y+20,dx,19,None,muted,.88)
 for t in [0,400,800,1200,1600,1856]:
  u=x+dx*t/stops[-1]
  line([(u,y+39),(u,y+46)],muted,1.2)
  text(u,y+61,str(t),19,ink,'A')
 for x1,t,col,lw in [(x,'主要河流',river,3.7),(x+160,'其他河流',stream,1.65)]:
  line([(x1,1152),(x1+42,1152)],col,lw)
  text(x1+52,1152,t,18.5,align='left')
 rect(x,1185,42,14,'#479cca',None)
 text(x+52,1192,'内陆水面',18.5,align='left')
 circle(x+181,1192,5,ink)
 text(x+212,1192,'城镇',18.5,align='left')
 C.saveState();C.setDash([6,3])
 line([(x+316,1152),(x+358,1152)],'#524544',1.7)
 C.restoreState()
 text(x+368,1152,'市界',18.5,align='left')
 line([(x+337,1186),(x+330,1197),(x+344,1197)],ink,1,ink,True)
 text(x+368,1192,'山峰',18.5,align='left')
 text(x,1234,'俯角 45°      垂直夸张 4.5 倍',17.8,muted,align='left')
 text(x,1267,'经纬度与东西向比例尺以海平面为基准',17.5,muted,align='left')

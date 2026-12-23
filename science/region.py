"""Continuous 3D terrain with muted surroundings."""
from relief import *
from scipy.ndimage import gaussian_filter1d
cache=Path('work/full')
row=np.load(cache/'row.npy')
z=np.load(cache/'z.npy')
xv=np.broadcast_to(np.arange(w,dtype='float32')[None,:],row.shape)
def fullmask(gs):
 return rasterize(gs,out_shape=z.shape,transform=aff,default_value=1,dtype='uint8')
def lift(v):
 return cv.remap(v,xv,row,cv.INTER_LINEAR)
def landshade():
 occ,sun=np.load(cache/'light.npy')
 l=np.zeros_like(z)
 for r,weight,stretch in [(1,.35,1.85),(3,.31,2.2),(10,.21,3.15),(32,.13,4.5)]:
  dy,dx=np.gradient(blur(z,r)*(stretch/step))
  nd=(.59*dx+.55*dy+.59)/np.sqrt(1+dx*dx+dy*dy)
  l+=weight*((nd.clip(-.5,1)-.59)*.52)
 l+=.19*(.16-occ)+.21*(.15-sun)+.095*(z-blur(z,18))/155+.06*(z-blur(z,65))/230
 l-=.063*np.exp(-z/195)+.008
 l=lift(l)*1.085-.012
 terrain=elev(lift(blur(z,1.4)))
 for i,col in enumerate([36,46,56]):
  b=terrain[:,:,i]
  b[:]=b+np.minimum(l,0)*(b-col)+np.maximum(l,0)*(258-.67*b)
 return uint(terrain)
if not (cache/'shaded.npy').exists():np.save(cache/'shaded',landshade())
terrain=np.load(cache/'shaded.npy')
land=lift(fullmask([g for _,g in load('boundary/land.geojson')])*255)>127
raw=lift(fullmask([g for _,g in load('boundary/city.geojson')])*255)
# Generalise sub-pixel folds in the administrative colour mask on steep ridges.
inside=(blur(raw,4)>128)
inside=cv.morphologyEx(inside.astype('uint8'),cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(13,13)))
inside=cv.morphologyEx(inside,cv.MORPH_OPEN,cv.getStructuringElement(cv.MORPH_ELLIPSE,(13,13)))
near=cv.dilate((~land).astype('uint8'),cv.getStructuringElement(cv.MORPH_ELLIPSE,(25,25)))
inside[near>0]=(raw[near>0]>127).astype('uint8')
inside=inside.astype(bool)
# Map outline follows the visible terrain, terminating at the coast.
curves,_=cv.findContours(inside.astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
cnt=max(curves,key=cv.contourArea)[:,0,:]
p=gaussian_filter1d(cnt.astype(float),4,axis=0,mode='wrap')
inland=near[cnt[:,1],cnt[:,0]]==0
gaps=np.flatnonzero(~inland)
pieces=[a for a in np.split(p,gaps) if len(a)>100]
if inland[0] and inland[-1] and len(pieces)>1:pieces=[np.vstack([pieces[-1],pieces[0]]),*pieces[1:-1]]
np.savez(cache/'edges.npz',**{str(i):np.array(sh.LineString(a/3).simplify(.55).coords) for i,a in enumerate(pieces)})
print('land border parts',len(pieces),[len(v) for v in pieces][:20],flush=True)
# Rerender the portion of the Dazhang beyond the old city clipping mask.
zh=blur(z,1.6)*.72+blur(z,4)*.28
g=next(g for p,g in load('rivers/named.geojson') if p['name']=='大樟溪')
v=np.array(g.segmentize(60).coords)
x=(v[:,0]-left)/step
y=(top-v[:,1])/step
height=gaussian_filter1d(zh[np.int32(y).clip(0,len(z)-1),np.int32(x).clip(0,w-1)],1.8)
np.save(cache/'dazhang',np.stack([x,y*s-height*c*ex/step],axis=1))
del zh
bg=terrain.copy()
grey=cv.cvtColor(terrain,cv.COLOR_RGB2GRAY)
for j,k in enumerate([244,246,246]):
 bg[:,:,j][~inside]=uint(.32*terrain[:,:,j][~inside]+.31*grey[~inside]+.37*k)
bg[~land]=[211,233,246]
coast=cv.morphologyEx(land.astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
bg[coast>0]=[125,162,180]
ridge=np.abs(row-np.roll(row,1,axis=0))>4
ridge=cv.dilate(ridge.astype('uint8'),np.ones((3,1),np.uint8)).astype(bool)|(coast>0)
bg[ridge]=blur(bg,.72)[ridge]
a=np.zeros_like(z,dtype='uint8')
for p,g in load('rivers/streams.geojson'):
 coords=np.array(g.coords)
 coords[:,0]=(coords[:,0]-left)/step
 coords[:,1]=(top-coords[:,1])/step
 wid=4 if p['rank']==2 else 3 if g.length>4300 else 2
 cv.polylines(a,[np.int32(np.round(coords*16))],False,255,wid,cv.LINE_AA,shift=4)
a=blur(lift(a),.52)
a[~land]=0
water=[g for p,g in load('rivers/water.geojson') if p['area_km2']>=.055 and not (g.centroid.x>step*1500 and not p['typ'] and not p['name'])]
filled=lift(fullmask(water)*255)
filled[~land]=0
for layer,tint in [(a,[63,144,190]),(filled,[71,156,202])]:
 y,x=np.nonzero(layer)
 t=layer[y,x].astype('f')[:,None]/255
 t[~inside[y,x]]*=.58
 bg[y,x]=uint(bg[y,x]*(1-t)+np.float32(tint)*t)
Image.fromarray(bg).save(cache/'relief.png',compress_level=2)
preview(Image.fromarray(bg),'full/base',1440)

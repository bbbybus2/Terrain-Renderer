"""Render projected raster layers for the journal figure; leave earlier rendering intact."""
from geo import *
from pathlib import Path
cache=Path('work/sci')
stops=[0,150,350,600,850,1100,1400,1650,1856]
cols=['a8cbae','c2d9b5','dbe4bf','f4eac9','e3c799','d2a379','b37a54','96573d','7d392a']
def elev(t):
 return np.stack([np.interp(t,stops,a).astype('float32') for a in np.array([list(bytes.fromhex(i)) for i in cols]).T],axis=-1)
def main():
 row=np.load('work/row.npy')
 d=np.load('work/depth.npy')
 m=np.load('work/mask.npy')
 z=np.load('work/z.npy')
 xv=np.broadcast_to(np.arange(w,dtype='float32')[None,:],row.shape)
 def lift(v):
  return cv.remap(v,xv,row,cv.INTER_LINEAR)
 # Use the same oblique grid and local terrain horizons as the original.
 occ,sun=np.load('work/light.npy')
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
 terrain=uint(terrain)
 ocean=1-mask([g for _,g in load('boundary/land.geojson')])
 dist=cv.distanceTransform(1-ocean,cv.DIST_L2,5)
 sea=cv.resize(ocean*255,(w,h),interpolation=cv.INTER_AREA)
 bg=np.full((h,w,3),255,np.uint8)
 bg[sea>120]=[218,236,246]
 coast=cv.morphologyEx((sea>120).astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
 bg[coast>0]=[127,164,184]
 side=(row>=0)&(d<1e4)&(d>=-11*np.clip((lift(dist)-3)/260,0,1))
 land=d>1e4
 mat=np.zeros((h,w),'f')
 for r,k in [(2,.16),(7,.28),(18,.28),(45,.28)]:
  gy,gx=np.gradient(blur(m.astype('f'),r))
  mat+=k*lift(gx/(np.hypot(gx,gy)+.0001))
 bg[side]=uint(np.array([179,182,181])[None,:]+(mat[side]*39+d[side]*.07)[:,None])
 bg[land]=terrain[land]
 edge=cv.morphologyEx((side|land).astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
 bg[edge>0]=uint(bg[edge>0].astype(float)*.84+np.float32([64,80,82])*.16)
 ridge=np.abs(row-np.roll(row,1,axis=0))>4
 ridge=cv.dilate(ridge.astype('uint8'),np.ones((3,1),np.uint8)).astype(bool)
 bg[ridge]=blur(bg,.72)[ridge]
 bg[edge>0]=blur(bg,.68)[edge>0]
 # Preserve the surface occlusion of small channels; named rivers are vector overlays.
 a=np.zeros_like(m)
 for p,g in load('rivers/streams.geojson'):
  coords=np.array(g.coords)
  coords[:,0]=(coords[:,0]-left)/step
  coords[:,1]=(top-coords[:,1])/step
  wid=4 if p['rank']==2 else 3 if g.length>4300 else 2
  cv.polylines(a,[np.int32(np.round(coords*16))],False,255,wid,cv.LINE_AA,shift=4)
 a=blur(lift(a),.52)
 a[~land]=0
 water=[g for p,g in load('rivers/water.geojson') if p['area_km2']>=.055 and not (g.centroid.x>step*1500 and not p['typ'] and not p['name'])]
 filled=lift(mask(water)*255)
 filled[~land]=0
 for layer,tint in [(a,[63,144,190]),(filled,[71,156,202])]:
  y,x=np.nonzero(layer)
  t=layer[y,x].astype('f')[:,None]/255
  bg[y,x]=uint(bg[y,x]*(1-t)+np.float32(tint)*t)
 Image.fromarray(bg).save(cache/'relief.png',compress_level=2)
 preview(Image.fromarray(bg),'sci/base',1400)
if __name__=='__main__':main()

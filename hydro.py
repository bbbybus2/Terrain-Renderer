from geo import *
from scipy.ndimage import gaussian_filter1d
z=np.load('work/z.npy')
z=blur(z,1.6)*.72+blur(z,4)*.28
row=np.load('work/row.npy')
d=np.load('work/depth.npy')
m=np.load('work/mask.npy')
land=d>1e4
city=load('boundary/city.geojson')[0][1]
sh.prepare(city)
bg=np.load('work/bg.npy')
def loc(geom):
 coords=np.array(geom.coords)
 x=(coords[:,0]-left)/step;y=(top-coords[:,1])/step
 iz=z[np.clip(np.int32(y),0,n-1),np.clip(np.int32(x),0,w-1)]
 if len(y)>8:
  iz=gaussian_filter1d(iz,1.8)
 return np.array([x,y*s-iz*(c*ex/step)]).T
water=[]
for p,g in load('rivers/water.geojson'):
 if p['area_km2']>=.055 and not (g.centroid.x>step*1500 and not p['typ'] and not p['name']):
  water.append(g)
 if p['name'] in ['惠女水库','山美水库','彭村水库','龙门滩水库']:
  print(p['name'],np.round(loc(g.centroid)[0]/3,1))
filled=cv.remap(mask(water)*255,np.broadcast_to(np.arange(w,dtype='f')[None,:],row.shape),row,cv.INTER_LINEAR)
filled[~land]=0
a=np.zeros_like(m)
b=np.zeros_like(filled)
q=np.zeros_like(filled)
lines={}
for route,target in [('streams',a),('named',b)]:
 for p,g in load('rivers/'+route+'.geojson'):
  if not city.intersects(g):continue
  name=p['name']
  wid={1:10,2:7,3:4}[p['rank']] if route=='named' else (5 if p['rank']==2 else 3 if g.length>4300 else 2)
  if name in ['晋江']:wid=14
  if name in ['桃溪','浐溪','涌溪']:wid=9
  clipped=g.intersection(city)
  if route=='named':
   print(name,round(clipped.length/1e3,1),end=' ')
  for line in sh.get_parts(clipped):
   if line.length<140:continue
   coords=loc(line.segmentize(60))
   if route=='named' and line.length>.42*clipped.length:
    lines[name]=coords
    print(' '.join('%d,%d'%tuple(v/3) for v in coords[np.linspace(0,len(coords)-1,9).astype(int)]),end='')
   if route=='streams':
    coords=np.array(line.coords)
    coords[:,0]=(coords[:,0]-left)/step
    coords[:,1]=(top-coords[:,1])/step
   v=np.int32(np.round(coords*16))
   cv.polylines(target,[v],False,255,wid,cv.LINE_AA,shift=4)
   if route=='named':cv.polylines(q,[v],False,255,wid+(4 if wid>4 else 1),cv.LINE_AA,shift=4)
  if route=='named':print()
np.savez('work/linecoords.npz',**lines)
for p,g in load('boundary/centers.geojson'):
 print(p['name'],np.round(loc(g)[0]/3,1))
print('peak',np.unravel_index(z.argmax(),z.shape),z.max())
def paint(mask,color,opacity):
 y,x=np.nonzero(mask)
 t=mask[y,x].astype('f')[:,None]*(opacity/255)
 bg[y,x]=uint(bg[y,x]*(1-t)+np.float32(color)*t)
a=cv.remap(a,np.broadcast_to(np.arange(w,dtype='f')[None,:],row.shape),row,cv.INTER_LINEAR)
a[~land]=0
a=cv.dilate(a,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)),iterations=1)
a=blur(a,.6)
a=uint(a*.83)
# Smooth the silhouettes while preserving the main river paths through hidden valleys
ridge=np.abs(row-np.roll(row,1,axis=0))>4
ridge=cv.dilate(ridge.astype('uint8'),np.ones((3,1),np.uint8)).astype(bool)
bg[ridge]=blur(bg,.68)[ridge]
q[~land]=0
b[~cv.dilate(land.astype('uint8'),np.ones((5,5),np.uint8)).astype(bool)]=0
q=blur(q,.45)
b=blur(b,.45)
paint(blur(cv.dilate(a,np.ones((3,3),np.uint8)),.5),(198,244,240),.42)
paint(q,(232,251,246),.73)
paint(a,(19,139,202),.92)
paint(b,(3,122,202),1.)
paint(filled,(23,143,202),.97)
np.save('work/map',bg)
preview(Image.fromarray(bg),'hydro',1600)

from geo import *
row=np.load('work/row.npy')
d=np.load('work/depth.npy')
m=np.load('work/mask.npy')
xv=np.arange(w,dtype='float32')[None,:]
yv=np.arange(h,dtype='float32')[:,None]
def lift(v):
 return cv.remap(v,np.broadcast_to(xv,row.shape),row,cv.INTER_LINEAR)
def mix(a,b,t):
 if isinstance(t,np.ndarray) and t.ndim==2:t=t[:,:,None]
 return a+(np.float32(b)-a)*t
ocean=1-mask([g for _,g in load('boundary/land.geojson')])
dist=cv.distanceTransform(1-ocean,cv.DIST_L2,5)
# Taper the cut face at the coastline
side=(row>=0)&(d<1e4)
thick=np.clip((lift(dist)-3)/260,0,1)
side &= (d>=-64*thick)
surface=d>1e4
solid=side|surface
def back():
 # the sea fades into the neutral ground outside the study area
 ox=(xv-w*.78)/1400;oy=(yv-h*.83)/1300
 strength=np.clip((yv-1350)/620,0,1)*np.clip((xv-1430)/680,0,1)
 strength*=np.clip((xv*.5+yv-3520)/230,0,1)
 strength=blur(strength,100)
 a=cv.resize(ocean.astype('float32'),(w,h),interpolation=cv.INTER_AREA)
 wave=cv.distanceTransform(cv.resize(1-m,(w,h),interpolation=cv.INTER_NEAREST),cv.DIST_L2,cv.DIST_MASK_PRECISE)
 a=blur(a,72)
 a=blur(a,85)
 t=np.minimum(1,a*1.66+.64*np.exp(-wave/85))*strength
 t*=np.minimum(1,np.maximum(0,(xv-1630)/580))
 t*=np.minimum(1,np.maximum(0,(yv-1460)/395))
 paper=np.float32([248,246,238])
 sea=mix(np.array([157,210,211],'f'),[104,174,192],1-np.exp(-wave/310))
 for k,tone in enumerate([.46,.38,.3,.26,.20,.16,.1,.06]):
  r=[9,19,33,52,77,109,150,200][k]
  sea=mix(sea,[248,255,247],tone*np.exp(-((blur(wave,1.6+k*.9)-r)/1.35)**2))
 sea=mix(sea,[72,153,163],.70*np.exp(-wave/8))
 bg=mix(paper,sea,t)
 del sea
 cast=solid.astype('f')*(1-.82*strength)
 for offset,spread,opacity in [(45,50,.21),(16,18,.2),(4,5,.27)]:
  shadow=blur(np.roll(cast,(offset,offset//2),(0,1)),spread)
  bg=mix(bg,[29,43,44],shadow*opacity)
 return uint(bg)
bg=back()
print('background',flush=True)
def sides():
 mat=np.zeros((h,w),'f')
 for r,k in [(1.8,.18),(6,.24),(21,.29),(48,.29)]:
  gy,gx=np.gradient(blur(m.astype('f'),r))
  mat+=k*lift((gx-gy*.38)/(np.hypot(gx,gy)+.0001))
 y,x=np.where(side)
 elev=d[y,x]
 atmos=np.clip(1+mat[y,x]*.43,.5,1.4)
 line=elev+np.sin(x/86)*1.5+np.sin(x/47)*.55
 color=np.stack([np.interp(line,[-64,-60,-55,-42,-39,-36,-21,-13,-8,0,50,150],b) for b in np.array([[96,90,76],[119,107,84],[138,123,98],[154,136,108],[124,110,94],[157,139,111],[166,151,124],[155,144,117],[176,164,130],[161,153,118],[172,157,123],[202,179,131]]).T],axis=1)
 color *= (atmos*(1+.015*np.sin(line*.72)+.025*np.cos(line*.34)))[:,None]
 bg[side]=uint(color)
sides()
land=lift(np.load('work/albedo.npy'))
bg[surface]=land[surface]
# Antialias the surface rim.
edge=cv.morphologyEx(solid.astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(bool)
bg[edge]=blur(bg,.78)[edge]
bg=uint(bg.astype('f')+np.random.default_rng(12).normal(0,1.6,solid.shape).astype('f')[:,:,None])
np.save('work/bg',bg)
preview(Image.fromarray(bg),'terrain',1520)

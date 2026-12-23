"""Full-frame elevation, illumination and oblique view; no administrative cutouts."""
from geo import *
from pathlib import Path
from rasterio.merge import merge
from rasterio.warp import reproject, Resampling
import ctypes as ct
cache=Path('work/full')
cache.mkdir(exist_ok=True)
pad=256
lib=ct.CDLL('work/rays.so')
ptr=lambda a:ct.c_void_p(a.ctypes.data)
tiles=sorted(Path('reference').rglob('*.tif'))
assert len(tiles)==9
a,t=merge(tiles)
z=np.full((n+pad,w),-9999,'f')
reproject(a[0],z,src_transform=t,src_crs=4326,dst_transform=aff,dst_crs=crs,resampling=Resampling.bilinear,num_threads=6,dst_nodata=-9999)
assert z.min()>-9999
del a
z[z<0]=0
print('DEM range',z.min(),z.max(),'top row',z[0].min(),z[0].max(),flush=True)
old=np.load('work/z.npy',mmap_mode='r')
print('diff inside',abs(old-z[:n])[np.load('work/mask.npy')>0].max())
np.save(cache/'z',z)
zs=blur(z,1.6)*.72+blur(z,4)*.28
m=np.ones_like(z,dtype='uint8')
row=np.full((h,w),-1,'f')
depth=np.zeros_like(row)
lib.project(w,len(z),h,ptr(zs),ptr(m),ct.c_float(s),ct.c_float(c*ex/step),ct.c_float(0),ptr(row),ptr(depth))
print('projection',row.min(),row.max(),'valid',np.mean(depth==1e5),flush=True)
assert np.all(depth==1e5)
np.save(cache/'row',row)
z=blur(z,.95)/step
res=np.zeros((2,len(z),w),'float32')
lib.lighting(w,len(z),ptr(z),ptr(res))
np.save(cache/'light',res)

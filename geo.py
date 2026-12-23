import numpy as np, json, os, cv2 as cv, shapely as sh, rasterio as rio
from pyproj import Transformer
from shapely.ops import transform
from shapely.geometry import shape
from rasterio.transform import from_origin
from rasterio.features import rasterize
from PIL import Image
cv.setNumThreads(6)
crs='+proj=tmerc +lat_0=25.15 +lon_0=118.29 +k=1 +datum=WGS84 +units=m +no_defs'
pr=Transformer.from_crs('EPSG:4326',crs,always_xy=True)
w,n=4800,5600
step=35
ang=np.radians(45)
s,c=np.sin(ang),np.cos(ang)
h=int(n*s)
ex=4.5
top=97500;left=-step*w/2
aff=from_origin(left,top,step,step)
def xy(x,y,z=0):
 a,b=pr.transform(x,y)
 return (a-left)/step,(top-b)/step*s-z/step*c*ex
def load(file):
 return [(f['properties'],transform(pr.transform,shape(f['geometry']))) for f in json.load(open(file))['features']]
def mask(shapes):
 return rasterize(shapes,out_shape=(n,w),transform=aff,default_value=1,dtype='uint8')
def blur(a,r):
 if r>10:
  k=max(1,int(r/5))
  b=cv.resize(a,(a.shape[1]//k,a.shape[0]//k),interpolation=cv.INTER_AREA)
  return cv.resize(blur(b,r/k),(a.shape[1],a.shape[0]),interpolation=cv.INTER_CUBIC)
 return cv.GaussianBlur(a,(0,0),r)
def uint(a):
 return a.clip(0,255).astype('uint8')
def preview(img,name='raw',width=1440):
 img.resize((width,round(img.height*width/img.width)),Image.Resampling.LANCZOS).save('work/'+name+'.jpg',quality=94)
stops=[0,55,135,260,450,650,860,1070,1290,1500,1700,1850]
cols=['e3e2b0','c8d998','a1c787','81b081','609a7c','7c9e6f','b5b06e','dbb678','ca8e57','ac7151','d7ad87','fff4d9']
def ramp(z):
 return np.stack([np.interp(z,stops,a).astype('float32') for a in np.array([list(bytes.fromhex(x)) for x in cols]).T],axis=-1)
if __name__=='__main__':
 from glob import glob
 from rasterio.merge import merge
 from rasterio.warp import reproject,Resampling
 a,t=merge(sorted(glob('reference/*.tif')))
 z=np.zeros((n,w),np.float32)
 reproject(a[0],z,src_transform=t,src_crs=4326,dst_transform=aff,dst_crs=crs,resampling=Resampling.bilinear,num_threads=6)
 z[z<0]=0
 print('max',z.max(),np.unravel_index(z.argmax(),z.shape))
 np.save('work/z',z)

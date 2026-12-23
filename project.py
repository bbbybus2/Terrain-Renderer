from geo import *
import ctypes as ct
from pathlib import Path
z=np.load('work/z.npy')
z=blur(z,1.6)*.72+blur(z,4)*.28
city=load('boundary/city.geojson' if Path('boundary/city.geojson').exists() else 'boundary/350500.json')
m=mask([g for _,g in city])
m=uint(blur(m.astype('f'),1)>.45)
row=np.full((h,w),-1,'f')
depth=np.zeros_like(row)
lib=ct.CDLL('work/rays.so')
def ptr(a):
 return ct.c_void_p(a.ctypes.data)
base=64
lib.project(w,n,h,ptr(z),ptr(m),ct.c_float(s),ct.c_float(c*ex/step),ct.c_float(base),ptr(row),ptr(depth))
np.save('work/row',row)
np.save('work/depth',depth)
np.save('work/mask',m)
print('bounds',cv.boundingRect((row>=0).astype('uint8')))

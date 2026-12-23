from geo import *
import ctypes as ct
z=np.load('work/z.npy')
z=blur(z,.95)/step
res=np.zeros((2,n,w),'float32')
lib=ct.CDLL('work/rays.so')
lib.lighting(w,n,ct.c_void_p(z.ctypes.data),ct.c_void_p(res.ctypes.data))
np.save('work/light',res)

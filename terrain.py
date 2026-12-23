from geo import *
import ctypes as ct
z=np.load('work/z.npy')
occ,sun=np.load('work/light.npy')
def illuminate():
 # Blend fine and regional relief. Slope aspects in image coordinates.
 light=0
 for r,weight,stretch in [(.95,.35,2.15),(3,.30,2.7),(11,.23,3.65),(32,.12,5.3)]:
  dy,dx=np.gradient(blur(z,r)*(stretch/step))
  nd=(.59*dx+.55*dy+.59)/np.sqrt(1+dx*dx+dy*dy)
  light+=weight*((nd.clip(-.5,1)-.59)*.60)
 light+=.25*(.24-occ)+.28*(.23-sun)
 light+=.11*(z-blur(z,18))/155
 light+=.075*(z-blur(z,65))/230
 light-=.115*np.exp(-z/195)+.036
 return light
light=illuminate()
print('shading',np.percentile(light[z>300],[1,5,25,50,75,95,99]))
color=ramp(blur(z,1.5))
for i,(shade,lit) in enumerate([(14,291),(47,262),(63,214)]):
 b=color[:,:,i]
 ratio=np.clip(1+light*1.18,.1,1)
 b[:]=b*ratio+shade*(1-ratio)+np.maximum(0,light)*lit*.83
color=uint(color)
np.save('work/albedo',color)

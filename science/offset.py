import numpy as np, shapely as s
def gcj_offset(lon,lat):
    x=lon-105
    y=lat-35
    rlat=np.deg2rad(lat)
    phi=np.pi*x
    psi=np.pi*y
    dbase=(20*np.sin(6*phi)+20*np.sin(2*phi))*2/3
    dlat=(-100+2*x+3*y+.2*y*y+.1*x*y+.2*np.sqrt(abs(x)) + dbase +
        (20*np.sin(psi)+40*np.sin(psi/3)+160*np.sin(psi/12)+320*np.sin(psi/30))*2/3)
    dlon=(300+x+2*y+.1*x*x+.1*x*y+.1*np.sqrt(abs(x)) + dbase +
        (20*np.sin(phi)+40*np.sin(phi/3)+150*np.sin(phi/12)+300*np.sin(phi/30))*2/3)
    a=6378245.0
    e2=.006693421622965943
    d=1-e2*np.sin(rlat)**2
    return np.rad2deg(dlon*np.sqrt(d)/(a*np.cos(rlat))), np.rad2deg(dlat*d**1.5/(a*(1-e2)))
def wgs(x,y):
    ax,ay=x,y
    for _ in range(6):
        dx,dy=gcj_offset(ax,ay)
        ax,ay=x-dx,y-dy
    return ax,ay
def correct(g):
    return s.transform(g,wgs,interleaved=False)

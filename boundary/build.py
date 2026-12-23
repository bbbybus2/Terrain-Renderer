"""Generate regional land and Quanzhou boundary polygons for topographic rendering.
Runs after extract.py. Use Python with numpy, shapely >= 2.1 and pyproj.
"""
from pathlib import Path
import json, math
import numpy as np
import shapely as s
from shapely.ops import linemerge, unary_union, polygonize, substring
from shapely.geometry import shape, mapping, Polygon, MultiPolygon, LineString, Point, box
from pyproj import Transformer
project=Transformer.from_crs(4326,32650,always_xy=True).transform
def km2(g):return s.transform(g,project,interleaved=False).area/1e6

# Standard approximation, inverse by fixed-point iteration, limited to the region.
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
def read(name):
    return json.load(open(name+'.json'))['features']
def save(name,features):
    a=[]
    for props,g in features:
        assert g.is_valid and not g.is_empty,(name,props,s.is_valid_reason(g))
        g=s.orient_polygons(g)
        a.append(dict(type='Feature',properties=props,geometry=mapping(g)))
    Path(name+'.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=a),ensure_ascii=False,separators=(',',':')))
def save1(name,title,g):
    save(name,[({'name':title},g)])
datav=correct(shape(read('350500')[0]['geometry']))
source_counties={}
places=[]
countyprops={}
for f in read('350500_full'):
    p=f['properties']
    props={'name':p['name'],'adcode':p['adcode']}
    g=correct(shape(f['geometry'])).buffer(0)
    source_counties[p['name']]=g
    countyprops[p['name']]=props
    c=Point(*wgs(*p['center']))
    print(p['name'],c,g.contains(c))
    places.append((props,c))
save('centers',places)
save1('datav_city','泉州市',datav)
save('datav_counties',[(countyprops[n],g) for n,g in source_counties.items()])
print('DataV area',km2(datav))
fujian=read('350000_full')
fjcity=next(shape(f['geometry']) for f in fujian if f['properties']['name']=='泉州市')
nearby=unary_union([shape(f['geometry']).boundary for f in fujian if f['properties']['name']!='泉州市'])
rough=correct(linemerge(fjcity.boundary.intersection(nearby)))
main=max(datav.geoms,key=lambda g:g.area)
raw=LineString(main.exterior.coords)
a=np.array(raw.coords)
i,j=sorted([np.argmin(np.linalg.norm(a-p,axis=1)) for p in [rough.coords[0],rough.coords[-1]]])
inland=LineString(a[i:j+1])
assert inland.length>5
if inland.coords[0][0]<inland.coords[-1][0]:inland=inland.reverse()
sea=s.from_wkb(Path('osm_coast.wkb').read_bytes())
bbox=box(117.30,24.16,119.55,26.14)
coast=max(sea.geoms,key=lambda g:g.length)
west=coast.project(Point(inland.coords[-1]))
east=coast.project(Point(inland.coords[0]))
qcoast=substring(coast,west,east)
print('inland',inland.coords[0],inland.coords[-1])
print('coast',qcoast.coords[0],qcoast.coords[-1])
print('coast crosses inland',qcoast.intersection(inland))
tmp=Polygon([*inland.coords,*qcoast.coords])
print('merged',km2(tmp),s.is_valid_reason(tmp))
print('nearby lands')
polys=list(polygonize(unary_union([bbox.boundary,sea])))
print(len(polys))
for p in sorted(polys,key=lambda g:-g.area)[:24]:print(km2(p),p.bounds,p.distance(datav),len(p.interiors))
print('whole intersection',inland.intersection(coast))
print('extra',km2(tmp.difference(max(polys,key=lambda g:g.area))))
ocean=next(z for z in polys if z.contains(Point(119.35,24.35)))
region_land=bbox.difference(ocean).union(source_counties['金门县'])
mainland=max(region_land.geoms,key=lambda g:g.area)
pieces=tmp.intersection(mainland)
print('pieces',pieces.geom_type,[km2(p) for p in s.get_parts(pieces)])
other=[p for p in region_land.geoms if p.area<.7 and p.intersects(datav)]
print('islands',len(other),sum(map(km2,other)))
for p in sorted(datav.geoms,key=lambda g:-g.area):
 if not p.intersects(region_land): print('missing',p.centroid,km2(p))
for p in datav.geoms:
    if not p.intersects(region_land):
        other.append(p)
region_land=unary_union([region_land,*other])
city=unary_union([pieces,*other])
save1('land','区域陆地',region_land)
save1('city','泉州市',city)
q_inland=linemerge(city.boundary.intersection(inland)) if city.boundary.intersection(inland).geom_type!='LineString' else city.boundary.intersection(inland)
q_coast=linemerge(city.boundary.difference(q_inland))
print('Lengths',q_inland.length,q_coast.length)
for g in sorted(s.get_parts(q_inland),key=lambda g:-g.length)[:3]:print(g.bounds,g.length)
save1('inland','泉州陆界',q_inland)
save1('coast','泉州海岸',q_coast)
print('City area',km2(city),city.bounds)
print('City symmetric difference vs region overlap',km2(city.difference(region_land)))
print('county initial difference',km2(datav.symmetric_difference(unary_union(list(source_counties.values())))))
internal=linemerge(unary_union([g.boundary for g in source_counties.values()]).difference(datav.boundary))
inlines=s.get_parts(internal)
print('internal',len(inlines))
for line in sorted(inlines,key=lambda g:-g.length):
 print('L',round(line.length,4),tuple(round(x,5) for x in line.coords[0]),tuple(round(x,5) for x in line.coords[-1]),line.is_ring,tuple(round(datav.boundary.distance(Point(p)),6) for p in [line.coords[0],line.coords[-1]]))
inlines_adj=[]
for l in inlines:
    c=list(l.coords)
    for idx in [0,-1]:
        pt=Point(c[idx])
        if city.contains(pt) and datav.boundary.distance(pt)<1e-10:
            delta=city.boundary.distance(pt)
            closest=city.boundary.interpolate(city.boundary.project(pt))
            print('extend',pt,delta,closest)
            c.insert((0 if idx==0 else len(c)),tuple(np.array(closest.coords[0])*1.05-np.array(c[idx])*.05))
    inlines_adj.append(LineString(c))
districts=list(polygonize(unary_union([city.boundary,*inlines_adj])))
covered={k:[] for k in source_counties}
for g in districts:
    if not city.contains(g.representative_point()):continue
    county=max(source_counties,key=lambda k:source_counties[k].intersection(g).area)
    covered[county].append(g)
district_geom={k:unary_union(v) for k,v in covered.items()}
for p,c in places:
 k=p['name'];print(k,km2(source_counties[k]),km2(district_geom[k]),district_geom[k].contains(c),km2(source_counties[k].symmetric_difference(district_geom[k])))
print('city mismatch',km2(city.symmetric_difference(unary_union(list(district_geom.values())))))
assert all(district_geom[p['name']].contains(c) for p,c in places)
assert km2(city.symmetric_difference(unary_union(list(district_geom.values()))))<.001
save('counties',[(countyprops[name],g) for name,g in district_geom.items()])
save1('internal','泉州区县内界',linemerge(city.intersection(internal)))

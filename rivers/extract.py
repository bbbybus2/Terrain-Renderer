from check import d
import geopandas as gp, shapely
w=gp.read_file("water.gpkg")
used=[]
def byname(n):return d.index[d.name==n].tolist()
named=[]
def coords(i):return list(d.loc[i].geometry.coords)
def collect(name,r,idx,addon=None):
 g=shapely.line_merge(shapely.MultiLineString(list(d.loc[idx].geometry)),directed=True)
 assert g.geom_type=='LineString',(name,g.geom_type)
 if addon:g=shapely.LineString(list(g.coords)+addon)
 assert not set(used).intersection(idx)
 used.extend(idx)
 named.append(dict(name=name,rank=r,osmid=','.join(map(str,d.loc[idx].id)),geometry=g))
 print(name,round(gp.GeoSeries([g],crs=4326).to_crs(32650).length[0]*0.001,1),'  '.join('%.5f  %.5f'%(p.x,p.y) for p in [g.interpolate(t,normalized=True) for t in [.25,.50,.75]]))

# Split three original ways at exact OSM confluence vertices. Preserve upstream branches.
def split_at(i,up,new_i):
 c=coords(i)
 x=c.index(coords(up)[-1])
 d.loc[new_i]=d.loc[i]
 d.loc[new_i,'geometry']=shapely.LineString(c[:x+1])
 d.loc[i,'geometry']=shapely.LineString(c[x:])
split_at(1,1229,10000)
split_at(415,1480,10001)
split_at(435,415,10002)
# Waterbody centrelines at Huinu reservoir and Luoyang sluice.
# Retain a water-only interpolation up to the reservoir wall, then span the 150 m dam face.
top=coords(435)[:-1]
res=[(118.5690,25.0828),(118.57108,25.08191),(118.57246,25.0818),(118.57288017,25.08098998)]
mouth=[(118.6642,24.97196),(118.6658,24.9674),(118.6674,24.9644),(118.67058,24.9601),(118.6716945,24.9585736)]
assert shapely.LineString([top[-1]]+res).difference(w.loc[202].geometry).length<1e-7
assert shapely.LineString([coords(910)[-1]]+mouth).difference(w.loc[12].geometry).length<1e-7
d.loc[435,'geometry']=shapely.LineString(top+res+[coords(2252)[0]])
collect('晋江',1,[26])
collect('西溪',1,[1186,340,1187,1185,1195,163,172,153,2,152,154,0,234,141])
collect('东溪',1,[139,198,417])
collect('桃溪',2,[2233,184,188,180,181,179,140])
collect('湖洋溪',2,[145,142,1197,1196])
collect('诗溪',2,[155,157,164,24,27,437,439])
collect('梅溪',3,[147])
collect('罗溪',2,[408,430,429,418])
collect('蓝溪',2,[1228,1227,1224,1223,614,1222,1225,1230,1229,1])
collect('英溪',3,[243])
collect('东田溪',3,[233])
collect('龙门溪',3,[300,10000])
collect('龙潭溪',2,[177,176,175,159,178])
collect('坑仔口溪',2,[191,156])
collect('九十九溪',2,[324,218])
collect('洛阳江',1,[1480,415,435,2252,412,413,910],mouth)
collect('黄塘溪',2,[219])
collect('林辋溪',2,[79])
collect('浐溪',2,[118,594])
collect('国宝溪',2,byname('国宝溪'))
collect('涌溪',2,byname('涌溪'))
collect('大樟溪',1,[115,121,114,117,119,116,53])
collect('梓溪',3,byname('梓溪'))
collect('双芹溪',3,[129])
collect('蕉溪',3,[130])
collect('石龙溪',3,[478])
collect('福前溪',2,[1560,50])
collect('龙涓溪',2,[851,1264,1263,1262,1261,345,1260])
n=gp.GeoDataFrame(named,crs='EPSG:4326')
n.to_file('named.geojson',driver='GeoJSON',coordinate_precision=7)
s=d[~d.index.isin(used)&(d.typ!='canal')&((d.l>0.65)|(d.typ=='river'))].copy()
s=s.set_crs(4326,allow_override=True)
s['rank']=3
s.loc[s.index.isin([414,2624,2625,411,939]),'rank']=2
s[['name','rank','id','geometry']].to_file('streams.geojson',driver='GeoJSON',coordinate_precision=7)

from pathlib import Path
import geopandas as gp
from shapely import Point
import hashlib
assert hashlib.md5(Path("fujian.pbf").read_bytes()).hexdigest()=="71b9c8c7b6da007bcd8747f401887edb"
n=gp.read_file("named.geojson").set_index('name')
assert n.crs.to_epsg()==4326 and not n.index.duplicated().any()
assert len(n)==28 and n.geometry.is_simple.all() and n.geometry.is_valid.all()
for file in ('streams.geojson','water.geojson'):
 data=gp.read_file(file)
 assert data.crs.to_epsg()==4326 and data.is_valid.all()
 print(file,len(data),data.crs,data.is_valid.value_counts())
n=n.to_crs(32650)
for a,b in [('西溪','晋江'),('东溪','晋江'),('桃溪','东溪'),('湖洋溪','东溪'),('诗溪','东溪'),('罗溪','东溪'),('梅溪','东溪'),('蓝溪','西溪'),('龙门溪','蓝溪'),('英溪','西溪'),('东田溪','西溪'),('龙潭溪','西溪'),('坑仔口溪','西溪'),('九十九溪','晋江'),('黄塘溪','洛阳江'),('浐溪','大樟溪'),('国宝溪','浐溪'),('涌溪','大樟溪'),('梓溪','涌溪'),('双芹溪','浐溪'),('蕉溪','浐溪'),('石龙溪','浐溪')]:
 g=n.loc[a].geometry
 h=n.loc[b].geometry
 distance=Point(g.coords[-1]).distance(h)
 print(a,b,'%0.1f m'%distance)
 assert distance<0.1

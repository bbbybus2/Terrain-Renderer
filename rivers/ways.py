import sys;sys.path.insert(0,"deps")
import osmium, json, geopandas as gpd, shapely
import os
bbox=shapely.box(117.35,24.25,119.3,26.0)
data=[]
class Ways(osmium.SimpleHandler):
 def way(self,w):
  typ=w.tags.get('waterway')
  if not typ in ('river','stream','canal'): return
  name=w.tags.get('name:zh-Hans') or w.tags.get('name:zh') or w.tags.get('name')
  if not name and typ=='canal': return
  try:
   ls=shapely.LineString([(n.lon,n.lat) for n in w.nodes])
  except: return
  if not ls.intersects(bbox):return
  data.append(dict(id=w.id,name=name or '',typ=typ,geometry=ls))
Ways().apply_file("fujian.pbf",locations=True)
gdf=gpd.GeoDataFrame(data,crs=4326)
gdf.to_file('ways.gpkg')
for (name,typ),d in gdf.groupby(['name','typ']):
 l=d.to_crs(32650).length.sum()/1000
 if l<4: continue
 print(name or '???',typ,len(d),round(l,1),' '.join('%.4f'%v for v in d.total_bounds))

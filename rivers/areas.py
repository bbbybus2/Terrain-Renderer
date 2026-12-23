import sys;sys.path.insert(0,"deps")
import osmium, json, geopandas as gpd, shapely
bbox=shapely.box(117.35,24.25,119.3,26.0)
data=[]
factory=osmium.geom.WKBFactory()
class Areas(osmium.SimpleHandler):
 def area(self,a):
  if a.tags.get('natural')!='water' and a.tags.get('waterway')!='riverbank' and a.tags.get('landuse')!='reservoir':return
  name=a.tags.get('name:zh-Hans') or a.tags.get('name:zh') or a.tags.get('name')
  typ=a.tags.get('water') or a.tags.get('waterway') or a.tags.get('landuse') or ''
  try:
   g=shapely.from_wkb(factory.create_multipolygon(a))
  except: return
  if g.area<0.0000025 or not g.intersects(bbox):return
  data.append(dict(id=a.id,name=name or '',typ=typ,geometry=g))
Areas().apply_file('fujian.pbf',locations=True)
gdf=gpd.GeoDataFrame(data,crs=4326)
gdf['area_km2']=gdf.to_crs(32650).area/1.e6
gdf.to_file('water.gpkg')
gdf.geometry=gdf.geometry.make_valid().simplify(.00012)
print(gdf[gdf.area_km2>1].drop(columns='geometry').to_string())
gdf.to_file('water.geojson',driver='GeoJSON',coordinate_precision=7)

from pathlib import Path
import sys
sys.path.insert(0, '../rivers/deps')
import osmium
from shapely.geometry import LineString, Polygon, box
from shapely.ops import linemerge,unary_union,polygonize
import shapely
bbox=box(117.30,24.16,119.55,26.14)
lines=[]
class Coasts(osmium.SimpleHandler):
 def way(self,w):
  if w.tags.get("natural")!="coastline":return
  try: l=LineString([(n.lon,n.lat) for n in w.nodes])
  except:return
  if l.intersects(bbox):lines.append(l.intersection(bbox))
Coasts().apply_file('../rivers/fujian.pbf',locations=True)
merged=linemerge(unary_union(lines))
print(len(merged.geoms),merged.bounds)
for l in sorted(merged.geoms,key=lambda x:-x.length)[:20]:
 print(l.length,l.coords[0],l.coords[-1],l.bounds,l.is_ring)
print('non-rings')
for l in merged.geoms:
 if not l.is_ring: print(l.length,l.coords[0],l.coords[-1],l.bounds)
open('osm_coast.wkb','wb').write(merged.wkb)

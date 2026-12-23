import geopandas as gp
d=gp.read_file('ways.gpkg').cx[117.6:118.97,24.48:25.85]
d['l']=d.to_crs(32650).length/1000
d['x1']=d.geometry.apply(lambda g:g.coords[0][0]); d['y1']=d.geometry.apply(lambda g:g.coords[0][1]); d['x2']=d.geometry.apply(lambda g:g.coords[-1][0]); d['y2']=d.geometry.apply(lambda g:g.coords[-1][1])
def show(d):
 print(d[['name','typ','l','x1','y1','x2','y2']].sort_values(['name','y1']).round(4).to_string())
if __name__=='__main__':
 show(d.loc[~(d.name=='') & (d.l>1)])
 print('unnamed')
 show(d.loc[(d.name=='') & (d.l>8)])

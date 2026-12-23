# 泉州地区地形图边界资料

全部输出均采用 WGS 84 地理坐标，依次为经度、纬度。市县范围用于地形图裁剪和注记，陆地轮廓不表示海域管辖范围，也不能用于勘界或面积统计。

## 可复现流程

在本目录执行 `python3 -B extract.py`，再执行 `python3 build.py`。前者依赖 `../rivers/fujian.pbf` 和 pyosmium，后者使用 NumPy、Shapely 2.1 以上版本及 pyproj。第一步会生成 `osm_coast.wkb`。

1. 以阿里云 DataV [泉州市](https://geo.datav.aliyun.com/areas_v3/bound/350500.json)、[泉州市下辖区域](https://geo.datav.aliyun.com/areas_v3/bound/350500_full.json) 及 [福建省下辖区域](https://geo.datav.aliyun.com/areas_v3/bound/350000_full.json) 为市、县概略界线与城区参考点，按 [DataV 的坐标系说明](https://www.alibabacloud.com/help/zh/datav/datav-7-0/user-guide/map-data-format-1) 将 GCJ-02 迭代转为近似 WGS 84。地市共边底图用于辨认泉州与厦门、莆田在海岸上的交界处。
2. 取 [Geofabrik 福建省摘录](https://download.geofabrik.de/asia/china/fujian.html) 的 OpenStreetMap 海岸线，将河口和海湾的陆地范围细化。数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) 使用。金门列岛与少数未被该提取包覆盖的岛礁保留 DataV 概略轮廓。县级分区以新岸线闭合，根据与原区县相交面积归属零散小块，适合区域尺度示意。外海小岛并未逐一核对。
3. `city.geojson` 含市域陆地与岛屿，`land.geojson` 为全区陆地遮罩，西南角 117.30°E、24.16°N，东北角 119.55°E、26.14°N。`inland.geojson`、`coast.geojson` 对应市域陆界与岸线，`counties.geojson` 为区县多边形，`internal.geojson` 为陆地区县内界。`centers.geojson` 为 DataV 的 center 点，表示城镇大致位置，不表明现政府或办公机构地址。
4. 以 EPSG:32650 检查区县合并结果与市域遮罩，几何均有效，12 个城镇参考点均落在其对应的面内，合并结果与市域陆地遮罩的对称差面积小于 1 平方米。此处仅验证数据内部一致性，不能据此推断地理定位精度。

`datav_city.geojson`、`datav_counties.geojson` 为更换岸线之前的对照文件。

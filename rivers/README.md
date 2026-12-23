# 泉州水系图层

制图使用 WGS 84 经纬度，图层均含市外几何，叠图时应裁切。源数据为 [Geofabrik 福建省 2026-12-17 版](https://download.geofabrik.de/asia/china/fujian/fujian-261217.osm.pbf) 的 OpenStreetMap 提取包。下载文件与发布方 MD5 校验值相符。数据署名为 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，衍生数据遵循 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。另存的 HydroRIVERS 备选数据包未参与制图。

## 文件

- `named.geojson` 含 28 条具名河线。每条线沿流向合并，`osmid` 记录参与的 OSM way 编号。无名河段按汇流关系和途经村镇推定名称。图中的河线是概化的中心线，不能用来量算官方河长或河宽。
- `streams.geojson` 含 971 条背景水道，已剔除前述具名线段。以 OSM 的 river 和部分 stream 为主，保留原始名称字段，不建议自动标注。
- `water.geojson` 含 864 个水面，多数为水库、河道水面。保留大致 0.025 平方公里以上的原始面并简化约 12 米。
- `rank` 用于图面线宽分级，1 较粗、2 居中、3 较细。分级综合水系位置和可读性。河长及分位点仅供图面布局，见 `positions.txt`。
- `verify.txt` 记录几何检验。具名线均为简单线，背景水道和水面均有效。逐一核对的 22 处上下游汇合点间距均小于 0.1 米。此项只检验数据内部连通。

## 河名取舍与局限

1. 依据[《泉州市志》第二卷第四章](https://data.fjdsfzw.org.cn/upload/Annals/2011/%E6%B3%89%E5%B7%9E%E5%B8%82%E5%BF%97/epub/ops/114.htm)的流向、乡镇与支流汇合关系识别无名河段。永春境内的东溪上游标桃溪，汇湖洋溪后标东溪。双溪口以下标晋江。九十九溪含北源，南源另留背景水道。晋江线至 OSM 岸线附近停止，感潮河口部分以水面表示。
2. 按[德化县政府公开资料第 15 页](https://www.dehua.gov.cn/zwgk/tzgg/202509/P020250917603634733551.pdf#page=15)，涌溪和浐溪在涌口汇流，汇流后为大樟溪。汇流点距泉州市域边缘约 1 公里，大樟溪大部在市界外。浐溪上游另按当地河段名保留国宝溪。
3. 洛阳江按[泉州市水利局资料](https://slj.quanzhou.gov.cn/zwgk/slxw/mtjj/202505/t20250512_3168016.htm)及[北高干渠输水工程资料第 137 至 139 页](https://sthjj.quanzhou.gov.cn/hjgl/hbsp/hpslqkgk/202306/P020250730772624946053.pdf#page=137)，沿罗溪镇、马甲镇、惠女水库、河市西溪、洛阳闸口串联。惠女水库出库段及洛阳闸上水面采用水面内的概化连接线。库区跨越约 150 米的坝体附近空档。河市东溪另留背景河线。
4. 蓝溪按[安溪项目公开环评水文资料第 144 页](https://sthjj.quanzhou.gov.cn/hjgl/hbsp/hpslqkgk/202509/P020250917615057494473.pdf#page=144)取芦田、西坪、虎邱至官桥的主流，包含 OSM 的小蓝溪，官桥以南为龙门溪。南安罗东溪标为罗溪，南安兰溪按旧志标东田溪。
5. 部分小支流缺失源头、穿越涵洞或入海口的短段，OSM 的未命名小溪覆盖不均。图中水体范围与水位、测绘年份有关。

## 复现

在本目录使用系统 Python 3，安装 pyosmium、Shapely 和 GeoPandas。保留同一日期、同一校验和的 `fujian.pbf`，依次执行 `python3 ways.py`、`python3 areas.py`、`python3 extract.py > positions.txt` 和 `python3 verify.py > verify.txt`。提取脚本按指定版本的中间图层行号挑选河段。使用其他日期的 PBF 需按 OSM ID 重新核对。

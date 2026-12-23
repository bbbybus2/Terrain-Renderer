# Terrain Renderer · 泉州地形与水系

沿晋江西溪、东溪一路看向泉州湾。这套制图脚本将高程瓦片、海岸线和河网投影到同一幅斜视地形图上，用 C++ 与 OpenMP 计算光照，再用 Python 绘制河流、地名和高程图例。

![泉州斜视地形图，从西北山地到东南海湾的河流水系](docs/quanzhou.jpg)

*泉州示例选注 23 条河流及山美、惠女两座水库。高程来自 Copernicus GLO-30，水系与海岸线来自 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，区划参考阿里云 DataV。*

## 运行条件

建议使用 Linux 或 WSL，安装支持 OpenMP 的 g++ 和 DejaVu 字体。在仓库根目录运行下列命令。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p reference work fonts
g++ -ffast-math -march=native -O3 -shared -fPIC -fopenmp rays.cpp -o work/rays.so
```

将 `NotoSansSC-VF.ttf` 和 `NotoSerifSC-VF.ttf` 放在 `fonts/`，也可将环境变量 `TERRAIN_FONTS` 设为已有字体目录。科研版还会在同一目录读取 `arial.ttf` 与 `arialbd.ttf`。字体和原始地理数据需另行准备。

## 准备图层

| 位置 | 文件与处理 |
| --- | --- |
| `reference/` | 下载 [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/) 中 N24、N25 与 E117、E118、E119 交叉的六幅 GeoTIFF |
| `rivers/fujian.pbf` | 按[水系说明](rivers/README.md)获取福建 OSM 摘录。脚本依赖 2026-12-17 快照中的河段顺序，换版本需重新核对河段及校验值 |
| `boundary/` | 按[边界说明](boundary/README.md)准备 `350500.json`、`350500_full.json`、`350000_full.json` |

```bash
(cd rivers && python ways.py && python areas.py && python extract.py > positions.txt && python verify.py)
(cd boundary && python extract.py && python build.py)
```

## 渲染与标注

```bash
python geo.py
python light.py
python project.py
python terrain.py
python render.py
python hydro.py > work/positions
python labels.py --final
```

输出为 `泉州地形与水系.png`，4800 × 3959 像素。只调整注记时，可保留 `work/map.npy` 并重跑最后一步。切换到其他地区时，需要更改投影中心、数据范围、河段选择与标注坐标。

地形网格为 35 米，正交投影俯角 45°，垂直夸张 4.5 倍。比例尺仅适用于东西向。水系线宽表示制图层级，不能据此估算流量。边界和岸线经过概化，仅供地形展示。

## Copernicus 数据声明

[Copernicus WorldDEM-30 许可与署名](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

## 科研版

生成的论文插图 PDF 排版宽 180 mm，高约 149.4 mm。地形、岸线、细小水道及水面为栅格。主要河道、文字、符号、定位图与高程色标为矢量。同版 PNG 为 4252 × 3531 像素、600 dpi。两种文件保留同一组 23 个河名。

**建议图注**　泉州市地形与主要水系。地势由西北山地向东南沿海降低，西溪和东溪在南安汇合为晋江，向东南注入泉州湾。主图使用 Copernicus GLO-30 数字表面模型，以 45° 俯角正交投影显示，垂直夸张 4.5 倍。右上角示泉州市在福建省的位置。

**坐标说明**　主图边框刻度以零高程平面计算，山顶等高处的显示位置会因斜视而北移，不能直接据图读取实际纬度。主比例尺仅适用于东西向。定位图用省级 DataV 文件内的地级市概略范围单独制图，比例尺独立。图面蓝线粗细用于辨别河道层次，不对应河宽或流量，灰色侧面只表示地形的裁切位置。

**重现方法**　在项目根目录保留前述流程生成的 work/z.npy、light.npy、mask.npy、row.npy、depth.npy 和 linecoords.npz 文件。科研版另使用 ReportLab、fontTools、PyMuPDF 和本机 Arial、Noto Sans SC 字体。修改图中文字时先重新生成字体子集。

```sh
mkdir -p work/sci
python3 science/font.py
PYTHONPATH=. python3 science/relief.py
PYTHONPATH=. python3 science/figure.py --final
```

## 科研版全幅图

全幅图保留科研版的经纬度范围、视角和比例尺，采用连续的地表替代泉州市域边缘的模型侧壁。原有的 6 幅高程数据加上 `reference/north/` 下 N26 行的 3 幅 Copernicus GLO-30 原始瓦片，用于补齐北侧地形。渲染时在南缘外多取 256 行网格，以涵盖斜视时可见的高地。核查每个图框内像素都有地表投影。

主图虚线为泉州市陆域概略界线，沿可见地形概化。市界外地形与河流以降低饱和度的颜色显示，灰字表示周边地级市的区域名称。图例中的高程色带以泉州市域内为准。大樟溪沿水道延伸至市外，市外小支流并未全部标注。六个周边市名依据同版福建省地级市区划放置，仅指示所在区域。

完成前面的基础渲染后，执行以下步骤。保留 `work/rays.so`、`work/linecoords.npz`、`work/z.npy` 及 `work/mask.npy`。调整光照参数后需重新计算 `work/full/shaded.npy`。

```sh
mkdir -p work/full
PYTHONPATH=. python3 science/region_data.py
PYTHONPATH=. python3 science/region.py
python3 science/font.py --regional
PYTHONPATH=. python3 science/figure.py --regional --final
```

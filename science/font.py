import os
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
import sys
root=Path('work/full' if '--regional' in sys.argv else 'work/sci')
glyphs=''.join(p.read_text() for p in [*Path("science").glob("*.py"),Path('labels.py')])+"方向垂直夸张倍俯角泉州市主河流行政界线省域市域其他支流高程水库城镇山峰经纬度海平面福建省千米投影等积海拔海岸线位置研究区高程投影距离东西向驻地次级主要河段"
for wt in [450,600]:
 f=TTFont(os.path.join(os.getenv('TERRAIN_FONTS','fonts'), 'NotoSansSC-VF.ttf'))
 s=subset.Subsetter()
 s.populate(text=glyphs+''.join(chr(i) for i in range(32,128))+'°′×©–')
 s.subset(f)
 instantiateVariableFont(f,{'wght':wt},inplace=True)
 for rec in f['name'].names:
  if rec.nameID in (1,4,6):
   rec.string=('NotoSansSC-'+str(wt)).encode(rec.getEncoding())
 f.save(root/('NotoSansSC-'+str(wt)+'.ttf'))

"""夏夏动态背景。纯标准库生成可离线操作的单文件 HTML。"""
from pathlib import Path
import math,json,argparse,html
SCENES=dict(line.split() for line in """aurora 极光松原
tide 暖日潮汐
ink 烟雨叠山
bamboo 竹影月白
dunes 流金沙丘
sail 云帆远洋
canyon 青雾峡谷
lotus 金鳞莲塘
grove 晨光森林
alpine 雪夜小屋
silk 蚕丝浪涌
prism 棱镜折光
bokeh 迷离光斑
warp 跃迁星轨
fiber 光纤瀑布
fireworks 烟火绽放
portal 霓虹环廊
galaxy 螺旋星系
eclipse 日冕食相
meteor 流星雨
jelly 荧光水母
coral 珊瑚花园
seed 风中蒲公英
reed 萤火芦苇
rain 雨夜都市
atom 电子云轨
grid 落日网格
hypno 黑白涡纹
fold 折纸飞群
chrome 液态银珠
bauhaus 几何舞台
ribbon 彩带穿梭
cube 晶体方阵
wave 律动声环
radar 深海声呐
honey 蜂巢信号
saturn 行星光环
dna 双螺旋
iris 花瓣万象
sand 星砂漏斗""".splitlines())
LAYOUTS=dict(line.split() for line in """full 全景放映
left 左侧留白
poster 圆拱画报
lake 水面倒影
strip 胶片长卷
triptych 错落三联
vinyl 黑胶唱片
kaleido 万花映镜
tv 复古电视
clock 悬浮时钟
prism 棱镜切片
polaroid 即显相纸""".splitlines())
def resolve(value,choices):
    v=str(value).strip().lower()
    if v.isdigit() and 1<=int(v)<=len(choices):return list(choices)[int(v)-1]
    for k,label in choices.items():
        if v in (k,label):return k
    raise ValueError('没有这个题材或构图，请用 --list 查看编号。')
def render(scene='aurora',layout='full',title='',speed=1):
    speed=float(speed)
    if not .1<=speed<=3 or not math.isfinite(speed):raise ValueError('速度范围为 0.1 到 3。')
    title=str(title).strip()
    if len(title)>48:raise ValueError('标题请控制在 48 字以内。')
    args=dict(scene=resolve(scene,SCENES),layout=resolve(layout,LAYOUTS),title=title,speed=speed,scenes=SCENES,layouts=LAYOUTS)
    prefix=Path(__file__).resolve().parents[1]/'assets'
    source=prefix/'backdrop'
    doc=(source/'stage.html').read_text(encoding='utf-8').replace('@@PAINT@@',(source/'paint.js').read_text(encoding='utf-8'))
    license=prefix/'LICENSE.txt'
    if license.is_file():doc+='\n<!--\n'+license.read_text(encoding='utf-8')+'\n-->\n'
    return doc.replace('@@CONFIG@@',json.dumps(args,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026'))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--list',action='store_true');p.add_argument('--scene',default='aurora');p.add_argument('--layout',default='full')
    p.add_argument('--title',default='');p.add_argument('--speed',type=float,default=1);p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.list:
        for d in (SCENES,LAYOUTS):print('　'.join(f'{i+1} {k} {v}' for i,(k,v) in enumerate(d.items())))
    else:
        if not a.out or a.out.suffix.lower()!='.html':p.error('请选择新的 HTML 文件名。')
        s=render(a.scene,a.layout,a.title,a.speed)
        with a.out.open('x',encoding='utf-8') as file:file.write(s)
        print(a.out)

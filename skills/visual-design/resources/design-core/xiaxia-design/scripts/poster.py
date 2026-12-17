"""离线封面设计工具。导出单文件网页，可在本地浏览器修改文字、图形并保存高清图片。"""
import argparse
import json
from pathlib import Path

# 主题的纸面、字色、主色、次色、高光色、字体。顺序与绘图模块一致。
themes = """glass 液态玻璃 e8f1fc 132848 186ffc 68fdef f6c5f3 sans
minimal 黑白极简 f8f7f3 181715 171719 b8bbbe e8e9e7 sans
brut 新粗野主义 ffe551 1c151a ff5370 7a57f4 fffff0 sans
analog 复古拟物 f0e4cb 362820 b5501f 888659 f5c24e serif
soft 新拟物 dfe7f1 2c3c5a 264ebe 8199c3 fbfeff sans
jelly 果冻软糖 fff5e8 682139 fc5574 ffbd37 f26751 sans
swiss 瑞士网格 f5f3eb 141315 f9391e 323237 e1dfd4 sans
bauhaus 包豪斯构成 f5ebd4 191e22 d53119 154a99 fdc123 sans
ink 留白水墨 f7f5e8 1d3030 9d291e 486461 b9c3b5 serif
pixel 像素街机 202449 fff2c2 ff8a75 7abffa ffd951 mono
metal 精密金属 d3dbe2 192129 1f5686 647489 f7fdff mono
print 双色孔版 fff1d8 11295a 1f459d ec533b eaa562 serif
terminal 磷光终端 061f17 c5ffcf 61ea86 19773e 91ff67 mono
paper 手工剪纸 fff4dc 512e31 d95331 1f685f f9ab52 serif
aurora 极光弥散 141738 eeffff 74f6ce 7f5df8 fbb5e6 sans
news 报刊社论 f7f4e9 22201b 9b3021 242827 958b7e serif
memphis 孟菲斯 f9d6e4 2b2251 6944e5 fd7048 ffdc44 sans
clay 黏土浮雕 f7edff 452558 7445c8 e990cb f3bc69 sans
blueprint 工程蓝图 16458c f0fafe b4e1ff 5996ed ffffff mono
eink 电子墨水 e8e9e4 181b20 15191c 777d7e fcfff8 mono
y2k 千禧镭射 ebe5ff 30204d 6642e8 63eaff fe77ca sans
deco 装饰艺术 123036 f3e5c3 efc475 8d713d fff0c8 serif
cork 软木手账 f8e8c3 462615 9b4528 577260 f4ca68 serif
neon 霓虹灯管 1d122a fbe6fa fc62c8 9d6aff 67eefa sans
ocean 深海声呐 03343e dcfffb 56e9ce 109697 aafff3 mono
linen 亚麻刺绣 f5efe3 2e422e 325937 c26447 96a660 serif
hud 赛车仪表 171b20 f4f8ee dbff23 f24521 525968 mono
pop 波普漫画 fff3bc 271931 e83151 36bdf2 fde11a sans
wood 木刻年轮 ffe8bc 492815 834121 cb7938 f5b564 serif
orbit 宇宙轨道 0f1631 f1f5ff acc4ff 7555d6 ffc879 sans
ticket 票据档案 fde4a2 322218 a3361d 326b61 fff6e3 mono
minimaljp 侘寂庭院 f1eee5 312d27 9b462c 464b35 c1b28d serif
cyber 赛博切角 191734 f2f0ff 6bf1ff fd538b 6b54ff mono
pastel 粉彩粉笔 fff0e9 5f3453 e680a4 89b7e9 f9bb5f serif
synth 合成波 241441 fff2fb ff81a2 8155ed fbc36f sans
bento 分格便当 f4f3f0 172438 2643e2 fdae5a 80cfba sans
circuit 透明电路 10463e e3fff7 cdf48c 40bc91 b3f7e4 mono
botanic 植物图谱 f8f7eb 213f2e 2d633c 85a352 dd931f serif
film 电影胶片 29261f fff1d5 f5bb67 b15839 89acc1 serif
fold 折纸几何 e5f6f7 1b3847 216382 6cc7ca f59367 sans"""
T = {v[0]: v[1:] for v in (row.split() for row in themes.splitlines())}
K = {
    'video': ['视频封面','把晚霞装进播放器','给一首歌，做一个会动的封面','3:4'],
    'note': ['知识卡片','留白的三种用法','划分层次　引导视线　留出呼吸','3:4'],
    'product': ['产品发布','微光阅读灯','从书桌到床头，轻轻转动就能调光','4:3'],
    'podcast': ['播客封面','下班后的两小时','聊聊工作以外，最想做的那件事','1:1'],
    'event': ['活动海报','海边音乐会','周六傍晚六点　白沙湾草地','3:4'],
    'quote': ['每日金句','慢慢走，风景会等你。','清晨写给自己的一句话','3:4'],
    'news': ['资讯头条','城市书房延长开放','周五起，夜间阅读区开放至十点','16:9'],
    'playlist': ['音乐歌单','沿海公路','三首歌，陪你把车开到日落','3:4'],
    'book': ['图书封面','山与海之间','一个建筑师的岛屿手记','3:4'],
    'invite': ['邀请函','来春天里坐坐','四月的第一个周末　花园茶室','3:4'],
    'course': ['课程海报','从零开始做动效','五节课，学会节奏、曲线和转场','4:3'],
    'album': ['音乐专辑','回声档案','在陌生的城市，收集熟悉的声音','1:1']
}
R = ['3:4','4:3','1:1','9:16','16:9']
def resolve(key, options):
    for k, info in options.items():
        if key in [k, info[0]]:return k
    raise ValueError('未找到「'+key+'」，请用 --list 查看可选项。')
def design(theme='glass', template='video', title='', subtitle='', author='', ratio=''):
    theme, template = resolve(theme,T), resolve(template,K)
    if ratio and ratio not in R:raise ValueError('画幅只支持 '+'、'.join(R))
    for s,n in [(title,36),(subtitle,64),(author,18)]:
        if len(s)>n:raise ValueError(f'「{s[:12]}…」请精简到 {n} 字以内。')
    data = dict(themes=T, templates=K, ratios=R, theme=theme, template=template, title=title.strip() or K[template][1], subtitle=subtitle.strip() or K[template][2], author=author.strip(), ratio=ratio or K[template][3], seed=0)
    html=(Path(__file__).resolve().parents[1]/'assets'/'poster'/'editor.html').read_text(encoding='utf-8')
    return html.replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k,default in [('theme','glass'),('template','video'),('title',''),('subtitle',''),('author',''),('ratio',''),('out','')]:
        p.add_argument('--'+k,default=default)
    p.add_argument('--list',action='store_true')
    opts=vars(p.parse_args())
    if opts.pop('list'):
        for group in [T,K]:print('  '.join(k+'='+v[0] for k,v in group.items()))
        print('画幅  '+'  '.join(R))
        return
    dest=opts.pop('out')
    if not dest or Path(dest).suffix.lower()!='.html':p.error('请用 --out 指定一个新的 .html 文件')
    try:
        html=design(**opts)
        with Path(dest).open('x',encoding='utf-8') as f:f.write(html)
    except (ValueError,OSError) as err:p.error(str(err))
    print(dest,'·',opts['theme'],'·',opts['template'])
if __name__=='__main__':main()

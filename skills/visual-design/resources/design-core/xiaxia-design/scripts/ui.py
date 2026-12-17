"""从已公开的夏夏动效中选取风格和功能，离线导出独立 HTML。仅使用 Python 标准库。"""
import argparse, functools, html, json, re, sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1]/'assets'
@functools.lru_cache(None)
def read(name):
    return json.loads((ASSETS/(name+'.json')).read_text(encoding='utf-8'))
def js(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))
L=read('library')
styles,roles,fx=L['styles'],L['roles'],L['special']
license_text=(ASSETS/'LICENSE.txt').read_text(encoding='utf-8')
def aliases(text):
    return {line.split()[0]:line.split()[1:] for line in text.strip().splitlines()}
S=aliases("""
glass AppleGlass 苹果透明玻璃 苹果液态玻璃 液态玻璃 透明玻璃 通透玻璃 磨砂玻璃 玻璃拟态 毛玻璃 苹果风 苹果 玻璃 ios macos visionos glassmorphism
minimal 黑白 极简 极简主义 冷淡风 黑白极简
brut 新粗野 粗野主义 粗野 撞色硬阴影
analog 复古拟物 老式收音机 模拟录音台 复古机械
soft 新拟物 柔和拟物 浮雕按钮 软拟物
jelly 果冻 软糖 Q弹 弹弹糖
swiss 瑞士 网格排版
bauhaus 包豪斯 包浩斯 三原色几何
ink 山水 水墨 宣纸 国风
pixel 像素 八位机 街机 8bit
metal 拉丝金属 金属 工业风 银色机械
print 孔版 双色印刷 risograph
terminal 磷光 黑客 终端 代码雨
paper 剪纸 纸雕 拼贴
aurora 弥散 极光
news 报刊 杂志 报纸 编辑风
memphis 孟菲斯
clay 粘土 黏土 橡皮泥
blueprint 蓝图 工程制图
eink 墨水屏 电子纸 电子墨水 电纸书
y2k 千禧 镭射
deco 装饰艺术 盖茨比
cork 软木 手帐 手账
neon 霓虹
ocean 深海 声呐
linen 亚麻 刺绣 针织
hud 赛车 仪表盘风
pop 波普 漫画
wood 木刻 木纹 原木
orbit 宇宙 太空 星球
ticket 票据 票根 车票
minimaljp 日系 侘寂 禅意
cyber 赛博朋克 赛博
pastel 粉彩 粉笔
synth 合成波 蒸汽波
bento 便当
circuit 电路
botanic 植物 花草
film 胶片 电影
fold 折纸
""")
R=aliases("""
player 音乐播放器 播放器 播放 暂停 音乐
precision 精调 刻度尺
favorite 点赞 爱心 收藏 喜欢
knob 旋钮 旋扭 旋转调节
switch 拨动开关 切换按钮 开关
gallery 轮播 相册 画廊 走马灯
dock 程序坞 工具坞 工具栏
bars 柱状图 条形图
line 折线图 趋势图 折线
flip-card 翻牌 翻转卡片 卡片翻转
month 日历 月历 选日
slider 滑块 滑条 滑杆 滑动条 音量条
network 关系图 关系网
keypad 键盘 数字输入
rank-table 排行榜 排序表格 表格
dialog 弹窗 对话框 弹框
bottom-nav 导航栏 底栏 底部导航
segments 分段器 分段
arrange 拖动排序 手动排序
gauge 仪表盘 仪表
sheet 抽屉 底部弹层 上拉面板
hold-confirm 长按 长按确认
rating 评分 打分 星星
area 面积图
radar 雷达
rewind 撤销
radio-cards 单选
tabs 选项卡 标签页
folding 折叠 手风琴
command 命令面板 快捷指令
dropdown 下拉
folders 文件夹 树形
wizard 引导 向导
notices 通知 消息
download 下载 进度条 加载
passphrase 密码 口令
suggest 搜索 联想
moments 时间轴 时间线
versus 对比条
lens 放大镜 探照灯
chips 多选 标签筛选
pagination 分页
stepper 计数器 步进
curtain 对比滑块 对比滑幕 前后对比
breadcrumbs 面包屑
heat 热力图 热图
ring 圆环 环形图
entry 表单
scatter 散点图
inline 换算
""")
F=aliases("""
xs-particles-local-dandelion 蒲公英 吹散花种
xs-particles-local-nebula 星云
xs-particles-local-flock 鸟群 群鸟
xs-particles-water-garden 锦鲤
xs-particles-medusa 水母
xs-particles-event-horizon 黑洞
xs-particles-local-floating-ink 浮墨
xs-lab-reaction-fan 表情扇
26-switch-lamp 拉绳台灯 拉绳开关
26-switch-sky 昼夜开关 日夜开关 昼夜切换
26-switch-glass 液态玻璃开关 透明玻璃开关 玻璃开关
27-progress-liquid 玻璃进度条
27-progress-zipper 拉链进度条 金属拉链
27-progress-ink 水墨进度条
28-volume-string 拨弦
28-volume-dbmeter 分贝表
22-keyboard-garden 花园键盘
22-keyboard-cat 猫咪键盘 猫猫键盘
""")
def norm(s):
    return re.sub(r'[\s_\-·]+','',s).casefold()
def matches(query,table,dic):
    q=norm(query)
    hits=[]
    for k,label in table.items():
        labels=label[:2] if table is styles else ([label[0]] if table is fx else [label])
        for token in [k]+labels+dic.get(k,[]):
            term=norm(token)
            if token==k and query!=k and k not in ('y2k','dock','hud','ios') and not re.search(r'(?<![a-z])'+re.escape(k)+r'(?![a-z])',query.lower()):continue
            if term and term in q:hits.append((q.index(term),-len(term),k))
    out=[];end=-1
    for at,size,key in sorted(hits):
        if at<end:continue
        end=at-size
        if key not in out:out.append(key)
    return out
def public_id(key):
    return key if key in fx else 'xs-'+key.replace('/','-')
def extract(key,title='',items=None):
    if key in fx:return (ASSETS/'special'/(key+'.html')).read_text(encoding='utf-8')
    st,role=key.split('/')
    token,original=read('params')[key]
    c=original.copy()
    if title:c['topic']=html.escape(title)
    if items:c['items']=[html.escape(v) for v in items]
    h=read('base'+('0' if token[0]<'8' else '8'))[token]
    label=html.escape((title or original['topic'])+' · '+roles[role]+' · '+c['style'])
    body=read('parts')
    return h.replace('@@TITLE@@',label)+'function mount(render){const root=document.querySelector("#stage");const c='+js(c)+';render(root,c);'+body['paint'][st]+'\n'+body['body'][role]
def notice(k):
    src=public_id(k)
    return '<!-- '+src+'\n'+('设计参考 '+L['refs'][src]+'\n' if src in L['refs'] else '')+license_text+'\n-->'
def component(k,title='',items=None):
    raw=extract(k,title,items)
    # 开启后保留一整圈转动，保证勾号正向
    if k.endswith('/switch'):
        raw=raw.replace('.ct.ct1 .ct-sw[aria-checked=true] i{transform:rotate(180deg)}','.ct.ct1 .ct-sw[aria-checked=true] i{transform:rotate(360deg)}')
    return raw+'\n'+notice(k)
def resolve(q,style='',role='',special=''):
    if special:
        if special not in fx:raise ValueError('没有该特写，请用 --list 查看。')
        return [special]
    h=matches(q,fx,F)
    s=style.split(',') if style else matches(q,styles,S)
    r=role.split(',') if role else matches(q,roles,R)
    if h and not style and not role and len(s)<=1 and len(r)<=1:return h
    if (style and not all(k in styles for k in s)) or (role and not all(k in roles for k in r)):raise ValueError('风格或控件编号不在目录中，请用 --list 查看。')
    if not s and not r:raise ValueError('未匹配到风格或功能。请用 --list 查看可选词，或按需求另行设计。')
    return [a+'/'+b for a in (s or ['glass']) for b in (r or ['player','switch','knob','dock'])]
def showcase(keys,title='',items=None):
    cards=[]
    for key in keys:
        if key in fx:label,hint=fx[key]
        else:
            st,r=key.split('/');label=styles[st][0]+' · '+roles[r];hint=styles[st][2]
        cards.append([key,label,hint,component(key,title,items)])
    scene=(ASSETS/'compare.html').read_text(encoding='utf-8')
    fields={'@@DATA@@':js(cards).replace('<','\\u003c'),'@@HEADING@@':html.escape(title or '动效试衣间')}
    return re.sub('@@DATA@@|@@HEADING@@',lambda m:fields[m[0]],scene)+'\n<!--\n'+license_text+'\n-->'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='?',default='')
    for k in ('style','role','special','title','items','app','out'):p.add_argument('--'+k,default='')
    p.add_argument('--list',action='store_true')
    a=p.parse_args()
    if a.list:
        for table in (styles,roles,fx):
            print('  '.join(k+'='+ (v[0] if isinstance(v,list) else v) for k,v in table.items()))
        return
    if not a.out or Path(a.out).suffix.lower()!='.html':p.error('请给出 --out 文件名.html')
    title=a.title.strip()
    if len(title)>32:p.error('标题请控制在 32 字以内')
    items=re.split('[,，]',a.items) if a.items else None
    if items and (len(items)!=6 or any(not t or len(t)>12 for t in items)):p.error('请提供 6 个用逗号分隔的短标签，每项 1 到 12 字')
    # 显式应用、控件和特写始终保留原入口。只有整站需求才交给建站脚本。
    if not (a.app or a.role or a.special or items) and a.query:
        location = str(Path(__file__).resolve().parent)
        if location not in sys.path:sys.path.insert(0, location)
        import webpage
        a.query=webpage.clean_query(a.query)
        if webpage.is_website(a.query):
            return webpage.generate(a.query, a.out, style=a.style, title=title)
        a.query=webpage.component_context(a.query)
    if not (a.app or a.style or a.role or a.special or items) and not re.search('组件|控件|对比|几种|并排|比较|切换风格',a.query):
        # 书名号、直角引号内可放应用名，避免把标题中的风格错当作设计要求
        quoted=r'[「《“『"]([^」》”』"]{1,32})[」》”』"]'
        named=re.search(r'(?:叫做?|取名|名字|命名|标题)(?:为|是|用)?[：: ]*'+quoted,a.query)
        if not named:
            named=re.search(r'[「《“『"]((?:落日|日落)邮局)[」》”』"]',a.query) or re.search(quoted,a.query)
        context=a.query if named is None else a.query[:named.start()]+a.query[named.end():]
        requested=matches(context,styles,S)
        alias=re.search('落日邮局|日落邮局',a.query)
        player=bool(re.search('音乐播放器|音乐播放页|听歌|真播放|播放器|随身听',context) or alias)
        multi=bool(re.search('播放器[、,，和与及]+(?:开关|旋钮|滑[杆条块]|点赞|收藏按钮|程序坞|日历)',context))
        if player and requested in ([],['glass']) and not multi:
            a.app='player'
        elif re.search('专注钟|专注计时|番茄钟|专注时钟',context) and requested in ([],['bauhaus']):
            a.app='focus'
        elif re.search('旅[途行游].{0,5}手[账帐]|旅行日记',context) and set(requested).issubset({'paper','cork','ticket'}):
            a.app='journal'
        if a.app and not title:
            title=named[1] if named else (alias[0] if alias else '')
    if a.special and (a.style or a.role or a.app):p.error('请单独指定特写编号')
    if a.app:
        apps=read('apps')
        if a.app not in apps or a.style or a.role or a.special or items:p.error('请用 --app 单独指定成品，改风格或控件请改用 --style 和 --role')
        name,src=apps[a.app]
        result=(ASSETS/(a.app+'.html')).read_text(encoding='utf-8').replace('__TITLE__',html.escape(title or name))
        keys=[src]
        credit='\n<!--\n'+license_text+'\n-->'
        result=result.replace('<meta charset=',credit+'\n<meta charset=',1) if a.app=='journal' else result+credit
    else:
        keys=resolve(a.query,a.style,a.role,a.special)
        if len(keys)>50:p.error('一次最多比较 50 个组件，请缩小范围')
        result=component(keys[0],title,items) if len(keys)==1 else showcase(keys,title,items)
    with Path(a.out).open('x',encoding='utf-8') as f:f.write(result)
    print(a.out, '·', ', '.join(keys), '·',len(result.encode()),'bytes')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as e:sys.exit('未导出。'+str(e))

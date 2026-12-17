"""无依赖演示文稿生成器。40 套独立构图，25 种版式。文本、曲线和图解用可编辑的原生形状构成。"""
import argparse, math, re, sys, zipfile, json, unicodedata as ud
from pathlib import Path
from html import escape
from contextlib import contextmanager
from math import pi, sin, cos
from itertools import count
from xml.etree.ElementTree import fromstring

# 主题色按背景、正文、第一重点、第二重点、第三重点排列。
THEMES="""
aurora 极光银环 080E26 F3FAFF 83E9FF A699FF 4082FA
eclipse 日蚀光晕 241522 FFF6E9 FFA484 FFD9A6 ED4564
prism 冰川棱镜 EAF2FB 07234B 084BBA 439FE0 78D6CE
vinyl 黑胶回放 241E20 FCEFE3 FFB155 FF7956 EBDFCB
silk 丝绸光幕 220E31 FBF0FF F4B2FF E98198 A263FF
ink 山水长卷 F6F2E8 18372F A43522 428175 8DB2A6
bamboo 竹影听风 EBF1E7 132E23 206348 A2442B 6A9958
lotus 荷塘月色 FBF0E7 4D2637 A42B49 308580 E59791
crane 云鹤衔日 1D3144 F6EDD9 FFC892 E76043 A4D9D4
fan 折扇春秋 F7ECDA 422A23 9C2F1A B18032 E5AE53
bauhaus 包豪斯构成 F8F1DC 181923 BE3216 1946B7 F4B720
signal 路标信号 F5EDDC 141F37 123EB9 EC4629 FFC429
paper 拼贴画室 FFEBDD 461D2F A43644 168782 FA974B
arch 拱廊回响 ECE3D6 252B2A 8D3E1C 275E57 E8A559
sport 赛道切片 142F68 FDFEF8 FAE54A FF7256 5CB2FF
atlas 翠岭等高线 063D38 F6F5D9 D1EF82 63D9A5 FFD976
delta 河口三角洲 ECF4ED 133942 02595E 56B199 EAB957
metro 城市轨道 F2F0E7 222524 B02E24 2356BD E7AE32
stars 星座地图 0B1830 F2F6FB D1B8FF 79C4F7 F8DB78
island 珊瑚岛屿 094968 FFF9D9 FFD68B 55DAD0 FF8056
bloom 紫藤花序 EFE8FF 391C65 6030AB EE72A2 A583EB
pearl 珍珠泡沫 FAECF5 4B1B3E 8C306C 819AFF E8A1C4
cherry 夏日樱桃 FFF0D8 571932 A3213B 175937 F26C65
iris 镜头光圈 1D213B F3F3FF B1C3FF A783FF FF88B0
shell 贝壳螺旋 F8E7DE 592719 AA3C1B C4855E ECAD90
circuit 电路迷宫 031E23 DFFCF2 5AFFB9 4ECCC6 B3D953
pulse 心跳脉冲 260C24 FFF1F2 FF8EA7 B447A0 FFA358
spectrum 彩色频谱 101018 F4F4FF 76DBFF C663EF FF9655
mesh 数字风洞 101744 F2F5FF 87E6FF 5A86FC E3B4FE
orbit 卫星轨道 E8EFF8 102840 104EAB 3097D0 ECA04B
sunrise 山谷日出 FFEDCF 492920 9F3218 E97443 F6B331
ocean 海上风帆 DEEFF7 0B3751 005975 2299BE F47742
desert 沙丘驼影 F7DBB7 512311 953C24 E89A4D C46031
forest 松林晨雾 133634 F4F7DD D9ECA2 7AB191 D5AA5F
alpine 雪线之上 DAEAF4 133052 174579 5686B2 E37056
tower 流光唱塔 161E36 E3F6FF 73ECFF 748DFB B489FF
stairs 进阶阶梯 FCEDD7 301D2E AC323A 173A79 ED843B
box 城市幕墙 EFF3E8 1B3130 16625A DB5946 EABC36
origami 折纸飞鸟 F1EDE8 201D35 4523A1 9882F3 FC6448
cube 空间魔方 171E28 F1F9F8 BDF16D 349F8C FFAB5C
"""
FAMILIES=['光影','东方','构成','地图','有机','数字','风景','空间']
# 显式列出每个版式接收的布局信息，命令行与文档同源。
LAYOUTS="""
cover 首页 大标题与副标题
agenda 目录 分栏条目索引
chapter 章节 章节数字与章节引言
summary 概览 重点结论与论据
split 左右双栏 两项观点的并排叙述
quote 引言 大字引文和署名
metric 指标 关键数字与三项拆解
data 横向条形 数值按行比较
columns 纵向柱形 柱高反映数值比例
trend 趋势 折线标出各项变化
share 构成 百分比分段及图例
matrix 四象限 分区归纳四项观察
table 明细表 栏目数值与说明
process 路线图 顺序节点与阶段动作
steps 阶梯 递进关系图
funnel 漏斗 逐层收窄的四级示意
cycle 循环 四步闭环流程
pyramid 金字塔 自下而上的三层结构
hub 关系图 中心主题与四个分支
compare 前后对照 从早期方案到当前方案
lesson 课程 一项核心知识与练习清单
faq 问答 逐项对照问题与解答
plan 计划 时间网格及阶段排期
closing 结尾 总结与下一步
background 留白背景 保留可编辑的主题插画
"""
themes={k:t for k,*t in (s.split() for s in THEMES.strip().splitlines())}
layouts={k:t for k,*t in (s.split() for s in LAYOUTS.strip().splitlines())}
NS='http://schemas.openxmlformats.org/'
drawing=NS+'drawingml/2006/main'
office=NS+'officeDocument/2006/relationships'
ppt=NS+'presentationml/2006/main'
rootns=f'xmlns:a="{drawing}" xmlns:r="{office}" xmlns:p="{ppt}"'
def u(v):return round(9525*v)
def sq(x):return str(round(x,3))
def mix(a,b,t):
    t=max(0,min(1,t))
    return ''.join('%02X'%round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (0,2,4))
def clean(s):
    return escape(re.sub('[\x00-\x08\x0b\x0c\x0e-\x1f]','',str(s)),quote=True)
def rel(*links):
    data=''.join(f'<Relationship Id="rId{i}" Type="{office}/{kind}" Target="{part}"/>' for i,(kind,part) in enumerate(links,1))
    return f'<Relationships xmlns="{NS}package/2006/relationships">{data}</Relationships>'
def paint(c):
    if not c:return '<a:noFill/>'
    if isinstance(c,str):return '<a:solidFill><a:srgbClr val="'+c+'"/></a:solidFill>'
    steps=[f'<a:gs pos="{round(i*100000/(len(c)-2))}"><a:srgbClr val="{k}"/></a:gs>' for i,k in enumerate(c[1:])]
    return '<a:gradFill rotWithShape="1"><a:gsLst>'+''.join(steps)+f'</a:gsLst><a:lin ang="{round((c[0]%360)*60000)}" scaled="1"/></a:gradFill>'
def width(s):
    return sum(1.02 if ud.east_asian_width(v) in ('F','W') else .32 if v in ' jilt,.:;|I' else .88 if v in 'MW@' else .63 if v.isdigit() else .71 for v in str(s))
def group_tree():
    return '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
class Page:
    def __init__(self,theme):
        self.key=theme
        self.serial=count(2)
        self.name,self.bg,self.fg,self.ac,self.b,self.c=themes[theme]
        self.family=list(themes).index(theme)//5
        self.line=mix(self.bg,self.fg,.24)
        self.muted=mix(self.bg,self.fg,.89)
        self.weak=mix(self.bg,self.fg,.08)
        self.xml=[]
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#{self.bg}"/>']
        self.height=720
    @contextmanager
    def group(self,name,x=0,y=0,size=0):
        # 画布为 1280 × 720，插画为 500 × 500。每组在演示文稿中可以拆开。
        n=next(self.serial)
        i,j=(500,500) if size else (1280,720)
        w,h=(size,size) if size else (1280,720)
        self.xml.append(f'<p:grpSp><p:nvGrpSpPr><p:cNvPr id="{n}" name="{clean(name)}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="{u(x)}" y="{u(y)}"/><a:ext cx="{u(w)}" cy="{u(h)}"/><a:chOff x="0" y="0"/><a:chExt cx="{u(i)}" cy="{u(j)}"/></a:xfrm></p:grpSpPr>')
        self.svg.append(f'<g transform="translate({x},{y}) scale({w/i})">')
        yield
        self.xml.append('</p:grpSp>')
        self.svg.append('</g>')
    def shape(self,kind,x,y,w,h,col,points=None,stroke=None,sw=1,name='图形',txt=None):
        n=next(self.serial)
        body=''
        nv='<p:cNvSpPr/>'
        bounds=f'<a:off x="{u(x)}" y="{u(y)}"/><a:ext cx="{u(w)}" cy="{u(h)}"/>'
        geo=f'<a:prstGeom prst="{kind}"><a:avLst/></a:prstGeom>'
        fill=paint(col)
        if not col:svgcol='none'
        elif isinstance(col,str):svgcol='#'+col
        else:
            stops=''.join(f'<stop offset="{i/(len(col)-2)}" stop-color="#{clr}"/>' for i,clr in enumerate(col[1:]))
            self.svg.append(f'<defs><linearGradient id="g{n}" x1="0%" y1="0%" x2="100%" y2="0%" gradientTransform="rotate({col[0]} .5 .5)">{stops}</linearGradient></defs>')
            svgcol=f'url(#g{n})'
        border=f'<a:ln w="{max(1,u(sw))}" cap="rnd">{paint(stroke)}<a:round/></a:ln>'
        style=f'fill="{svgcol}" stroke="{("#"+stroke) if stroke else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
        if points:
            path=''.join('<a:'+op+'><a:pt x="'+str(u(a-x))+'" y="'+str(u(b-y))+'"/></a:'+op+'>' for op,(a,b) in zip(['moveTo']+['lnTo']*(len(points)-1),points))
            if col:path+='<a:close/>'
            geo=f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="l" t="t" r="r" b="b"/><a:pathLst><a:path w="{u(w)}" h="{u(h)}" fill="{"norm" if col else "none"}" stroke="{1 if stroke else 0}">{path}</a:path></a:pathLst></a:custGeom>'
            d=' '.join(sq(a)+','+sq(b) for a,b in points)
            self.svg.append(f'<{"polygon" if col else "polyline"} points="{d}" {style}/>')
        elif txt:
            t,sz,color,bold,align,serif=txt
            nv='<p:cNvSpPr txBox="1"/>'
            east='Songti SC' if serif else 'PingFang SC'
            latin='Georgia' if serif else 'Arial'
            attr=f'lang="zh-CN" sz="{round(sz*75)}" b="{int(bold)}"'
            body=f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="{align}"><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft></a:pPr><a:r><a:rPr {attr}>{paint(color)}<a:latin typeface="{latin}"/><a:ea typeface="{east}"/></a:rPr><a:t>{clean(t)}</a:t></a:r></a:p></p:txBody>'
            anchor,xx={'l':('start',x),'ctr':('middle',x+w/2),'r':('end',x+w)}[align]
            self.svg.append(f'<text x="{xx}" y="{y+h/2+sz*.35}" fill="#{color}" font-family="{latin},{east},sans-serif" font-size="{sz}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{clean(t)}</text>')
        elif kind=='ellipse':self.svg.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2}" ry="{h/2}" {style}/>')
        else:self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {style}/>')
        self.xml.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{n}" name="{clean(name)} {n}"/>{nv}<p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>{bounds}</a:xfrm>{geo}{fill}{border}</p:spPr>{body}</p:sp>')
    def box(self,x,y,w,h,c):self.shape('rect',x,y,w,h,c,name='色块')
    def dot(self,x,y,r,c,stroke=None,sw=1):self.shape('ellipse',x-r,y-r,r*2,r*2,c,stroke=stroke,sw=sw,name='圆形')
    def poly(self,pts,c=None,lc=None,sw=1):
        xs,ys=zip(*pts)
        self.shape('rect',min(xs),min(ys),max(.01,max(xs)-min(xs)),max(.01,max(ys)-min(ys)),c,pts,lc,sw,'轮廓')
    def lineTo(self,x,y,X,Y,c=None,w=1):self.poly([(x,y),(X,Y)],None,c or self.line,w)
    def t(self,x,y,width_px,t,sz=26,c=None,b=False,align='l',serif=None):
        if t=='':return
        actual=min(sz,width_px/max(.1,width(t)))
        if actual<12:raise ValueError('文字过长，请分句或缩短：'+str(t)[:23])
        h=actual*1.3
        self.shape('rect',x,y-h/2,width_px,h,None,name=str(t)[:22],txt=(t,actual,c or self.fg,b,align,self.family==1 if serif is None else serif))
    def wrap(self,x,y,w,text,sz,lines=2,c=None,bold=False):
        text=str(text)
        if not text:return
        if '\n' in text:
            lines0=text.splitlines()
            if len(lines0)>lines:raise ValueError('手动换行超过可用行数')
            for j,part in enumerate(lines0):self.t(x,y+(j-(len(lines0)-1)/2)*sz*1.28,w,part,sz,c,bold)
            return
        if width(text)*sz<=w*1.09:
            self.t(x,y,w,text,sz,c,bold)
            return
        for size in range(sz,14,-1):
            rows=['']
            for token in re.findall(r'[A-Za-z0-9]+|.',str(text)):
                if width(rows[-1]+token)*size>w:rows.append('')
                rows[-1]+=token
            if len(rows)<=lines:
                # 中文标点不应单独占一行，短句平衡两行字数。
                if len(rows)>1 and width(rows[-1])<width(rows[-2])*.47:
                    full=''.join(rows[-2:])
                    cut=len(full)//2
                    near=[i for i in range(1,len(full)) if full[i-1] in '，。；、！？' and abs(i-cut)<=max(2,len(full)*.26)]
                    if near:cut=min(near,key=lambda i:abs(i-cut))
                    if not re.search('[a-zA-Z0-9]',full) and max(width(full[:cut]),width(full[cut:]))*size<=w:rows[-2:]=[full[:cut],full[cut:]]
                if not any(r and r[0] in '，。；、！？）」' for r in rows):break
        if len(rows)>lines:raise ValueError('段落过长，请缩短：'+str(text)[:23])
        for i,s in enumerate(rows):self.t(x,y+(i-(len(rows)-1)/2)*size*1.28,w,s,size,c,bold)
    def slide(self):
        return f'<p:sld {rootns}><p:cSld><p:bg><p:bgPr>{paint(self.bg)}<a:effectLst/></p:bgPr></p:bg><p:spTree>{group_tree()}{"".join(self.xml)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
def arc(x,y,r,start=0,end=360,sy=1,turn=0,count=80):
    a=turn*pi/180
    return [(x+r*(cos(t)*cos(a)-sy*sin(t)*sin(a)),y+r*(cos(t)*sin(a)+sy*sin(t)*cos(a))) for t in ((start+(end-start)*k/count)*pi/180 for k in range(count+1))]
def art(p,x0,y0,size):
    with p.group(p.name+' · 可编辑插图',x0,y0,size):
        k=p.key
        g,f,a,b,c=p.bg,p.fg,p.ac,p.b,p.c
        L,P,D,B=p.lineTo,p.poly,p.dot,p.box
        grad=lambda x,y,ang=90:(ang,x,y)
        def star(x,y,w,color):
            P([(x,y-w),(x+w*.14,y-w*.15),(x+w*.68,y),(x+w*.14,y+w*.15),(x,y+w),(x-w*.14,y+w*.15),(x-w*.68,y),(x-w*.14,y-w*.15)],color)
        def sphere(x,y,r,color):
            D(x,y,r,(56,'FFFFFF',mix('FFFFFF',color,.48),color,mix(g,color,.32)))
            P(arc(x,y,r*.92,209,279),None,mix(color,'FFFFFF',.84),r*.023)
        def bird(x,y,s,col):
            P([(x-s,y),(x-s*.45,y-s*.06),(x,y+s*.2),(x+s*.36,y-s*.22),(x+s,y-s*.36),(x+s*.45,y-s*.12),(x,y+s*.38),(x-s*.45,y+s*.03)],col)
        def tiles(x,y,w,h,col):
            P([(x,y),(x-w,y-w*.51),(x-w,y+h-w*.51),(x,y+h)],grad(col,mix(col,g,.23)))
            P([(x,y),(x+w,y-w*.51),(x+w,y+h-w*.51),(x,y+h)],grad(mix(col,'13182C',.33),mix(col,'13182C',.64)))
            P([(x,y),(x-w,y-w*.51),(x,y-w*1.02),(x+w,y-w*.51)],grad(mix(col,'FFFFFF',.68),col,28))
        if k=='aurora':
            for i in range(5):
                P(arc(250,250,224-i*6,0,360,.72,-48),None,mix(g,c,.18+.09*i),1.2)
            for i,col in enumerate([(128,'233776',c,'EAFFFF',a,'1A3594','445FFC'),(27,'B292FF','FFFFFF','646DE1','241459','ACF7FF'),(115,'17266A',b,'EAFFFF',c)]):
                r=217-i*41
                P(arc(250,250,r,0,360,.73,-48)+arc(256,258,r-38,360,0,.73,-48),col)
                P(arc(250,250,r,167,295,.73,-48),None,mix(a,f,.72),1.65)
            sphere(244,251,69,b)
            sphere(397,90,34,a)
            star(112,333,38,f);star(361,112,13,a)
        elif k=='eclipse':
            for i in range(10):D(250,248,228-6*i,None,mix(g,c,.14+.055*i),1.8)
            D(250,248,169,(65,b,a,c))
            D(270,229,147,(55,g,g,mix(g,c,.26)))
            star(118,363,42,b);star(405,141,22,f);star(206,131,12,a)
        elif k=='prism':
            A=(247,30);Z=(260,468);pts=[(37,255),(160,175),(305,147),(471,232),(354,326),(162,312),(37,255)]
            for j in range(3):
                P([A,*pts[j:j+2]],grad([a,b,c][j],'FFFFFF',60+j*45))
                P([Z,*pts[j:j+2]],grad([c,a,b][j],f,80+j*45))
            for j in range(3,6):
                P([Z,*pts[j:j+2]],grad([a,b,c][j-3],['ECFFFF','8FBDEB',a][j-3],40*j))
            P([pts[0],pts[3],pts[5]],grad('FFFFFF',c,32));P([pts[3],pts[4],pts[5]],grad(a,b))
            star(165,185,52,'FFFFFF')
        elif k=='vinyl':
            D(252,246,214,(22,'070709','37343D','100F16','403B43','070709'))
            for i in range(23):D(252,246,102+i*4.6,None,mix(c,g,.7+i%3*.09),.9)
            D(252,246,92,b);D(252,246,68,None,a,2);D(252,246,10,g)
            P([(444,52),(459,251),(389,356)],None,c,10);D(444,52,25,a);L(400,345,366,379,c,22)
        elif k=='silk':
            # 每缕丝带沿双曲线簇收窄，交叠处保留细高光。
            for j in range(30):
                line=[];rim=[]
                for i in range(81):
                    u=i/80;v=j/29-.5
                    z=sin(pi*u)**.78
                    x=14+472*u+z*v*42
                    y=309+85*sin(2*pi*u+.37)+z*(91*cos(7.7*u+2.8*v)+194*v+30*sin(5*v))
                    line.append((x,y));rim.append((x,y+12*z))
                P(line+rim[::-1],(21,mix(c,g,.3),mix(b,c,j/30),mix(a,'FFFFFF',.48),c))
                P(line,None,mix(a,b,j/29),.85)
        elif k=='ink':
            D(333,127,57,a)
            for j in range(5):
                def ridge(i):
                    return 165+j*53+45*sin(i*.065+j*1.3)+17*sin(i*.205+j*1.2)+6*sin(i*.79+j*3)+2.6*sin(i*3.45)+10*sin(i*.14)
                pts=[(11+i*478/168,ridge(i)) for i in range(169)]
                col=mix(c,f,j*.239)
                P(pts+[(489,452),(11,452)],(90,col,mix(col,g,.29),g,g))
                P(pts,None,col,.68)
            for j in range(3):bird(136+j*32,100+11*sin(j*4),13-j*2,f)
            for j in range(6):L(225+85*cos(j*4),414+j*6,360+64*cos(j*4),414+j*6,mix(f,g,.55+j*.06),1.4)
        elif k=='bamboo':
            D(188,215,155,grad(mix(g,c,.5),g));D(333,124,44,b)
            for x,dx,col in [(74,22,c),(399,-39,a),(284,-16,f)]:
                for j in range(5):
                    u0,v=x+dx*j,463-83*j
                    L(u0,v,u0+dx,v-71,col,12-1.5*j)
                    if j%2:
                        for i in range(5):
                            xx=108*cos(i*1.95+j*.6);yy=-94*sin(i*1.3)
                            P([(u0,v),(u0+xx*.64-6,v+yy*.36-8),(u0+xx,v+yy),(u0+xx*.64+6,v+yy*.36+3)],grad(col,mix(col,g,.25),33))
        elif k=='lotus':
            for i in range(5):
                x=250+149*cos(i*1.3);y=329+56*sin(i*1.3)
                P(arc(x,y,81,34,366,.49,i*5)+[(x,y)],grad(b,mix(f,b,.44)))
            for j in range(-4,5):
                P([(242,344),(215+j*34,290),(249+j*51,96+9*j*j),(293+j*27,265),(270,326)],(70,c,'FFF8EA',a))
            D(253,300,19,'FFBD40');D(384,105,41,mix(a,g,.68))
        elif k=='crane':
            D(250,223,166,(85,a,c,b))
            for i in range(6):L(65,291+i*25,436,291+i*25,g,3+i*2)
            P([(20,180),(110,153),(206,212),(340,58),(417,36),(284,243),(256,269),(191,243)],grad('FFFFFF','FCE8D4'))
            P([(20,180),(110,153),(206,212),(130,191)],'121C2A')
            P([(259,242),(393,196),(413,203),(292,265),(109,275)],f)
            D(407,199,9,b);P([(412,196),(477,217),(409,206)],'101932')
        elif k=='fan':
            for i in range(23):
                t=-160+i*6
                P(arc(250,370,233,t,t+6.04,count=9)+arc(250,370,64,t+6,t,count=3),(35,(b,c)[i%2],(c,a)[i%2]))
                P(arc(250,370,230,t,t+6,count=8)+arc(250,370,190,t+6,t,count=8),a if i%2 else mix(a,b,.36))
                L(250,376,*arc(250,370,112,t,t,count=1)[0],f,2.8)
            D(250,376,12,f);L(250,385,250,450,b,3);B(241,421,18,39,a)
        elif k=='bauhaus':
            B(28,28,221,221,b);D(138,138,110,c);B(249,28,221,221,a)
            P([(249,249),(470,249),(470,28)],f)
            P(arc(249,249,221,90,180)+[(249,249)],a)
            for i in range(6):B(249+i*37,249,18,221,f)
            D(359,359,66,g);D(359,359,46,c)
        elif k=='signal':
            B(217,53,50,397,f);B(217,70,11,377,mix(f,g,.4))
            for x,y,s,shade in [(51,69,1,a),(454,255,-1,b)]:
                P([(x,y),(x+s*318,y),(x+s*405,y+75),(x+s*318,y+150),(x,y+150)],shade)
                for i in range(3):
                    m=x+s*(61+95*i)
                    P([(m,y+34),(m+s*52,y+75),(m,y+116)],None,c if i==2 else g,18)
                for n in [17,133]:D(242,y+n,4,g)
            B(151,447,182,14,f)
        elif k=='paper':
            P([(24,145),(312,42),(458,349),(167,466)],b)
            D(343,211,127,c)
            P([(242,32),(450,144),(247,370),(67,242)],a)
            P([(67,242),(236,336),(128,402)],f)
            for i in range(10):L(194+i*19,258-i*9,143+i*19,386-i*9,g,7)
        elif k=='arch':
            for i in range(8):
                r=210-22*i
                P(arc(250,239,r,180,360)+[(250+r,453),(250-r,453)],(a,c,g,b)[i%4])
            D(250,278,38,c)
        elif k=='sport':
            D(250,250,222,b)
            for j in range(-11,12):
                d=18*j;m=math.sqrt(222**2-d*d)
                Q=lambda t:(250+(t+d)*.707,250+(d-t)*.707)
                L(*Q(-m),*Q(m),g if j<0 else a,5+(j+11)*.36)
            P([(20,264),(230,160),(186,275),(479,212),(230,372),(260,252)],c)
        elif k=='island':
            # 珊瑚礁群与浅滩。由多个岛环分隔出航道。
            for bx,by,w,h,tilt in [(143,159,98,.91,17),(309,309,156,.68,-35),(387,110,55,.61,26),(93,390,67,.58,-23)]:
                for j in range(5):
                    r=w*(1-.125*j)
                    ring=[]
                    for i in range(65):
                        u=i*pi/32
                        rad=r*(1+.095*sin(3*u)+.073*cos(7*u))
                        xx=rad*cos(u);yy=h*rad*sin(u)
                        v=tilt*pi/180
                        ring.append((bx+xx*cos(v)-yy*sin(v),by+xx*sin(v)+yy*cos(v)))
                    P(ring,[mix(g,b,.25),mix(g,b,.5),b,'C5F3D8',a][j])
                P(arc(bx,by,r*.66,0,360,h,tilt),grad(c,b,140))
            for j in range(19):
                D(46+21*j,307-91*sin(.19*j+.25)+30*sin(.32*j),2.2,'FFFFFF')
        elif k=='atlas':
            for j in range(21):
                r=188-7*j
                pts=[]
                for i in range(121):
                    t=2*pi*i/120
                    v=r*(1+.11*sin(3*t+j*.14)+.079*sin(5*t+.06*j)+.035*cos(9*t))
                    pts.append((231+v*cos(t)+1.75*j,260+v*sin(t)-1.6*j))
                P(pts,None,mix(g,a,.26+.037*j),1.5 if j%4 else 3)
            D(267,230,17,c);D(267,230,7,g)
            for i in range(4):L(361,402+i*8,449-i*11,402+i*8,a,2)
        elif k=='delta':
            # 河口的主航道与滩涂支流，每个分汊独立可编辑。
            D(250,250,218,grad(b,a,87))
            for j in range(7):
                level=225+j*27
                span=(218**2-(level-250)**2)**.5
                P([(250-span+2*span*i/80,level+9*sin(i*.13+j*.75)) for i in range(81)],None,mix(b,g,.27),1.6)
            for j in range(6):
                points=[]
                for i in range(2,72):
                    t=i/72;u=pi*1.04+pi*.89*t
                    z=218-j*23+sin(8*t+j*.35)*j*6
                    points.append((250+z*cos(u),263+z*sin(u)))
                P(points,None,mix(c,g,.1+j*.13),21-j*1.4)
            for direction in [-1,1]:
                for j in range(4):
                    curve=[]
                    for i in range(81):
                        t=i/80
                        x=246+19*sin(7*t)+direction*(53*j+18)*t**1.65
                        y=42+(386-14*j*j)*t
                        curve.append((x,y))
                    P(curve,None,mix(a,b,.04*j),19-j*3)
                    P(curve[24:],None,mix(b,g,.15),2)
            for i in range(3):bird(352+31*i,348-20*i,16-i,g)
        elif k=='metro':
            for j in range(7):
                L(45+j*67,26,45+j*67,471,p.line);L(31,45+j*67,469,45+j*67,p.line)
            for pts,col in [([(45,246),(179,246),(313,112),(447,112)],b), ([(45,45),(179,179),(179,313),(313,447)],a), ([(45,380),(313,380),(380,313),(380,45)],c)]:
                P(pts,None,col,18)
                for m,n in pts:D(m,n,10,g,f,3.5)
            for m,n in [(179,246),(380,112),(246,380)]:D(m,n,19,g,f,5)
        elif k=='stars':
            for m in [68,125,182,219]:D(250,250,m,None,mix(a,g,.47),2)
            for j in range(5):
                L(*arc(250,250,219,j*36,j*36,count=1)[0],*arc(250,250,-219,j*36,j*36,count=1)[0],mix(g,b,.5),1.9)
            pts=[(112,301),(196,409),(248,249),(174,171),(282,114),(401,214),(369,366),(248,249),(112,301)]
            P(pts,None,b,4.7)
            for j,(m,n) in enumerate(pts[:-1]):
                D(m,n,17,None,a,2);star(m,n,30 if j%2 else 23,c)
        elif k=='bloom':
            for j in range(46):
                t=j*pi/23
                def pos(r,v):return (250+r*cos(t)-v*sin(t),250+r*sin(t)+v*cos(t))
                P([pos(14,0)]+[pos(131+91*cos(m*.095),34+36*sin(m*.095)) for m in range(-30,34)]+[pos(56,-15)],(j*7%360,c,b if j%8<4 else a,g))
            D(250,250,48,a);D(250,250,23,b)
        elif k=='pearl':
            for x,y,r,col in [(263,198,147,c),(132,341,104,b),(381,336,73,a),(90,132,54,c),(441,114,22,b),(282,427,31,a),(144,249,32,c)]:
                sphere(x,y,r,col)
        elif k=='cherry':
            P([(135,319),(233,215),(317,49),(315,221),(339,323)],None,b,10)
            for side in [1,-1]:P([(315,58),(315+86*side,34),(315+138*side,94),(315+67*side,98)],grad(b,mix(b,c,.59),23))
            for x,y in [(138,334),(346,306)]:
                D(x,y,108,(70,c,a,f));P(arc(x,y,84,208,255),None,g,11)
        elif k=='iris':
            for j in range(10):
                t=j*36
                P(arc(250,250,218,t,t+36)+arc(250,250,83,t+83,t+47),(t,a if j%3 else c,b,mix(g,b,.2)))
            D(250,250,227,None,b,2)
        elif k=='shell':
            # 由内向外画对数螺线和弯曲的气室隔壁。
            def spiral(t,swell=1):
                r=268*math.exp(-t*.187)*swell
                return (183+r*cos(t-.17),193+r*sin(t-.17))
            for j in range(54):
                t=j*pi/12
                curve=[spiral(t+q*pi/192) for q in range(17)]
                lower=[spiral(t+.52+q*pi/192,.33) for q in range(17)]
                def rib(v):
                    return [spiral(v+.52*i/16,math.exp(-1.108*i/16)) for i in range(17)]
                P(curve+rib(t+pi/12)+lower[::-1]+rib(t)[::-1],(30+j*15,mix(a,g,.15),mix(b,g,.57),a))
                P(rib(t),None,g,3.2*math.exp(-t*.17))
                P(curve,None,b,1.5)
            for j in [.91,.87,.845]:
                P([spiral(i*.049,j) for i in range(124)],None,mix(c,g,.59),.9)
        elif k=='circuit':
            B(149,149,202,202,a);B(159,159,182,182,g);B(181,181,138,138,grad(b,a,26))
            for j in range(7):
                y=176+j*24;z=(j-3)*35
                for pts in [[(150,y),(117,y),(79,y+z),(32,y+z)],[(350,y),(383,y),(421,y+z),(468,y+z)]]:
                    for line in [pts,[(y,x) for x,y in pts]]:P(line,None,b,2.4);D(*line[-1],6,g,c,3)
        elif k=='pulse':
            for j in range(16):
                z=7*j
                P([(16,260+z),(86,260+z),(141,167+z),(218,359+z),(279,37+z),(344,285+z),(409,189+z),(480,189+z)],None,mix(a,g,j/17),8 if not j else 2)
            D(279,37,14,c)
        elif k=='spectrum':
            for i in range(32):
                r=22+142*(.5+.5*sin(i*.44))*(.72+.28*cos(i*.21))+42*(1+sin(i*.8))*.5
                B(12+i*15,250-r,11,2*r,(90,a,mix(a,b,i/31),b,c))
        elif k=='mesh':
            for i in range(38):
                P([(30+j*5,182+i*5+67*cos(.084*j+.089*i)+65*sin(.025*j+i*.112)) for j in range(89)],None,mix(a,c,i/37),1.6)
        elif k=='orbit':
            sphere(250,250,109,a)
            for j in range(4):
                pts=arc(250,250,220-j*12,0,360,.5,j*47)
                P(pts,None,(a,b,c,f)[j],2)
                sphere(*pts[4+8*j],17+j*2,(c,a,b,c)[j])
        elif k in ['sunrise','ocean','desert','forest','alpine']:
            if k=='sunrise':D(324,160,106,c)
            elif k=='desert':
                for j in range(7):
                    L(344-j*27,125+j*13,468-18*j,125+j*13,mix(a,g,.3+.065*j),2)
            elif k=='ocean':
                for j in range(3):bird(308+j*51,89+24*cos(j*2),21-j*2,f)
                for j in range(4):L(290-j*21,206+j*11,457-32*j,206+j*11,b,2)
            elif k=='forest':
                for x in range(6):
                    L(99+61*x,62+28*cos(x),99+61*x,330,mix(g,a,.22),7)
                    for j in range(7):
                        P([(99+61*x-48,155+23*j+26*cos(x)),(99+61*x,56+23*j+26*cos(x)),(99+61*x+48,155+23*j+26*cos(x))],mix(g,a,.16+.025*j))
            elif k=='alpine':
                for j in range(6):
                    L(320+j*29,66+12*j,411+j*9,66+12*j,mix(c,g,.07*j),6)
            if k=='alpine':
                for j in range(3):
                    x=104+138*j;y=(148,52,201)[j]
                    P([(max(13,x-180),397),(x,y),(min(486,x+196),397)],grad(a,b,44))
                    P([(x,y),(min(486,x+196),397),(x-24,397)],f)
                    P([(x,y),(x+45,y+85),(x-9,y+53),(x-31,y+92)],'FFFFFF')
            if k=='ocean':
                P([(180,89),(180,272),(46,272)],'FFFFFF')
                P([(192,151),(192,272),(273,272)],b)
                P([(39,281),(282,281),(229,318),(91,318)],f)
            for j in range(6):
                y=(182 if k=='sunrise' else 328 if k in ['ocean','alpine'] else 230)+j*(43 if k=='sunrise' else 16 if k in ['ocean','alpine'] else 33)
                h=(13 if k in ['ocean','alpine'] else 53)
                pts=[(14+472*i/80,y+h*sin(i*.078+j*.88)+(.3*h*cos(i*.23+j*.5) if k in ['ocean','sunrise'] else 0)) for i in range(81)]
                P(pts+[(486,460),(14,460)],grad(mix(b,a,j*.16),mix(a,f,j*.1),63))
            if k=='forest':
                for j in range(11):
                    x=36+j*43;h=132+94*cos(j*.75)
                    P([(x-24,454),(x,454-h),(x+24,454)],mix(f,g,.95-j*.023))
            if k=='desert':
                for x,y,r in [(119,329,1.1),(194,341,.83),(255,339,.68)]:
                    P([(x+r*m,y+r*n) for m,n in [(0,0),(6,-17),(16,-23),(27,-18),(31,-12),(38,-12),(44,-31),(53,-29),(48,-25),(44,-4),(33,-3),(36,12),(29,-1),(12,0),(6,16),(7,0)]],f)
            if k=='sunrise':
                for i in range(4):bird(88+i*37,118-15*sin(i),16-i,f)
        elif k=='tower':
            for j in range(6):
                y=403-j*52
                r=185-j*19
                P(arc(250,y,r,0,180,.29)+arc(250,y-31,r,180,0,.29),(8,mix(b,g,.5),a,c,b,g))
                P(arc(250,y-31,r,0,360,.29),(25,mix(b,g,.54),c,b,a))
                P(arc(250,y-30,r-5,0,180,.29),None,'DBFEFF',1.6)
            sphere(250,86,58,c)
        elif k=='stairs':
            for j in reversed(range(5)):
                x=80+j*85
                y=373-j*49
                tiles(x,y,65,57+j*23,(b,b,c,c,a)[j])
                L(x-57,y-29,x,y,g,1.4)
            sphere(420,89,42,a)
        elif k=='box':
            D(354,131,94,c)
            for x,rise,width0,col in [(48,301,114,a),(164,69,116,f),(282,169,88,b),(372,221,88,a)]:
                top=480-rise
                P([(x,rise),(x+width0,rise-53),(x+width0,462),(x,462)],grad(col,mix(col,g,.5),40))
                for i in range(1,6):
                    L(x+i*width0/6,rise-8.85*i,x+i*width0/6,461,g,2.6)
                for j in range(1,int((top-50)/32)+1):
                    y=rise+32*j
                    L(x,y,x+width0,y-53,g,1)
        elif k=='origami':
            nodes=[(19,129),(179,175),(276,257),(451,45),(372,231),(486,168),(394,265),(267,333),(213,465),(184,308)]
            for ids,col in [([0,1,2,9],a),([1,2,7,9],b),([2,3,4],a),([4,5,6],b),([2,4,6,7],c),([9,7,8],a),([2,7,9],f)]:
                P([nodes[i] for i in ids],grad(mix(col,'FFFFFF',.5),col,32))
        elif k=='cube':
            for z in range(2):
                for j in range(2):
                    for n in range(2):
                        tiles(246+107*(j-n),230+56*(j+n)-111*z,103,105,(a,b,c)[(j+n+z)%3])
        else:raise ValueError(k)
def package(pages,theme,out):
    # 标准 16:9 页面，空白布局和通用母版。每页自带独立的矢量插图、图表与文本框。
    prefix='application/vnd.openxmlformats-officedocument.presentationml.'
    types={'ppt/presentation.xml':'presentation.main','ppt/slideMasters/slideMaster1.xml':'slideMaster','ppt/slideLayouts/slideLayout1.xml':'slideLayout'}
    entries={}
    def write(k,s):
        data=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'+s).encode()
        fromstring(data)
        entries[k]=data
    write('_rels/.rels',rel(('officeDocument','ppt/presentation.xml')))
    ids=[]
    links=[('slideMaster','slideMasters/slideMaster1.xml')]
    for i,p in enumerate(pages,1):
        name=f'slides/slide{i}.xml'
        write('ppt/'+name,p.slide())
        types['ppt/'+name]='slide'
        write(f'ppt/slides/_rels/slide{i}.xml.rels',rel(('slideLayout','../slideLayouts/slideLayout1.xml')))
        ids.append(f'<p:sldId id="{i+255}" r:id="rId{i+1}"/>')
        links.append(('slide',name))
    write('ppt/_rels/presentation.xml.rels',rel(*links))
    write('ppt/presentation.xml',f'<p:presentation {rootns}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>{"".join(ids)}</p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
    mapping=' '.join(f'{q}="{q}"' for q in 'accent1 accent2 accent3 accent4 accent5 accent6 hlink folHlink'.split())
    write('ppt/slideMasters/slideMaster1.xml',f'<p:sldMaster {rootns}><p:cSld><p:spTree>{group_tree()}</p:spTree></p:cSld><p:clrMap {mapping} bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>')
    write('ppt/slideMasters/_rels/slideMaster1.xml.rels',rel(('slideLayout','../slideLayouts/slideLayout1.xml'),('theme','../theme/theme1.xml')))
    write('ppt/slideLayouts/slideLayout1.xml',f'<p:sldLayout {rootns} type="blank" preserve="1"><p:cSld name="自由排版"><p:spTree>{group_tree()}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    write('ppt/slideLayouts/_rels/slideLayout1.xml.rels',rel(('slideMaster','../slideMasters/slideMaster1.xml')))
    title,bg,fg,a,b,c=themes[theme]
    colors=['111111','FFFFFF',fg,bg,a,b,c,fg,'799A9B','BE7641','245AAC','6831B0']
    cm=''.join(f'<a:{n}><a:srgbClr val="{v}"/></a:{n}>' for n,v in zip('dk1 lt1 dk2 lt2 accent1 accent2 accent3 accent4 accent5 accent6 hlink folHlink'.split(),colors))
    fm=''.join(f'<a:{i}Font><a:latin typeface="Arial"/><a:ea typeface="PingFang SC"/><a:cs typeface="Arial"/></a:{i}Font>' for i in ('major','minor'))
    fn='<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    ln=''.join(f'<a:ln w="{w}">{fn}<a:prstDash val="solid"/></a:ln>' for w in [9525,19050,28575])
    ef='<a:effectStyle><a:effectLst/></a:effectStyle>'*3
    write('ppt/theme/theme1.xml',f'<a:theme xmlns:a="{drawing}" name="{title}"><a:themeElements><a:clrScheme name="{title}">{cm}</a:clrScheme><a:fontScheme name="正文">{fm}</a:fontScheme><a:fmtScheme name="形状"><a:fillStyleLst>{fn*3}</a:fillStyleLst><a:lnStyleLst>{ln}</a:lnStyleLst><a:effectStyleLst>{ef}</a:effectStyleLst><a:bgFillStyleLst>{fn*3}</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>')
    ct=''.join(f'<Override PartName="/{k}" ContentType="{prefix}{v}+xml"/>' for k,v in types.items())
    write('[Content_Types].xml',f'<Types xmlns="{NS}package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>{ct}</Types>')
    with zipfile.ZipFile(out,'x') as z:
        for k,v in entries.items():
            z.writestr(zipfile.ZipInfo(k,(2026,12,14,0,0,0)),v,zipfile.ZIP_DEFLATED,compresslevel=7)

def catalog():
    return '\n'.join([str(i+1).zfill(2)+'  '+FAMILIES[i//5]+'  '+k+'  '+t[0] for i,(k,t) in enumerate(themes.items())]+['']+[k+'  '+'  '.join(t) for k,t in layouts.items()])
def key_of(d,s):
    if s in d:return s
    for k,v in d.items():
        if v[0]==s:return k
    raise ValueError('未找到名称 '+str(s)+'，请运行 --list 查看可选项')
samples={
 'cover':['让街角重获生机','社区公共空间微更新试点提案'],
 'agenda':['今天一起决定的四件事',''],
 'chapter':['从一把长椅开始','先确认居民在哪里停下，再讨论增加多少设施。'],
 'summary':['走访里反复出现的需求','一张能停下来的椅子，比多一条通道更有用。'],
 'split':['两种空间，服务两种节奏',''],
 'quote':['如果能坐下来等，我愿意提前十分钟来。','来自一次放学时段的模拟访谈'],
 'metric':['四处试点预计增加的座位',''],
 'data':['各试点可增加多少座位',''],
 'columns':['各试点可增加多少座位',''],
 'trend':['每周新增座位数',''],
 'share':['各试点在新增座位中的占比',''],
 'matrix':['四类人群的停留习惯',''],
 'table':['逐点核对容量与改造内容',''],
 'process':['把试点落到四周内',''],
 'steps':['从现场记录到设计准则',''],
 'funnel':['逐层筛选合适的街角',''],
 'cycle':['让反馈进入下一轮设计',''],
 'pyramid':['设施建设的优先顺序',''],
 'hub':['每个角色如何参与','街角共建'],
 'compare':['从快速通过到愿意停留',''],
 'lesson':['怎么画一张停留地图','记录人在何处停下，也记下离开的原因。'],
 'faq':['试点前需要明确的问题',''],
 'plan':['试点排期',''],
 'closing':['下周去树下见面','邀请附近居民一起体验，现场收集第一轮反馈。'],
 'background':['','']
}
def example(k):
    series=[
        ('校门口','补足接送时段的临时等候区',34),('老书店','将沿街橱窗前的空地改成阅读角',22),
        ('公交站','为换乘人群留出避雨座位',16),('小广场','用可移动长椅围出邻里交谈区',28)]
    tasks=[('现场观察','分时段记录街角人流'),('绘制草图','标出通行与等候区域'),('小样试放','请居民试用移动座椅'),('跟进回访','按使用反馈调整位置')]
    rows={
      'agenda':[('选在哪里','从居民最常停留的地方开始'),('放些什么','比较遮阴、座位和通道'),('怎么试用','先放可移动的小样'),('如何评估','一周后观察使用情况')],
      'summary':[('遮阴','居民更愿意选择下午有树荫的一侧'),('通行','座椅需要避开通勤时段的主路'),('交谈','面对面的座椅方便邻里聊天')],
      'split':[('步行通道','把座椅退出主路，留出一条连续的直线。清晨和傍晚重点观察通行速度。'),('停留空间','在树下设置成组的移动座椅，预留婴儿车空间。午后观察乘凉与聊天的人数。')],
      'trend':[('第一周','',8),('第二周','',23),('第三周','',17),('第四周','',32)],
      'matrix':[('上学的孩子','愿意停在能看到校门的位置'),('附近的老人','偏爱树下有靠背的座位'),('等车的人','需要清楚看到车辆进站'),('带娃的家长','需要能放婴儿车的空地')],
      'funnel':[('登记备选','记录社区内有余量的街角'),('排除冲突','避开出入口和主要通行线'),('检查遮阴','核对午后两点的树影'),('确认试点','选择有人愿意参与的地点')],
      'pyramid':[('安心通行','先为轮椅与行人留好连续通道'),('舒适停留','引入遮阴和休息座椅'),('邻里活动','根据使用反馈布置共享空间')],
      'hub':[('居民','提供日常使用反馈'),('设计师','调整座椅间距'),('志愿者','记录客流变化'),('社区','协调试点时段')],
      'compare':[('调整前','单排座椅朝向车道，午后缺少遮阴，行人要绕开等候的人群。'),('试放后','把座位移到树下，预留通行带和轮椅转弯空间，让等候与通行彼此错开。')],
      'lesson':[('找位置','在草图上标出三个入口'),('观察','为停留超过一分钟的人画点'),('讨论','比较正午和傍晚的分布')],
      'faq':[('下雨怎么办','预先确认有顶棚的备用位置'),('谁来搬动座椅','由当班志愿者统一复位'),('怎么判断合适','一周后回访并核对现场记录')]
    }.get(k,series if k in ('metric','data','columns','share','table') else tasks)
    return [dict(name=item[0],detail=item[1],value=item[2] if len(item)>2 else None) for item in rows]

def make(theme,k,index,spec):
    p=Page(theme)
    A,B,C,G,F,M,W=p.ac,p.b,p.c,p.bg,p.fg,p.muted,p.weak
    t,txt,D,L,P,R=p.t,p.wrap,p.dot,p.lineTo,p.poly,p.box
    demo=not spec or 'title' not in spec and 'items' not in spec
    title=spec.get('title',samples[k][0])
    subtitle=spec.get('subtitle',samples[k][1] if demo else '')
    full=k in ('cover','chapter','quote','background','closing')
    items=spec.get('items',example(k) if demo and not full else [])
    if not full and not items:raise ValueError(k+' 需要 items，请提供本页真实内容')
    n=len(items)
    names=[q['name'] for q in items];detail=[q.get('detail','') for q in items]
    size={'split':2,'compare':2,'pyramid':3,'hub':4,'cycle':4,'matrix':4}.get(k)
    if not full and ((size and n!=size) or not 2<=n<=4):
        raise ValueError(k+' 需要 '+(str(size) if size else '2–4')+' 个条目')
    def num(v):return f'{v:,}'.rstrip('0').rstrip('.') if isinstance(v,float) and '.' in f'{v:,}' else f'{v:,}'
    if k in ('metric','data','columns','trend','table','share'):
        values=[r.get('value') for r in items]
        if not all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1e12 for v in values):
            raise ValueError('value 须为 0 到 1 万亿的有限数值')
        if k=='share' and sum(values)<=0:raise ValueError('占比的总数应大于零')
        top=max(values) or 1
        total=sum(values)
        unit=spec.get('unit','席' if demo else '')
        vals=[num(v)+unit for v in values]
    shade=[A,B,C,mix(F,B,.44)]
    if k=='background':
        art(p,809,260,437)
        return p
    tag=spec.get('tag','示例提案' if demo else '')
    footer=spec.get('note','虚构项目 · 仅作示例' if demo else '')
    def number(x,y,i):
        t(x,y,75,f'{i+1:02}',22,A,True)
    def arrow(x,y,color):
        L(x-24,y,x+19,y,color,3)
        P([(x+6,y-11),(x+19,y),(x+6,y+11)],None,color,3)
    if k=='cover':
        if p.family==2:
            Bx=543;art(p,655,69,576);R(66,59,147,11,A);R(213,59,78,11,B);R(291,59,42,11,C)
        elif p.family==1:
            Bx=538;art(p,648,61,587);R(75,85,7,50,A)
        else:
            Bx=541
            art(p,663,95,549) if p.key=='vinyl' else art(p,661,68,567)
            L(70,87,580,87,p.line,1.5);D(70,87,6,A)
        # 深色封面在小屏和投影下保留清晰的副标题与眉题。
        dark=int(G[:2],16)<128
        if dark:M=F
        t(98 if p.family==1 else 70,115,480,tag,20,mix(A,F,.36) if dark else A,True)
        txt(68,319,Bx,title,76,2,F,True)
        txt(72,493,Bx-16,subtitle,27,2,M)
        t(72,635,566,footer,17,M)
        return p
    if k=='chapter':
        art(p,655,55,575)
        t(58,191,510,str(spec.get('number','01')),172,A,True)
        txt(72,402,565,title,56,2,F,True)
        txt(73,550,538,subtitle,24,2,M)
    elif k=='quote':
        art(p,915,330,315)
        t(72,147,215,'“',168,A,False,'l',True)
        txt(82,339,805,title,53,3,F,True)
        L(83,524,153,524,A,4)
        t(177,524,710,subtitle,23,M)
    elif k=='closing':
        art(p,54,90,518)
        R(627,156,121,6,A)
        txt(624,306,585,title,58,2,F,True)
        txt(626,478,534,subtitle,25,3,M)
    else:
        # 内容页只抽取插画的线条、色块和材质，避免缩小整幅主画后难以辨认。
        t(70,100,975,title,48,F,True)
        L(71,160,1209,160,p.line,1.4);L(71,160,186,160,A,5)
        if p.family==0:
            for j in range(4):
                P(arc(1151+9*j,96,29,0,360,.5,-53),None,mix(A,B,j/3),2.4)
        elif p.family==1:
            D(1183,95,18,A);L(1101,104,1183,104,G,3)
            L(1101,104,1163,104,M,1)
        elif p.family==2:
            D(1114,98,19,B);R(1133,79,38,38,A)
            P([(1171,79),(1209,117),(1171,117)],C)
        elif p.family==3:
            for j in range(6):
                P([(1088+x*4,87+5*j+10*sin(x*.23+j*.26)) for x in range(31)],None,mix(A,B,j/5),1.5)
        elif p.family==4:
            for j in range(5):D(1110+19*j,98,6+3*j,mix(A,B,j/4))
        elif p.family==5:
            for j in range(13):
                dh=9+15*abs(cos(j*.61))
                R(1090+9*j,99-dh,5,dh*2,mix(A,C,j/12))
        elif p.family==6:
            P([(1096,112),(1131,73),(1155,112)],B)
            P([(1123,112),(1168,64),(1208,112)],A)
        else:
            for j in range(3):
                u=1107+j*34
                P([(u-17,96),(u,83),(u+17,96),(u,109)],shade[j])
        if p.family==1:
            R(34,82,7,35,A)
        if p.family==2:
            R(186,158,69,5,B);D(271,160,6,C)
        if p.family in (3,5):
            for j in range(4):L(210+13*j,157,210+13*j,163,B,2)
        if p.family==7:
            P([(186,158),(209,158),(213,163),(190,163)],B)
    
    L(70,649,1209,649,p.line,1.2)
    t(71,677,983,footer,16,M)
    t(1108,677,101,str(index).zfill(2),17,A,True,'r')
    if full:return p
    if k=='agenda':
        art(p,65,180,440)
        for i in range(n):
            y=207+(i+.5)*403/n
            number(568,y,i)
            t(634,y-16,565,names[i],30,F,True)
            t(634,y+21,565,detail[i],21,M)
            if i<n-1:L(568,y+50,1200,y+50)
    if k=='summary':
        txt(71,271,1137,subtitle,43,2,F,True)
        for i in range(n):
            w=1140/n;x=70+i*w
            L(x,388,x+w-24,388,shade[i],5)
            number(x,429,i);t(x,486,w-28,names[i],30,F,True)
            txt(x,558,w-28,detail[i],24,3,M)
    if k in ('split','compare'):
        for i in range(2):
            x=72+i*603
            if k=='split':
                # 版画式分区。一侧呈现平行通行，另一侧用折线路径聚合。
                if i==0:
                    for j in range(7):
                        P([(x+j*62,218),(x+48+j*62,218),(x+143+j*62,320),(x+95+j*62,320)],mix(A,B,j/6))
                else:
                    for j in range(6):
                        v=x+43+86*j
                        P(arc(v,270,42,180 if j%2 else 0,360 if j%2 else 180)+[(v,270)],mix(B,A,j/5))
                        P(arc(v,270,20,0 if j%2 else 180,180 if j%2 else 360)+[(v,270)],mix(A,B,j/5))
            else:
                t(x,271,145,'01' if i==0 else '02',81,M if not i else A,True)
                L(x,338,x+518,338,M if not i else A,2 if not i else 6)
            t(x,395,506,names[i],40,F,True)
            txt(x,513,506,detail[i],25,4,M)
        if k=='compare':arrow(639,337,A)
    if k=='metric':
        t(58,350,467,num(round(total,8)),149,A,True)
        t(75,483,499,spec.get('totalLabel','合计')+('  '+unit if unit else ''),28,M)
        for i in range(n):
            y=203+(i+.5)*407/n
            L(604,y+43,1206,y+43)
            t(611,y,277,names[i],26,F,True);t(896,y,308,vals[i],41,A,True,'r')
    if k=='data':
        for i in range(n):
            y=192+(i+.5)*405/n
            t(72,y,196,names[i],25,F,True)
            R(293,y-16,669,32,W)
            if values[i]:R(293,y-16,669*values[i]/top,32,A if values[i]==top else B)
            t(970,y,238,vals[i],31,F,True,'r')
    if k in ('columns','trend'):
        w=1098/n
        pts=[(91+w*(i+.5),537-287*v/top) for i,v in enumerate(values)]
        for q in range(5):L(78,537-q*71.75,1203,537-q*71.75)
        if k=='trend':
            P([(pts[0][0],537),*pts,(pts[-1][0],537)],(90,mix(A,G,.66),G))
            P(pts,None,A,6)
        for i,(x,y) in enumerate(pts):
            if k=='trend':D(x,y,10,G,A,5)
            elif values[i]:R(x-w*.235,y,w*.47,537-y,A if values[i]==top else B)
            if k=='trend':
                lower=all(y>q[1] for q in pts[max(0,i-1):i]+pts[i+1:i+2]) and y<492
                labelY=y+(38 if lower else -38)
                bound=min(w*.9,width(vals[i])*29+22)
                R(x-bound*.5,labelY-19,bound,38,G)
                t(x-w*.45,labelY,w*.9,vals[i],29,F,True,'ctr')
            else:t(x-w*.45,y-32,w*.9,vals[i],29,F,True,'ctr')
            t(x-w*.45,589,w*.9,names[i],23,F,False,'ctr')
    if k=='share':
        x=76
        for i in range(n):
            v=values[i]/total
            if v:R(x,232,1126*v,132,shade[i])
            x+=1126*v
            w=1126/n;q=76+i*w
            D(q+9,438,8,shade[i])
            t(q+35,438,w-54,names[i],26,F,True)
            t(q,521,w-24,f'{v:.1%}',49,F,True)
            t(q,588,w-24,vals[i],21,M)
    if k=='table':
        headers=spec.get('headers',['地点','容量','改造内容'] if demo else ['项目','数值','说明'])
        for i,(x,w) in enumerate([(74,238),(336,237),(600,598)]):t(x,213,w,headers[i],22,A,True)
        L(73,248,1204,248,A,2)
        for i in range(n):
            y=249+(i+.5)*361/n
            t(74,y,239,names[i],25,F,True);t(336,y,233,vals[i],26,A,True)
            txt(600,y,592,detail[i],22,2,M)
            L(74,y+180/n,1204,y+180/n)
    if k=='matrix':
        L(640,204,640,595);L(72,398,1206,398)
        for i in range(4):
            x=87+589*(i%2);y=248+207*(i//2)
            D(x+14,y,14,shade[i])
            t(x+49,y,433,names[i],30,F,True)
            txt(x+49,y+76,451,detail[i],23,2,M)
    if k=='process':
        w=1128/n
        L(79,351,1192,351,A,2)
        arrow(1184,351,A)
        for i in range(n):
            x=87+i*w
            t(x,263,w-22,items[i].get('date',f'{i+1:02}'),44,A,True)
            D(x+7,351,13,G,A,5);D(x+7,351,4,A)
            t(x,435,w-22,names[i],32,F,True)
            txt(x,523,w-24,detail[i],25,3,M)
    if k=='steps':
        w=1138/n
        for i in range(n):
            x=71+i*w;y=518-i*51
            R(x,y,w-4,85+i*51,mix(G,A,.10+i*.09))
            L(x,y,x+w-4,y,A,4)
            number(x+14,y+44,i)
            t(x+14,y-105,w-28,names[i],29,F,True)
            txt(x+14,y-51,w-28,detail[i],22,2,M)
    if k=='funnel':
        for i in range(n):
            y=209+i*391/n;d=391/n
            w=271-181*i/n;v=w-162/n
            P([(356-w,y),(356+w,y),(356+v,y+d-9),(356-v,y+d-9)],mix(A,G,.15+i*.14))
            D(356,y+d*.49,24,G);t(332,y+d*.49,48,f'{i+1:02}',22,F,True,'ctr')
            t(703,y+d*.5-19,492,names[i],27,F,True)
            t(703,y+d*.5+18,492,detail[i],21,M)
    if k=='cycle':
        for i in range(4):
            s=i*90-90
            P(arc(333,397,174,s,s+81)+arc(333,397,91,s+81,s),shade[i])
            pos=arc(333,397,132,s+43,s+43,count=1)[0]
            D(*pos,24,G);t(pos[0]-23,pos[1],46,str(i+1),22,F,True,'ctr')
            y=250+100*i
            D(641,y,10,shade[i]);t(672,y,204,names[i],24,F,True)
            txt(892,y,304,detail[i],21,2,M)
    if k=='pyramid':
        for i in range(3):
            w=250-85*i;y=588-127*i;v=max(0,w-83)
            P([(343-w,y),(343+w,y),(343+v,y-119),(343-v,y-119)],shade[i])
            number(671,y-63,i);t(739,y-83,431,names[i],27,F,True)
            txt(739,y-32,444,detail[i],20,2,M)
    if k=='hub':
        for i in range(4):
            m=i%2;y=273+i//2*248;x=78+m*795
            L(640,398,x+393*(1-m),y,p.line,3)
            t(x,y-25,335,names[i],29,F,True,'ctr')
            txt(x+29,y+40,296,detail[i],21,2,M)
        D(640,398,122,A)
        t(541,398,198,subtitle or title,33,G,True,'ctr')
    if k=='lesson':
        R(72,205,476,399,W)
        R(72,205,10,399,A)
        t(115,315,126,'“',103,A,False,'l',True)
        txt(116,447,382,subtitle,31,4,F,True)
        for i in range(n):
            y=206+(i+.5)*390/n
            R(626,y-10,20,20,A);R(630,y-6,12,12,G)
            t(683,y-20,507,names[i],27,F,True);t(683,y+21,507,detail[i],22,M)
    if k=='faq':
        for i in range(n):
            y=191+(i+.5)*416/n
            t(78,y,60,'Q',32,A,True)
            t(142,y,442,names[i],27,F,True)
            txt(645,y,547,detail[i],24,2,M)
            if i!=n-1:L(79,y+206/n,1201,y+206/n)
    if k=='plan':
        periods=spec.get('periods',['第一周','第二周','第三周','第四周'] if demo else ['01','02','03','04'])
        if not 2<=len(periods)<=8:raise ValueError('排期需要 2 到 8 个时段')
        w=808/len(periods)
        for i,label in enumerate(periods):
            x=393+i*w
            L(x,246,x,605);t(x+4,216,w-8,label,22,F,True,'ctr')
        for i,row in enumerate(items):
            start=row.get('start',min(i+1,len(periods)));end=row.get('end',min(start+1,len(periods)) if demo else start)
            if not 1<=start<=end<=len(periods):raise ValueError('时段需要从 1 开始，结束序号不得超过总时段数')
            y=249+(i+.5)*350/n
            t(77,y,297,names[i],26,F,True)
            R(393,y-15,808,30,W);R(393+(start-1)*w,y-15,w*(1+end-start),30,shade[i])
    return p

def run():
    parser=argparse.ArgumentParser(description=__doc__)
    for s in ('theme','pages','title','subtitle','data','out','svg-dir'):
        parser.add_argument('--'+s)
    parser.add_argument('--list',action='store_true')
    a=parser.parse_args()
    if a.list:print(catalog());return
    if not(a.out or a.svg_dir):raise ValueError('请提供 --out 文件.pptx 或 --svg-dir 目录')
    payload=json.loads(Path(a.data).read_text('utf-8-sig')) if a.data else {}
    key=key_of(themes,a.theme or payload.get('theme','aurora'))
    chosen=a.pages or payload.get('pages','cover,data,process,background')
    if isinstance(chosen,str):
        chosen=list(layouts) if chosen=='all' else re.split('[,，]',chosen)
    if not chosen:raise ValueError('没有选择页面')
    docs=[];files=[]
    for i,q in enumerate(chosen,1):
        spec=q.copy() if isinstance(q,dict) else {}
        k=key_of(layouts,spec.pop('layout','cover') if isinstance(q,dict) else q.strip())
        if k=='cover' or len(chosen)==1:
            for name in ['title','subtitle']:
                val=getattr(a,name) or spec.get(name,payload.get(name))
                if val:spec[name]=val
            if len(chosen)==1:
                for field in ('items','unit','tag','number','note','headers','totalLabel','periods'):
                    if field in payload:spec.setdefault(field,payload[field])
        if k=='cover' and any(isinstance(v,dict) for v in chosen) and 'title' not in spec:raise ValueError('自定义封面需要 title')
        if k!='background' and isinstance(q,dict) and 'title' not in spec:raise ValueError('自定义页面需要 title')
        docs.append(make(key,k,i,spec))
        if a.svg_dir:files.append(Path(a.svg_dir)/f'{i:02}-{key}-{k}.svg')
    if any(f.exists() for f in files):raise ValueError('请使用新目录保存 SVG')
    if a.out:
        if not a.out.lower().endswith('.pptx'):raise ValueError('输出文件的扩展名需为 .pptx')
        package(docs,key,a.out)
    for page,f in zip(docs,files):
        f.parent.mkdir(exist_ok=True,parents=True)
        text=''.join(page.svg)+'</svg>'
        fromstring(text)
        with f.open('x',encoding='utf-8') as out:out.write(text)
    print(themes[key][0],len(docs),'页',a.out or '',a.svg_dir or '')
if __name__=='__main__':
    try:run()
    except (OSError,ValueError,KeyError,IndexError,TypeError,AttributeError) as e:sys.exit('生成未完成，检查输入或选择新的输出路径。'+str(e))

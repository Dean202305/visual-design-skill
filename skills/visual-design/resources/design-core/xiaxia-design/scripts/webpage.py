"""将一句中文或结构化资料写成单文件离线网站。只使用 Python 标准库。"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import ui

SITE = ui.ASSETS / "site"
# 先看明确的交付目标，避免把「网站里的开关」扩成一个网站。
SITE_WORD = r'网站|建站|官网|小站|站点|网页|主页|首页|落地页|形象站|展示站|企业站|品牌站|独立站|电商站|购物站|产品站|个人站|介绍.{0,8}的?页面|(?:产品|公司|企业|品牌|商品)(?:介绍|推广|展示)?(?:页面|站)|(?:餐馆|电子|在线|点单|扫码|咖啡|餐饮|饮品)菜单|着陆页|单页站|网店|商城|作品集|博客|产品页|单品页|在线小店|线上商店|电商小店|线上小店|咖啡馆|咖啡店|开(?:个|一间|一家|一个)?(?:小店|商店|店铺)|电商页|个人简历页|咖啡菜单|在线菜单|饮品菜单|(?:建|做|搭)(?:一?个)?站(?:[吧，,。\s]|$)|产品展示页|品牌页|website|\bhomepage\b|landing\s*page|\bportfolio\b'
NAMED = r'[「《“『"]([^」》”』"\n]{1,32})[」》”』"]'
TYPES = {
    'portfolio': ('作品集', '作品筛选、画廊与联系', ['glass', 'swiss', 'film']),
    'company': ('企业官网', '业务介绍、合作流程与咨询单', ['minimaljp', 'ink', 'blueprint']),
    'product': ('产品展示', '多角度展示、细节与问答', ['swiss', 'metal', 'bauhaus']),
    'store': ('小商店', '商品筛选、购物袋与本地清单', ['bento', 'brut', 'botanic']),
    'blog': ('个人博客', '文章搜索、阅读与收藏', ['news', 'ink', 'orbit']),
    'cafe': ('咖啡菜单', '饮品筛选、数量与点单清单', ['linen', 'minimaljp', 'deco']),
    'music': ('音乐小站', '曲目故事、完整播放器与本地导入', ['aurora', 'glass', 'synth']),
}
ASK = '你想做哪种？①作品集 ②企业官网 ③产品展示 ④小店 ⑤博客 ⑥音乐小站 ⑦咖啡菜单。没想好就说「你决定」。'
ABSTAIN = r'你[来做全权]*[决选定想安排]|由你|你看着|随[意便]|都行|不会选|没想好|没想法|不确定|不知道|不用问|[别不]再?问|直接[给做出]|自己[决选定]|自由发挥|全[交权]|看着办|无所谓|帮我选|先做|不追问|只[要给]我?(?:文件|成品|离线|网页|html|HTML)|自[行主]决定|你来做|交给你|看你的'
KIND_WORDS = [
    ('cafe', r'咖啡|饮品店|奶茶|咖啡馆|cafe|coffee'),
    ('store', r'网店|电商|购物|卖|[商小]店|店铺|商城|下单|选购|小铺|\b(shop|store|ecommerce)\b'),
    ('blog', r'博客|文章|写作|周刊|随笔|游记|日记|专栏|日志|读书笔记|杂志网站|\bblog\b'),
    ('portfolio', r'作品|个人|个人介绍|简历|求职|[摄拍][影照]|设计师|画廊|画册|portfolio'),
    ('company', r'企业|公司|机构|团队|品牌|工作室|事务所|服务介绍|门店|官网|company'),
    ('product', r'产品|发布页|推广|单品|落地页|着陆页|介绍页|音箱|音响|收音机|product|landing\s*page'),
    ('music', r'音乐|听歌|歌曲|歌[手单]|乐队|唱片|播放器|落日邮局|\bmusic\b'),
]
STYLE_HINTS = [
    (r'科技|未来感|深色|暗色|梦幻|暗黑|光晕', 'aurora'),
    (r'简约|高级感|极简|干净|大气|留白|简洁|现代感', 'minimal'),
    (r'可爱|温柔|奶油|少女|治愈', 'pastel'),
    (r'复古|旧照|电影感', 'film'),
    (r'设计感|排版感|国际主义', 'swiss'),
    (r'中式|东方|古风|国潮', 'ink'),
    (r'透明|液态|通透|水晶', 'glass'),
    (r'自然|绿色|森系', 'botanic'),
]


def clean_query(text):
    """链接、包名、交付说明不属于视觉需求，不吞掉紧邻的中文。"""
    s = re.sub(r'https?://[a-z0-9./_?=&%:#@+~-]+|[a-z0-9_.-]+\.zip', ' ', text, flags=re.I)
    s = re.sub(r'(?:请按|按照|按|使用|调用|用)(?:这个|这套|本次的|上面的)?[「《“『"]?(?:夏夏设计工坊|xiaxia-design)[」》”』"]?(?:里的?|这个)?(?:技能|skill)?', ' ', s, flags=re.I)
    return re.sub(r'(?:请|先)?下载(?:后|并|和|、)?解压|下载(?:该|本|这个|刚才的|上面的)?(?:压缩包|附件|技能包|文件包|链接)|(?:离线\s*)?HTML\s*下载(?:地址|链接|文件)|(?:给我|提供)(?:一个|一份)?(?:能|可)?下载(?:地址|链接|文件)|可下载的?(?:离线)?\s*HTML|按\s*SKILL\.md(?:原样)?生成', ' ', s, flags=re.I).strip()


def component_context(text):
    """既有页面的题材不应平白产生第二个控件。"""
    return re.sub(r'(?:音乐|听歌|唱片|音频|播放|歌曲|视频)(?=(?:小站|网页|网站|官网|主页))', '', text)


def split_name(raw):
    """仅把真正的站名从风格与用途里分开，允许给中文类型加引号。"""
    names = []

    def replace(m):
        token = m[1].strip()
        named = re.search(r'(?:叫做?|叫作|站名|题为|命名|名字|名称|取名)(?:为|[定就]?是|用)?[：: ]*$', raw[:m.start()])
        if not named and (re.search(SITE_WORD, token, re.I) or
                          re.search(r'你决定|你来定|随便|没想好|交给你|公司|品牌|电商|商店|产品展示|咖啡菜单', token) or
                          ui.matches(token, ui.styles, ui.S) or re.search(r'风格?$|极简|透明玻璃', token)):
            return token
        if named:
            names.insert(0,token)
        else:
            names.append(token)
        return ' '

    q = re.sub(NAMED, replace, raw)
    return q, names[0] if names else ''


def is_website(text):
    q, _ = split_name(clean_query(text))
    if not re.search(SITE_WORD, q, re.I):
        return False
    other = r'PPTX?|幻灯片|演示文稿|海报|(?:网页|网站|作品集|官网)(?:的)?(?:封面|配图|壁纸)|(?:做张|一张).{0,8}封面'
    convert = r'把.{0,12}(?:PPTX?|幻灯片|海报).{0,8}(?:变成|改成|生成|转成|做成|放到|嵌入).{0,6}(?:网站|主页|官网|网页)'
    if re.search(other, q, re.I) and not re.search(convert, q, re.I):
        return False
    site = r'(?:网站|网页|官网|主页|首页|博客|商城|网店)'
    unit = r'(?:开关|按钮|控件|特写|组件|旋钮|播放器|播放页|菜单|进度条|滑块|音量|导航|表单|图表|弹窗|输入框|日历|特效|专注钟|番茄钟|手[账帐]|背景|卡片|轮播|侧栏|琴弦|拉链)'
    # 保护单件和视频指令。先看是「给网站加」还是「做一个带它的网站」。
    if re.search(r'(?:咖啡|在线|饮品|电子|点单|扫码|餐馆|餐饮)菜单',q):
        return True
    if re.search(unit, q):
        if re.search(r'单个控件|四种开关|并排|只[要做].{0,6}'+unit, q):
            return False
        if re.search(site + r'(?:里[面]?的?|用的|上用的|中的|上的|的|需要[个一]*|增加|添加|新增|加[个一]|上加)[^，。；,;!?！？]{0,18}?' + unit, q):
            return False
        if re.search(site + r'(?:一个|一套|的)?(?:.{0,8}风[格的]*)?' + unit, q):
            return False
        if re.search(r'(?:不[是做要]+(?:一个)?|用于|放[进在到]|装到|适合|适用于|嵌入|加到|用在).{0,5}' + site, q):
            return False
        if re.search(r'(?:给|在).{0,5}'+site+r'(?:加|做|装|放|里|上|用|展示)', q):
            return False
        if re.search(r'(?:音乐|听歌|乐队|电台|歌手)(?:的)?(?:网页|小站|网站|官网|主页)', q):
            return True
        if re.search(r'整站|网站|官网|主页|首页|小站|站点|落地页|作品集|商城|博客|网店|website|landing\s*page', q, re.I):
            return True
        return False
    return not re.search(r'多个网页|网页特效|网页动效|网页壁纸|落日邮局.{0,12}(?:给我|输出)网页', q)


def category(q):
    # 商品购买、阅读等直接意图优先于行业词，咖啡豆网店不应变成点单菜单。
    if re.search(r'网店|电商|购物车|购物站|网购|商城|在线小店|线上小店|线上商店|卖周边|卖.{0,12}(?:杯|豆|茶具|器具|礼盒|咖啡机)',q):
        return 'store'
    if re.search(r'博客|文章|随笔|周刊|日志|专栏',q):
        return 'blog'
    if re.search(r'(?:咖啡|在线|饮品|电子|点单|扫码|餐馆|餐饮)菜单',q):
        return 'cafe'
    if re.search(r'咖啡豆|咖啡机|咖啡杯',q):
        return 'product' if not re.search(r'店|卖|小铺',q) else 'store'
    if re.search(r'摄影(工作室|公司)|门店|酒吧|餐厅|餐馆|理发店|民宿|诊所|健身房|律所|酒店|教育机构',q) and not re.search(r'卖|作品集',q):
        return 'company'
    if re.search(r'产品(?:官网|主页|展示|页|站)|单品(?:官网|主页|页)|新品|产品介绍|介绍.{0,5}(?:产品|商品)|商品页',q):
        return 'product'
    if re.search(r'(?:音乐|唱片|乐队|歌手|听歌|电台)(?:的)?(?:网站|小站|站点|主页|网页|官网)|音乐[类型]?站',q):
        return 'music'
    for k, pattern in KIND_WORDS:
        if re.search(pattern,q,re.I):
            return k
    return None


def pick_style(q, forced):
    if forced:
        if forced not in ui.styles:
            raise ValueError('请选择一种站点风格，用 --list 看编号。')
        return forced
    # 去掉否定和排除的形容词，防止「不要玻璃，要极简」选错。
    clean = re.sub(r'(?:不要|别用|避免|去掉|不用|不喜欢)[^，,。.、；;！!?？\s]{1,12}', ' ', q)
    found = ui.matches(clean, ui.styles, ui.S)
    if found:
        return found[0]
    return next((s for pattern, s in STYLE_HINTS if re.search(pattern, clean)), None)


def plan(text, kind='', style='', title=''):
    raw = clean_query(text)
    q, name = split_name(raw)
    intent = kind or category(q)
    key = intent or 'portfolio'
    if key not in TYPES:
        raise ValueError('未知站点类型，请用 --list 查看。')
    label, content, default = TYPES[key]
    match = pick_style(q, style)
    options = list(dict.fromkeys(([match] if match else []) + default))[:3]
    nick = title or name
    if not nick:
        explicit = re.search(r'(?:名[字称](?:就|定)?(?:叫|是|用|为)|站名[为是叫用：:]|取名为?|叫做?)([^，,。；;！？\s]{1,24})', q)
        if explicit:
            nick = re.sub(r'(的)?(个人|公司|品牌|产品|音乐|企业)?(网站|官网|主页|网页|小站)$', '', explicit[1])
    ask = not intent and not nick and not re.search(ABSTAIN, raw, re.I)
    return dict(kind=key, label=label, title=nick, style=options[0], styles=options,
                suggestions=[ui.styles[s][0] for s in options], features=content,
                question=ASK if ask else '', fallback=intent is None)


def read(name):
    return (SITE / name).read_text(encoding='utf-8')


def string(v, n, key, optional=False):
    if not isinstance(v, str) or not (optional or v.strip()) or len(v.strip()) > n:
        raise ValueError(key + ' 请填' + ('不超过' if optional else ' 1 到 ') + str(n) + ' 个字。')
    if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', v):
        raise ValueError(key + ' 包含不可显示字符。')
    return v.strip()


FIELDS = dict(name=32, headline=52, intro=240, contact=100, caption=64, about=900, section=28)
ITEM_FIELDS = dict(title=60, tag=16, text=8000, image=24)


def material(brief, data, art, kind):
    if not isinstance(brief, dict):
        raise ValueError('资料需要是 JSON 对象。')
    for k, v in brief.items():
        if k in FIELDS:
            data[k] = string(v, FIELDS[k], k, k in ('contact', 'caption', 'about'))
        elif k == 'items':
            if not isinstance(v, list) or not 1 <= len(v) <= 12:
                raise ValueError('请提供 1 到 12 个条目。')
            if kind == 'music' and len(v) != 3:
                raise ValueError('音乐小站提供三首内置曲，请给三段介绍。')
            items = []
            for i, line in enumerate(v):
                if not isinstance(line, dict) or not {'title', 'text'} <= line.keys():
                    raise ValueError('每项至少包含 title 和 text。')
                row = dict(tag=TYPES[kind][0], image=data['items'][i % len(data['items'])]['image'])
                for f, x in line.items():
                    if f == 'price' and kind in ('store', 'cafe'):
                        if type(x) not in (int, float) or not .01 <= x <= 999999.99 or not re.fullmatch(r'\d{1,6}(?:\.\d{1,2})?', str(x)):
                            raise ValueError('商品单价请填 0.01 到 999999.99，最多两位小数。')
                        row[f] = x
                    elif f in ITEM_FIELDS:
                        row[f] = string(x, ITEM_FIELDS[f], f)
                    else:
                        raise ValueError('未识别的条目字段 ' + f)
                if kind in ('store', 'cafe') and 'price' not in row:
                    raise ValueError('商品需要 price 单价。')
                if row['image'] not in art:
                    raise ValueError('图片代号不在图册中，换自己的照片请在网页内操作。')
                items.append(row)
            data['items'] = items
        else:
            raise ValueError('未识别的资料字段 ' + k)

def serialize(data):
    # 防止用户文字提前闭合内嵌数据块。
    return ui.js(data).replace('<', r'\u003c').replace('>', r'\u003e').replace('&', r'\u0026')


def build(p, brief=None, clean=False):
    kind, style = p['kind'], p['style']
    pages = json.loads(read('pages.json'))
    art = json.loads(read('album.json'))
    item = pages[kind]
    defaults = json.loads(ui.js(pages)) if not clean else {}
    if brief is not None:
        material(brief, item, art, kind)
    if p['title']:
        item['name'] = string(p['title'], 32, '站名')
    if clean:
        art = {k: art[k] for k in sorted({t['image'] for t in item['items']})}
    product = {'kind': kind, 'style': style, 'page': item, 'art': art,
               'styles': {k: [v[0], *v[3:]] for k, v in ui.styles.items() if not clean or k == style},
               'labels': {k: v[0] for k, v in TYPES.items() if not clean or k == kind}}
    if not clean:
        product.update(defaults=defaults, choices={k: v[2] for k, v in TYPES.items()},
                       fields=FIELDS, limits=ITEM_FIELDS)
    if not clean or kind == 'music':
        product['player'] = (ui.ASSETS / 'player.html').read_text(encoding='utf-8').replace('__TITLE__', '落日邮局')
    files = {'TITLE': html.escape(item['name']), 'STYLE': read('site.css'), 'ENGINE': read('site.js'),
             'EDITOR': '' if clean else '<script id="edit">\n' + read('edit.js') + '\n</script>',
             'TOOLS': '' if clean else '<style id="tools">\n' + read('edit.css') + '\n</style>',
             'DATA': serialize(product), 'LICENSE': ui.license_text}
    return re.sub(r'@@([A-Z]+)@@', lambda m: files[m[1]], read('page.html'))


def load_brief(path):
    if not path:
        return None
    src = Path(path)
    if not src.is_file() or src.suffix.lower() != '.json' or src.stat().st_size > 512 * 1024:
        raise ValueError('资料请用不超过 512 KB 的本地 JSON 文件。')
    return json.loads(src.read_text(encoding='utf-8-sig'))


def generate(query, out, kind='', style='', title='', brief='', clean=False):
    if not out or Path(out).suffix.lower() != '.html':
        raise ValueError('请给出 --out 文件名.html')
    p = plan(query, kind, style, title)
    text = build(p, load_brief(brief), clean)
    with Path(out).open('x', encoding='utf-8') as f:
        f.write(text)
    print(out, '·', p['label'], '·', p['suggestions'][0], '·', len(text.encode()), 'bytes')
    if not clean:
        print('用底部工具换风格、改内容或保存网页。未填写的部分使用可替换的示例。')


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('query', nargs='?', default='')
    for key in ('kind', 'style', 'title', 'brief', 'out'):
        arg.add_argument('--' + key, default='')
    for key in ('list', 'plan', 'clean'):
        arg.add_argument('--' + key, action='store_true')
    a = arg.parse_args()
    if a.list:
        print('  '.join(k+'='+v[0] for k,v in TYPES.items()))
        print('  '.join(k+'='+v[0] for k,v in ui.styles.items()))
        print('图片', ' '.join(json.loads(read('album.json'))))
    elif a.plan:
        print(json.dumps(plan(a.query, a.kind, a.style, a.title), ensure_ascii=False, indent=2))
    else:
        generate(a.query, a.out, a.kind, a.style, a.title, a.brief, a.clean)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError) as e:
        sys.exit('未导出。' + str(e))

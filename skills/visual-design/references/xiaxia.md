# 夏夏离线原型与可编辑产物

当需要低成本试交互、比较设计方向或生成独立文件时，按下面的用途调用。用户只需描述目标。读取当前项目、已选方向、竞品结论和设计记忆后，由 Agent 选择参数。当前项目的修改先定位实际组件与数据流。只做诊断时可查词表与样例，按需求决定是否生成文件。

## 从需求到样稿

- 先看交付物。「网站放一个播放控件」选 UI 单件，「能听本地音乐」选完整播放器，「介绍曲目并试听」选音乐站。企业工作台、原生界面沿用现有架构，在临时目录试单个控件，把验证过的行为迁回真实组件。
- 方向未定时用同一份内容试 2–3 种不同结构或操作方式，说明主要动作、信息密度与取舍，按主流程确认。已选方向、明确指定样例或授权代选时直接实施。关键词推断只作建议，尤其要检查用途回退、默认玻璃、极光和演示数字。
- 按 [设计内核](design-core.md) 做反模板审查。界面仍执行 [细节](interface-craft.md) 和 [按用途选动效](motion-recipes.md)。选 glass 只得到样稿，逐层验证 [透明、折射、高光、阴影](liquid-glass.md)。现有品牌和已确认交互优先。定制输出副本，保留来源注释与许可。
- 在输出目录用 Python 3.9+ 标准库运行。下例把 X 设为技能目录内的脚本路径，实际执行前替换技能根路径。用参数数组传用户内容，长文和数据写本地 UTF-8 JSON。每个脚本都支持 --list。使用新文件名，按需生成。

```sh
X="/技能目录/resources/design-core/xiaxia-design/scripts"
python3 -B "$X/webpage.py" "做一份可编辑的咖啡菜单" --plan
python3 -B "$X/webpage.py" --kind cafe --style linen --brief menu.json --out menu.html
python3 -B "$X/ui.py" --style minimal,ink,bauhaus --role switch --title 夜灯 --out compare.html
python3 -B "$X/ui.py" --special 27-progress-zipper --out zipper.html
python3 -B "$X/ui.py" --app player --title 落日邮局 --out player.html
python3 -B "$X/deck.py" --theme ink --data report.json --out report.pptx --svg-dir slides
python3 -B "$X/poster.py" --theme bauhaus --template album --title 海岸来信 --ratio 3:4 --out poster.html
python3 -B "$X/backdrop.py" --scene lotus --layout full --out stage.html
```

## 选用与实测

**整站**。portfolio 作品筛选，company 服务咨询，product 多视图，store 购物袋，blog 搜索阅读，music 曲目试听，cafe 菜单计价。用 --kind 和 --style 明确用途与风格。默认可换用途、改图文和另存副本，--clean 生成展示版。menu.json 的最小示例如下。

```json
{"name":"示例咖啡馆","headline":"今日手冲","items":[{"title":"手冲咖啡","tag":"咖啡","text":"示例饮品","price":22,"image":"coffee"}]}
```

可补 intro、caption、section、about 和 contact。items 有 1–12 项，音乐站固定 3 项，商品与饮品使用元为单位的 price，最多两位小数。省略字段可能带入演示内容，逐项核对主图、品牌、价格、业绩与联系信息。用编辑器换本地图。离线测窄屏和桌面，改一处内容、切换风格、导出并重开，核对展示版去掉编辑器。分享前核对内嵌图片与文本。导出仅保留当前用途的修改，临时音轨、购物袋和留言另行处理。订单、支付、发信、部署按真实接入状态说明。

**控件与应用**。查 [风格、功能和特写词表](../resources/design-core/xiaxia-design/references/catalog.md)。多风格与多功能按笛卡尔积生成，单次至多 50 件，优先固定一个功能比较，可单件下载。普通 player 是模拟进度。真实试听用 --app player，测播放、切歌、拖动昼夜与本地导入。--app focus 测旋钮和暂停，--app journal 测盖章和编辑后另存。特写按编号独立生成。接回产品时核对真实事件、键盘和触屏、打断与复位、减少动态效果。

**演示文稿**。按 [模板记忆](design-memory.md) 优先匹配指定母版。适合用模板快速出稿时查 [版式和数据格式](../resources/design-core/xiaxia-design/references/deck.md)。report.json 可用 {"pages":[{"layout":"cover","title":"试点复盘"},{"layout":"data","title":"示例数量","unit":"项","items":[{"name":"甲","value":2},{"name":"乙","value":3}]}]}。也可用 --pages cover,data,process,background 试版。核对真实数据，渲染检查溢出和中文字体。文字与形状可编辑，图形数据变化需重新生成。要求联动图表时用支持原生数据源的工具。

**海报与背景**。查 [海报画幅和模板](../resources/design-core/xiaxia-design/references/poster.md) 或 [场景和构图](../resources/design-core/xiaxia-design/references/backdrop.md)。海报检查改字、换图、裁切和 PNG 实际尺寸。动态背景检查播放、暂停、全屏与静帧保存。要求图片时实际导出并核对文件，PNG 只保留单帧。交付说明实测范围。

[固定源代码](https://github.com/xiaxia-motion/xiaxia-design-skill/tree/090c6d478ad585315cb3b6179b9e87e36e02b16f/xiaxia-design) · [MIT 许可](../resources/design-core/xiaxia-design/assets/LICENSE.txt)。保留上游脚本、运行资源与四份词表，设计决策由 Visual Design 统一管理。第三方导入的素材逐项核对使用权。

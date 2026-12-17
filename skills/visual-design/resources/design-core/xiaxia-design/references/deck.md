# 可编辑演示文稿

40 套主题和 25 种版式可组合为 1,000 种页面。每个主题有独立绘制的形状组合。生成的 PPTX 使用 16∶9 宽屏，标题、条形、轨迹等均可直接选中，主插画请先取消组合。图形数据由输入生成，演示文稿中更改数字不会自动调整图形，需要按原数据重新生成。不同系统字体替换可能略微改变排版。

## 快速试做

在技能目录运行，使用 Python 3 标准库，输出时请给新文件名。

```sh
python3 scripts/deck.py --list
python3 scripts/deck.py --theme ink --pages background --out 山水背景.pptx --svg-dir 单页素材
python3 scripts/deck.py --theme aurora --pages cover --title 春季成果展 --subtitle 城市空间设计 --out 封面.pptx
python3 scripts/deck.py --theme bauhaus --pages all --out 版式样册.pptx
python3 scripts/deck.py --data 内容.json --out 社区试点.pptx
```

不选页面时依次生成首页、横向条形、路线图和留白背景。指定多个版式用英文逗号分开。SVG 为逐页可独立使用的矢量图。PPTX 为原生对象，渐变和文字效果以演示软件为准。

## 使用真实内容

已有数据请提供 UTF-8 JSON。未指定内容的版式使用虚构演示素材，制作正式文件时按页明确提供内容，缺少的数据向用户询问，避免将演示数字当成真实结果。标题和每条要点尽量短。正文较长时分成多页。

```json
{
  "theme":"atlas",
  "pages":[
    {"layout":"cover","tag":"示例","title":"社区试点","subtitle":"两处公共空间观察"},
    {"layout":"data","title":"新增座位数量","unit":"席","note":"虚构数据","items":[{"name":"书店","value":18},{"name":"车站","value":26}]},
    {"layout":"process","title":"下月计划","items":[{"date":"第 1 周","name":"现场记录","detail":"按时间段观察"},{"date":"第 2 周","name":"复盘","detail":"确定调整清单"}]},
    {"layout":"background"}
  ]
}
```

- theme 可以写主题编号或中文名。每页 layout 可写版式编号或中文名，note 为页脚，tag 为首页短标签，number 为章节数字。
- cover、chapter、quote、closing 写 title 和 subtitle，background 不含文字。其余版式用 2 至 4 个 items，每项提供 name 和按需填写的 detail。split 和 compare 固定 2 项，pyramid 固定 3 项，matrix、hub、cycle 固定 4 项。summary 和 lesson 的 subtitle 是中心论点，hub 用它填写中心节点。
- metric、data、columns、trend、share、table 使用非负数字 value，unit 为统一单位。metric 显示合计，share 按合计计算百分比，table 支持 headers 三个列名。process 允许用 date 设置各节点时间。plan 可提供 periods 时段名数组，每一项用从 1 开始的 start 和 end 选择起止时段。
- SVG 可用于页面背景，PPTX 内的文字仍可编辑。导出之后请在实际演示设备检查中文字体、段落、数字和画面。

## 主题

| 类型 | 编号 | 主题 |
|---|---|---|
| 光影 | aurora | 极光银环 |
| 光影 | eclipse | 日蚀光晕 |
| 光影 | prism | 冰川棱镜 |
| 光影 | vinyl | 黑胶回放 |
| 光影 | silk | 丝绸光幕 |
| 东方 | ink | 山水长卷 |
| 东方 | bamboo | 竹影听风 |
| 东方 | lotus | 荷塘月色 |
| 东方 | crane | 云鹤衔日 |
| 东方 | fan | 折扇春秋 |
| 构成 | bauhaus | 包豪斯构成 |
| 构成 | signal | 路标信号 |
| 构成 | paper | 拼贴画室 |
| 构成 | arch | 拱廊回响 |
| 构成 | sport | 赛道切片 |
| 地图 | atlas | 翠岭等高线 |
| 地图 | delta | 河口三角洲 |
| 地图 | metro | 城市轨道 |
| 地图 | stars | 星座地图 |
| 地图 | island | 珊瑚岛屿 |
| 有机 | bloom | 紫藤花序 |
| 有机 | pearl | 珍珠泡沫 |
| 有机 | cherry | 夏日樱桃 |
| 有机 | iris | 镜头光圈 |
| 有机 | shell | 贝壳螺旋 |
| 数字 | circuit | 电路迷宫 |
| 数字 | pulse | 心跳脉冲 |
| 数字 | spectrum | 彩色频谱 |
| 数字 | mesh | 数字风洞 |
| 数字 | orbit | 卫星轨道 |
| 风景 | sunrise | 山谷日出 |
| 风景 | ocean | 海上风帆 |
| 风景 | desert | 沙丘驼影 |
| 风景 | forest | 松林晨雾 |
| 风景 | alpine | 雪线之上 |
| 空间 | tower | 流光唱塔 |
| 空间 | stairs | 进阶阶梯 |
| 空间 | box | 城市幕墙 |
| 空间 | origami | 折纸飞鸟 |
| 空间 | cube | 空间魔方 |

## 版式

| 编号 | 版式 | 内容 |
|---|---|---|
| cover | 首页 | 大标题与副标题 |
| agenda | 目录 | 分栏条目索引 |
| chapter | 章节 | 章节数字与章节引言 |
| summary | 概览 | 重点结论与论据 |
| split | 左右双栏 | 两项观点的并排叙述 |
| quote | 引言 | 大字引文和署名 |
| metric | 指标 | 关键数字与三项拆解 |
| data | 横向条形 | 数值按行比较 |
| columns | 纵向柱形 | 柱高反映数值比例 |
| trend | 趋势 | 折线标出各项变化 |
| share | 构成 | 百分比分段及图例 |
| matrix | 四象限 | 分区归纳四项观察 |
| table | 明细表 | 栏目数值与说明 |
| process | 路线图 | 顺序节点与阶段动作 |
| steps | 阶梯 | 递进关系图 |
| funnel | 漏斗 | 逐层收窄的四级示意 |
| cycle | 循环 | 四步闭环流程 |
| pyramid | 金字塔 | 自下而上的三层结构 |
| hub | 关系图 | 中心主题与四个分支 |
| compare | 前后对照 | 从早期方案到当前方案 |
| lesson | 课程 | 一项核心知识与练习清单 |
| faq | 问答 | 逐项对照问题与解答 |
| plan | 计划 | 时间网格及阶段排期 |
| closing | 结尾 | 总结与下一步 |
| background | 留白背景 | 保留可编辑的主题插画 |

# 视觉与交互选型

先列出用户任务、现有设计变量、实现平台和性能限制。每项仅选择解决实际问题的参考，记录「问题 → 采用手法 → 项目组件 → 验收」。沿用项目与品牌约束，新增依赖按主流程说明并确认。以下是方法索引，不预装第三方代码。离线可按本页直接实施。引入外部实现前核验作者、版本、兼容性和许可证，不能从预览推断可再分发。

## 构图与交互

- 参考 UI Layouts 的区块拆分和 Superdesign 的并行探索。用同一批真实长度的内容分别尝试任务优先、数据优先和关系优先布局。比较首屏主任务可见性、完成步数、窄屏阅读顺序。方向选定后仅保留一套组件树。
- 在 DawnUI 中按业务状态找微组件，结合夏夏的控件对照与 [SmoothUI](https://github.com/educlopez/smoothui) 的连续位移。分段切换保留同一个滑块，目标按实际按钮边界计算，内容更新时保留焦点与滚动位置。按[连续动效](continuity.md)验收。
- 参考 [Morphicons](https://github.com/guillermolg00/morphicons)。展开与关闭沿同一中心、笔画粗细和路径方向插值。路径无法对应就淡变，语义无关的目的地维持独立图标。更新可访问名称、aria-expanded 或 aria-pressed。审批成功只由真实结果触发，失败恢复操作并显示原因。
- 参考 [Canvas UI](https://github.com/DavidHDev/canvas-ui)。文字、焦点、表单留在原生控件或 DOM，效果层不接管命中。按[玻璃规范](liquid-glass.md)保留透明、边缘折射、高光和投影，模糊可选。用触点局部坐标调整反射方向，离屏停止绘制。先测 CSS/SVG，确需 WebGL 时限制像素比，丢失上下文、低性能或降低透明度时回退到高对比实色表面。

## 色彩与排版

借鉴 [Flexoki](https://github.com/kepano/flexoki) 的纸墨关系。按场景选一组基调，映射到项目 DESIGN.md 的 canvas、surface、text、muted、accent、focus 和状态色，分别记录明暗值。既有品牌优先。正文对比度至少 4.5:1，大字和必要图形至少 3:1，透明层在最亮与最暗背景分别测。状态同时有文字或形状。

| 方向 | 适用条件 | 实施 |
|---|---|---|
| Ink & Paper | 长文、知识库 | 中性纸底、墨色正文，低饱和批注 |
| Graphite | 高密度工作台 | 石墨灰阶区分表面，强调色留给选中与焦点 |
| Porcelain | 商业产品 | 高明度瓷白底，靠轻投影分层 |
| Brand Adaptive | 已有品牌 | 从标识提取角色色，金蓝白场景用墨蓝正文、金色定位、白色内容层 |
| Cinematic | 宣传与展陈 | 按镜头明暗设置字幕承托，避免进入业务表单 |

中文沿用平台或品牌字库。[Mona Sans](https://github.com/github/mona-sans) 可用于拉丁字和数字，Maple Mono 用于代码和编号。按实际字体支持的轴设置字重与宽度，暗色字重减 40，静态字库取最近可用值并注明。金额右对齐、统一小数位，日期和百分比使用 tabular-nums，实测 111→888、负数、跨位与中英混排，缺少等宽数字时仅数字回退等宽字体。保留真实精度。

## 专项资源

- scroll-craft 用于滚动叙事，Pattern Craft 用于低干扰底纹，Spectral.js 用于颜料混色探索。保留正常滚动和跳过入口，混色后重测对比度。
- motion-skills、animate 用于分镜和节拍规划。仅在明确要视频或分享时制作改稿短片，沿用素材授权规则。
- ThreeUI 探索三维组件，CozyClay 预演机位，3dviz-pro-max 拆解场景、灯光与渲染。为无三维支持环境交付静态替代。
- Departure Mono 限像素风短标题，Fluent Emoji 限适合的情绪反馈。App Store Screenshots 采用真实界面、单屏单卖点和目标设备安全区。
- [Figma to Code](https://github.com/bernaferrari/FigmaToCode) 用于提取布局草案。先映射变量、自动布局与变体，再替换为项目原生组件。按同尺寸叠图检查基线、内边距、裁切和字号，再测长内容、键盘、深色和窄屏。导出代码须复查语义、权限及数据绑定。

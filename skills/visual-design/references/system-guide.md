# 官方规范选型与项目继承

每次新建、修改、评审界面先读取项目 DESIGN.md、品牌手册、主题与组件代码，检查历史偏好和基准截图。明确用户当前要求和项目已确认规则优先。已有产品保持品牌、交互和平台语义，冲突记录依据，重大变化先确认。社区蓝图提供风格参考。下表是本技能的选型建议，外部规范只补足缺项。

|项目与 profile|主参考|提取与辅助|
|---|---|---|
|财务看板 finance|[Carbon](https://carbondesignsystem.com/building-blocks/foundations/spacing/overview)|小间距分组数字，较大间距拆分任务，结合 Ant 栅格。时间、单位、来源、异常同屏可查|
|管理后台 admin|[Ant Design](https://ant.design/docs/spec/layout/)|24 栅格组织主次，Carbon 控制表格密度。列表详情互返保持选中项|
|AI 工作台 ai|[Fluent 2](https://fluent2.microsoft.design/layout)|按邻近关系组织命令与结果，用 Atlassian 语义变量统一页面|
|团队协作 team|[Atlassian](https://atlassian.design/foundations/spacing/)|把间距映射为共享变量，组件内部和跨模块区分，用 Fluent 组织命令层级|
|苹果设备 apple|[Apple HIG](https://developer.apple.com/design/human-interface-guidelines/layout)|安全区、动态字体、系统导航、横竖屏连续性|
|Android android|[Material 3](https://m3.material.io/foundations/layout/canonical-examples/overview)|按可用窗口宽度调整列表详情、辅助面板和信息流，参照[自适应布局](https://developer.android.com/develop/adaptive-apps/guides/canonical-layouts)|
|跨平台 cross / 展示 showcase|Fluent 2 / 项目品牌|分别补平台交互或内容节奏。品牌表达页保留独特构图|

选一个主体系并说明辅助来源解决什么问题。按任务调整桌面行高下限，紧凑 36–40、标准 44–48、舒适 56–64px，展示型根据内容决定。触屏热区与视觉尺寸分开，遵循具体平台要求。上面及脚本数值为建议预设。例：已有 941px 双栏切换、12px 模块间隔的项目继续采用其约定，检查 940 和 941 两侧。

## 在项目中落实

新项目选定方向后执行 `python3 scripts/project_design.py PROJECT --profile finance`，路径相对技能目录。写入 DESIGN.md 与 design-tokens.css。存在任一文件将返回 existing，先读原文，保持其他人修改并按需手工补缺。已有其他变量系统直接映射已有语义变量。填入实际产品定位、品牌色和状态、字号、图标、焦点、密度、网格、转场、已确认例外及来源。Web 入口接入主题，原生用平台组件。不要全局替换数值或引入六套组件依赖。

## 渲染、修正与复测

从项目目录运行 `node /path/to/visual-design/scripts/layout_audit.cjs ./index.html ./audit-before 390,767,768,1199,1200,1440`。支持本地开发 URL。使用已有 Node 和 Playwright，必要时指定 VISUAL_DESIGN_PLAYWRIGHT_MODULE、VD_BROWSER_PATH。输出目录必须为新目录。省略宽度使用 320、390、768、940、941、1024、1440、1920。按项目增补断点两侧。使用脱敏样例，截图只存本地。

- audit.json 和每宽度 PNG。退出 0 表示没有命中规则，1 表示有发现，2 表示运行失败。检查运行异常、页面溢出、疑似裁切和窄屏触控目标。检查嵌套滚动、可点击父容器等误报。
- 同一左边缘用相同 data-vd-align 值标注。模块可加 `data-vd-gap="--vd-module-gap" data-vd-padding="--vd-card-padding" data-vd-radius="--vd-radius"` 检查纵向间隔、左内距和左上圆角。精确匹配 px 值，其他单位、表达式需人工复核。未标注时不宣称这些检查已覆盖。
- 查看截图，按用户目标复核首屏层级、留白、对齐与明暗主题；按 [验收规范](review.md) 及原有 design_audit.py 补查可读性、键盘、放大、真实流程和长内容。缺浏览器时使用宿主可用工具，记录缺测。
- 对确认的问题在授权范围内修改组件或变量，保留原始基准，在新目录复跑同样用例。逐项记录修复前后与遗留风险。用户要求先预览时先提交预览，确认后进行完整验收。脚本只报告，改稿由 Agent 执行。

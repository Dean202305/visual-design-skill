"""Create missing design defaults only in a new project. Existing standards win."""
import argparse
from pathlib import Path

PROFILES = {
    "finance": ("Carbon", "Ant Design", "紧凑", 40),
    "admin": ("Ant Design", "Carbon", "标准", 48),
    "ai": ("Fluent 2", "Atlassian", "舒适", 56),
    "team": ("Atlassian", "Fluent 2", "标准", 48),
    "apple": ("Apple HIG", "项目品牌", "标准", 48),
    "android": ("Material 3", "项目品牌", "标准", 48),
    "cross": ("Fluent 2", "Apple HIG / Material 3", "标准", 48),
    "showcase": ("项目品牌", "Fluent 2", "展示", 64),
}


def create(root, profile):
    main, extra, density, row = PROFILES[profile]
    doc, css = root / "DESIGN.md", root / "design-tokens.css"
    if any(p.exists() or p.is_symlink() for p in (doc, css)):
        return "existing"
    root.mkdir(parents=True, exist_ok=True)
    tokens = {f"space-{x}": x for x in (4, 8, 12, 16, 24, 32, 48)}
    tokens.update({"module-gap": 12, "card-padding": 16, "page-padding": 24,
                   "radius": 12, "body": 14, "heading": 24, "row": row, "target": 44})
    with css.open("x", encoding="utf-8") as f:
        f.write(":root {\n" + "".join(f"  --vd-{k}: {v}px;\n" for k, v in tokens.items()) +
                "  --vd-transition: 220ms;\n}\n@media (max-width: 767px) {\n"
                "  :root { --vd-page-padding: 16px; }\n}\n"
                "@media (pointer: coarse) { :root { --vd-row: max(44px, var(--vd-target), " + str(row) + "px); } }\n"
                "@media (prefers-reduced-motion: reduce) { :root { --vd-transition: 0ms; } }\n")
    with doc.open("x", encoding="utf-8") as f:
        f.write(f"""# {root.resolve().name} · 界面规范

## 用途与依据
项目类型为 {profile}。主体系选用 {main}，辅助参考 {extra}。记录已确认的用户任务、首屏决策和品牌约束后再定稿。以下为可调整的项目起点。

## 组件与层级
采用{density}密度，桌面行最小高度 {row}px。触屏目标至少 44px，允许长内容撑开。首屏先显示当前任务、关键指标、下一步。重要数字等宽，金额小数对齐。状态同时提供文字。颜色、字体、图标、浅色与深色映射继承品牌资产，记录确认的例外。

## 变量与布局
Web 入口引入 [design-tokens.css](design-tokens.css)。模块间隔、容器内距、页面边距分别用 --vd-module-gap、--vd-card-padding、--vd-page-padding。正文、标题、圆角、行高下限使用 --vd-body、--vd-heading、--vd-radius、--vd-row。原生实现映射到平台单位。
默认小于 768px 用单栏，768–1199px 按最小可读宽度合并次栏，1200px 起看板可用 16+8 栅格。窄屏优先待办，详情独立展示，返回保留列表位置。实际断点由内容验证。
过渡使用 --vd-transition，减少动态时保留文字反馈。提交防重，失败保留输入。

## 验收与变更
对照关键状态截图检查对齐、间距、触控、焦点、键盘与信息优先级。覆盖空态、长文本、失败重试和断点两侧。记录确认日期、偏好、例外、复测证据及未验证项。
""")
    return "created"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--profile", required=True, choices=PROFILES)
    args = parser.parse_args()
    print(create(args.project, args.profile))

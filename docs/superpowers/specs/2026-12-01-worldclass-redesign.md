# 世界级重设计规格

> 用户请求：重新设计 UI/UX，包括布局、动效、操作体验，世界级水准，开始吧，让我们创造奇迹。

## Design Read

Reading this as: high-stakes offline field tool for Werewolf judges, for game hosts who need certainty under pressure, with a calm precision-instrument / Apple-like language, leaning toward native CSS design tokens, semantic HTML, system fonts and restrained state-explaining motion.

## Dials

- `DESIGN_VARIANCE: 5` — 高压裁判场景，不追求艺术化不对称；用稳定的 rail + canvas 建立可靠感。
- `MOTION_INTENSITY: 4` — 动效只解释状态变化，不做表演。
- `VISUAL_DENSITY: 4` — 信息可读优先，留出呼吸，不变成驾驶舱。

## AI 顾问审查结论

三位顾问分别给出视觉系统、交互文案、动效性能方向；采用以下共识：

- 现状是功能完整但「工具味」强：单列 760px、紫色 AI accent、emoji 当图标、桌面大片空白、移动底栏文字拥挤。
- 视觉应改为冷石墨/瓷白 + 单一交互 accent；阵营色只作为数据编码，不抢交互焦点。
- 桌面改 `rail + content canvas`；移动保留 bottom nav，但用 CSS icon tokens 与更短标签。
- 去 emoji：用内联 SVG sprite / CSS mask，不外链、不新增依赖。
- 文案从功能清单改成任务上下文：「主持一局狼人杀，从选板子到天亮都在这一页」。
- 动效从「处处淡入」改为「只在因果需要处动」：搜索键入不整表淡入；夜次增减用方向位移；数值变化才 bump；折叠只淡入不位移；计时到点单次呼吸。
- 世界级细节：rail 活动指示条、数字右对齐、表面阴影/边框一致、chip 选中态不再实心、弹层抓手、焦点可见、状态反馈不抢焦点。

## 目标

1. 布局：桌面 `>=1024px` 左侧 248px rail + 内容画布；移动 `<1024px` 单列 + 固定底栏；五档宽度无横向溢出。
2. 表面：统一 oklch tokens、系统字体、fluid type、radius/shadow/spacing scale；深浅色自动跟随系统。
3. 图标：CSS/SVG token 替代所有 UI chrome emoji；知识正文里的语义箭头保留。
4. 交互：当前工作区始终自说明；夜次/板子/步数/可撤销状态一眼可见；反馈不打断。
5. 动效：同一状态同一节奏；只用 `opacity`/`transform`；减少动态效果归零；长列表稳定满帧。
6. 工程：保留单文件、离线、PWA、既有逻辑与所有回归测试；不引入框架/字体/CDN/动画库。

## 非目标

- 不重写游戏知识数据。
- 不改 URL、section id、primary nav `data-sec`、核心函数签名。
- 不新增依赖、不引入登录/后端/构建系统。
- 不做营销落地页、滚动视差、GSAP、逐项 stagger、Awwwards 式表演。
- 不把第三方 PDF 库重新改成 CDN。

## 统一设计 token

| 类别 | 值 | 用途 |
| --- | --- | --- |
| `--bg` / `--bg2` | `oklch(.155 .012 262)` / `oklch(.185 .014 262)` | 暗色冷石墨底 |
| `--surface` / `--surface-2` | `oklch(.215 .016 262)` / `oklch(.26 .018 262)` | 卡片与次级表面 |
| `--text` / `--text-2` / `--text-3` | `oklch(.955 .008 262)` / `.73` / `.57` | 文本三级 |
| `--accent` | `oklch(.70 .135 268)` | 仅交互元素 |
| 阵营色 | god/civ/wolf/third/gold | 仅 `.badge/.blab/.verdict/.diff` |
| 圆角 | `--r-sm:8px` / `--r-md:12px` / `--r-lg:16px` | 输入/按钮/卡片 |
| 间距 | 4 / 8 / 12 / 16 / 24 / 32 | 统一节奏 |
| 动效 | 120 / 200 / 280ms | 按压 / 内容 / 弹层 |
| 曲线 | `cubic-bezier(.2,0,0,1)` / `cubic-bezier(.32,.72,0,1)` | 入场 / 位移 |

浅色下用瓷白/冷灰与更深 accent；`@supports not (color: oklch(...))` 回退现有 hex。

## 状态动效规则

- 导航：只做 120ms opacity；当前 rail 项颜色/指示条过渡；不再 pop 图标。
- 搜索：键入不整表淡入；分类切换才容器淡入 120ms。
- 夜次：+1 `translateX(12px)→0`；-1 `translateX(-12px)→0`；200ms。
- 数值：仅 `old !== new` 时 bump，120ms，无 translateY。
- 折叠：只 opacity 0→1，200ms；不 translate、不 height、不 display 位移。
- 弹层：`280ms` opacity + sheet transform，原路退场；可打断。
- 分步：前进/后退方向位移，progress value 不动画。
- 计时：每秒数字不动；到点单次 opacity 呼吸 + 颜色，reduce 下保留颜色。
- 完全不动：focus ring、`[hidden]`、打印链路、游戏数据、localStorage/结算逻辑。

## 验收

- `tests/worldclass_redesign_regression.py` 全部通过。
- 既有 `ux_motion_regression.py`、`state_persistence_regression.py`、`final_review_regression.py`、`offline_pwa_check.py`、`performance_check.py` 全部通过。
- 真实 Chrome 检查 320 / 375 / 768 / 1280 / 1440 与深浅色、减少动态效果、离线 reload。
- 长列表滚动 p95 <= 33.4ms，CLS < 0.01，无 console error。
- `git diff --check` 干净，JS parse 通过。

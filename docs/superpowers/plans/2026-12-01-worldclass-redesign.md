# 世界级重设计实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 在不引入框架、字体、图标包、动画库或 CDN 的前提下，把 WolfJudge 从「功能完整的单文件工具」升级为「冷静、精确、可信的离线裁判仪器」。

**Design Read：** Reading this as: high-stakes offline field tool for Werewolf judges, with a calm precision-instrument / Apple-like language, leaning toward native CSS design tokens, semantic HTML and restrained state-explaining motion.

**Dials：** `DESIGN_VARIANCE 5`（高压场景，不追求艺术化不对称）、`MOTION_INTENSITY 4`（只解释状态）、`VISUAL_DENSITY 4`（信息可读优先）。

**架构：** 保留 `index.html` 单文件数据、状态、逻辑与所有既有功能；用追加式设计层覆盖视觉；桌面用 rail + content canvas，移动端保留底部导航；用 CSS icon tokens 替代 emoji；所有交互态沿用已有 `aria-*`/undo/status/dialog 逻辑；继续只动 `opacity`/`transform`。

**技术栈：** 原生 HTML/CSS/JS、CSS custom properties、CSS Grid、container queries、Playwright Python、Chrome 158。

**规格：** `docs/superpowers/specs/2026-12-01-worldclass-redesign.md`

## 全局约束

- 不改 98 角色 / 82 板子 / 术语 / FAQ 的知识内容。
- 不改 URL、section id、primary nav data-sec、核心函数名与事件委托语义。
- 不新增依赖、不外链字体、不引入 SVG 图标包、不引入 JS 动画库。
- 不破坏既有 UX/状态/离线/性能回归。
- 主题跟随系统；深浅色都必须 WCAG AA；减少动态效果必须关闭空间与持续动效。
- 桌面 `>=1024px`：左侧 rail + 内容画布；`<1024px`：单列 + 底部导航。
- 320 / 375 / 768 / 1280 / 1440 均无横向溢出。
- 所有动效只解释因果：导航、筛选、弹层、分步、数值、到点、完成、撤销。

## 文件

- 修改：`index.html`（设计 tokens、布局、表面语言、图标、文案、上下文显示、动效精修）
- 修改：`sw.js`（缓存版本 bump）
- 修改：`manifest.webmanifest`（主题色）
- 修改：`.gitignore`（忽略本地设计截图）
- 修改：`tests/offline_pwa_check.py`（缓存版本）
- 新增：`tests/worldclass_redesign_regression.py`
- 新增：`docs/superpowers/specs/2026-12-01-worldclass-redesign.md`

## 审查重点（Review Focus）

1. 桌面 grid 与移动 fixed nav 不能互相污染，底部安全区必须保留。
2. `switchSec()` 必须同步更新 rail 当前工作区、顶部 kicker、context line、nav aria-current。
3. 去 emoji 不能破坏 `bmClose` 文案断言、按钮 `data-act` 委托、历史搜索渲染与 `undo` 状态。
4. CSS icon tokens 不能依赖外部资源，且在 forced colors / 深浅色下仍可见。
5. `select` 自定义箭头不能覆盖文字或破坏原生键盘操作。
6. 长列表 98 张卡片在桌面双主题滚动仍需 p95 <= 33.4ms。
7. 弹层与分步层不能因新布局出现滚动链、焦点丢失或关闭后 `display` 残留。
8. 所有新增可见文案不得含 emoji，不得用感叹号，不得出现「Oops / 已完成！」式文案。

---

### 任务 1：世界级设计验收测试

**文件：** `tests/worldclass_redesign_regression.py`

- [ ] **步骤 1：编写失败测试** — 覆盖 oklch tokens、radius scale、系统字体、5 个 section intro、rail meta、去 emoji、CSS icon mask、search field wrapper、select arrow、desktop grid、nav sticky、深浅色、减少动态效果、1280/1440 无溢出、无 console 错误。
- [ ] **步骤 2：运行确认失败** — `PYTHONUTF8=1 python tests/worldclass_redesign_regression.py`，预期首个新设计断言失败。
- [ ] **步骤 3：Commit** — `git add tests/worldclass_redesign_regression.py && git commit -m "test: add world-class redesign regression"`

### 任务 2：设计系统与表面语言

**文件：** `index.html`

- [ ] **步骤 1：实现最少代码** — 追加统一 tokens：oklch 冷石墨/瓷白、单一 teal-cobalt 交互 accent、语义阵营色仅数据编码、系统字体栈、fluid type、radius/shadow/space scale；用 `:where`/`:is` 统一 button/card/chip/select/dialog/nav 表面。
- [ ] **步骤 2：运行测试** — 预期进入 DOM/icon/layout 断言失败。
- [ ] **步骤 3：Commit** — `git commit -am "feat: world-class design tokens"`

### 任务 3：布局与图标系统

**文件：** `index.html`

- [ ] **步骤 1：实现最少代码** — 新 header/rail/section-intro DOM；桌面 `body` grid、`nav` sticky rail、content canvas；移动保留 bottom nav；两个搜索输入包 `.search-field`；CSS data-URI icon tokens 替代所有 chrome emoji；`select` 品牌化箭头；nav icon mask。
- [ ] **步骤 2：运行测试** — 预期进入上下文同步断言失败。
- [ ] **步骤 3：Commit** — `git commit -am "feat: precision instrument layout"`

### 任务 4：上下文、文案与状态动效

**文件：** `index.html`

- [ ] **步骤 1：实现最少代码** — `SECTION_META` + `switchSec()` 同步当前工作区/顶部文案；`updateNightUI()` 同步按钮文案；状态条/撤销/空态/完成文案去临时感；分步显示 board/night/progress；统一入场、按压、数值 bump、方向位移、弹层退场 token；不改业务逻辑。
- [ ] **步骤 2：运行测试** — 预期世界级套件通过；旧套件若有文案差异则最小修复测试或实现，不放宽断言。
- [ ] **步骤 3：Commit** — `git commit -am "feat: contextual world-class ux"`

### 任务 5：离线、主题与发布边界

**文件：** `sw.js`, `manifest.webmanifest`, `.gitignore`, `tests/offline_pwa_check.py`

- [ ] **步骤 1：实现最少代码** — SW bump v4；manifest 双主题色；忽略 `.pi/`；更新离线测试缓存名。
- [ ] **步骤 2：全量验证** — `PYTHONUTF8=1 python tests/*.py`、真实 Chrome 离线 reload、帧率测试、`node` JS parse、git diff check。
- [ ] **步骤 3：最终审查** — 全新上下文审查者复核 `git diff`；Critical/Important 一轮修复后重跑全量套件。
- [ ] **步骤 4：Commit** — `git commit -am "feat: world-class pwa release"`

## 自检

- 规格覆盖：布局/动效/操作体验/文案/深浅色/减少动态/性能/离线全部对应任务。
- 步骤无歧义：验证命令与断言均写入测试文件。
- 类型一致性：保留 `switchSec(name)`、`setJudgeSelection(value,night,persist=true)`、`showStep(direction)`、`showStatus(text)`、`setUndo(label,fn)` 签名。
- 比例：计划锁定边界，不抄写 1900 行产品代码。

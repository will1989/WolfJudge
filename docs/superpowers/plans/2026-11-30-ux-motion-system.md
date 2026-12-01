# 狼人杀指南体验与动效系统实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 让系统承担判断、撤销、状态筛选与离线下发；用一套克制的 compositor-only 动效解释状态变化，不改变游戏资料内容。

**架构：** 继续维持单文件 `index.html` + `sw.js` + `manifest.webmanifest` 的零构建 PWA；PDF 依赖改成本地 `vendor/` 并纳入 SW 缓存；把板子详情与分步主持改成原生 `<dialog>`，共享 `closeLayer()` 与状态动效 token；所有回归由 `tests/ux_motion_regression.py` 在真实 Chrome 中验证。

**技术栈：** 原生 HTML/CSS/JS、Playwright Python、Chrome 158、Python `http.server`。

**规格：** 本计划即用户给出的两大原则与九条体验准则、动效标准；AI 顾问审查结论作为取证材料，不另起产品范围。

## 全局约束

- 不新增运行时框架、动画库、构建步骤或外部 CDN 请求。
- 不改动 79 角色 / 58 板子 / 198 术语 / 42 FAQ 的知识内容与数据结构。
- 不改动 `printBoardSheet()` 的离屏 iframe 尺寸与打印链路。
- 不把 `tests/`、`docs/`、`.pi/` 发布到 GitHub Pages。
- 所有动效只用 `transform`/`opacity` 或离散 `display`/`overlay`；空间位移在 `prefers-reduced-motion: reduce` 下归零。
- 所有可点击控件使用 `<button>`；所有状态控件具备 `aria-pressed`/`aria-expanded`/`aria-current`/`aria-disabled`；全局 `:focus-visible`。
- 所有可丢失操作提供「撤销」；所有离线能力不得依赖网络；所有反馈不得使用 `alert()`。
- 320 / 375 / 768 / 1280 宽度与深浅色系统主题均无横向溢出。

## 文件

- 修改：`index.html`（语义控件、状态文案、统一 token、条件唤醒、撤销、计时、模拟器、弹层、主题、响应式、PDF 本地化）
- 修改：`sw.js`（缓存版本与本地 PDF 依赖清单）
- 修改：`manifest.webmanifest`（双主题色）
- 修改：`.github/workflows/deploy.yml`（仅发布站点文件与 `vendor/`）
- 新增：`vendor/pdf-lib.min.js`、`vendor/html2canvas.min.js`
- 测试：`tests/ux_motion_regression.py`

## 审查重点（Review Focus）

1. 深夜法官切板/查详情再返回，夜次与自定义板子不能丢失或错乱。
2. 首夜与第 2 夜的唤醒顺序必须按角色条件自动筛选，不能出现无夜间行动或尚未解锁的角色。
3. 第三方存活时不得误报好人/狼人胜；人数扣减超额必须说明。
4. 搜索历史、重置、结算、切板四种丢状态操作必须可撤销。
5. 离线导出 PDF 不得弹阻塞对话框，必须给出打印兜底。
6. 快速重复输入、快速开关弹层、连点加减与导航不得闪烁、卡在中间态或留下无限动画。
7. 减少动态效果下不得出现持续闪烁、旋转或空间位移。
8. 键盘用户必须能完成筛选、开弹层、Esc 退出、分步前进/后退，且焦点可见。
9. 浅色系统主题下原生控件、文字、底色对比必须成立。

---

### 任务 1：建立失败回归套件

**文件：** `tests/ux_motion_regression.py`

- [ ] **步骤 1：编写失败测试** — 覆盖统一 token、语义状态、夜次同步、条件唤醒、计时器切换、撤销、模拟器、分步方向、原生弹层、响应式、深浅色、减少动效、长列表帧率、无 console 错误。
- [ ] **步骤 2：运行并确认失败** — `python tests/ux_motion_regression.py`，预期首个断言 `--motion-fast` 缺失而失败。
- [ ] **步骤 3：Commit** — `git add tests/ux_motion_regression.py && git commit -m "test: add ux motion regression suite"`

### 任务 2：统一设计 token、语义控件与反馈语言

**文件：** `index.html`

- [ ] **步骤 1：写失败断言** — 测试已包含 token、按钮 transition、`aria-*`、`focus-visible`、状态文案与减少动效断言。
- [ ] **步骤 2：实现最少代码** — 加入 `--motion-*`/深浅色变量；把 `div/span` 控件改成 `button`；补 `aria-*`、状态文案、全局 press/hover/focus、44px 触控目标、safe-area 与 320px 单列规则；建立 `showStatus()`/`setUndo()` 与 `#status/#undo`。
- [ ] **步骤 3：运行测试** — 预期进入下一组功能断言失败。
- [ ] **步骤 4：Commit** — `git commit -am "feat: unify interaction language"`

### 任务 3：系统判断与状态保全

**文件：** `index.html`

- [ ] **步骤 1：写失败断言** — 测试已包含夜次同步、首夜专属、第 2 夜角色、第三方胜负、撤销、板子搜索、空白态下一步、自定义板持久化。
- [ ] **步骤 2：实现最少代码** — `nightOrderFor()` 与 `buildSteps()` 共用一份顺序；补 `狼巫`；按夜次隐藏未解锁角色；`setJudgeSelection()` 统一夜次与板子切换并撤销；`updateSimEvents()` 按板子隐藏无关事件；结算/重置/历史清空可撤销；`localStorage` 保留自定义板与法官状态；模拟器第三方判定不再臆造胜利。
- [ ] **步骤 3：运行测试** — 预期进入弹层/离线断言失败。
- [ ] **步骤 4：Commit** — `git commit -am "feat: let system own state"`

### 任务 4：状态动效与原生弹层

**文件：** `index.html`

- [ ] **步骤 1：写失败断言** — 测试已包含分步方向、原生 dialog、Esc、进度、弹层滚动约束、计时器有限提醒、长列表帧率、减少动效。
- [ ] **步骤 2：实现最少代码** — 两个覆盖层改 `<dialog>`；`openLayer()/closeLayer()` 共用入场/退场；`@starting-style` + `transition-behavior:allow-discrete`；容器级 `rise-in`、数值 `bump`、导航图标 `pop`、步骤方向动画；删除无限闪烁与重复计时按钮；`showStep()` 更新原生 `<progress>`。
- [ ] **步骤 3：运行测试** — 预期全部 UI 行为通过，仅离线资源断言失败。
- [ ] **步骤 4：Commit** — `git commit -am "feat: motion explains state"`

### 任务 5：离线承诺与发布边界

**文件：** `index.html`, `sw.js`, `manifest.webmanifest`, `vendor/*`, `.github/workflows/deploy.yml`

- [ ] **步骤 1：写失败断言** — 测试已包含无 CDN、vendor 存在、SW 清单、安装提示条件、无 alert/dialog、发布路径不为 `.`。
- [ ] **步骤 2：实现最少代码** — 下载两个 PDF 依赖到 `vendor/`；`loadScript()` 改本地路径；SW 版本 v3 并预缓存；导出失败用状态条 + 系统打印兜底；`beforeinstallprompt`/standalone 判断；双 `theme-color`；CI 组装 `public/` 后上传。
- [ ] **步骤 3：运行完整测试** — `python "C:/Users/wzf/.pi/agent/skills/webapp-testing/scripts/with_server.py" --server "python -m http.server 4173 --bind 127.0.0.1" --port 4173 -- python tests/ux_motion_regression.py`，预期 `PASS: ux/motion regression suite`。
- [ ] **步骤 4：静态核查** — `grep -n "alert(\|cdn.jsdelivr\|font-weight:600\|infinite" index.html`，预期仅保留小范围 PDF loading spinner。
- [ ] **步骤 5：最终审查** — 全新上下文审查者对 `git diff` 做一次整分支审查；Critical/Important 一轮修复后重跑完整套件。
- [ ] **步骤 6：Commit** — `git commit -am "feat: offline pdf and release boundary"`

## 自检

- 规格覆盖：九条体验准则对应任务 2/3；动效状态清单对应任务 4；性能、响应式、减少动效、深浅色对应任务 2/4/5。
- 步骤无歧义：每个任务只改列出的文件，验证命令与断言都写在测试里。
- 类型一致性：`curNight` 只由 `setJudgeSelection()`/`nightMinus`/`nightPlus` 更新；`nightNum` 只由 `updateNightUI()` 写入；`nightOrderFor()` 是法官顺序与分步流程的唯一来源。
- 比例：计划不抄写代码，只锁定边界与验收。

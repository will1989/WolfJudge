# 状态变化与体验审查结论

> 三个 AI 顾问（产品/文案/交互、动效、工程/无障碍/性能）只读审查后的合并结论；实现见 `index.html`、`sw.js`、`manifest.webmanifest`、`.github/workflows/deploy.yml`。

## 顾问共同确认的最高风险

1. `curNight` 与 `#nightNum` 脱节，板子入口只改显示不改状态 → 法官照错夜次。
2. `狼巫` 有夜间台词但不在 `CANON` → 整夜漏唤醒。
3. 离线宣称与 CDN PDF 依赖冲突 → 赛场断网导出失败并弹阻塞 alert。
4. 快速输入全量重建长列表、计时器无限闪烁、display 瞬变 → 动效不解释状态且有性能/无障碍代价。
5. 自定义板、夜次、历史清空、模拟器重置无持久化/撤销 → 赛中状态易丢且难恢复。

## 统一动效语言

| 变量 | 值 | 用途 |
| --- | --- | --- |
| `--motion-fast` | `120ms` | 按压、选中、图标确认 |
| `--motion-normal` | `200ms` | 内容替换、数值跳动、结果出现 |
| `--motion-sheet` | `280ms` | 弹层与分步层进出 |
| `--motion-out` | `cubic-bezier(.2,0,0,1)` | 入场、快起慢停 |
| `--motion-in` | `cubic-bezier(.4,0,1,1)` | 退场语义 |
| `--motion-move` | `cubic-bezier(.32,.72,0,1)` | 弹层位移 |
| `--nudge` / `--sheet-shift` | `4px` / `min(28px,6vh)` | 小幅方向与来源说明 |

状态规则：页面/容器只做一次 opacity 入场；弹层从遮罩与底部原路返回；分步前进/后退用 12px 方向位移；数值只做一次 bump；计时数字每秒不动，到点仅三次呼吸且 `animationend` 停止；长列表不做 stagger；减少动态效果下所有空间位移与持续动画归零。动效只触碰 `opacity`/`transform`，不碰尺寸、布局属性和持续 blur。

## 按状态变化落地的改动

- **出现 / 消失**：板子详情与分步主持改为原生 `<dialog>`；统一 `openLayer()` / `closeLayer()`，Esc、原生 cancel、焦点与背景滚动约束一致；关闭是 280ms 退场而非瞬灭。
- **换内容**：词典、板子预览、法官顺序、模拟结果使用容器级一次淡入；搜索加 120ms 防抖，不做逐项 stagger。
- **换选中状态**：分段、分类、自定义角色、计时预设统一 `aria-pressed` 与颜色过渡；去掉 `.chip.on` 的 `font-weight:600`，消除选中时宽度抖动。
- **按下 / 悬停 / 焦点**：全局 press scale、hover/focus-visible、44px 触控目标；`div/span` 假按钮改为 `<button>`。
- **加载 / 完成 / 出错**：PDF 按钮显示 `aria-busy` 与小范围 spinner；完成/错误改为 `role=status` 状态条；离线失败直接降级系统打印，不用 `alert()`。
- **数值跳动**：模拟器只给变化数字一次 bump；结算、重置、历史清空、切板子可撤销；第三方存活时不臆断屠边胜负。
- **此刻没用的不出现**：首夜专属、第二夜起、偶数夜、条件蓄力角色由 `NIGHT_ROLE_RULES` 自动筛；模拟器事件按板子角色显示；自定义人数自动核对；PDF/安装提示按能力出现。
- **不打断**：板子详情返回保留夜次；法官板子/夜次/自定义板写入 `localStorage`；安装提示只在未安装且可安装时出现。

## 验证

- `PYTHONUTF8=1 python tests/ux_motion_regression.py` → `PASS: ux/motion regression suite`
- `PYTHONUTF8=1 python tests/state_persistence_regression.py` → `PASS: state persistence`
- 真实 Chrome：`SW controller: .../sw.js`、`cache keys: ['wolf-guide-v3']`、离线 reload 后页面标题正常。
- 320 / 375 / 768 / 1280 与浅色/深色/减少动态效果均在回归套件覆盖。

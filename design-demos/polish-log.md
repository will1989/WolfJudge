# 打磨记录 — WolfJudge 三方向初稿

工具：playwright-core + chrome headless，390×844 手机壳视口，deviceScaleFactor 2，file:// 直开。
每方向截 3 屏（夜流程 / 板子 / 结算），逐张原图查看。截图存于 C:/tmp/wjtest/dir-{A,B,C}-{1,2,3}.png。
所有截图控制台 errs: []（无 JS 报错）。

## 轮次 1（三方向各 1 轮，已执行）

### 方向 A · 夜剧场 Moonfall（A-夜剧场.html）
看到的最伤三处：
1. `.cd.done{background:#5a6party88}` — CSS 笔误（编辑器污染），烛点 done 态样式失效 → **已修**：删除重复行，保留 `#5a6888`。
2. 结算屏 verdictZone 初始为空，「结算今夜」按钮下大片留白略显失衡 → 接受：点击后 verdict-card 带 rise 动画填充，属于「时间有形状」设计意图，空态留白引导点击。
3. 月相在 si=0 时几乎全暗，首屏视觉重心偏弱 → 接受：与「天黑请闭眼」叙事一致，烛点 now 态的 flicker 光晕提供焦点。
修复后重截 dir-A-1/2/3，确认：星空 26 颗程序化分布、月相 mask 位移、烛点三态、板子 pip 点阵+图例、结算三行计数均正确。

### 方向 B · 法官手札 The Ledger（B-法官手札.html）
看到的最伤三处：
1. 目录屏 `.idx-row` hover 用 seal-soft 红底，与「档案纸+藏蓝墨」主色略有冲突 → 接受：朱红是案卷体系第二主题色（印章/条目编号），hover 红底与 idx-no 红字同源，不违和。
2. 结案屏初始只有 tally + 盖章按钮，220px stamp-zone 留白大 → 接受：与 A 同理，盖章动画（scale 2.4→1 + rotate）需要空间，留白是仪式感的一部分。
3. rail 进度节点 now 态 ping 动画无限循环，可能在长时间停留时显得噪 → 接受：1.6s 低频低幅度（scale .7→1.5 淡出），实测不干扰阅读台词。
截图确认：横格纸纹、卷宗页眉（第 2/6 条）、六条 entry 明暗层次（.45/1/.28）、红左边框提示、盖章结算均正确。

### 方向 C · 圆桌席 The Ring（C-圆桌席.html）
看到的最伤三处：
1. 结算块引用夜流程块声明的变量，`Cannot access 'miniRing' before initialization` → **已修**：整段结算块移到夜流程块之前（声明顺序修正）。
2. 12 座位环在夜流程与结算 mini-ring 两处渲染，样式同源但尺寸不同，需确认不互相污染 → 确认：SEATS 数组单一事实源，两 ring 各自独立 DOM，点击循环 alive→dead→sheriff→wolf 正常。
3. 底部操作行「上一步 / 下一步·狼人」双按钮在小屏可能挤压 → 确认：390px 下 flex 布局正常，disabled 态置灰正确。
截图确认：座位环 12 席、当前角色绿脉冲、脚本条 swap 动画、板子阵营比例条、结算 mini-ring + 自动存活行 + 判定卡均正确。

## 轮次 2（index.html 落地版，已执行）

工具同轮次 1，截图为 C:/tmp/wjtest/imp-1~imp-11.png（390×844，deviceScaleFactor 2），覆盖：词典/板子/法官/夜流程前中后/结算/FAQ 深色 8 屏 + 浅色 3 屏（词典/夜间/破晓）。

核查项与结论：
1. 疑似问题：烛点 `.cd` 浅色样式仅有 `@media (prefers-color-scheme:light)` 覆盖（index.html:225），担心与手动主题切换不协同 → **排除**：全站无手动切换（grep 无 data-theme/toggleTheme），深浅色统一由 prefers-color-scheme 驱动（含根变量 :root L22 / light L34），`.cd` 覆盖与全站机制一致。
2. `.cd.now` 用 `var(--accent)` + color-mix 光晕，浅色下自动取 `#a35408`，三态（done/now/upcoming）在深浅两模式截图均清晰可辨 → 通过。
3. 浅色破晓帧：`.overlay.dawn` 的文字色覆盖（big/note/head/rn）全部生效，dawn-sky 渐变与星点淡出正确 → 通过。
4. reduce-motion（index.html:281-283）全局压制 flicker/riseIn/tw 等循环动画 → 在位。
5. 卫生检查：无 `#5a6party88` 类笔误残留、无 TODO/FIXME/debugger/console.log → 通过。

结论：11/11 截图合格，无溢出、无重排、无 JS 报错，未发现需修复的次级瑕疵，轮次 2 零代码改动。

## 结论
三方向初稿各完成 1 轮打磨，2 个真 bug（A CSS 笔误、C 声明顺序）已修复并重截验证，其余观察点均为有意设计决策（留白/仪式感动效），予以保留。无重排、无溢出、无 JS 报错。
index.html 落地版完成轮次 2 复核：11 张截图全部合格，主题机制确认统一走 prefers-color-scheme，零改动收工。

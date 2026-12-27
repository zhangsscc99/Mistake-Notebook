# TASK: 基于现状出 4 版更好看的 UI 设计稿图（执行器：gpt-6.3-astra / high）

## 背景
线上错题本项目（网页端 Vue 3 + Vant，移动优先 390×844，桌面 1440×900）：
- 现状截图（**当前线上界面**，每路由 × 两视口，共 110 张）：`docs/ui-shots/before/`（如 `Login-390.png`、`Homepage-390.png`、`Categories-390.png`、`CategoryDetail-390.png`、`PaperBuilder-390.png`、`Practice-390.png`、`Profile-390.png`）
- 现状源码：`frontend/src`（**本轮只读、不得改**）；产品名「智卷错题通」，核心链路：拍照录题 → AI 分类 → 错题本 → 组卷 → 练习/讲解；还有社区/老师端/机构版
- 之前做过一次「全站去 emoji + 钢笔蓝」的重设计，用户反馈「变丑了」已回退。**这次只出设计稿图供用户挑选，不动代码**。

## 要产出的东西
**4 版方向不同的「更好看」UI 设计稿图**（每版 1 张 PNG），方向和现在/互相都要肉眼可辨，不是同一稿换颜色。建议覆盖的方向（可调整但 4 版必须差异明显）：
- A 清爽工具型（高对比、细线、信息密但有秩序，接近成熟效率工具）
- B 纸感错题本（米白纸张、细格线/铅笔记号、克制手写气质，别用花体）
- C 专注深色（深墨蓝/炭黑、低眩光、适合晚间刷题；重点色只一处）
- D 明快亲和（明亮中性底、圆润但不廉价、学生向但不幼稚）

### 每张图的内容（每张必须包含 ≥3 个手机屏，且是同一套视觉体系）
1. **首页 / 拍照录题**（标题「错题本整理助手」、拍照、相册、最近处理的题）
2. **错题分类**（数学/语文/英语… + 总题数/计数）
3. **错题详情或练习**（题干、答案/解析、操作按钮）— 或组卷页
文案用产品真实文案（智卷错题通、错题本整理助手、拍照、相册、最近处理的题、错题分类、总题数、数学、语文、英语、进入错题本、欢迎回来…），简体中文；不要 emoji 图标（用内联 SVG 或几何图形/线性图标）；不要外网字体/图片/CDN。

### 做法（HTML mock + 真渲染截图）
- 静态 mock 放 `docs/ui-proposals/<vA|vB|vC|vD>/index.html`（+ css），允许共用一份 `render.mjs` 用仓库已有 Playwright（`frontend/node_modules` 里有 `@playwright/test`，可 `import { chromium } from 'playwright'` 或 `@playwright/test` 的 chromium；Chromium 已装）以固定视口（如 1180×2500，`deviceScaleFactor=2`）截图。
- 每版导出 `docs/ui-proposals/vA.png`、`vB.png`、`vC.png`、`vD.png`（竖版海报：同版 3 个手机屏并排或上下排，带版式标题、色板/字体小标注更好）。
- 4 张图放在**同级**，文件名固定；PNG 尺寸一致、画面不溢出、无空白大块、无破字（确保系统有中文字体；若容器中文渲染成方块（tofu），加字体栈/确认可用字体，不要交方块图）。
- 写 `docs/UI-PROPOSALS.md`：每版一段 —— 风格名 / 一句话概念 / 色板（≥5 个 hex）/ 字体与字号层级 / 为什么比现状好看（对照当前截图说具体哪几处）/ 开发改动面估算（只改 CSS token 还是动结构）/ 风险；最后给出**你推荐的 1 版 + 理由**，并写「用户否决上次重设计的原因可能是什么，这版如何避开」。
- 自查：渲染后自己至少看一轮每张 PNG（能看图就看图；不能就检查 DOM 尺寸/溢出/字体回退、像素统计非空白），把发现与修正写进文档。

## 边界
- 不改 `frontend/src`、不改线上、不装新依赖（用已有 playwright）。
- 只新增 `docs/ui-proposals/**` 与 `docs/UI-PROPOSALS.md`。
- 跑 node/npm 用 `env -u NODE_CHANNEL_FD -u NODE_CHANNEL_SERIALIZATION_MODE`；`/data` 磁盘紧（~3G），别留大缓存。
- 提交到分支 `lane/ui-proposals`（worktree `/data/app/mistake-wt-proposals`），**不要 push、不要动 main**。

## 验收（写进文档）
- `ls -la docs/ui-proposals/v{A,B,C,D}.png` 4 张存在且非空；用 node 读 PNG 头打印 `width×height`；
- 每张 ≥ 1000px 宽；4 版主色/底色互不相同（列出 hex）；
- 文中包含推荐的 1 版；commit message 写清做了哪 4 版。

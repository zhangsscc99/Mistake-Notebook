# TASK: 错题本前端视觉打磨（执行器：gpt-6.3-astra / high）

## 用户原话
- 「我们可以用Astra high先优化一下项目前端吗」
- 「看起来不精致 很多细节」

## 工作区与现状
- 仓库 worktree：`/data/app/mistake-wt-ui`，分支 `lane/ui-polish`，基于 `origin/main`（40937ba）
- 前端：`frontend/` — Vue 3 + Vant 4（vue-cli 5），`src/views` 35 个页面 / `src/router` 55 条路由 / `src/components` 6 个公共组件；移动端优先（390×844），同时要能看桌面（1440×900）
- 后端已在服务器本机 :8080 运行（Spring Boot + MySQL，真数据），前端 dev server 用 `npm run serve`（:3060）
- 现有 e2e：`frontend/e2e`（api/*.spec.js + ui/*.spec.js），`npx playwright test`；helpers 在 `e2e/helpers.js`（register / injectSession 可直接用于登录态）
- 已知：`python3` 的 emoji 统计脚本逻辑在同仓库可复用（78 个 emoji / 14 文件；`src/App.vue`、`src/styles/global.css`、`CategoryDetail.vue` 等最多）
- 必读：`docs/refs/frontend-design/SKILL.md`（Anthropic frontend-design skill，设计原则以它为准）

## 目标
把整个前端从「能用的程序员工件」打磨到「成熟消费级产品」的精致度：统一设计系统、统一控件库、清掉 AI 模板味（emoji 图标、光晕渐变、滥用毛玻璃、每屏不同圆角/阴影/字号），修掉肉眼可见的细节问题。

### 不可动的边界
- 路由、API 调用、数据结构、业务逻辑、权限、状态管理**零改动**；不改后端、`cloudfunctions/`、`miniprogram/`
- 不删任何功能 / 按钮 / 页面 / 入口；e2e 依赖的文案与选择器必须保留（如「智卷错题通」「进入错题本」「总题数」「分类」，以及 `.van-nav-bar__left`、`.app-tabbar`、`.van-tabbar` 等）
- 不引入外部 CDN 字体 / 图标 / 图片；图标统一用内联 SVG 组件
- UI 文案保持中文；不出现 emoji
- 现有 e2e 必须全绿，**不得删断言/放宽断言凑绿**；如测试与现状冲突，先判定「测试过期 vs 代码回归」
- 提交在 `lane/ui-polish` 分支，**不要 push**、不要动 main

## 步骤（按顺序，每步 commit）

### 1. 审计（先量、再改）
- `docs/UI-AUDIT.md`：≥30 条具体缺陷，每条写明 页面 / 选择器或文件:行 / 现状 / 修法 / 严重度。必须覆盖：
  - emoji 清单（全部 78 个 + 渲染后逐路由复查 child 组件注入）
  - 色板/字号/圆角/阴影/间距 现状清单（现状有多乱要数字）
  - 逐路由问题：溢出、对齐、层级、触控区、空态、加载态、错误态、桌面宽度下难看处
  - 截图基线：`docs/ui-shots/before/<route>-<390|1440>.png`
- 跑一次现状 e2e 记基线（`npx playwright test`），把结果写进审计文档

### 2. 设计规范 `docs/DESIGN.md`
- 4–6 个命名 hex 色值 + 中性色阶；一个主色，不要彩虹渐变 / 霓虹光晕 / 彩色阴影 / 双色渐变文字
- 字体栈（`PingFang SC / Noto Sans SC / Microsoft YaHei` 兜底，不联网字体）、字号层级（H1 26–30 移动 / 40–44 桌面、正文 15–16、次要 13.5、最小 12）
- 间距刻度、圆角刻度（8–12）、卡片「hairline border XOR 轻阴影」二选一全站统一
- 按钮四档：primary（实心主色）/ secondary（1px 描边）/ ghost（纯文字）/ icon-only（≥40 桌面 ≥44 移动）；每档 hover / active / focus-visible / disabled 四态规则；数字用 tabular-nums
- 图标集：`frontend/src/components/AppIcon.vue`（统一 1.5px stroke、`viewBox="0 0 24 24"`、`currentColor`、aria-hidden），需要的字形都加在这里
- 空态 / 加载态 / 错误态 / 断网态的统一表现
- 首屏结构概念 + 3–5 条原则 + 一句自检：「这些里哪条是我给任何类似产品都会做的？」

### 3. 实现
- 新建设计 token（如 `frontend/src/styles/design-tokens.css`）+ 公共控件样式；逐页迁移，旧样式清理（禁止同一文件里新旧两套并存）
- 覆盖面：
  - **第一梯队（逐页精修，含每页自审）**：Login、Homepage、Categories、CategoryDetail、Camera、Analyzing、Practice、PaperBuilder、QuestionSelector、Profile、Settings
  - **第二梯队（统一到规范 + 修明显细节）**：Community、HelpBoard、HelpDetail、CheckinPlaza、FriendsPk、PkPlay、Leaderboard、Variants、VariantList、ReportList、LearningReport、LearningReportView、MistakeReport、ParentReports、AiChat、Classroom、ClassNotebooks、ClassNotebookPractice、OrgCases、OrgCaseDetail、StudentHomework、StudentHomeworkDetail、QuestionExplain
  - **第三梯队（继承 token + 一致性检查 + 清 emoji/溢出）**：`src/views/teacher/*`（13 页）
  - 公共组件：AppTabBar、TabBar、TeacherTabBar、QuestionStudyTools、QuestionText、SectionedReport
- 手机优先：底部 tabbar 不遮内容 + 安全区；页面滚动与固定栏；触摸热区 ≥44px

### 4. 视觉自审 ≥2 轮
- 每轮：截图 → 自己用看图工具逐页挑毛病（编号缺陷单）→ 修 → 再截图
- 产出 `docs/ui-shots/after/<route>-<390|1440>.png`（第一梯队每页两视口 + 关键页第二梯队）+ `docs/UI-REVIEW.md`（每轮发现 + 改了什么 + 结论数字）

### 5. 机器验收脚本 `frontend/scripts/verify-ui.mjs`（package.json 加 `"verify:ui": "node scripts/verify-ui.mjs"`）
- 自己起/复用 dev server（3060）与本机后端（8080）
- 所有路由（未登录页直接进；登录后学生端 / 老师端 / 机构端用 e2e 的 register+injectSession 走通）在 390×844 与 1440×900 下断言：
  - `document.documentElement.scrollWidth <= innerWidth`（无横向溢出）
  - 页面 `innerText` 无 emoji（`/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u` 为 null；表单控件内在值不算）
  - 可见 `button, a, [role=button]` 中交互控件最小高度 ≥40（移动视口 ≥44）
  - 无 console error / pageerror
  - 抽查主要文本元素对比度：正文 ≥4.5:1、大标题 ≥3:1（按 WCAG 相对亮度算）
- 末行打印固定 token `UI_VERIFY_OK`；连跑两次输出一致
- 最后同跑：`npm run build` 通过 + `npx playwright test` 全绿

## 交付物
- `lane/ui-polish` 分支上的完整提交（多个 commit，说明写清 原值→新值 依据）
- `docs/UI-AUDIT.md`、`docs/DESIGN.md`、`docs/UI-REVIEW.md`、`docs/ui-shots/**`
- `frontend/scripts/verify-ui.mjs` + package.json 的 `verify:ui`
- 最终数字：emoji 剩 0 / 溢出 0 / 最小触控尺寸 / 对比度实测 / e2e 结果 / verify 输出

## 执行提示
- 设计决策归你（执行器）。按 `docs/refs/frontend-design/SKILL.md` 的「AI tells」逐条对照，不接受「通用模板」。
- 建议先装依赖：`cd frontend && npm ci`（如失败改 `npm install --no-audit --no-fund`）；Playwright 浏览器若缺就 `npx playwright install chromium`。
- 磁盘紧：`/data` 只剩 ~6G，别留大文件/缓存（`frontend/node_modules` 正常，清掉 `--outDir` 以外的临时产物）。
- 每完成一页/一梯队就 commit，别攒到最后。

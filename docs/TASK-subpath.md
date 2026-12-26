# TASK: 错题本公网 `/mistake/` 子路径部署修复（执行器：gpt-6.3-astra / high）

## 背景（已实测）
线上入口 https://openfolio.uk/mistake/ 由网关 `/root/Portfolio-Manager/portfolio-proxy.js` 反代到本机 8081（`/data/app/Mistake-Notebook/frontend/static-server.js`，它再把 `/api/*` 转给 8080 后端）。当前前端是**根路径构建**（vue.config.js 未设 publicPath → `/`），放到 `/mistake/` 前缀下页面直接空白：

- `curl https://openfolio.uk/mistake/` → 返回 index.html，其中 `<script src="/js/app.1e36b45d.js">` 是根路径
- 浏览器实际请求 `https://openfolio.uk/js/app.…js` → 网关按无前缀路径落到主站（3051），返回主站 HTML → 脚本不执行，`<div id="app">` 空
- 同理页面里的 API 调用打到 `/api/...` → 网关的 `/api` 也指向主站后端，不是 8080
- 网关对 `/mistake/*` **不做去前缀**（对比 `isChentang` 等分支 `req.url.replace(/^\/chentang(?=\/|$)/, "")`）

## 要做的改动（小、准，别扩大）
1. `frontend/vue.config.js`：加 `publicPath: process.env.VUE_APP_PUBLIC_PATH || '/'`（默认不变，dev/e2e 行为不动）。
2. `frontend/src/router/index.js`：`createWebHistory()` → `createWebHistory(process.env.BASE_URL)`（vue-cli 注入 publicPath 为 BASE_URL）。
3. `frontend/src/api/config.js:45` 的 `window.location.href = '/login'` 改为带 `process.env.BASE_URL` 前缀（默认 '/' 时仍是 /login）。
4. 自查 `src` 里其它硬编码绝对路径 / `API_BASE_URL` 拼接（已看：`OrgLogo.vue` 的 `/uploads/` 前缀、`TeacherBankPicker.vue` 的 `API_BASE_URL.replace(/\/api\/?$/, '')`、`TeacherOrg.vue`/`TeacherHomeworkDetail.vue` 的 uploads 拼接），在 `VUE_APP_PUBLIC_PATH=/mistake/` + `VUE_APP_API_BASE_URL=/mistake/api` 下都要对。若有问题就地修（改动写进报告）。
5. `/root/Portfolio-Manager/portfolio-proxy.js`：只为 `isMistake` 加去前缀分支（与 `isChentang` 同款写法，放在同一串 `else if` 链里），其它路由/文件一个字不动：
   ```js
   } else if (isMistake) {
     req.url = req.url.replace(/^\/mistake(?=\/|$)/, "") || "/";
   }
   ```
   （该文件不在 git 里，直接改；改完 `node --check /root/Portfolio-Manager/portfolio-proxy.js` 必须过。）

不要动：业务代码、API 路径、e2e 断言、verify-ui 断言、`static-server.js` 逻辑（它收到的就是剥完前缀的 `/`、`/js/...`、`/api/...`）。

## 验收（把命令输出贴进 docs/SUBPATH-VERIFY.md）
A. **默认路径不回归**：`cd frontend && npx playwright test` 43/43；`npm run verify:ui` 跑一次末行 `UI_VERIFY_OK`（dev 下 publicPath 仍为 '/'）。
B. **子路径构建**：`VUE_APP_PUBLIC_PATH=/mistake/ VUE_APP_API_BASE_URL=/mistake/api npm run build` → 检查 `dist/index.html` 里所有脚本/样式路径都以 `/mistake/` 开头（贴一段原文）。
C. **模拟真机**：起 `PORT=8181 API_TARGET=http://127.0.0.1:8080 node <worktree>/frontend/static-server.js`（用 B 的 dist；注意 static-server 的 DIST_DIR 是相对 `__dirname/dist`，可直接在 worktree 用），再起一个临时小网关（端口 8180，逻辑=对 `/mistake/*` 去前缀转发到 8181，其余 404 即可）。Playwright 打开 `http://127.0.0.1:8180/mistake/` 断言：
   - 页面出现「智卷错题通」和「进入错题本」（登录页渲染）
   - 所有 `/mistake/js/*`、`/mistake/css/*` 响应 200 且 `content-type` 不是 text/html
   - 在 `/mistake/` 内路由跳转（点「进入错题本」/ 直开 `/mistake/login` 刷新）都能打开
   - 登录请求发到 `/mistake/api/...` 并拿到后端 JSON（用 e2e helpers 的 register 建个测试账号登录即可）
   - 贴出：请求列表摘要 + 最终 URL + 标题/正文片段；截图可选
D. 把 A/B/C 的输出与命令写进 `docs/SUBPATH-VERIFY.md`，**不要**动 `docs/UI-REVIEW.md` 已有内容。
E. 提交到分支 `lane/subpath`（worktree 在 `/data/app/mistake-wt-subpath`），不要 push、不要动 main。

## 提示
- 跑 node/npm 前 `env -u NODE_CHANNEL_FD -u NODE_CHANNEL_SERIALIZATION_MODE`。
- `/data` 只剩 ~4G，别留大产物；临时网关脚本放 /tmp 即可，跑完把 8180/8181 进程关掉（3060/8080 是别人在用的别碰）。
- 网关改完**不要重启网关进程**，由调度方重启并做线上验证。

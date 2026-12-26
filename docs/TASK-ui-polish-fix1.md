# TASK: verify:ui 冷启动修复（执行器：gpt-6.3-astra / high）

## 背景
你完成的 lane/ui-polish（HEAD 652fff5）已通过我复跑：`npm run build` 通过、`npx playwright test` 43/43 通过。
但我独立复跑 `npm run verify:ui` 时**服务未在跑（3060 无监听）的冷启动路径直接崩**：

```
DOMException [TimeoutError]: The operation was aborted due to timeout
    at async ready (file:///…/frontend/scripts/verify-ui.mjs:13:22)
    at async ensureService (…verify-ui.mjs:42:9)
    at async main (…verify-ui.mjs:301:3)
run1 rc=1 / run2 rc=1
```

已实测根因：`vue-cli-service serve` 冷启动时端口先监听但 HTTP 请求会挂 >3s（我在 3060 空载起 dev server，t≈4–24s 请求挂 3.0s 超时，t≈28s 才 200）。`ready()` 用 `AbortSignal.timeout(3000)`，只在 `error.cause.code === 'ECONNREFUSED'` 时返回 false，其它（AbortError/TimeoutError）会**抛出**，于是在等待编译完成的循环里直接终止整个脚本。所以你的两次通过都是因为当时 3060 已有现成 dev server（复用路径），冷启动路径从未真正跑过。

## 要修什么
只改 `frontend/scripts/verify-ui.mjs`（可加注释）：
- `ready(url)`：连接被拒 + 请求超时（AbortError / TimeoutError / fetch failed 的 timeout 类）一律视为「未就绪」返回 false，继续在 `ensureService` 的 deadline 内重试；只有真正意外错误才抛。
- `ensureService`：确认给子进程足够启动余量（180s），并且脚本退出/失败时 `shutdown()` 能把自己起的进程组清干净（不残留 3060）。
- 顺手检查 `npm` 启动方式（`spawn('npm', ['run','serve'])`）在无 `NODE_CHANNEL_FD` 污染时能正常起（中台环境有该变量时会 SIGABRT，建议子进程 env 里删除 `NODE_CHANNEL_FD` / `NODE_CHANNEL_SERIALIZATION_MODE`，未定义则无副作用）。

不要改动任何 UI 代码、断言阈值和覆盖面。

## 验收（必须真跑并贴证据）
1. 先确认 3060 无监听（`ss -ltn | grep :3060` 为空）→ `cd frontend && npm run verify:ui` **连续两次**都通过：退出码 0、末行 `UI_VERIFY_OK`、两次输出 `cmp` 字节一致（同时验证脚本自己起的 dev server 退出后不残留）。
2. 再跑一次 `npm run verify:ui`（这次 3060 空或复用皆可）确认真实通过；
3. `npx playwright test` 仍 43/43 通过（可不重跑，但若你动了任何前端代码就必须重跑并写结果）。
4. 把冷启动复现根因 + 修复 + 两次冷启动输出写进 `docs/UI-REVIEW.md` 的「机器验收」节（追加一段，不改原有结论）。
5. 提交在 `lane/ui-polish` 分支，不要 push、不要动 main；commit message 写明 原值→新值。

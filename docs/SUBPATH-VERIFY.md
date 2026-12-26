# 错题本 /mistake/ 子路径验收

2026-12-26，在 `lane/subpath`（基线 `0e5f174`）验证。使用本机 8080 后端，未重启线上网关，未做公网验收。复跑 B、C 时，可将文末折叠区内的临时脚本放入下方创建的 `$d`。以下命令均从本工作树的 `frontend` 目录运行。长日志仅摘录关键行。

```sh
cd /data/app/mistake-wt-subpath/frontend
unset NODE_CHANNEL_FD NODE_CHANNEL_SERIALIZATION_MODE
d=$(mktemp -d /tmp/subpath.XXXXXX)
```

## 路径自查和网关

- Vue CLI 的 `publicPath` 默认为 `/`。Vue Router、401 登录页判断与跳转、排行榜分享链接使用同一 `BASE_URL`。路由表中的 `/homepage` 等仍由路由器解析。
- Spring 的上下文是 `/api`，上传接口返回 `/uploads/文件名`。原先学生选题和教师题库选题会去掉 API 地址末尾的 `/api`，导致图片请求落到 SPA。两处现在共用解析函数，上传图片走 `/mistake/api/uploads/文件名`。
- 题目列表、详情和预览、AI 引用图、机构标志及头像显示处兼容 `/uploads/…` 和旧版保存的 `/api/uploads/…`。已带子路径的地址、外链、blob 和 data 地址保持原样。只处理显示地址，不改保存数据或接口路径。
- `TeacherOrg`、`Profile` 上传时及师生作业详情显示时，已有拼接会保留 `/mistake/api`，无需修改这些拼接。未改 `static-server.js`、测试断言或 `docs/UI-REVIEW.md`。

网关在仓库外。`$d/proxy.before` 是本次修改前的临时副本。与修改前的副本比对，只有下面两行新增。

```sh
node --check /root/Portfolio-Manager/portfolio-proxy.js && echo 'node --check exit=0'
diff -U1 "$d/proxy.before" /root/Portfolio-Manager/portfolio-proxy.js | tail -n+3
```

```diff
node --check exit=0
@@ -382,2 +382,4 @@
     req.url = req.url.replace(/^\/chentang(?=\/|$)/, "") || "/";
+  } else if (isMistake) {
+    req.url = req.url.replace(/^\/mistake(?=\/|$)/, "") || "/";
   } else if (isFrontendNavigation && pathname !== "/") {
```

## A. 默认根路径

```sh
BROWSER=none npx playwright test
npm run verify:ui
```

```text
Running 27 tests using 3 workers
  27 passed (1.5m)
> mistake-notebook-frontend@0.1.0 verify:ui
> node scripts/verify-ui.mjs

390×844  54 个路由入口，55 个画面，最小高度 44px，正文 4.71:1，大字 6.78:1
1440×900  54 个路由入口，55 个画面，最小高度 40px，正文 4.71:1，大字 6.78:1
表情字符 0，页面溢出 0，控制台错误 0，页面异常 0
UI_VERIFY_OK
```

工作树路径影响 Playwright 的收集结果，原因见 [UI-AUDIT 自动化基线](UI-AUDIT.md#自动化基线)。在本目录，16 项 API 和 11 项 UI 各运行一次。原工作树路径包含 `ui/`，Chromium 项目的 `/ui\/.*\.spec\.js/` 也会匹配全部 16 项 API。为复现原来的 43 项，在临时目录复制同一份源码、配置和测试，保留原依赖软链接。未调整测试匹配规则。首次启动临时副本时开发服务器在测试收集前退出（`Exit code: 137`），生产构建结束后用相同命令重跑。

```sh
mkdir -p "$d/ui/frontend"
cp -a src e2e scripts .env.* package*.json playwright.config.js vue.config.js static-server.js node_modules "$d/ui/frontend/"
diff -qr --exclude=node_modules --exclude=playwright-report --exclude=test-results --exclude=.gitignore --exclude=README.md . "$d/ui/frontend/" && echo 'frontend source, config and tests identical'
(cd "$d/ui/frontend" && npx playwright test --list | tail -2 && BROWSER=none npx playwright test)
```

```text
frontend source, config and tests identical
Total: 43 tests in 8 files
Running 43 tests using 3 workers
  43 passed (1.9m)
```

## B. 子路径生产构建

```sh
VUE_APP_PUBLIC_PATH=/mistake/ VUE_APP_API_BASE_URL=/mistake/api nice -n 10 npm run build
node "$d/index.cjs"
```

```text
> mistake-notebook-frontend@0.1.0 build
> vue-cli-service build
 WARNING  Compiled with 2 warnings1:21:33 PM
  js/pdf-export.18a482af.js (552 KiB)
  app (570 KiB)
  Build at: 2026-12-26T13:21:34.403Z - Hash: f4c26a42caaf88e6 - Time: 119195ms
 DONE  Build complete. The dist directory is ready to be deployed.
```

构建成功。Browserslist 提示数据过期，webpack 提示 PDF 导出包及应用入口超过建议大小。检查 `dist/index.html` 中所有 `script` 和 `link` 的资源地址。下方为统计和 HTML 原文。

```html
JS=4 CSS=2 prefixed=6/6
<script defer="defer" src="/mistake/js/vendor-vant.c8ddd301.js"></script><script defer="defer" src="/mistake/js/vendor-vue.a578bc08.js"></script><script defer="defer" src="/mistake/js/chunk-vendors.f28d1160.js"></script><script defer="defer" src="/mistake/js/app.16fce76e.js"></script><link href="/mistake/css/vendor-vant.14d2b275.css" rel="stylesheet"><link href="/mistake/css/app.d07c4307.css" rel="stylesheet">
```

## C. 本地模拟反代

临时脚本启动 `PORT=8181 API_TARGET=http://127.0.0.1:8080 node "$PWD/static-server.js"` 和 8180 网关，退出时按 PID 清理。临时网关仅接受 `/mistake` 和 `/mistake/*`，去前缀后转发给本工作树中的静态服务器。Playwright 用 `e2e/helpers.js` 的 `register` 创建学生账号，浏览器在登录页填写账号、密码，点击「进入错题本」。断言登录响应为 JSON，包含令牌且用户 ID 与注册结果一致。以下摘要按方法、路径、状态码和响应类型合并。

```sh
bash "$d/run.sh"
ss -ltnH | grep -E ':(8180|8181) ' || echo '8180/8181 free'
```

```text
Mistake Notebook frontend listening on 0.0.0.0:8181
Proxying /api/* to http://127.0.0.1:8080
127.0.0.1:8180/mistake/* -> 127.0.0.1:8181/*
GET / -> 404
入口 http://127.0.0.1:8180/mistake/login?redirect=/homepage 登录 - 智卷错题通 进入错题本
直开 http://127.0.0.1:8180/mistake/login 登录 - 智卷错题通 进入错题本
刷新 http://127.0.0.1:8180/mistake/login 登录 - 智卷错题通 进入错题本
login JSON success=true, token present, id matches register
js 19 responses, all 200, application/javascript; charset=utf-8
css 10 responses, all 200, text/css; charset=utf-8
1x GET /mistake/ 200 text/html
3x GET /mistake/css/app.d07c4307.css 200 text/css
3x GET /mistake/js/chunk-vendors.f28d1160.js 200 application/javascript
3x GET /mistake/js/app.16fce76e.js 200 application/javascript
3x GET /mistake/js/vendor-vue.a578bc08.js 200 application/javascript
3x GET /mistake/css/vendor-vant.14d2b275.css 200 text/css
3x GET /mistake/js/vendor-vant.c8ddd301.js 200 application/javascript
3x GET /mistake/css/page-login.61765bb0.css 200 text/css
3x GET /mistake/js/page-login.00cd83d9.js 200 application/javascript
3x GET /mistake/js/4920.a7f86e49.js 200 application/javascript
2x GET /mistake/login 200 text/html
1x POST /mistake/api/auth/login 200 application/json
1x GET /mistake/css/page-home.4a4e981c.css 200 text/css
1x GET /mistake/js/page-home.720aa29e.js 200 application/javascript
1x GET /mistake/api/questions 200 application/json
1x GET /mistake/api/categories 200 application/json
最终 URL http://127.0.0.1:8180/mistake/homepage
标题 首页 - 智卷错题通
正文 下午好，子路径测试 错题本整理助手 拍下试卷，选出想要订正的题目。 开始拍照 从相册选择 拍照识别 一次最多 10 张 智能分类 按学科整理 组卷练习 支持导出打印 首页 分类 对话 组卷 社区 我的 欢迎回来
SUBPATH_OK
```

附加检查使用实际上传的 PNG 和浏览器会话草稿，分别检查师生选题及旧版头像地址。首次重复加载同图时，浏览器收到缓存校验结果 304。仅在附加检查中关闭浏览器缓存，执行 `bash "$d/run.sh" extra` 重跑，确认三个页面均拿到 200 且解码成功。拦截浏览器分享调用读取 URL，未发送分享。用无效会话触发后端 401，检查令牌清除及登录页渲染。

```text
teacher/bank-picker img.preview GET /mistake/api/uploads/<id>.png 200 image/png decoded
question-selector img.original-image GET /mistake/api/uploads/<id>.png 200 image/png decoded
homepage img.web-avatar GET /mistake/api/uploads/<id>.png 200 image/png decoded
share http://127.0.0.1:8180/mistake/leaderboard
GET /mistake/api/user/leaderboard 401 -> http://127.0.0.1:8180/mistake/login token cleared
EXTRA_OK
8180/8181 free
```

<details>
<summary>复跑 B、C 的临时脚本（仅保存到 /tmp）</summary>

```sh
cat > "$d/index.cjs" <<'EOF'
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('dist/index.html', 'utf8')
const tags = html.match(/<(?:link|script)\b[^>]*>/gi)
const paths = tags.map(t => t.match(/(?:href|src)=["']([^"']+)/i)?.[1]).filter(Boolean)
const js = paths.filter(p => /\.js($|\?)/.test(p)).length
const css = paths.filter(p => /\.css($|\?)/.test(p)).length
assert(js && css && paths.every(p => p.startsWith('/mistake/')))
console.log('JS=' + js, 'CSS=' + css, 'prefixed=' + paths.length + '/' + paths.length)
console.log(html.slice(html.indexOf(tags[0]),html.indexOf('</head>')))
EOF

cat > "$d/gateway.cjs" <<'EOF'
const http = require('node:http')
http.createServer((req, res) => {
  if (!/^\/mistake(?=\/|$)/.test(req.url)) {
    res.writeHead(404).end()
    return
  }
  req.url = req.url.replace(/^\/mistake(?=\/|$)/, "") || "/"
  const proxy = http.request({
    hostname: '127.0.0.1', port: 8181, method: req.method,
    path: req.url, headers: req.headers
  }, upstream => {
    res.writeHead(upstream.statusCode, upstream.headers)
    upstream.pipe(res)
  })
  proxy.on('error', () => res.writeHead(502).end())
  req.pipe(proxy)
}).listen(8180, '127.0.0.1', () => console.log('127.0.0.1:8180/mistake/* -> 127.0.0.1:8181/*'))
EOF

cat > "$d/smoke.cjs" <<'EOF'
const assert = require('node:assert/strict')
const { chromium, request, expect } = require('@playwright/test')
const { register } = require(process.cwd() + '/e2e/helpers.js')
const root = 'http://127.0.0.1:8180/mistake/'
async function smoke() {
  const api = await request.newContext()
  const browser = await chromium.launch()
  try {
    const user = await register(api, { nickName: '子路径测试' })
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true })
    const responses = [], errors = []
    page.on('pageerror', e => errors.push(e.message))
    page.on('requestfailed', r => errors.push(r.url()))
    page.on('request', r => { if (!r.url().startsWith(root)) errors.push(r.url()) })
    page.on('response', r => responses.push(r))
    const enter = page.getByRole('button', { name: '进入错题本' })
    async function loginPage(action, response) {
      assert.equal(response.status(), 200)
      await expect(page.getByRole('heading', { name: '智卷错题通' })).toBeVisible()
      await expect(enter).toBeVisible()
      assert.equal(new URL(page.url()).pathname, '/mistake/login')
      console.log(action, page.url(), await page.title(), await enter.innerText())
    }
    await loginPage('入口', await page.goto(root))
    await loginPage('直开', await page.goto(root + 'login'))
    await loginPage('刷新', await page.reload())
    await page.getByLabel('账号', { exact: true }).fill(user.username)
    await page.getByLabel('密码', { exact: true }).fill(user.password)
    const login = page.waitForResponse(root + 'api/auth/login')
    await enter.click()
    const r = await login
    assert.equal(r.request().method(), 'POST')
    assert.equal(r.status(), 200)
    assert.match(r.headers()['content-type'], /application\/json/)
    const json = await r.json()
    assert(json.success && json.data.token && json.data.id === user.id)
    console.log('login JSON success=true, token present, id matches register')
    await expect(page).toHaveURL(root + 'homepage')
    await expect(page.getByText('错题本整理助手')).toBeVisible()
    await page.waitForLoadState('networkidle')
    const assets = responses.filter(r => /\/mistake\/(js|css)\//.test(r.url()))
    for (const type of ['js','css']) {
      const files = assets.filter(r => r.url().startsWith(root + type + '/'))
      assert(files.length > 0)
      for (const file of files) {
        assert.equal(file.status(), 200)
        assert.match(file.headers()['content-type'], type === 'js' ? /javascript/ : /text\/css/)
      }
      console.log(type, files.length, 'responses, all 200,', files[0].headers()['content-type'])
    }
    assert.deepEqual(errors, [])
    const counts = new Map()
    for (const r of responses) {
      const label = [r.request().method(), new URL(r.url()).pathname, r.status(), r.headers()['content-type'].split(';')[0]].join(' ')
      counts.set(label, (counts.get(label) || 0) + 1)
    }
    for (const [label, n] of counts) console.log(n + 'x', label)
    console.log('最终 URL', page.url())
    console.log('标题', await page.title())
    console.log('正文', (await page.locator('body').innerText()).replace(/\s+/g,' ').slice(0,110))
    console.log('SUBPATH_OK')
  } finally {
    await browser.close()
    await api.dispose()
  }
}
smoke().catch(e => { console.error(e); process.exitCode = 1 })
EOF

cat > "$d/extra.cjs" <<'EOF'
const assert = require('node:assert/strict')
const { chromium, request, expect } = require('@playwright/test')
const { register, call, data, expectOk, TINY_PNG } = require(process.cwd() + '/e2e/helpers.js')
const root = 'http://127.0.0.1:8180/mistake/'
async function check() {
  const api = await request.newContext()
  const browser = await chromium.launch()
  try {
    const student = await register(api)
    const teacher = await register(api, { role: 'TEACHER' })
    const upload = await call(api, { method: 'POST', path: '/upload/file', token: student.token,
      multipart: {file: {name:'test.png', mimeType:'image/png', buffer:TINY_PNG}} })
    expectOk(upload)
    const imageUrl = data(upload).url
    assert(imageUrl.startsWith('/uploads/'))
    const target = root + 'api' + imageUrl
    const page = await browser.newPage()
    const cdp = await page.context().newCDPSession(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.setCacheDisabled", { cacheDisabled: true })
    await page.goto(root + 'login')
    async function setUser(user) {
      await page.evaluate(({token, profile, imageUrl}) => {
        localStorage.setItem('mn_token', token)
        localStorage.setItem('mn_profile', JSON.stringify({...profile, avatarUrl:'/api' + imageUrl}))
        const draft = { mode:'teacher_bank', segments:[{text:'1+1=?'}], imageUrl }
        sessionStorage.setItem('recognitionDraft', JSON.stringify(draft))
        sessionStorage.setItem('teacherBankDraft', JSON.stringify(draft))
      }, {token:user.token, profile:user.profile, imageUrl})
    }
    async function imageOn(route, selector) {
      const response = page.waitForResponse(target, {timeout:15000})
      await page.goto(root + route)
      const img = page.locator(selector)
      await expect(img).toHaveAttribute('src', '/mistake/api' + imageUrl)
      const r = await response
      assert.equal(r.status(), 200)
      assert.match(r.headers()['content-type'], /^image\//)
      await img.evaluate(img => img.decode())
      console.log(route, selector, 'GET /mistake/api/uploads/<id>.png', r.status(), r.headers()['content-type'], 'decoded')
    }
    await setUser(teacher)
    await imageOn('teacher/bank-picker', 'img.preview')
    await setUser(student)
    await imageOn('question-selector', 'img.original-image')
    await imageOn('homepage', 'img.web-avatar')
    await page.goto(root + 'leaderboard')
    await page.evaluate(() => Object.defineProperty(navigator, 'share', {value: async ({url}) => { window.captured = url }}))
    await page.locator('.share').click()
    assert.equal(await page.evaluate(() => window.captured), root + 'leaderboard')
    console.log('share', await page.evaluate(() => window.captured))
    await page.evaluate(() => localStorage.setItem('mn_token', 'expired-test-session'))
    const unauthorized = page.waitForResponse(r => r.url() === root + 'api/user/leaderboard' && r.status() === 401)
    await page.reload({waitUntil:'commit'})
    const denied = await unauthorized
    await expect(page).toHaveURL(root + 'login')
    await expect(page.getByText('进入错题本')).toBeVisible()
    assert.equal(await page.evaluate(() => localStorage.getItem('mn_token')), null)
    console.log('GET', new URL(denied.url()).pathname, denied.status(), '->', page.url(), 'token cleared')
    console.log('EXTRA_OK')
  } finally {
    await browser.close()
    await api.dispose()
  }
}
check().catch(e => { console.error(e); process.exitCode = 1 })
EOF

cat > "$d/run.sh" <<'EOF'
set -eo pipefail
unset NODE_CHANNEL_FD NODE_CHANNEL_SERIALIZATION_MODE
d=$(dirname "$0")
export NODE_PATH="$PWD/node_modules"
if ss -ltnH | grep -Eq ':(8180|8181) '; then echo 'Port occupied'; exit 1; fi
PORT=8181 API_TARGET=http://127.0.0.1:8080 node "$PWD/static-server.js" > "$d/static.log" 2>&1 &
static_pid=$!
node "$d/gateway.cjs" > "$d/gateway.log" 2>&1 &
gateway_pid=$!
trap 'kill "$gateway_pid" "$static_pid" 2>/dev/null || true; wait "$gateway_pid" "$static_pid" 2>/dev/null || true' EXIT
for i in {1..50}; do
  curl -fsS http://127.0.0.1:8180/mistake/ -o /dev/null 2>/dev/null && break
  sleep 0.2
done
kill -0 "$static_pid" "$gateway_pid"
cat "$d/static.log" "$d/gateway.log"
test "$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:8180/)" = 404 && echo 'GET / -> 404'
if [ "$1" != extra ]; then
  E2E_API=http://127.0.0.1:8180/mistake/api node "$d/smoke.cjs" 2>&1 | tee "$d/smoke.log"
fi
E2E_API=http://127.0.0.1:8180/mistake/api node "$d/extra.cjs" 2>&1 | tee "$d/extra.log"
EOF
```

</details>

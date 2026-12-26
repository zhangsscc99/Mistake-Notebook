import { spawn } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { setTimeout as sleep } from 'node:timers/promises'
import { chromium, request } from '@playwright/test'
import helpers from '../e2e/helpers.js'

const { API, register, createQuestion, call, data, expectOk, injectSession } = helpers
const base = 'http://127.0.0.1:3060'
const services = []
const retryableCodes = new Set([
  'ECONNREFUSED', 'ETIMEDOUT', 'ABORT_ERR', 'UND_ERR_ABORTED',
  'UND_ERR_CONNECT_TIMEOUT', 'UND_ERR_HEADERS_TIMEOUT', 'UND_ERR_BODY_TIMEOUT'
])

async function ready(url) {
  try {
    const response = await fetch(url, { signal: AbortSignal.timeout(3000) })
    await response.body?.cancel()
    if (!response.ok) throw Error(url + ' HTTP ' + response.status)
    return true
  } catch (error) {
    // Vue CLI 首次编译时已监听端口，HTTP 探测仍可能超时。fetch 也会把超时包装在 cause 中。
    for (const reason of [error, error.cause]) {
      if (reason?.name === 'AbortError' || reason?.name === 'TimeoutError' || retryableCodes.has(reason?.code)) return false
    }
    throw error
  }
}

async function ensureService(url, folder, command, args) {
  if (await ready(url)) return
  const env = { ...process.env, BROWSER: 'none' }
  delete env.NODE_CHANNEL_FD
  delete env.NODE_CHANNEL_SERIALIZATION_MODE
  const child = spawn(command, args, {
    cwd: fileURLToPath(new URL(folder, import.meta.url)),
    env,
    detached: true, stdio: ['ignore', 'pipe', 'pipe']
  })
  services.push(child)
  let log = ''
  for (const stream of [child.stdout, child.stderr]) {
    stream.on('data', chunk => { log = (log + chunk).slice(-1500) })
  }
  let failure
  child.on('error', error => { failure = error })
  const deadline = Date.now() + 180_000
  while (Date.now() < deadline) {
    await sleep(500)
    if (failure) throw failure
    if (child.exitCode !== null || child.signalCode) break
    if (await ready(url)) return
  }
  throw Error(url + ' 未就绪\n' + log)
}

function signalGroup(pid, signal) {
  if (!pid) return false
  try {
    return process.kill(-pid, signal)
  } catch (error) {
    if (error.code !== 'ESRCH') throw error
    return false
  }
}

async function shutdown() {
  // npm 可能先于 Vue CLI 退出，等整个进程组释放端口再结束验收。
  await Promise.all(services.map(async ({ pid }) => {
    if (!signalGroup(pid, 'SIGTERM')) return
    const deadline = Date.now() + 3000
    while (signalGroup(pid, 0)) {
      if (Date.now() >= deadline) {
        signalGroup(pid, 'SIGKILL')
        break
      }
      await sleep(50)
    }
  }))
  services.length = 0
}

// 用已有测试辅助函数建立真实的班级、题库、报告和对战关系。
async function seed(request) {
  const student = await register(request, { nickName: '小林' })
  const teacher = await register(request, { role: 'TEACHER', nickName: '陈老师' })
  const friend = await register(request, { nickName: '小雨' })
  async function api(user, path, body, method = body ? 'POST' : 'GET') {
    const res = await call(request, { token: user.token, path, method, data: body, timeout: 180000 })
    expectOk(res, path)
    return data(res)
  }
  const learn = (path, body) => api(student, path, body)
  const teach = (path, body) => api(teacher, '/teacher/' + path, body)
  const cls = await teach('classes', { name: '初一数学', grade: '初一' })
  const classId = cls.id
  await learn('/classroom/join', { code: cls.joinCode })
  await teach('classes/' + classId + '/approve', { studentId: student.id })
  const q = await createQuestion(request, student.token, { tags: ['一元一次方程'] })
  const category = (await learn('/categories')).find(c => c.name === '数学')
  const bank = await teach('bank', { classId, category: '数学', difficulty: 'easy', questions: [{ content: q.content, text: q.content }] })
  const set = { classId, title: '一元一次方程练习', questionIds: bank.ids }
  const homework = await teach('homework', { ...set, description: '写出每一步的计算过程。', dueAt: '2099-12-31T23:59:00' })
  const notebook = await teach('notebooks/publish', set)
  const paper = await teach('papers', { ...set, duration: 40 })
  await createQuestion(request, friend.token)
  await learn('/social/friends', { username: friend.username })
  await api(friend, '/social/friends/' + student.id + '/accept', {})
  const { lastMatch } = await learn('/social/pk', { friendId: friend.id })
  await api(friend, '/social/pk/' + lastMatch.id + '/accept', {})
  const posts = await learn('/social/help')
  const help = posts.find(post => post.seeded) || posts[0]
  if (!help) throw Error('缺少互助详情的本地演示数据')
  const [parent, learning, mistake] = await Promise.all([
    teach('students/' + student.id + '/parent-reports', { note: '计算已进步' }),
    learn('/study/learning-reports', {}),
    learn('/study/mistake-reports', { questionId: q.id })
  ])
  return { student, teacher, classId, question: q.id, ids: {
    CategoryDetail: category.id, LearningReportView: learning.id, MistakeReport: mistake.id,
    QuestionExplain: q.id, ClassNotebookPractice: notebook.id, TeacherNotebookDetail: notebook.id,
    StudentHomeworkDetail: homework.id, TeacherHomeworkDetail: homework.id, ParentReportView: parent.id,
    TeacherParentReport: parent.id, HelpDetail: help.id, PkPlay: lastMatch.id, TeacherSetDetail: paper.id,
    TeacherStudentDetail: student.id
  }}
}

// 相机硬件和 OCR 之外的本地输入。选题页用同一张图片和三处百分比坐标。
function draft() {
  const canvas = document.createElement('canvas')
  canvas.width = 680
  canvas.height = 460
  const c = canvas.getContext('2d')
  c.fillStyle = '#fff'
  c.fillRect(0, 0, 680, 460)
  c.fillStyle = '#223246'
  c.font = 'bold 26px sans-serif'
  c.fillText('一元一次方程    随堂练习', 54, 60)
  c.font = '24px sans-serif'
  const segments = ['已知 x + 3 = 8，求 x 的值。', '解方程 3x − 7 = 14。', '已知 2(x − 1) = 6，求 x。'].map((text, i) => {
    c.fillText((i + 1) + '.   ' + text, 96, 142 + i * 112)
    return {
      text, subject: '数学', confidence: 0.96, isDifficult: i === 0,
      bounds: { top: 20 + i * 24.35, left: 6, width: 88, height: 18 }
    }
  })
  const sample = { tempFilePath: canvas.toDataURL(), segments }
  sessionStorage.setItem('recognitionDraft', JSON.stringify(sample))
  sessionStorage.setItem('teacherBankDraft', JSON.stringify({ mode: 'teacher_bank', ...sample }))
}

function measure(width) {
  const issues = []
  if (innerWidth !== width) issues.push('视口宽度异常 ' + innerWidth)
  const mobile = innerWidth === 390
  const root = document.documentElement
  if (root.scrollWidth > innerWidth) issues.push('页面超宽 ' + (root.scrollWidth - innerWidth))
  const emoji = document.body.innerText.match(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u)
  if (emoji) issues.push('发现图形字符 ' + emoji[0])
  function visible(el) {
    const rect = el.getBoundingClientRect()
    return rect.width && rect.height && el.checkVisibility({ opacityProperty: true, visibilityProperty: true })
  }
  let minHeight = Infinity
  for (const el of document.querySelectorAll('button, a, [role="button"], [role="tab"]')) {
    if (!visible(el)) continue
    const { height } = el.getBoundingClientRect()
    minHeight = Math.min(minHeight, height)
    if (height < (mobile ? 44 : 40)) issues.push(el.outerHTML.slice(0, 110) + ' 高度 ' + height)
  }

  // 颜色通道以 sRGB 合成，计算亮度前转到线性空间。
  function rgba(value) {
    if (!/^rgba?\(/.test(value)) throw Error('无法解析 ' + value)
    const [r, g, b, a = 1] = value.match(/[\d.]+/g).map(Number)
    return [r, g, b, a]
  }
  function over(front, back) {
    return [0, 1, 2].map(i => front[i] * front[3] + back[i] * (1 - front[3]))
  }
  function luminance(rgb) {
    const [r, g, b] = rgb.map(c => c / 255).map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
  }
  function contrast(element) {
    let ink = rgba(getComputedStyle(element).color)
    let paper = [0, 0, 0, 0]
    for (let e = element; e; e = e.parentElement) {
      const style = getComputedStyle(e)
      const layer = rgba(style.backgroundColor)
      const composite = fg => {
        const a = fg[3] + layer[3] * (1 - fg[3])
        if (a === 0) return [0, 0, 0, 0]
        const rgb = [0, 1, 2].map(i => (fg[i] * fg[3] + layer[i] * layer[3] * (1 - fg[3])) / a)
        return [...rgb, a * Number(style.opacity)]
      }
      ink = composite(ink)
      paper = composite(paper)
    }
    const a = luminance(over(ink, [255, 255, 255]))
    const b = luminance(over(paper, [255, 255, 255]))
    return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
  }
  const ratios = { normal: Infinity, large: Infinity }
  let samples = 0
  for (const el of document.body.querySelectorAll('*')) {
    if (!Array.from(el.childNodes).some(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim())) continue
    if (el.closest('style,script,select,textarea,svg') || !visible(el)) continue
    const css = getComputedStyle(el)
    const size = parseFloat(css.fontSize)
    const large = size >= 24 || (size >= 18.667 && Number(css.fontWeight) >= 700)
    const key = large ? 'large' : 'normal'
    const value = contrast(el)
    ratios[key] = Math.min(ratios[key], value)
    samples++
    if (value < (large ? 3 : 4.5)) issues.push(el.className + ' ' + el.innerText.slice(0, 22) + ' 对比度 ' + value.toFixed(2))
    if (size < 12) issues.push(el.className + ' 字号 ' + size)
  }
  if (!samples) issues.push('没有正文')
  return { minHeight, ...ratios, issues }
}

function pathFor({ path, name }, fixtures) {
  const params = { slug: 'xinghe', type: 'paper', id: fixtures.ids[name] }
  const url = path.replace(/:(\w+)/g, (_, key) => {
    if (params[key] == null) throw Error(name + ' 缺少路径参数 ' + key)
    return encodeURIComponent(params[key])
  })
  if (name === 'Variants') return url + '?ids=' + fixtures.question
  if (name === 'TeacherStudentDetail') return url + '?classId=' + fixtures.classId
  return url
}

async function scan(browser, fixtures, width, height) {
  const mobile = width === 390
  const issues = []
  const pages = new Map()
  const pending = new Map()
  const results = []

  async function session(role) {
    if (pages.has(role)) return pages.get(role)
    const page = await browser.newPage({
      viewport: { width, height }, isMobile: mobile, hasTouch: mobile, locale: 'zh-CN'
    })
    pages.set(role, page)
    const loading = new Set()
    pending.set(page, loading)
    page.on('request', req => loading.add(req))
    page.on('requestfinished', req => loading.delete(req))
    page.on('requestfailed', req => loading.delete(req))
    page.on('console', message => {
      if (message.type() === 'error') issues.push(page.url() + ' ' + message.text())
    })
    page.on('pageerror', error => issues.push(page.url() + ' ' + error.message))
    const account = fixtures[role]
    if (account) await injectSession(page, account.token, account.profile)
    await page.addInitScript(draft)
    return page
  }

  async function sample(page, name) {
    // SPA 切换不一定触发 load。请求结束后，按钮从禁用变为可用还会触发颜色过渡。
    const colorsChanging = () => document.getAnimations().some(animation =>
      animation instanceof CSSTransition && animation.playState === 'running' &&
      ['color', 'background-color'].includes(animation.transitionProperty)
    )
    const deadline = Date.now() + 90000
    do {
      await sleep(300)
      if (Date.now() > deadline) throw Error(name + ' 等待页面请求或颜色过渡超时')
    } while (pending.get(page).size || await page.evaluate(colorsChanging))
    const result = await page.evaluate(measure, width)
    issues.push(...result.issues.map(issue => name + ' ' + issue))
    results.push(result)
  }

  const guest = await session('guest')
  await guest.goto(base + '/login')
  await guest.waitForSelector('#app .login-page')
  // 读取运行中的路由表，新增入口会自动纳入验收。
  const routes = await guest.evaluate(() => {
    const router = document.querySelector('#app').__vue_app__.config.globalProperties.$router
    return router.options.routes.map(({ name, path, meta, redirect }) => ({
      name: name || 'Root', path,
      expected: redirect ? router.resolve(redirect).name : name,
      role: meta?.public ? 'guest' : meta?.teacher ? 'teacher' : 'student'
    }))
  })
  for (const route of routes) {
    const { name, role, expected } = route
    const page = await session(role)
    const url = pathFor(route, fixtures)
    // 列表与详情复用 ParentReports，详情需要首次挂载时的参数。
    if (page.url() === 'about:blank' || name === 'ParentReportView') {
      await page.goto(base + url, { timeout: 90000 })
    } else {
      await page.evaluate(async path => {
        await document.querySelector('#app').__vue_app__.config.globalProperties.$router.push(path)
        window.scrollTo(0, 0)
      }, url)
    }
    await page.waitForFunction(target => {
      const app = document.querySelector('#app')
      return app?.__vue_app__?.config.globalProperties.$route.name === target && app.innerText.trim()
    }, expected, { timeout: 60000 })
    if (name === 'ParentReportView') await page.getByText('返回列表').waitFor()
    if (name === 'QuestionSelector') await page.locator('.question-box').first().waitFor()
    if (name === 'TeacherBankPicker') await page.locator('.image-wrap .overlay').first().waitFor()
    await sample(page, name)
    if (name === 'Homepage') {
      const image = await page.evaluate(() => JSON.parse(sessionStorage.recognitionDraft).tempFilePath)
      await page.locator('input[type=file]').setInputFiles({
        name: '练习.png', mimeType: 'image/png', buffer: Buffer.from(image.split(',')[1], 'base64')
      })
      await page.locator('.preview-image').waitFor()
      await sample(page, 'Camera')
    }
  }
  for (const page of pages.values()) await page.close()
  const minimum = key => Math.min(...results.map(result => result[key]))
  const stats = [minimum('minHeight'), minimum('normal'), minimum('large')]
  if (!stats.every(Number.isFinite)) issues.push('缺少控件、正文或标题样本')
  if (issues.length) throw Error(width + 'px\n' + issues.join('\n'))
  return width + '×' + height + '  ' + routes.length + ' 个路由入口，' + results.length +
    ' 个画面，最小高度 ' + stats[0] + 'px，正文 ' + stats[1].toFixed(2) + ':1，大字 ' + stats[2].toFixed(2) + ':1'
}

async function main() {
  if (!/^http:\/\/(127\.0\.0\.1|localhost):8080\/api$/.test(API)) throw Error('请使用本机 8080 测试库')
  await ensureService(API + '/orgs', '../../backend/', 'mvn', ['spring-boot:run'])
  await ensureService(base, '../', 'npm', ['run', 'serve'])
  const context = await request.newContext()
  try {
    const fixtures = await seed(context)
    const browser = await chromium.launch()
    try {
      const summaries = await Promise.all([scan(browser, fixtures, 390, 844), scan(browser, fixtures, 1440, 900)])
      console.log(summaries.join('\n'))
    } finally {
      await browser.close()
    }
  } finally {
    await context.dispose()
  }
}

// 信号或异常导致同步退出时，无法等待异步清理。
process.once('exit', () => {
  for (const { pid } of services) signalGroup(pid, 'SIGKILL')
})
process.once('SIGINT', () => process.exit(130))
process.once('SIGTERM', () => process.exit(143))
try {
  await main()
} finally {
  await shutdown()
}
console.log('表情字符 0，页面溢出 0，控制台错误 0，页面异常 0')
console.log('UI_VERIFY_OK')

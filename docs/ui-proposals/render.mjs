import { chromium } from '../../frontend/node_modules/playwright/index.mjs'
import { fileURLToPath } from 'node:url'

const browser = await chromium.launch()
const versions = process.argv.slice(2)
try {
  for (const version of versions.length ? versions : ['A', 'B', 'C', 'D']) {
    if (!/^[ABCD]$/.test(version)) throw new Error('Expected A, B, C or D')
    const page = await browser.newPage({ viewport: {width: 1360, height: 1440}, deviceScaleFactor: 2 })
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    page.on('request', request => {
      if (!request.url().startsWith('file:')) errors.push(request.url())
    })
    page.on('requestfailed', request => errors.push(request.url()))
    await page.goto(new URL(`v${version}/index.html`, import.meta.url).href)
    await page.evaluate(() => document.fonts.ready)
    const report = await page.evaluate(() => {
      const screens = [...document.querySelectorAll('.screen')]
      const bounds = screens.map(screen => {
        const {x, y, width, height} = screen.getBoundingClientRect()
        const gap = screen.querySelector(':scope > .spacer').getBoundingClientRect().height
        return {x, y, width, height, gap}
      })
      const violations = []
      const labels = [
        ['错题本整理助手', '拍照', '相册', '最近处理的题'],
        ['错题分类', '总题数', '128', '数学', '语文', '英语'],
        ['开始练习', '直角三角形', '答案', '解析', '还不会', '我会了']
      ]
      labels.forEach((group, index) => {
        for (const label of group) {
          if (!screens[index]?.innerText.includes(label)) violations.push('missing ' + label)
        }
      })
      for (const area of [...screens, document.querySelector('header'), document.querySelector('footer')]) {
        const box = area.getBoundingClientRect()
        for (const el of area.querySelectorAll('*:not(svg *)')) {
          if (!el.getClientRects().length) continue
          const r = el.getBoundingClientRect()
          if (r.left < box.left-1 || r.right > box.right+1 || r.top < box.top-1 || r.bottom > box.bottom+1 ||
              el.scrollWidth > el.clientWidth+1 && el.clientWidth > 0) {
            violations.push(el.outerHTML.slice(0,90))
          }
        }
      }
      if (screens.length !== 3 || bounds.some(b => b.width!==390 || b.height!==844) ||
          document.body.scrollWidth > innerWidth || document.body.scrollHeight > innerHeight) violations.push('board size')
      return {bounds, violations}
    })
    console.log(version, report)
    const session = await page.context().newCDPSession(page)
    await session.send('DOM.enable')
    await session.send('CSS.enable')
    const {root} = await session.send('DOM.getDocument')
    const fonts = new Set()
    for (const selector of ['.home h2', '.prompt', '.recent .question', '.subject b', '.equation', '.note']) {
      const {nodeId} = await session.send('DOM.querySelector',{nodeId:root.nodeId, selector})
      if (nodeId) {
        const usage = await session.send('CSS.getPlatformFontsForNode',{nodeId})
        for (const font of usage.fonts) fonts.add(font.familyName)
      }
    }
    console.log('Fonts:', [...fonts].join(', '))
    await page.screenshot({ path: fileURLToPath(new URL(`v${version}.png`, import.meta.url)) })
    if (errors.length || report.violations.length || ![...fonts].some(name => name.includes('CJK SC'))) {
      console.error(errors)
      process.exitCode = 1
    }
    await page.close()
  }
} finally {
  await browser.close()
}

<template>
  <div class="sectioned">
    <div v-for="(block, i) in blocks" :key="i" class="block">
      <h3 v-if="block.title" class="block-title">{{ block.title }}</h3>
      <p class="block-text">{{ block.text }}</p>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'

// 把「【标题】正文」结构文本拆成分块，和小程序 utils/sections.js 保持一致
export function parseSectionedText(text) {
  const lines = String(text || '').replace(/\r\n/g, '\n').split('\n')
  const blocks = []
  let cur = null
  lines.forEach((raw) => {
    const line = raw.trim()
    if (!line) return
    const m = line.match(/^【(.+?)】\s*(.*)$/)
    if (m) {
      cur = { title: m[1], lines: m[2] ? [m[2]] : [] }
      blocks.push(cur)
    } else if (cur) {
      cur.lines.push(line)
    } else {
      cur = { title: '', lines: [line] }
      blocks.push(cur)
    }
  })
  return blocks.map((b) => ({ title: b.title, text: b.lines.join('\n') }))
}

export default {
  name: 'SectionedReport',
  props: {
    content: { type: String, default: '' }
  },
  setup(props) {
    const blocks = computed(() => parseSectionedText(props.content))
    return { blocks }
  }
}
</script>

<style scoped>
.sectioned:not(:empty) {
  padding: var(--gutter); background: var(--paper); border: var(--edge); border-radius: var(--r-lg);
}
.block + .block { margin-top: var(--section); }
.block-title { color: var(--brand); margin-bottom: 8px; }
.block-text { color: var(--body); font-size: 16px; white-space: pre-wrap; line-height: 1.8; }
</style>

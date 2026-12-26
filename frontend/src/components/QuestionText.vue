<template>
  <div class="question-rich-text">
    <template v-for="(seg, idx) in resolvedSegments" :key="idx">
      <span v-if="seg.type === 'text'" class="question-text-flow">{{ seg.content }}</span>
      <pre v-else class="math-matrix">{{ seg.content }}</pre>
    </template>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { getQuestionSegments } from '../utils/questionFormat'

const props = defineProps({
  text: { type: String, default: '' },
  segments: { type: Array, default: null },
  preformatted: { type: Boolean, default: false }
})

const resolvedSegments = computed(() => {
  if (props.segments?.length) return props.segments
  return getQuestionSegments(props.text, { preformatted: props.preformatted })
})
</script>

<style scoped>
.question-rich-text { min-width: 0; font-size: 16px; line-height: 1.8; }
.question-text-flow { white-space: pre-wrap; overflow-wrap: anywhere; }
.math-matrix {
  font: var(--small)/1.6 Menlo, Consolas, monospace; margin: 8px 0; padding: 8px 12px;
  background: var(--desk); border-radius: var(--r-sm); white-space: pre; overflow-x: auto;
}
</style>

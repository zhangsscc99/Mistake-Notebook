<template>
  <div v-if="!editMode" class="study-tools" @click.stop>
    <div class="tool-row">
      <button class="tool-btn fill" @click="$emit('explain', question)">错题讲解</button>
      <button class="tool-btn" @click="$emit('mistake', question)">错因分析</button>
      <button class="tool-btn" @click="$emit('variants', question)">变式题</button>
    </div>
    <button class="note-btn" :class="{ on: question.hasNote }" @click="$emit('note', question)">
      {{ question.hasNote ? '查看批注与笔记' : '错题批注与笔记' }}
    </button>
    <button class="note-btn help" @click="$emit('help', question)">发到互助答疑</button>
  </div>
</template>

<script>
export default {
  name: 'QuestionStudyTools',
  props: {
    question: { type: Object, required: true },
    editMode: { type: Boolean, default: false }
  },
  emits: ['explain', 'mistake', 'variants', 'note', 'help']
}
</script>

<style scoped>
.study-tools { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 8px; margin-top: 8px; }
.tool-row { grid-column: 1 / -1; display: flex; gap: 8px; }
.tool-btn, .note-btn { flex: 1; font-size: var(--small); padding-inline: 4px; }
.tool-btn { border: var(--edge); }
.tool-btn.fill, .note-btn.on { background: var(--wash); }
</style>

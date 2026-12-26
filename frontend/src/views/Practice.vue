<template>
  <div class="page">
    <van-nav-bar title="开始练习" left-arrow @click-left="$router.back()" fixed placeholder />

    <div v-if="loading" class="empty">正在准备题目…</div>
    <div v-else-if="!questions.length" class="empty">
      没有可练的题目。{{ onlyUnmastered ? '这个分类的题都已标记为掌握。' : '先去拍照录入错题吧。' }}
      <button v-if="onlyUnmastered" class="ghost" @click="reload(false)">练全部题目</button>
    </div>

    <template v-else-if="!finished">
      <div class="progress-bar">
        <span>第 {{ index + 1 }} / {{ questions.length }} 题 · 已掌握 {{ masteredCount }}</span>
        <div class="track"><i :style="{ width: ((index + 1) / questions.length) * 100 + '%' }"></i></div>
      </div>

      <div class="sheet card">
        <div class="q-meta">
          <span class="tag">{{ current.category }}</span>
          <span class="diff" :class="'d-' + current.difficulty">{{ diffText(current.difficulty) }}</span>
          <span v-if="current.mastered" class="mastered">已掌握</span>
        </div>
        <p class="q-content">{{ current.content }}</p>

        <button v-if="!revealed" class="primary" @click="revealed = true">显示答案</button>
        <div v-else class="answer">
          <b>答案</b>
          <p>{{ current.answer || '暂无' }}</p>
          <b>解析</b>
          <p>{{ current.analysis || '暂无' }}</p>
          <button class="ghost" @click="$router.push('/explain/' + current.id)">看详细讲解</button>
        </div>
      </div>

      <div v-if="revealed" class="judge">
        <button class="secondary danger" @click="judge(false)">还不会</button>
        <button class="primary slim" @click="judge(true)">我会了</button>
      </div>
    </template>

    <div v-else class="sheet card done">
      <b>练完啦</b>
      <p>本次练习 {{ questions.length }} 题，标记「我会了」{{ masteredCount }} 题。</p>
      <button class="primary" @click="$router.back()">返回</button>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { showToast } from 'vant'
import studyAPI from '../api/study'

export default {
  name: 'PracticePage',
  setup() {
    const route = useRoute()
    const questions = ref([])
    const index = ref(0)
    const revealed = ref(false)
    const masteredCount = ref(0)
    const finished = ref(false)
    const loading = ref(true)
    const onlyUnmastered = ref(true)

    const current = computed(() => questions.value[index.value] || {})

    const reload = async (unmasteredOnly) => {
      onlyUnmastered.value = unmasteredOnly
      loading.value = true
      finished.value = false
      index.value = 0
      revealed.value = false
      masteredCount.value = 0
      try {
        const params = { onlyUnmastered: unmasteredOnly }
        if (route.query.categoryId) params.categoryId = route.query.categoryId
        const res = await studyAPI.practice(params)
        questions.value = res.data || []
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })
      } finally {
        loading.value = false
      }
    }

    const judge = async (mastered) => {
      const q = current.value
      if (mastered) {
        masteredCount.value += 1
        try {
          await studyAPI.updateMark({ questionId: q.id, mastered: true })
        } catch { /* 标记失败不阻断练习 */ }
      }
      const next = index.value + 1
      if (next >= questions.value.length) {
        finished.value = true
        return
      }
      index.value = next
      revealed.value = false
    }

    const diffText = (d) => ({ easy: '简单', medium: '中等', hard: '困难' }[d] || '中等')
    onMounted(() => reload(true))
    return { questions, index, revealed, current, masteredCount, finished, loading, onlyUnmastered, reload, judge, diffText }
  }
}
</script>

<style scoped>
.page { padding: 0 var(--gutter) 32px; }
.progress-bar { margin-block: 24px; color: var(--muted); font-size: var(--small); }
.track { height: 4px; background: var(--line); margin-top: 12px; }
.track i { display: block; height: 100%; background: var(--brand); }
.card { padding: var(--section); }
.q-meta, .judge { display: flex; gap: 12px; align-items: center; }
.q-meta { color: var(--muted); font-size: var(--small); }
.tag { padding: 4px 12px; border-radius: var(--r-sm); color: var(--brand); background: var(--wash); font-weight: 600; }
.mastered { color: var(--success); }
.q-content { font-size: 18px; line-height: 1.8; white-space: pre-wrap; padding: 24px 0; min-height: 156px; }
.answer { padding-top: 16px; border-top: var(--edge); }
.answer b { color: var(--brand); }
.answer p, .done p { margin: 8px 0 24px; line-height: 1.8; white-space: pre-wrap; }
.primary { width: 100%; min-height: 48px; }
.judge { margin-top: 16px; }
.judge > * { flex: 1; }
.done { margin-top: 32px; text-align: center; }
.done b { font-size: 22px; }
</style>

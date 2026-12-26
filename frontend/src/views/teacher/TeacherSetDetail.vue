<template>
  <div class="page">
    <van-nav-bar :title="isPaper ? '试卷' : '练习'" left-arrow @click-left="$router.back()" fixed placeholder />
    <div class="workspace-heading">
      <div class="kicker">{{ kindLabel }}</div>
      <h1>{{ title }}</h1>
      <p>{{ meta }}</p>
    </div>
    <div v-if="loading" class="empty">加载题目…</div>
    <div v-for="q in questions" :key="q.id || q.index" class="card">
      <div class="idx">第 {{ q.index }} 题</div>
      <div class="content">{{ q.content }}</div>
      <div class="q-meta" v-if="q.category || q.nickName">
        <span class="badge" v-if="q.category">{{ q.category }}</span>
        <span class="badge" v-if="q.nickName">{{ q.nickName }}</span>
      </div>
    </div>
    <div v-if="!loading && !questions.length" class="empty">这份试卷里没有可显示的题目<span>题目可能已被删除</span></div>
    <div v-if="!loading && isPaper" class="footer">
      <button v-if="questions.length" class="primary" @click="sendToClass">发给班级</button>
      <button v-if="questions.length" class="ghost" @click="addMore">继续加题</button>
      <button class="danger" @click="recall">删除试卷</button>
    </div>
    <div v-if="!loading && !isPaper" class="footer">
      <button class="danger" @click="recall">撤回练习</button>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import teacherAPI from '../../api/teacher'
import { fmtDay } from '../../utils/teacherClass'

export default {
  name: 'TeacherSetDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const loading = ref(true)
    const title = ref('')
    const classId = ref('')
    const meta = ref('')
    const questions = ref([])
    const isPaper = computed(() => route.params.type !== 'notebook')
    const kindLabel = computed(() => isPaper.value ? '仅老师可见的试卷' : '已发给学生的练习')

    const load = async () => {
      const id = route.params.id
      const type = isPaper.value ? 'paper' : 'notebook'
      if (!id) {
        loading.value = false
        title.value = '未找到'
        return
      }
      loading.value = true
      try {
        const res = type === 'notebook' ? await teacherAPI.classNotebook(id) : await teacherAPI.paper(id)
        const d = res.data || {}
        const rows = (d.questions || []).map((q, i) => ({ ...q, index: i + 1 }))
        classId.value = d.classId || ''
        title.value = d.title || (type === 'notebook' ? '班级练习' : '试卷')
        questions.value = rows
        meta.value = `${rows.length} 道题 · ${fmtDay(d.createdAt) || ''}`
      } catch (e) {
        title.value = '加载失败'
        showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })
      } finally {
        loading.value = false
      }
    }

    const sendToClass = () => {
      if (!questions.value.length) return showToast('试卷里没有题目')
      router.push({ path: '/teacher/send', query: { paperId: route.params.id } })
    }
    const addMore = () => {
      router.push({
        path: '/teacher/questions',
        query: { pick: 1, paperId: route.params.id, classId: classId.value }
      })
    }

    const recall = async () => {
      const paper = isPaper.value
      try {
        await showConfirmDialog({
          title: paper ? '删除试卷' : '撤回练习',
          message: paper ? '删除后学生本来也看不见。只是从试卷列表拿掉。' : '撤回后学生在「我的班级」将看不到这份练习。',
          confirmButtonText: paper ? '删除' : '撤回',
          confirmButtonColor: '#e11d48'
        })
        if (paper) await teacherAPI.recallPaper(route.params.id)
        else await teacherAPI.recallNotebook(route.params.id)
        showToast({ type: 'success', message: paper ? '已删除' : '已撤回' })
        setTimeout(() => router.back(), 400)
      } catch (e) {
        if (e !== 'cancel') showToast({ type: 'fail', message: e.response?.data?.message || '操作失败' })
      }
    }

    onMounted(load)
    return { loading, title, meta, questions, isPaper, kindLabel, sendToClass, addMore, recall }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 40px; }
.kicker { font-size: var(--caption); }
.card {
  background: var(--paper); margin: 8px 16px; padding: 16px; border-radius: var(--r-lg);
  border: var(--edge);
}
.idx { font-size: var(--caption); font-weight: 700; color: var(--brand); }
.content { margin-top: 8px; font-size: var(--copy); line-height: 1.55; color: var(--ink); white-space: pre-wrap; }
.q-meta { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
.badge { font-size: var(--caption); background: var(--desk); color: var(--muted); border-radius: var(--r-lg); padding: 2px 8px; }
.empty { text-align: center; padding: 28px 16px; color: var(--muted); }
.empty span { display: block; margin-top: 4px; font-size: var(--caption); }
.footer { margin: 16px; display: flex; flex-direction: column; gap: 8px; }
.danger { border: none; background: none; color: var(--danger); font-weight: 700; height: 40px; }
</style>

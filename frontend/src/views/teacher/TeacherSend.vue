<template>
  <div class="page">
    <van-nav-bar title="发给班级" left-arrow @click-left="$router.back()" fixed placeholder />
    <div class="workspace-heading">
      <h1>发给班级</h1>
      <p>发卷就是发作业。选发给哪个班，学生作答提交后你再批改。</p>
    </div>
    <p class="hint">学生可以打字或上传图片作答，老师在作业页打分。</p>

    <div class="section-head"><span>班级</span></div>
    <div class="chips">
      <button v-for="c in classes" :key="c.id" class="chip" :class="{ on: selected.id === c.id }" @click="selected = c">{{ c.name }}</button>
    </div>

    <div class="section-head"><span>名称</span></div>
    <div class="card"><input v-model="title" class="field" placeholder="例如：周五作业" maxlength="30" /></div>

    <div class="section-head"><span>截止时间</span></div>
    <div class="card row">
      <input v-model="dueAt" type="date" class="field" />
      <button v-if="dueAt" class="link" @click="dueAt = ''">清除</button>
    </div>

    <div class="section-head"><span>本次题目</span><span class="note" v-if="cart.length">{{ cart.length }} 道</span></div>
    <div v-for="q in cart" :key="q.id" class="card">
      <b>{{ q.index }}. {{ q.content }}</b>
      <span class="meta">{{ q.sourceLabel }} · {{ q.category }}</span>
    </div>
    <div v-if="!cart.length" class="empty">还没有试卷题目<span class="go" @click="$router.push('/teacher/paper')">去组卷页组建试卷</span></div>
    <div v-if="cart.length" class="footer">
      <button class="primary" :disabled="saving" @click="submit">{{ saving ? '发送中…' : '发给班级' }}</button>
    </div>
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import teacherAPI from '../../api/teacher'
import { setSelectedClassId, shortText } from '../../utils/teacherClass'

export default {
  name: 'TeacherSend',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const classes = ref([])
    const selected = ref({})
    const title = ref('')
    const dueAt = ref('')
    const cart = ref([])
    const saving = ref(false)
    const paperId = String(route.query.paperId || '')
    const fail = (e) => showToast({ type: 'fail', message: e.response?.data?.message || '发送失败' })

    const boot = async () => {
      const res = await teacherAPI.dashboard()
      classes.value = (res.data && res.data.classes) || []
      const want = Number(route.query.classId || 0)
      selected.value = classes.value.find((c) => c.id === want) || classes.value[0] || {}
      if (!paperId) return
      const r = await teacherAPI.paper(paperId)
      const d = r.data || {}
      if (d.title && !title.value) title.value = d.title
      cart.value = (d.questions || []).map((q, i) => ({
        id: q.id,
        index: i + 1,
        content: shortText(q.content, 60),
        category: q.category || '未分类',
        sourceLabel: q.source === 'teacher_bank' ? '题库' : '错题'
      }))
    }

    const submit = async () => {
      if (!selected.value.id) return showToast('请先选择班级')
      if (!paperId) return showToast('请打开一份试卷再发给班级')
      const name = title.value.trim() || '班级作业'
      saving.value = true
      try {
        await teacherAPI.createHomework({ classId: selected.value.id, title: name, paperId, dueAt: dueAt.value })
        setSelectedClassId(selected.value.id)
        showToast({ type: 'success', message: '作业已发给班级' })
        router.replace('/teacher/homework')
      } catch (e) { fail(e) }
      finally { saving.value = false }
    }

    onMounted(() => boot().catch(fail))
    return { classes, selected, title, dueAt, cart, saving, submit }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 32px; }
.section-head { display: flex; justify-content: space-between; margin: 16px 16px 8px; font-weight: 700; }
.note { font-weight: 500; color: var(--muted); }
.chips { display: flex; gap: 8px; flex-wrap: wrap; padding: 0 16px; }
.chip { border: none; background: var(--paper); border-radius: var(--r-lg); padding: 4px 12px; font-weight: 700; }
.chip.on { background: var(--brand); color: var(--paper); }
.hint { margin: 8px 16px; font-size: var(--caption); color: var(--muted); }
.card { background: var(--paper); margin: 0 16px 8px; padding: 16px; border-radius: var(--r-lg); border: var(--edge); }
.card.row { display: flex; align-items: center; gap: 8px; }
.field { width: 100%; height: 40px; border: none; background: transparent; }
.meta { display: block; margin-top: 4px; font-size: var(--caption); color: var(--muted); }
.link { border: none; background: none; color: var(--brand); font-weight: 700; }
.empty { text-align: center; padding: 24px; color: var(--muted); }
.go { display: block; margin-top: 8px; color: var(--brand); font-weight: 700; }
.footer { padding: 16px; }
.primary { width: 100%; }
.empty .go { display: flex; justify-content: center; align-items: center; }
</style>

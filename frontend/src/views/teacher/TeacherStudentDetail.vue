<template>
  <div class="page">
    <AppNavBar :title="ov.student?.nickName || '学生详情'" left-arrow @click-left="$router.back()" fixed placeholder />

    <div class="tabs">
      <button v-for="t in tabs" :key="t.key" :class="{ on: tab === t.key }" @click="tab = t.key">{{ t.label }}</button>
    </div>

    <!-- 学习情况 -->
    <template v-if="tab === 'overview'">
      <div class="card stat-grid">
        <div class="stat"><b>{{ ov.questionCount || 0 }}</b><span>错题</span></div>
        <div class="stat"><b>{{ ov.masteredCount || 0 }}</b><span>已掌握</span></div>
        <div class="stat"><b>{{ ov.noteCount || 0 }}</b><span>笔记</span></div>
        <div class="stat"><b>{{ ov.checkinStreak || 0 }}</b><span>连续打卡</span></div>
      </div>

      <div class="card">
        <h3>近 14 天新增</h3>
        <div v-if="ov.trend?.length" class="bars">
          <div v-for="d in ov.trend || []" :key="d.day" class="bar-col" :title="d.day + ' · ' + d.count + ' 题'">
            <div class="bar" :style="{ height: barHeight(d.count) }"></div>
            <span class="dot" :class="{ on: d.checked }"></span>
          </div>
        </div>
        <p v-if="!ov.trend?.length" class="hint">暂无每日新增和打卡记录。</p>
        <p v-else class="hint">柱高为当日新增错题，下方圆点为当日打卡</p>
      </div>

      <div v-if="ov.categories?.length" class="card">
        <h3>分类分布</h3>
        <div v-for="c in ov.categories" :key="c.name" class="dist">
          <span class="dist-name">{{ c.name }}</span>
          <div class="track"><i :style="{ width: pct(c.count) + '%' }"></i></div>
          <span class="dist-num">{{ c.count }}</span>
        </div>
      </div>

      <div class="card">
        <h3>作业情况</h3>
        <div class="stat-grid">
          <div class="stat"><b>{{ ov.homeworkSubmitted || 0 }}</b><span>已提交</span></div>
          <div class="stat"><b>{{ ov.homeworkGraded || 0 }}</b><span>已批改</span></div>
          <div class="stat"><b>{{ ov.homeworkAvgScore ?? '—' }}</b><span>平均分</span></div>
        </div>
      </div>
    </template>

    <!-- 错题 -->
    <template v-else-if="tab === 'questions'">
      <div v-if="!questions.length" class="empty">这位学生还没有错题。</div>
      <div v-for="(q, i) in questions" :key="q.id" class="card q">
        <div class="q-meta">
          <span class="idx">#{{ i + 1 }}</span>
          <span class="tag">{{ q.category }}</span>
          <span class="diff" :class="'d-' + q.difficulty">{{ diffText(q.difficulty) }}</span>
        </div>
        <p class="q-content">{{ q.content }}</p>
        <button class="ghost" @click="q.open = !q.open">{{ q.open ? '收起答案' : '查看答案与解析' }}</button>
        <div v-if="q.open" class="answer">
          <b>答案</b><p>{{ q.aiAnswer || '暂无' }}</p>
          <b>解析</b><p>{{ q.aiAnalysis || '暂无' }}</p>
        </div>
      </div>
    </template>

    <!-- 留言 -->
    <template v-else-if="tab === 'messages'">
      <div class="chat">
        <div v-if="!messages.length" class="empty">还没有留言，给学生留一句吧。</div>
        <div v-for="m in messages" :key="m.id" class="msg" :class="m.senderRole === 'TEACHER' ? 'mine' : 'theirs'">
          <div class="bubble">{{ m.content }}</div>
          <span class="time">{{ fmt(m.createdAt) }}</span>
        </div>
      </div>
      <div class="composer">
        <input v-model="draft" placeholder="写给学生的话…" @keyup.enter="send" />
        <button class="primary slim" :disabled="sending || !draft.trim()" @click="send">发送</button>
      </div>
    </template>

    <!-- 家长报告 -->
    <template v-else>
      <div class="card">
        <h3>生成家长端报告</h3>
        <p class="hint">根据学生错题、掌握率、打卡和作业情况，自动生成一份给家长看的报告。</p>
        <textarea v-model="note" class="note" placeholder="老师补充（可选），例如课堂表现…"></textarea>
        <button class="primary" :disabled="generating" @click="genReport">{{ generating ? '生成中…' : '生成报告' }}</button>
      </div>
      <div v-for="r in reports" :key="r.id" class="card report">
        <div class="report-main" @click="$router.push('/teacher/parent-reports/' + r.id)">
          <b>{{ r.title }}</b>
          <span>{{ fmt(r.createdAt) }}</span>
        </div>
        <button class="del" @click="removeReport(r)">删除</button>
      </div>
    </template>
  </div>
</template>

<script>
import { onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import teacherAPI from '../../api/teacher'

export default {
  name: 'TeacherStudentDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const studentId = route.params.id
    const tab = ref('overview')
    const tabs = [
      { key: 'overview', label: '学习情况' },
      { key: 'questions', label: '错题' },
      { key: 'messages', label: '留言' },
      { key: 'reports', label: '家长报告' }
    ]
    const ov = ref({})
    const questions = ref([])
    const messages = ref([])
    const reports = ref([])
    const draft = ref('')
    const note = ref('')
    const sending = ref(false)
    const generating = ref(false)

    const fail = (e) => showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })

    const loadOverview = async () => {
      const classId = route.query.classId
      const res = classId
        ? await teacherAPI.classStudentOverview(classId, studentId)
        : await teacherAPI.studentOverview(studentId)
      ov.value = res.data || {}
    }
    const loadQuestions = async () => {
      const classId = route.query.classId
      const res = classId
        ? await teacherAPI.classStudentQuestions(classId, studentId)
        : await teacherAPI.studentQuestions(studentId)
      questions.value = (res.data || []).map((q) => ({ ...q, open: false }))
    }
    const loadMessages = async () => {
      const res = await teacherAPI.messages(studentId)
      messages.value = res.data || []
    }
    const loadReports = async () => {
      const res = await teacherAPI.parentReports(studentId)
      reports.value = res.data || []
    }

    watch(tab, (t) => {
      if (t === 'questions' && !questions.value.length) loadQuestions().catch(fail)
      if (t === 'messages') loadMessages().catch(fail)
      if (t === 'reports') loadReports().catch(fail)
    })

    const send = async () => {
      if (!draft.value.trim()) return
      sending.value = true
      try {
        await teacherAPI.sendMessage(studentId, draft.value.trim())
        draft.value = ''
        await loadMessages()
      } catch (e) {
        fail(e)
      } finally {
        sending.value = false
      }
    }

    const genReport = async () => {
      generating.value = true
      try {
        const res = await teacherAPI.generateParentReport(studentId, note.value)
        note.value = ''
        showToast({ type: 'success', message: '已生成' })
        router.push('/teacher/parent-reports/' + res.data.id)
      } catch (e) {
        fail(e)
      } finally {
        generating.value = false
      }
    }

    const removeReport = async (r) => {
      await showConfirmDialog({ title: '删除报告', message: '删除后无法恢复' })
      await teacherAPI.deleteParentReport(r.id)
      reports.value = reports.value.filter((x) => x.id !== r.id)
    }

    const maxTrend = () => Math.max(1, ...(ov.value.trend || []).map((d) => d.count))
    const barHeight = (n) => Math.max(4, Math.round((n / maxTrend()) * 56)) + 'px'
    const pct = (n) => {
      const max = Math.max(1, ...(ov.value.categories || []).map((c) => c.count))
      return Math.round((n / max) * 100)
    }
    const diffText = (d) => ({ easy: '简单', medium: '中等', hard: '困难' }[d] || '中等')
    const fmt = (t) => (t ? String(t).replace('T', ' ').slice(0, 16) : '')

    onMounted(() => loadOverview().catch(fail))
    return {
      tab, tabs, ov, questions, messages, reports, draft, note, sending, generating,
      send, genReport, removeReport, barHeight, pct, diffText, fmt
    }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 80px; }
.tabs { display: grid; grid-template-columns: 1fr .8fr .8fr 1fr; gap: 4px; padding: 12px 16px 0; }
.tabs button { border: none; background: var(--paper); color: var(--muted); border-radius: var(--r-lg); padding: 8px 0; font-size: var(--small); font-weight: 600; }
.tabs button.on { background: var(--brand); color: var(--paper); }
.card { background: var(--paper); margin: 12px 16px; padding: 16px; border-radius: var(--r-lg); border: var(--edge); }
.card h3 { margin: 0 0 8px; font-size: var(--copy); }
.hint { margin: 0 0 8px; font-size: var(--caption); color: var(--muted); }
.stat-grid { display: flex; justify-content: space-around; text-align: center; }
.stat b { display: block; font-size: 20px; color: var(--ink); }
.stat span { font-size: var(--caption); color: var(--muted); }
.bars { display: flex; align-items: flex-end; gap: 4px; height: 70px; }
.bar-col { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 4px; }
.bar { width: 100%; border-radius: var(--r-sm) var(--r-sm) 0 0; background: var(--brand); }
.dot { width: 5px; height: 5px; border-radius: 50%; background: var(--line); }
.dot.on { background: var(--success); }
.dist { display: grid; grid-template-columns: 70px 1fr 32px; gap: 8px; align-items: center; margin-bottom: 8px; font-size: var(--caption); }
.track { height: 8px; background: var(--desk); border-radius: var(--r-lg); overflow: hidden; }
.track i { display: block; height: 100%; background: var(--brand); }
.empty { padding: 32px 24px; text-align: center; color: var(--muted); font-size: var(--small); }
.q-meta { display: flex; gap: 8px; align-items: center; font-size: var(--caption); color: var(--muted); }
.idx { font-weight: 700; color: var(--brand); }
.q-content { margin: 8px 0; line-height: 1.6; white-space: pre-wrap; font-size: var(--copy); }
.ghost { padding: 4px 12px; }
.answer { margin-top: 8px; background: var(--desk); border-radius: var(--r-lg); padding: 8px; font-size: var(--small); }
.answer p { margin: 4px 0 8px; white-space: pre-wrap; }
.d-easy { color: var(--success); }
.d-hard { color: var(--danger); }
.chat { padding: 12px 16px 0; display: flex; flex-direction: column; gap: 8px; }
.msg { display: flex; flex-direction: column; max-width: 78%; }
.msg.mine { align-self: flex-end; align-items: flex-end; }
.msg.theirs { align-self: flex-start; }
.bubble { padding: 8px 12px; border-radius: var(--r-lg); background: var(--paper); font-size: var(--copy); line-height: 1.6; white-space: pre-wrap; border: var(--edge); }
.msg.mine .bubble { background: var(--brand); color: var(--paper); }
.time { font-size: var(--caption); color: var(--muted); margin-top: 4px; }
.composer { position: fixed; left: 0; right: 0; bottom: 0; display: flex; gap: 8px; padding: 12px 16px calc(12px + env(safe-area-inset-bottom)); background: var(--paper); border-top: var(--edge); max-width: var(--reading); margin-inline: auto; }
.composer input { flex: 1; height: 40px; border: none; background: var(--desk); border-radius: var(--r-lg); padding: 0 16px; }
.note { width: 100%; height: 80px; border: none; background: var(--desk); border-radius: var(--r-lg); padding: 8px; resize: none; margin-bottom: 8px; }
.primary { width: 100%; }
.primary.slim { width: auto; padding: 0 20px; }
.report { display: flex; align-items: center; gap: 8px; }
.report-main { flex: 1; display: flex; flex-direction: column; cursor: pointer; }
.report-main span { font-size: var(--caption); color: var(--muted); }
.del { border: none; background: none; color: var(--danger); font-weight: 700; }
</style>

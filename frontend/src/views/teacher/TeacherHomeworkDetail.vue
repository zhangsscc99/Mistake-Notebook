<template>
  <div class="page">
    <van-nav-bar :title="hw.title || '作业详情'" left-arrow @click-left="$router.back()" fixed placeholder />
    <div class="workspace-heading">
      <div class="kicker">{{ hw.className || '作业' }}</div>
      <h1>{{ hw.title }}</h1>
      <p>截止 {{ hw.dueAt ? fmt(hw.dueAt) : '不限' }}</p>
      <div class="hero-stats">
        <div class="hero-stat"><b>{{ hw.submitted || 0 }}/{{ hw.studentCount || 0 }}</b><span>已交</span></div>
        <div class="hero-stat"><b>{{ hw.missing || 0 }}</b><span>未交</span></div>
        <div class="hero-stat"><b>{{ hw.graded || 0 }}</b><span>已批</span></div>
      </div>
    </div>

    <div class="section-head"><span>题目</span><span class="note">{{ (hw.questions || []).length }} 道</span></div>
    <div v-for="(q, i) in hw.questions || []" :key="i" class="card">
      <div class="q-index">第 {{ i + 1 }} 题</div>
      <div class="q-content">{{ q.content }}</div>
    </div>

    <div class="section-head"><span>学生</span><span class="note">{{ roster.length }} 人</span></div>
    <div v-if="roster.length > 6" class="search">
      <input v-model="keyword" placeholder="搜索学生昵称" />
    </div>
    <div v-for="s in visibleRoster" :key="s.studentId" class="card tap" @click="openGrade(s)">
      <div class="row">
        <div class="mark">{{ s.mark || (s.nickName || '学').slice(0, 1) }}</div>
        <div class="grow">
          <b>{{ s.nickName }}</b>
          <span>{{ s.statusKey === 'missing' ? '尚未提交' : (s.statusKey === 'graded' ? '点开查看作答' : '点开查看作答并打分') }}</span>
        </div>
        <span class="badge" :class="s.statusKey">{{ s.status }}</span>
      </div>
    </div>
    <div v-if="!roster.length" class="empty">班里还没有学生</div>
    <div class="footer">
      <button class="danger" @click="recall">撤回作业</button>
    </div>

    <van-popup v-model:show="gradeOpen" position="bottom" round :style="{ height: '86%' }">
      <div class="sheet">
        <div class="sheet-head">
          <b>{{ gradeStudent.nickName }}</b>
          <span>{{ gradeStudent.status }}</span>
          <button class="icon-button" aria-label="关闭" @click="gradeOpen = false"><AppIcon name="cross" /></button>
        </div>
        <div class="sheet-body">
          <div v-for="(item, i) in gradeItems" :key="i" class="grade-q">
            <div class="q-index">第 {{ item.index }} 题</div>
            <div class="q-content">{{ item.content }}</div>
            <div class="ans">{{ item.answer || (item.answerImage ? '' : '（空）') }}</div>
            <div v-if="item.answerImage" class="ans-img" @click="preview(item.answerImage)">
              <img :src="absUrl(item.answerImage)" alt="作答图片" />
              <span>查看原图</span>
            </div>
            <div class="mark-row">
              <button class="mark-chip" :class="{ 'on-right': item.result === 'right' }" @click="item.result = 'right'">对</button>
              <button class="mark-chip" :class="{ 'on-wrong': item.result === 'wrong' }" @click="item.result = 'wrong'">错</button>
            </div>
          </div>
          <label class="field">分数
            <input v-model="gradeScore" type="number" min="0" max="100" />
          </label>
          <p v-if="markHint" class="hint">{{ markHint }}</p>
          <textarea v-model="gradeComment" maxlength="200" placeholder="评语，选填" class="comment"></textarea>
          <button class="primary" :disabled="grading || gradeStudent.statusKey === 'missing'" @click="confirmGrade">确认批改</button>
        </div>
      </div>
    </van-popup>
  </div>
</template>

<script>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showConfirmDialog, showImagePreview, showToast } from 'vant'
import teacherAPI from '../../api/teacher'
import { fmtDay } from '../../utils/teacherClass'
import { API_BASE_URL } from '../../api/config'

export default {
  name: 'TeacherHomeworkDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const hw = ref({})
    const keyword = ref('')
    const gradeOpen = ref(false)
    const gradeStudent = ref({})
    const gradeItems = ref([])
    const gradeScore = ref('')
    const gradeComment = ref('')
    const grading = ref(false)
    const fail = (e) => showToast({ type: 'fail', message: e.response?.data?.message || '操作失败' })
    const fmt = fmtDay
    const absUrl = (url) => {
      if (!url) return ''
      if (/^(https?:|cloud:)/i.test(url)) return url
      return API_BASE_URL.replace(/\/$/, '') + url
    }
    const preview = (url) => {
      const src = absUrl(url)
      if (!src) return
      showImagePreview({ images: [src] })
    }
    const roster = computed(() => hw.value.roster || [])
    const visibleRoster = computed(() => {
      const kw = keyword.value.trim()
      if (!kw) return roster.value
      return roster.value.filter((s) => (s.nickName || '').includes(kw))
    })
    const markHint = computed(() => {
      const n = gradeItems.value.length
      const marked = gradeItems.value.filter((x) => x.result).length
      if (!n) return ''
      if (marked && marked !== n) return '请把每道题标成对或错'
      if (marked === n) {
        const right = gradeItems.value.filter((x) => x.result === 'right').length
        return `按对错预填 ${Math.round(right / n * 100)} 分，可改`
      }
      return ''
    })

    const load = async () => {
      const res = await teacherAPI.homeworkDetail(route.params.id)
      hw.value = res.data || {}
    }

    watch(gradeItems, (items) => {
      const n = items.length
      const marked = items.filter((x) => x.result).length
      if (marked === n && n) {
        const right = items.filter((x) => x.result === 'right').length
        gradeScore.value = String(Math.round(right / n * 100))
      }
    }, { deep: true })

    const openGrade = (s) => {
      if (s.statusKey === 'missing') return showToast('该学生尚未提交')
      gradeStudent.value = s
      const qs = hw.value.questions || []
      const answers = s.answers || []
      const marks = s.marks || []
      gradeItems.value = qs.map((q, i) => ({
        index: i + 1,
        content: q.content,
        answer: typeof answers[i] === 'object' ? (answers[i]?.text ?? answers[i]?.value ?? '') : (answers[i] ?? ''),
        answerImage: (s.answerImages && s.answerImages[i]) || (typeof answers[i] === 'object' ? (answers[i]?.image || '') : ''),
        result: marks[i] === 'right' || marks[i] === 'wrong' ? marks[i] : ''
      }))
      gradeScore.value = s.score == null ? '' : String(s.score)
      gradeComment.value = s.comment || s.feedback || ''
      gradeOpen.value = true
    }

    const confirmGrade = async () => {
      const n = gradeItems.value.length
      const marks = gradeItems.value.map((x) => x.result)
      if (marks.filter(Boolean).length !== n) return showToast('请把每道题标成对或错')
      grading.value = true
      try {
        await teacherAPI.grade(gradeStudent.value.submissionId || gradeStudent.value.id, {
          marks,
          score: Number(gradeScore.value),
          comment: gradeComment.value
        })
        gradeOpen.value = false
        await load()
        showToast({ type: 'success', message: '已批改' })
      } catch (e) { fail(e) }
      finally { grading.value = false }
    }

    const recall = async () => {
      await showConfirmDialog({ title: '撤回作业', message: '撤回后学生将看不到这份作业。', confirmButtonText: '撤回', confirmButtonColor: '#e11d48' })
      await teacherAPI.recallHomework(route.params.id)
      showToast({ type: 'success', message: '已撤回' })
      router.replace('/teacher/homework')
    }

    onMounted(() => load().catch(fail))
    return {
      hw, keyword, roster, visibleRoster, gradeOpen, gradeStudent, gradeItems, gradeScore, gradeComment,
      grading, markHint, fmt, absUrl, preview, openGrade, confirmGrade, recall
    }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 32px; }
.kicker { font-size: var(--caption); }
.section-head { display: flex; justify-content: space-between; margin: 16px 16px 8px; font-weight: 700; }
.note { font-weight: 500; color: var(--muted); }
.card { background: var(--paper); margin: 0 16px 8px; padding: 16px; border-radius: var(--r-lg); border: var(--edge); }
.q-index { font-size: var(--caption); color: var(--brand); font-weight: 700; }
.q-content { margin-top: 4px; font-size: var(--copy); line-height: 1.55; }
.search { margin: 0 16px 8px; background: var(--paper); border-radius: var(--r-lg); padding: 0 12px; }
.search input { width: 100%; height: 40px; border: none; }
.tap { cursor: pointer; }
.row { display: flex; align-items: center; gap: 8px; }
.mark { width: 36px; height: 36px; border-radius: 50%; background: var(--wash); color: var(--brand); font-weight: 700; display: flex; align-items: center; justify-content: center; }
.grow { flex: 1; display: flex; flex-direction: column; }
.grow span { font-size: var(--caption); color: var(--muted); margin-top: 2px; }
.badge { font-size: var(--caption); padding: 3px 8px; border-radius: var(--r-lg); white-space: nowrap; background: var(--desk); }
.badge.submitted { background: var(--wash); color: var(--danger); }
.badge.graded { background: var(--wash); color: var(--success); }
.badge.missing { color: var(--muted); }
.footer { padding: 16px; }
.danger { width: 100%; height: 42px; border: none; border-radius: var(--r-lg); background: var(--wash); color: var(--danger); font-weight: 700; }
.empty { text-align: center; padding: 20px; color: var(--muted); }
.sheet { display: flex; flex-direction: column; height: 100%; }
.sheet-head { display: flex; align-items: center; gap: 8px; padding: 16px; border-bottom: var(--edge); }
.sheet-head b { flex: 1; }
.sheet-head span { font-size: var(--caption); color: var(--muted); }
.sheet-body { flex: 1; overflow-y: auto; padding: 12px 16px 24px; }
.grade-q { background: var(--desk); border-radius: var(--r-lg); padding: 12px; margin-bottom: 8px; }
.ans { margin-top: 8px; color: var(--ink); font-size: var(--small); }
.ans-img { position: relative; height: 150px; margin-top: 8px; overflow: hidden; border-radius: var(--r-lg); background: var(--wash); cursor: pointer; }
.ans-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
.ans-img span { position: absolute; right: 8px; bottom: 8px; padding: 4px 8px; border-radius: var(--r-lg); color: var(--paper); font-size: var(--caption); font-weight: 700; background: rgb(25 38 57 / 0.55); }
.mark-row { display: flex; gap: 8px; margin-top: 8px; }
.mark-chip { flex: 1; height: 36px; border: none; border-radius: var(--r-lg); background: var(--paper); font-weight: 700; }
.mark-chip.on-right { background: var(--wash); color: var(--success); }
.mark-chip.on-wrong { background: var(--wash); color: var(--danger); }
.field { display: flex; align-items: center; gap: 8px; margin: 8px 0; font-size: var(--copy); }
.field input { flex: 1; height: 40px; border: none; background: var(--desk); border-radius: var(--r-lg); padding: 0 12px; }
.hint { font-size: var(--caption); color: var(--muted); }
.comment { width: 100%; min-height: 72px; border: none; background: var(--desk); border-radius: var(--r-lg); padding: 8px; }
.primary { width: 100%; margin-top: 12px; }
</style>

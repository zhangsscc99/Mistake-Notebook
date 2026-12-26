<template>
  <div class="page">
    <div class="workspace-heading">
      <h1>班级组卷</h1>
      <p>从题目里勾选生成试卷。打开后再发给任意班级。</p>
      <div class="hero-stats">
        <div class="hero-stat"><b>{{ papers.length }}</b><span>试卷数</span></div>
        <div class="hero-stat"><b>{{ totalQuestionCount }}</b><span>总题数</span></div>
      </div>
    </div>
    <button class="create" @click="createNewPaper"><AppIcon name="plus" size="18" /> 组建新卷</button>

    <div v-if="papers.length" class="section-head"><span class="section-title">我的试卷</span></div>
    <div v-for="p in papers" :key="p.id" class="paper" @click="goSet(p.id)">
      <div class="accent"></div>
      <div class="body">
        <div class="row">
          <div class="icon">卷</div>
          <div class="info">
            <b>{{ p.title }}</b>
            <span>{{ p.questionCount }} 道题 · {{ fmt(p.createdAt) }}</span>
          </div>
          <em><AppIcon name="arrow" size="16" /></em>
        </div>
        <div class="badges">
          <i>{{ p.questionCount }} 题</i>
          <i>仅老师可见</i>
        </div>
      </div>
    </div>
    <div v-if="!papers.length" class="empty">
      还没有试卷
      <span>从题目里选题组成试卷，打开后再发给任意班级</span>
      <button class="create slim" @click="createNewPaper">立即组建新卷</button>
    </div>
    <TeacherTabBar />
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import teacherAPI from '../../api/teacher'
import TeacherTabBar from '../../components/TeacherTabBar.vue'
import { fmtDay } from '../../utils/teacherClass'

export default {
  name: 'TeacherPaperHub',
  components: { TeacherTabBar },
  setup() {
    const router = useRouter()
    const papers = ref([])
    const fail = (e) => showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })
    const fmt = fmtDay
    const totalQuestionCount = computed(() => papers.value.reduce((sum, p) => sum + (p.questionCount || 0), 0))

    const reload = async () => {
      const p = await teacherAPI.papers()
      papers.value = p.data || []
    }

    const boot = async () => {
      await reload()
    }

    const createNewPaper = () => {
      router.push({ path: '/teacher/questions', query: { pick: 1, from: 'paper' } })
    }
    const goSet = (id) => router.push(`/teacher/sets/paper/${id}`)

    onMounted(() => boot().catch(fail))
    return { papers, totalQuestionCount, fmt, createNewPaper, goSet }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding: 20px 16px 90px; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
.chip { border: none; background: var(--paper); border-radius: var(--r-lg); padding: 4px 12px; font-weight: 700; }
.chip.on { background: var(--brand); color: var(--paper); }
.create {
  width: 100%; height: 44px; border: none; border-radius: var(--r-lg); color: var(--paper); font-weight: 700;
  background: var(--brand); margin-bottom: 12px;
}
.create.slim { width: auto; padding: 0 22px; margin-top: 16px; }
.section-head { display: flex; justify-content: space-between; margin: 16px 2px 8px; }
.section-title { font-weight: 700; }
.paper { display: flex; background: var(--paper); border-radius: var(--r-lg); margin-bottom: 8px; border: var(--edge); overflow: hidden; cursor: pointer; }
.accent { width: 5px; background: var(--brand); }
.body { flex: 1; padding: 16px; }
.row { display: flex; align-items: center; gap: 8px; }
.icon { width: 40px; height: 40px; border-radius: var(--r-lg); background: var(--brand); color: var(--paper); font-weight: 700; display: flex; align-items: center; justify-content: center; }
.info { flex: 1; min-width: 0; }
.info b { display: block; }
.info span { display: block; margin-top: 3px; font-size: var(--caption); color: var(--muted); }
.row em { font-style: normal; color: var(--muted); }
.badges { display: flex; gap: 8px; margin-top: 8px; }
.badges i { font-style: normal; font-size: var(--caption); font-weight: 700; color: var(--brand); background: var(--wash); border-radius: var(--r-lg); padding: 3px 8px; }
.empty { text-align: center; padding: 36px 8px; color: var(--muted); font-size: var(--copy); font-weight: 700; }
.empty span { display: block; margin-top: 8px; font-size: var(--small); font-weight: 500; }
</style>

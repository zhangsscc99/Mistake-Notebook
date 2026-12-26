<template>
  <div class="page" :class="{ picking }">
    <div class="workspace-heading">
      <h1>全班题目</h1>
      <p>学生错题按班级看。拍照识别进老师题库，不进学生错题</p>
      <div class="hero-stats">
        <div class="hero-stat" @click="sourceFilter = 'mistakes'"><b>{{ stats.total || 0 }}</b><span>错题</span></div>
        <div class="hero-stat"><b>{{ stats.studentCount || 0 }}</b><span>学生</span></div>
        <div class="hero-stat" @click="sourceFilter = 'bank'"><b>{{ bank.length }}</b><span>题库</span></div>
      </div>
      <button class="ghost-hero" @click="goCapture">拍照录入</button>
    </div>

    <div class="chips">
      <button class="chip" :class="{ on: sourceFilter === 'mistakes' }" @click="sourceFilter = 'mistakes'">学生错题</button>
      <button class="chip" :class="{ on: sourceFilter === 'bank' }" @click="sourceFilter = 'bank'">老师题库</button>
    </div>
    <div v-if="sourceFilter === 'mistakes'" class="chips">
      <button v-for="c in classes" :key="c.id" class="chip" :class="{ on: selected.id === c.id }" @click="selectClass(c)">{{ c.name }}</button>
    </div>
    <div class="search">
      <input v-model="keyword" placeholder="搜索题干" />
      <button v-if="keyword" class="clear" @click="keyword = ''">清除</button>
    </div>
    <div class="chips scroll">
      <button v-for="c in categoryChips" :key="c.value" class="chip" :class="{ on: category === c.value }" @click="category = c.value">{{ c.name }} {{ c.count }}</button>
    </div>
    <div v-if="sourceFilter === 'mistakes' && students.length" class="chips scroll">
      <button class="chip" :class="{ on: !studentId }" @click="studentId = 0">全班</button>
      <button v-for="s in students" :key="s.id" class="chip" :class="{ on: studentId === s.id }" @click="studentId = s.id">{{ s.nickName || s.name }} {{ s.questionCount }}</button>
    </div>
    <div class="chips">
      <button v-if="sourceFilter === 'mistakes'" class="chip" :class="{ on: onlyHot }" @click="onlyHot = !onlyHot">只看高频</button>
      <button v-if="!picking" class="chip" @click="picking = true">选题</button>
      <button v-if="picking" class="chip" @click="toggleVisible">{{ visibleAllSelected ? '取消当前' : '全选当前' }}</button>
    </div>

    <div class="section-head">
      <span class="section-title">题目</span>
      <span class="note">显示 {{ visible.length }} 道<span v-if="selectedCount"> · 已选 {{ selectedCount }}</span></span>
    </div>
    <div v-for="q in visible" :key="q.id" class="card" @click="onTap(q)">
      <div class="row">
        <div v-if="picking" class="check" :class="{ on: selectedMap[q.id] }"><AppIcon v-if="selectedMap[q.id]" name="checked" size="18" /></div>
        <div v-if="q.isHot" class="hot">{{ q.hotCount }}次</div>
        <div class="grow">
          <div class="content">{{ q.content }}</div>
          <div class="meta">
            <span class="badge">{{ q.category || '未分类' }}</span>
            <span class="badge">{{ q.nickName || '学生' }}</span>
            <span v-if="q.isHot" class="badge">高频</span>
            <span v-if="sourceFilter === 'bank'" class="badge">题库</span>
          </div>
        </div>
      </div>
    </div>
    <div v-if="!loading && !visible.length && sourceFilter === 'bank'" class="empty">还没有老师录入的题<span>点底部「拍照」识别，题目会进入老师题库</span></div>
    <div v-if="!loading && !visible.length && sourceFilter !== 'bank'" class="empty">没有符合条件的学生错题<span>换个分类、学生或搜索词试试</span></div>

    <div v-if="picking" class="dock">
      <div>已选 {{ selectedCount }} 道 · 当前显示 {{ visible.length }} 道</div>
      <div class="dock-actions">
        <button class="ghost" @click="cancelPick">取消</button>
        <button class="primary slim" @click="confirmPick">确认组卷</button>
      </div>
    </div>

    <TeacherTabBar />

    <van-popup v-model:show="showTitle" round position="center" :style="{ width: '86%', padding: '20px' }">
      <b>保存试卷</b>
      <input v-model="paperTitle" class="title-input" placeholder="例如：周五错题练习卷" maxlength="30" />
      <div class="popup-actions">
        <button class="ghost" @click="showTitle = false">取消</button>
        <button class="primary slim" @click="confirmSave">保存</button>
      </div>
    </van-popup>
  </div>
</template>

<script>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import teacherAPI from '../../api/teacher'
import TeacherTabBar from '../../components/TeacherTabBar.vue'
import { getSelectedClassId, setSelectedClassId } from '../../utils/teacherClass'
import { partitionPaperQuestions } from '../../utils/questionFormat'

export default {
  name: 'TeacherQuestions',
  components: { TeacherTabBar },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const classes = ref([])
    const selected = ref({})
    const mistakes = ref([])
    const bank = ref([])
    const students = ref([])
    const stats = ref({})
    const sourceFilter = ref(route.query.bank === '1' ? 'bank' : 'mistakes')
    const keyword = ref('')
    const category = ref('')
    const studentId = ref(0)
    const onlyHot = ref(false)
    const picking = ref(route.query.pick === '1')
    const selectedMap = reactive({})
    const loading = ref(false)
    const showTitle = ref(false)
    const paperTitle = ref('')
    const pendingIds = ref([])
    const fail = (e) => showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })

    const hotIndex = computed(() => {
      const map = {}
      for (const q of mistakes.value) {
        const key = String(q.content || '').replace(/\s+/g, '').toLowerCase()
        if (!map[key]) map[key] = { count: 0 }
        map[key].count += 1
      }
      return map
    })

    const decoratedMistakes = computed(() => mistakes.value.map((q) => {
      const key = String(q.content || '').replace(/\s+/g, '').toLowerCase()
      const hotCount = hotIndex.value[key]?.count || 1
      return { ...q, hotCount, isHot: hotCount >= 2 }
    }))

    const pool = computed(() => sourceFilter.value === 'bank' ? bank.value : decoratedMistakes.value)

    const categoryChips = computed(() => {
      const counts = {}
      for (const q of pool.value) {
        const name = q.category || '未分类'
        counts[name] = (counts[name] || 0) + 1
      }
      const chips = Object.keys(counts).map((name) => ({ name, value: name, count: counts[name] }))
      chips.sort((a, b) => b.count - a.count)
      return [{ name: '全部', value: '', count: pool.value.length }, ...chips]
    })

    const visible = computed(() => {
      const kw = keyword.value.trim().toLowerCase()
      return pool.value.filter((q) => {
        if (category.value && (q.category || '未分类') !== category.value) return false
        if (sourceFilter.value === 'mistakes' && studentId.value && q.userId !== studentId.value) return false
        if (onlyHot.value && sourceFilter.value === 'mistakes' && !q.isHot) return false
        if (kw && !String(q.content || '').toLowerCase().includes(kw)) return false
        return true
      })
    })

    const selectedCount = computed(() => Object.keys(selectedMap).filter((k) => selectedMap[k]).length)
    const visibleAllSelected = computed(() => visible.value.length > 0 && visible.value.every((q) => selectedMap[q.id]))

    const loadClass = async (cls) => {
      if (!cls?.id) return
      loading.value = true
      selected.value = cls
      setSelectedClassId(cls.id)
      try {
        const [q, b, st, stu] = await Promise.all([
          teacherAPI.classQuestions(cls.id),
          teacherAPI.bank(),
          teacherAPI.classStats(cls.id),
          teacherAPI.classStudents(cls.id)
        ])
        mistakes.value = (q.data && q.data.questions) || []
        bank.value = b.data || []
        stats.value = st.data || {}
        students.value = (stu.data || []).map((s) => ({ ...s, name: s.nickName }))
      } catch (e) { fail(e) }
      finally { loading.value = false }
    }

    const boot = async () => {
      const res = await teacherAPI.dashboard()
      classes.value = (res.data && res.data.classes) || []
      const want = Number(route.query.classId || getSelectedClassId() || 0)
      const cls = classes.value.find((c) => c.id === want) || classes.value[0]
      if (cls) await loadClass(cls)
      else {
        try {
          const b = await teacherAPI.bank()
          bank.value = b.data || []
        } catch (e) { fail(e) }
      }
    }

    const selectClass = (c) => loadClass(c)
    const goCapture = () => router.push('/teacher/capture')
    const onTap = (q) => {
      if (!picking.value) return
      selectedMap[q.id] = !selectedMap[q.id]
    }
    const toggleVisible = () => {
      const on = !visibleAllSelected.value
      visible.value.forEach((q) => { selectedMap[q.id] = on })
    }
    const fromPaper = () => route.query.from === 'paper' || !!route.query.paperId
    const cancelPick = () => {
      if (route.query.paperId) {
        router.back()
        return
      }
      if (fromPaper()) {
        router.push('/teacher/paper')
        return
      }
      picking.value = false
    }
    const readyQuestionIds = () => {
      const pool = [...mistakes.value, ...bank.value]
      const picked = pool.filter((q) => selectedMap[q.id])
      const { ready, blocked } = partitionPaperQuestions(picked, { teacher: true })
      if (!ready.length) {
        showToast(blocked.length ? '未解析完成的题目不能加入组卷' : '请先选题')
        return []
      }
      if (blocked.length) showToast(`已跳过 ${blocked.length} 道未解析完成的题`)
      return ready.map((q) => q.id)
    }
    const confirmPick = async () => {
      const ids = readyQuestionIds()
      if (!ids.length) return
      const paperId = route.query.paperId
      if (paperId) {
        try {
          await teacherAPI.updatePaper(paperId, { questionIds: ids })
          showToast({ type: 'success', message: '已加入试卷' })
          router.back()
        } catch (e) { fail(e) }
        return
      }
      pendingIds.value = ids
      paperTitle.value = '练习卷'
      showTitle.value = true
    }
    const confirmSave = async () => {
      const title = paperTitle.value.trim()
      if (!title) return showToast('请输入试卷名称')
      try {
        await teacherAPI.savePaper({ title, questionIds: pendingIds.value })
        showTitle.value = false
        showToast({ type: 'success', message: '试卷保存成功' })
        router.replace('/teacher/paper')
      } catch (e) { fail(e) }
    }

    watch(sourceFilter, () => { category.value = ''; studentId.value = 0; onlyHot.value = false })
    onMounted(() => boot().catch(fail))
    return {
      classes, selected, bank, students, stats, sourceFilter, keyword, category, studentId, onlyHot,
      picking, selectedMap, loading, categoryChips, visible, selectedCount, visibleAllSelected,
      showTitle, paperTitle, selectClass, goCapture, onTap, toggleVisible, cancelPick, confirmPick, confirmSave
    }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding: 20px 16px 120px; }
.ghost-hero { margin-top: 12px; border: none; background: var(--paper); color: var(--brand); border-radius: var(--r-lg); padding: 8px 16px; font-weight: 700; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.chips.scroll { flex-wrap: nowrap; overflow-x: auto; }
.chip { border: none; background: var(--paper); color: var(--ink); border-radius: var(--r-lg); padding: 4px 12px; font-size: var(--caption); font-weight: 700; white-space: nowrap; }
.chip.on { background: var(--brand); color: var(--paper); }
.search { display: flex; background: var(--paper); border-radius: var(--r-lg); padding: 0 12px; margin-bottom: 8px; border: var(--edge); }
.search input { flex: 1; height: 40px; border: none; background: transparent; }
.clear { border: none; background: none; color: var(--brand); font-weight: 700; }
.section-head { display: flex; justify-content: space-between; margin: 12px 2px 8px; }
.section-title { font-weight: 700; }
.note { font-size: var(--caption); color: var(--muted); }
.card { background: var(--paper); border-radius: var(--r-lg); padding: 16px; margin-bottom: 8px; border: var(--edge); }
.row { display: flex; gap: 8px; align-items: flex-start; }
.check { width: 22px; height: 22px; border-radius: var(--r-sm); border: 1.5px solid var(--brand); text-align: center; line-height: 20px; font-size: var(--caption); color: var(--paper); flex-shrink: 0; }
.check.on { background: var(--brand); border-color: var(--brand); }
.hot { font-size: var(--caption); color: var(--danger); font-weight: 700; flex-shrink: 0; }
.grow { flex: 1; min-width: 0; }
.content { font-size: var(--copy); line-height: 1.55; color: var(--ink); }
.meta { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 8px; }
.badge { font-size: var(--caption); background: var(--desk); color: var(--muted); border-radius: var(--r-lg); padding: 2px 8px; }
.empty { text-align: center; padding: 24px 8px; color: var(--muted); font-size: var(--small); }
.empty span { display: block; margin-top: 4px; font-size: var(--caption); }
.dock { position: fixed; left: 12px; right: 12px; bottom: calc(var(--tabs) + 8px); background: var(--paper); border-radius: var(--r-lg); padding: 12px 16px; z-index: 20; font-size: var(--small); max-width: var(--reading); margin-inline: auto; border-top: var(--edge); }
.dock-actions { display: flex; gap: 8px; margin-top: 8px; }
.ghost { padding: 8px 16px; }
.primary.slim { margin-left: auto; padding: 0 20px; }
.title-input { width: 100%; height: 42px; border: none; background: var(--desk); border-radius: var(--r-lg); padding: 0 12px; margin-top: 12px; }
.popup-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
.check { display: grid; place-items: center; }
</style>

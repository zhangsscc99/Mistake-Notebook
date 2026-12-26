<template>
  <div class="page">
    <van-nav-bar title="我的作业" left-arrow @click-left="$router.back()" fixed placeholder />

    <div v-if="!list.length" class="empty">还没有收到作业。</div>

    <div v-for="hw in list" :key="hw.id" class="card" @click="$router.push('/homework/' + hw.id)">
      <div class="head">
        <b>{{ hw.title }}</b>
        <span class="pill" :class="statusClass(hw)">{{ statusText(hw) }}</span>
      </div>
      <p v-if="hw.description" class="desc">{{ hw.description }}</p>
      <div class="meta">
        {{ hw.questionCount }} 题
        <span v-if="hw.teacherName"> · {{ hw.teacherName }} 老师</span>
        <span v-if="hw.dueAt"> · 截止 {{ fmt(hw.dueAt) }}</span>
      </div>
    </div>

    <AppTabBar />
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { showToast } from 'vant'
import classroomAPI from '../api/classroom'
import AppTabBar from '../components/AppTabBar.vue'

export default {
  name: 'StudentHomework',
  components: { AppTabBar },
  setup() {
    const list = ref([])
    onMounted(async () => {
      try {
        const res = await classroomAPI.homework()
        list.value = res.data || []
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })
      }
    })
    const statusText = (hw) => {
      if (hw.status === 'GRADED') return '已批改 ' + (hw.score ?? 0) + ' 分'
      if (hw.status === 'SUBMITTED') return '已提交'
      return hw.overdue ? '已逾期' : '待完成'
    }
    const statusClass = (hw) => {
      if (hw.status === 'GRADED') return 'ok'
      if (hw.status === 'SUBMITTED') return 'info'
      return hw.overdue ? 'hot' : 'todo'
    }
    const fmt = (t) => (t ? String(t).replace('T', ' ').slice(0, 16) : '')
    return { list, statusText, statusClass, fmt }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 90px; }
.card { background: var(--paper); margin: 12px 16px; padding: 16px; border-radius: var(--r-lg); border: var(--edge); cursor: pointer; }
.head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.head b { font-size: var(--copy); color: var(--ink); }
.pill { font-size: var(--caption); padding: 3px 8px; border-radius: var(--r-lg); white-space: nowrap; }
.pill.ok { background: var(--wash); color: var(--success); }
.pill.info { background: var(--wash); color: var(--brand); }
.pill.hot { background: var(--wash); color: var(--danger); }
.pill.todo { background: var(--desk); color: var(--muted); }
.desc { margin: 8px 0 0; font-size: var(--small); color: var(--muted); }
.meta { margin-top: 8px; font-size: var(--caption); color: var(--muted); }
.empty { padding: 40px 24px; text-align: center; color: var(--muted); font-size: var(--small); }
</style>

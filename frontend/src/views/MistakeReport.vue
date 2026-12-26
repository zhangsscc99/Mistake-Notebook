<template>
  <div class="page">
    <van-nav-bar :title="report.questionCount > 1 ? '错因深度分析' : '错因分析'" left-arrow @click-left="$router.back()" fixed placeholder />
    <div class="head">
      <b>{{ report.title }}</b>
      <span v-if="report.questionCount > 1" class="pill">综合 {{ report.questionCount }} 道错题</span>
    </div>
    <SectionedReport :content="report.content || ''" />
  </div>
</template>
<script>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import studyAPI from '../api/study'
import SectionedReport from '../components/SectionedReport.vue'
export default {
  name: 'MistakeReportView',
  components: { SectionedReport },
  setup() {
    const route = useRoute()
    const report = ref({})
    onMounted(async () => {
      const res = await studyAPI.getMistakeReport(route.params.id)
      report.value = res.data || {}
    })
    return { report }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding: 0 16px 32px; }
.head { padding: 16px 0; display: flex; flex-direction: column; gap: 4px; }
.head b { font-size: 17px; color: var(--ink); line-height: 1.5; }
.pill { align-self: flex-start; font-size: var(--caption); padding: 3px 8px; border-radius: var(--r-lg); background: var(--wash); color: var(--brand); font-weight: 700; }
</style>

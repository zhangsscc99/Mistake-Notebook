<template>
  <div class="page">
    <div class="workspace-heading">
      <h1>{{ profile.nickName || '教师' }}</h1>
      <p>拍照识别进老师题库，不进学生错题本。组卷页组建试卷后，打开再发给任意班级。</p>
      <div class="hero-stats">
        <div class="hero-stat" @click="$router.push('/teacher')"><b>{{ dash.classCount }}</b><span>班级</span></div>
        <div class="hero-stat" @click="$router.push('/teacher')"><b>{{ dash.studentCount || 0 }}</b><span>学生</span></div>
        <div class="hero-stat" @click="$router.push('/teacher/homework')"><b>{{ dash.assignmentCount || 0 }}</b><span>作业</span></div>
      </div>
    </div>

    <div class="section-head">教学</div>
    <div class="card list">
      <button @click="$router.push('/teacher/homework')">作业批改 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/paper')">班级组卷 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/report')">家长报告 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/capture')">拍照识别 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/questions')">全班题目 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/class-notebooks')">班级错题本 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/analytics')">教学效果分析 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/teacher/org')">我的机构主页 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/orgs')">机构目录 <span><AppIcon name="arrow" size="16" /></span></button>
      <button @click="$router.push('/community')">学习社区 <span><AppIcon name="arrow" size="16" /></span></button>
    </div>

    <div class="section-head">账号</div>
    <div class="card list">
      <button @click="logout">退出登录 <span><AppIcon name="arrow" size="16" /></span></button>
      <button class="danger" @click="deleteAccount">注销账号 <span><AppIcon name="arrow" size="16" /></span></button>
    </div>
    <p class="foot">退出登录后可重新选择学生或老师。班级和学生错题数据都会保留；注销才会删除云端数据。</p>
    <TeacherTabBar />
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import teacherAPI from '../../api/teacher'
import userAPI from '../../api/user'
import TeacherTabBar from '../../components/TeacherTabBar.vue'
import { clearSession, getProfile } from '../../utils/auth'

export default {
  name: 'TeacherMine',
  components: { TeacherTabBar },
  setup() {
    const router = useRouter()
    const profile = getProfile() || {}
    const dash = ref({ classCount: 0 })
    onMounted(async () => {
      try {
        const res = await teacherAPI.dashboard()
        const d = res.data || {}
        dash.value = { ...d, classCount: (d.classes || []).length }
      } catch { /* ignore */ }
    })
    const logout = async () => {
      await showConfirmDialog({ title: '退出登录', message: '退出后不会删除云端数据。下次登录可重新选择学生或老师。' })
      clearSession()
      router.replace('/login')
    }
    const deleteAccount = async () => {
      await showConfirmDialog({
        title: '注销账号',
        message: '将删除本账号的班级、题库与作业数据，且不可恢复。',
        confirmButtonText: '注销',
        confirmButtonColor: '#e11d48'
      })
      try {
        await userAPI.deleteAccount()
        clearSession()
        showToast({ type: 'success', message: '账号已注销' })
        router.replace('/login')
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '注销失败' })
      }
    }
    return { profile, dash, logout, deleteAccount }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding: 20px 16px 90px; }
.section-head { margin: 16px 2px 8px; font-weight: 700; }
.card.list { background: var(--paper); border-radius: var(--r-lg); overflow: hidden; border: var(--edge); }
.card.list button { width: 100%; display: flex; justify-content: space-between; background: none; border: none; padding: 16px; font-size: var(--copy); color: var(--ink); border-top: var(--edge); }
.card.list button:first-child { border-top: none; }
.card.list span { color: var(--muted); }
.danger { color: var(--danger) !important; }
.foot { margin: 16px 4px; font-size: var(--caption); color: var(--muted); line-height: 1.5; }
</style>

<template>
  <div class="login-page">
    <div class="hero">
      <WorkbookArt class="workbook" />
      <h1>智卷错题通</h1>
      <div class="subtitle">从一道错题开始，记下每次订正。</div>
    </div>

    <div class="account">
      <div class="card sheet">
        <div class="card-title">{{ mode === 'login' ? '欢迎回来' : '创建账号' }}</div>
        <div class="card-desc">
          {{ mode === 'login' ? '选择身份，登录后继续学习或教学。' : '第一次使用会创建账号，之后换设备也能找回' }}
        </div>

        <label class="field">
          <span>账号</span>
          <input v-model="username" maxlength="40" placeholder="2–40 个字符" />
        </label>
        <label class="field">
          <span>密码</span>
          <input v-model="password" type="password" maxlength="40" placeholder="至少 4 位" />
        </label>
        <label v-if="mode === 'register'" class="field">
          <span>昵称</span>
          <input v-model="nickName" maxlength="20" placeholder="匿名用户" />
        </label>
        <div class="field">
          <span>身份</span>
          <div class="role-row">
            <button class="role" :class="{ on: role === 'STUDENT' }" :aria-pressed="role === 'STUDENT'" @click="role = 'STUDENT'">
              <AppIcon name="school" size="20" />
              学生
              <i>整理错题与练习</i>
            </button>
            <button class="role" :class="{ on: role === 'TEACHER' }" :aria-pressed="role === 'TEACHER'" @click="role = 'TEACHER'">
              <AppIcon name="board" size="20" />
              教师
              <i>管理班级与作业</i>
            </button>
          </div>
        </div>

        <button class="login-btn primary" :disabled="submitting" @click="submit">
          {{ submitting ? '正在进入…' : (mode === 'login' ? (role === 'TEACHER' ? '进入教师工作台' : '进入错题本') : '创建并登录') }}
        </button>
        <button class="switch-btn" @click="mode = mode === 'login' ? 'register' : 'login'">
          {{ mode === 'login' ? '没有账号？去创建' : '已有账号？去登录' }}
        </button>
      </div>
      <p class="hint">退出后可切换身份，只有注销账号才会删除云端数据。</p>
      <button class="cases-link" @click="$router.push('/orgs')">查看机构版（演示案例 + 真实入驻）</button>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import userAPI from '../api/user'
import { setSession, getLastRole } from '../utils/auth'

export default {
  name: 'LoginPage',
  setup() {
    const router = useRouter()
    const mode = ref('login')
    const username = ref('')
    const password = ref('')
    const nickName = ref('匿名用户')
    const role = ref(getLastRole())
    const submitting = ref(false)

    const submit = async () => {
      if (submitting.value) return
      submitting.value = true
      try {
        const fn = mode.value === 'login' ? userAPI.login : userAPI.register
        const res = await fn({
          username: username.value,
          password: password.value,
          nickName: nickName.value,
          role: role.value
        })
        if (!res.success) throw new Error(res.message || '失败')
        setSession(res.data.token, res.data)
        showToast({ type: 'success', message: res.message || '欢迎回来' })
        router.replace(res.data.role === 'TEACHER' ? '/teacher' : '/homepage')
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || e.message || '登录失败' })
      } finally {
        submitting.value = false
      }
    }

    return { mode, username, password, nickName, role, submitting, submit }
  }
}
</script>

<style scoped>
.login-page { width: min(100%, 460px); margin: auto; padding: 28px 20px; }
.hero { margin: 0 0 20px; position: relative; padding-block: 12px; }
.workbook { width: 136px; position: absolute; right: -16px; top: 0; }
.subtitle, .card-desc, .hint { color: var(--muted); font-size: var(--small); }
.subtitle { margin-top: 8px; }
.card { padding: 20px; }
.card-title { font-size: 20px; font-weight: 700; }
.card-desc { margin: 4px 0 20px; }
.field { display: block; margin-bottom: 16px; font-weight: 600; font-size: var(--small); }
.field span { display: block; margin-bottom: 4px; }
.field input { width: 100%; font-weight: 400; }
.role-row { display: flex; gap: 8px; }
.role { display: grid; grid-template-columns: auto auto; justify-content: center; align-items: center; gap: 4px 8px; flex: 1;
  padding: 12px 4px; border: var(--edge); background: var(--paper); color: var(--body); font-size: var(--copy); }
.role i { grid-column: span 2; font: 400 var(--caption)/1.5 var(--ui-font); }
.role.on { background: var(--wash); border-color: var(--brand); color: var(--brand); }
.login-btn, .switch-btn { width: 100%; margin-top: 8px; }
.login-btn { height: 48px; font-size: 16px; }
.switch-btn { margin-bottom: -8px; font-size: var(--small); }
.hint, .cases-link { text-align: center; margin: 16px auto 0; font-size: var(--caption); }
.cases-link { display: block; font-size: var(--small); margin-top: 4px; }
@media (max-width: 374px) { .workbook { width: 95px; top: 8px; } .subtitle { max-width: 190px; } }
@media (min-width: 860px) {
  .login-page { width: min(100%, 1000px); min-height: 100dvh; display: grid; grid-template-columns: 1fr 420px; align-items: center; gap: 64px; }
  .hero { text-align: center; padding-bottom: 60px; }
  .workbook { position: static; width: 100%; margin-bottom: 24px; }
  .subtitle { font-size: 16px; margin-top: 16px; }
  .card { padding: 32px; }
}
</style>

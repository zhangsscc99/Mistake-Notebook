<template>
  <div class="page">
    <van-nav-bar title="机构版" left-arrow @click-left="goBack" fixed placeholder />
    <div class="intro">
      <h1>演示案例 + 真实入驻机构</h1>
      <p>使用加入码申请，老师通过后即可加入机构。</p>
    </div>
    <article v-for="org in orgs" :key="org.slug" class="card" @click="$router.push('/orgs/' + org.slug)">
      <img v-if="org.logoUrl" class="logo" :src="org.logoUrl" alt="" />
      <div v-else class="mark" :style="{ borderLeftColor: org.theme?.primary }">{{ org.mark }}</div>
      <div class="body">
        <div class="city">{{ org.city || '未填城市' }} · {{ org.classCount || 0 }} 个班 · {{ org.studentCount || 0 }} 人 · {{ org.demo ? '演示' : '入驻机构' }}</div>
        <h2>{{ org.name }}</h2>
        <p>{{ org.tagline }}</p>
        <b>{{ org.headline }}</b>
      </div>
    </article>
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import OrgLogo from '../components/OrgLogo.vue'
import orgAPI from '../api/org'
import { isLoggedIn, isTeacher } from '../utils/auth'

export default {
  components: { OrgLogo },
  name: 'OrgCases',
  setup() {
    const router = useRouter()
    const orgs = ref([])
    const fallback = () => {
      if (isLoggedIn() && isTeacher()) return '/teacher/mine'
      if (isLoggedIn()) return '/profile'
      return '/login'
    }
    const goBack = () => {
      const back = window.history.state && window.history.state.back
      if (typeof back === 'string' && back && !back.startsWith('/orgs')) {
        router.back()
        return
      }
      router.replace(fallback())
    }
    onMounted(async () => {
      try {
        const res = await orgAPI.list()
        orgs.value = res.data || []
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '案例加载失败' })
      }
    })
    return { orgs, goBack }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 40px; }
.intro { padding: 8px 20px 4px; }
.intro h1 { margin: 4px 0; font-size: var(--title); color: var(--ink); }
.intro p { margin: 0; font-size: var(--small); color: var(--muted); line-height: 1.6; }
.card {
  margin: 12px 16px; padding: 16px; background: var(--paper); border-radius: var(--r-lg);
  border: var(--edge); display: flex; gap: 16px;
  cursor: pointer;
}
.mark {
  width: 52px; height: 52px; border-radius: var(--r-lg); color: var(--brand);
  font-size: 20px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.logo {
  width: 52px; height: 52px; border-radius: var(--r-lg); object-fit: contain; background: var(--desk); flex-shrink: 0;
}
.city { font-size: var(--caption); color: var(--brand); }
.body h2 { margin: 4px 0; font-size: 18px; }
.body p { margin: 0 0 8px; font-size: var(--small); color: var(--muted); line-height: 1.5; }
.body b { font-size: var(--small); color: var(--brand); }
.mark { border-left: 4px solid var(--brand); }
</style>

<template>
  <div class="page" :style="pageStyle">
    <van-nav-bar :title="org.shortName || '机构案例'" left-arrow @click-left="goBack" fixed placeholder />
    <div class="hero" :style="heroStyle">
      <img v-if="org.logoUrl" class="logo" :src="org.logoUrl" alt="" />
      <div v-else class="mark">{{ org.mark }}</div>
      <div class="city">{{ org.city }} · {{ org.demo ? '演示数据' : '入驻机构' }}</div>
      <h1>{{ org.name }}</h1>
      <p>{{ org.tagline }}</p>
      <div class="headline">{{ org.headline }}</div>
    </div>

    <div class="stats">
      <div><b>{{ org.studentCount }}</b><span>在读学生</span></div>
      <div><b>{{ org.classCount }}</b><span>班级</span></div>
      <div><b>{{ (org.bank || []).length }}</b><span>专属样题</span></div>
    </div>

    <section class="card">
      <h2>这所机构怎么用</h2>
      <p>{{ org.pitch }}</p>
      <div class="chips">
        <i v-for="m in org.modules || []" :key="m">{{ m }}</i>
      </div>
    </section>

    <section class="card">
      <h2>教学分析</h2>
      <div class="metrics">
        <div v-for="a in org.analytics || []" :key="a.label">
          <span>{{ a.label }}</span>
          <b>{{ a.value }}</b>
          <em>{{ a.hint }}</em>
        </div>
      </div>
    </section>

    <section class="card">
      <h2>班级</h2>
      <div v-for="c in org.classes || []" :key="c.name" class="row">
        <div>
          <b>{{ c.name }}</b>
          <span>{{ c.grade }} · {{ c.students }} 人</span>
        </div>
        <span>{{ rate(c) }}</span>
      </div>
    </section>

    <section class="card">
      <h2>专属题库（样例）</h2>
      <article v-for="q in org.bank || []" :key="q.title" class="q">
        <div class="q-top">
          <b>{{ q.title }}</b>
          <em>{{ q.subject }} · {{ diff(q.difficulty) }}</em>
        </div>
        <p>{{ q.content }}</p>
      </article>
    </section>

    <section class="card">
      <h2>学生名册（样例）</h2>
      <div v-for="s in org.roster || []" :key="s.name" class="row">
        <div>
          <b>{{ s.name }}</b>
          <span>{{ s.className }}</span>
        </div>
        <span>错题 {{ s.questions }}{{ s.mastered != null ? ' · 掌握 ' + s.mastered : '' }}{{ s.submit != null ? ' · 提交 ' + s.submit + '%' : '' }}</span>
      </div>
    </section>

    <section class="card">
      <h2>落地路径</h2>
      <ol>
        <li v-for="(step, i) in org.story || []" :key="i">{{ step }}</li>
      </ol>
      <blockquote>
        {{ org.quote }}
        <cite>{{ org.quoteBy }}</cite>
      </blockquote>
    </section>
    <p class="foot">{{ org.demo ? '以上学生、班级、分数均为演示案例，不是真实机构数据。' : '班级、学生和题库来自该老师工作台的真实数据。' }}</p>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import OrgLogo from '../components/OrgLogo.vue'
import orgAPI from '../api/org'

export default {
  components: { OrgLogo },
  name: 'OrgCaseDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const org = ref({})
    const goBack = () => {
      const back = window.history.state && window.history.state.back
      if (typeof back === 'string' && back && back !== route.fullPath) {
        router.back()
        return
      }
      router.replace('/orgs')
    }
    const primary = computed(() => org.value.theme?.primary || 'var(--brand)')
    const accent = computed(() => org.value.theme?.accent || 'var(--wash)')
    const pageStyle = computed(() => ({
      '--org': primary.value,
      '--org2': accent.value
    }))
    const heroStyle = computed(() => ({
      borderLeftColor: primary.value
    }))
    const diff = (d) => ({ EASY: '基础', MEDIUM: '中等', HARD: '较难' }[d] || d)
    const rate = (c) => {
      if (c.submitRate == null && c.mastery == null) return (c.students || 0) + ' 人'
      return '提交 ' + (c.submitRate || 0) + '% · 掌握 ' + (c.mastery || 0) + '%'
    }

    onMounted(async () => {
      try {
        const res = await orgAPI.detail(route.params.slug)
        org.value = res.data || {}
        document.title = org.value.name + (org.value.demo ? ' - 机构案例' : ' - 机构主页')
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '案例不存在' })
      }
    })
    return { org, pageStyle, heroStyle, diff, rate, goBack }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 40px; }

.mark {
  width: 44px; height: 44px; border-radius: var(--r-lg); background: var(--wash); border-bottom: 3px solid var(--org2);
  display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 18px;
}
.logo {
  width: 56px; height: 56px; border-radius: var(--r-lg); object-fit: contain; background: var(--paper);
}
.city { margin-top: 12px; font-size: var(--caption); }
.hero h1 { margin: 4px 0; }
.hero p { margin: 0; font-size: var(--small); line-height: 1.6; }
.headline {
  margin-top: 16px; padding: 8px 12px; border-radius: var(--r-lg);
  background: var(--desk); font-weight: 700; font-size: var(--copy);
}
.stats {
  margin: 0 16px 12px; display: flex; background: var(--paper); border-radius: var(--r-lg);
  border: var(--edge);
}
.stats div { flex: 1; text-align: center; padding: 12px 0; border-left: var(--edge); }
.stats div:first-child { border-left: none; }
.stats b { display: block; color: var(--ink); }
.stats span { font-size: var(--caption); color: var(--muted); }
.card {
  margin: 0 16px 12px; padding: 16px; background: var(--paper); border-radius: var(--r-lg);
  border: var(--edge);
}
h2 { margin: 0 0 8px; font-size: 16px; color: var(--ink); }
.card > p { margin: 0; font-size: var(--copy); line-height: 1.7; color: var(--body); }
.chips { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 12px; }
.chips i {
  font-style: normal; font-size: var(--caption); padding: 4px 8px; border-radius: var(--r-lg);
  background: var(--wash); color: var(--brand); font-weight: 700;
}
.metrics { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.metrics div {
  background: var(--desk); border-radius: var(--r-lg); padding: 8px;
}
.metrics span, .metrics em { display: block; font-size: var(--caption); color: var(--muted); font-style: normal; }
.metrics b { display: block; margin: 4px 0; color: var(--ink); font-size: 16px; }
.row { display: flex; justify-content: space-between; gap: 8px; padding: 8px 0; border-top: var(--edge); font-size: var(--caption); color: var(--muted); }
.row:first-of-type { border-top: none; }
.row b { display: block; color: var(--ink); font-size: var(--copy); }
.q { padding: 8px 0; border-top: var(--edge); }
.q:first-of-type { border-top: none; padding-top: 0; }
.q-top { display: flex; justify-content: space-between; gap: 8px; }
.q em { font-style: normal; font-size: var(--caption); color: var(--brand); font-weight: 700; white-space: nowrap; }
.q p { margin: 4px 0 0; font-size: var(--small); line-height: 1.6; color: var(--body); }
ol { margin: 0; padding-left: 20px; color: var(--body); line-height: 1.7; font-size: var(--copy); }
blockquote {
  margin: 16px 0 0; padding: 12px; border-radius: var(--r-lg); background: var(--desk);
  font-size: var(--copy); line-height: 1.6; color: var(--ink);
}
cite { display: block; margin-top: 8px; font-style: normal; font-size: var(--caption); color: var(--muted); }
.foot { text-align: center; font-size: var(--caption); color: var(--muted); padding: 0 20px; }
.hero { padding: 20px; border-left: 4px solid var(--brand); background: var(--paper); margin: 16px; border-radius: var(--r-lg); }
</style>

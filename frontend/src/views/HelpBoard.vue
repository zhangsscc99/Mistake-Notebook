<template>
  <div class="page">
    <AppNavBar title="互助答疑" left-arrow @click-left="$router.push('/community')" />

    <div class="card composer">
      <div class="kicker">把卡住的一步写清楚</div>
      <input v-model="form.title" maxlength="80" placeholder="标题，例如：顶点式常数项怎么移" />
      <select v-model="form.subject">
        <option value="">科目（选填）</option>
        <option>数学</option><option>英语</option><option>物理</option>
        <option>化学</option><option>语文</option><option>其他</option>
      </select>
      <textarea v-model="form.content" maxlength="800" placeholder="你已经试过什么，卡在哪一步"></textarea>
      <textarea v-if="form.snippet || form.questionId" v-model="form.snippet" maxlength="200" class="snippet" placeholder="原题摘录"></textarea>
      <p v-if="form.questionId" class="attach">已附带错题 #{{ form.questionId }}</p>
      <button class="primary" :disabled="posting" @click="publish">{{ posting ? '发布中…' : '发布求助' }}</button>
    </div>

    <div class="filters">
      <button v-for="s in subjects" :key="s || 'all'" :class="{ on: filter === s }" @click="setFilter(s)">{{ s || '全部' }}</button>
    </div>

    <article v-for="post in posts" :key="post.id" class="card post" @click="$router.push('/community/help/' + post.id)">
      <div class="meta">
        <em v-if="post.subject">{{ post.subject }}</em>
        <span>{{ post.nickName }} · {{ post.createdAt }}</span>
      </div>
      <b>{{ post.title }}</b>
      <p>{{ post.preview }}</p>
      <i>{{ post.likeCount || 0 }} 赞 · {{ post.replyCount }} 条回复{{ post.seeded ? ' · 案例' : '' }}{{ post.questionId ? ' · 附带错题' : '' }}</i>
    </article>
    <p v-if="!posts.length && !loading" class="empty">还没有人提问。你来写第一条。</p>
  </div>
</template>

<script>
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { showToast } from 'vant'
import socialAPI from '../api/social'

export default {
  name: 'HelpBoard',
  setup() {
    const route = useRoute()
    const posts = ref([])
    const loading = ref(true)
    const posting = ref(false)
    const filter = ref('')
    const subjects = ['', '数学', '英语', '物理', '化学', '语文', '其他']
    const form = reactive({
      title: String(route.query.title || ''),
      subject: '',
      content: '',
      snippet: String(route.query.snippet || ''),
      questionId: route.query.questionId ? Number(route.query.questionId) : null
    })

    const load = async () => {
      loading.value = true
      try {
        const res = await socialAPI.listHelp(filter.value)
        posts.value = res.data || []
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })
      } finally {
        loading.value = false
      }
    }

    const setFilter = (s) => {
      filter.value = s
      load()
    }

    const publish = async () => {
      posting.value = true
      try {
        const payload = { ...form }
        if (!payload.questionId) delete payload.questionId
        await socialAPI.createHelp(payload)
        form.title = ''
        form.content = ''
        form.snippet = ''
        form.questionId = null
        showToast({ type: 'success', message: '已发布' })
        await load()
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '发布失败' })
      } finally {
        posting.value = false
      }
    }

    onMounted(load)
    return { posts, loading, posting, form, publish, subjects, filter, setFilter }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 40px; }
.card {
  background: var(--paper); margin: 12px 16px; padding: 16px; border-radius: var(--r-lg);
  border: var(--edge);
}
.kicker { font-size: var(--caption); color: var(--brand); font-weight: 700; margin-bottom: 8px; }
input, select, textarea {
  width: 100%; border: none; background: var(--desk); border-radius: var(--r-lg);
  padding: 8px 12px; margin-bottom: 8px; font-size: var(--copy); color: var(--ink);
}
textarea { min-height: 88px; resize: none; }
.snippet { min-height: 56px; }
.attach { margin: 0 0 8px; font-size: var(--caption); color: var(--brand); }
.primary {
  width: 100%;
}
.filters { display: grid; grid-template-columns: repeat(7, minmax(0,1fr)); gap: 4px; padding: 0 16px; }
.filters button {
  padding: 0; border-radius: var(--r-sm); font-size: var(--small);
  background: var(--paper); color: var(--muted);
}
@media (max-width: 367px) { .filters { grid-template-columns: repeat(4,1fr); } }
.filters button.on { background: var(--brand); color: var(--paper); }
.post {
  cursor: pointer;
}
.post .meta { display: flex; justify-content: space-between; font-size: var(--caption); color: var(--muted); }
.post em { font-style: normal; color: var(--brand); font-weight: 700; }
.post b { display: block; margin: 8px 0 4px; }
.post p { margin: 0; font-size: var(--small); color: var(--body); }
.post i { display: block; margin-top: 8px; font-style: normal; font-size: var(--caption); color: var(--muted); }
.empty { text-align: center; color: var(--muted); padding: 24px; }
</style>

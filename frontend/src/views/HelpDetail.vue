<template>
  <div class="page">
    <van-nav-bar title="互助详情" left-arrow @click-left="$router.push('/community/help')" />
    <div v-if="post.title" class="card">
      <div class="meta">
        <em v-if="post.subject">{{ post.subject }}</em>
        <span>{{ post.nickName }} · {{ post.createdAt }}</span>
      </div>
      <h1>{{ post.title }}</h1>
      <p class="body">{{ post.content }}</p>
      <p v-if="post.snippet" class="snippet">原题：{{ post.snippet }}</p>
      <button v-if="post.questionId" class="link" @click="$router.push('/explain/' + post.questionId)">查看附带错题</button>
      <div class="actions">
        <button class="ghost" @click="like">{{ post.liked ? '已赞' : '点赞' }} · {{ post.likeCount || 0 }}</button>
        <button v-if="post.mine" class="ghost danger" @click="removePost">删除帖子</button>
      </div>
    </div>

    <div class="section-head">回复 {{ (post.replies || []).length }}</div>
    <article v-for="reply in post.replies || []" :key="reply.id" class="card reply">
      <div class="meta">
        <b>{{ reply.nickName }}</b>
        <span>{{ reply.createdAt }}{{ reply.mine ? ' · 我' : '' }}</span>
      </div>
      <p>{{ reply.content }}</p>
      <button v-if="reply.mine" class="tiny" @click="removeReply(reply.id)">删除</button>
    </article>
    <p v-if="!(post.replies || []).length" class="empty">还没有回复，你来写第一步。</p>

    <div class="composer">
      <textarea v-model="draft" maxlength="500" placeholder="按步骤写，别只丢一个答案"></textarea>
      <button class="primary" :disabled="sending" @click="send">{{ sending ? '发送中…' : '回复' }}</button>
    </div>
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import socialAPI from '../api/social'

export default {
  name: 'HelpDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const post = ref({})
    const draft = ref('')
    const sending = ref(false)

    const load = async () => {
      try {
        const res = await socialAPI.helpDetail(route.params.id)
        post.value = res.data || {}
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '加载失败' })
      }
    }

    const send = async () => {
      sending.value = true
      try {
        const res = await socialAPI.replyHelp(route.params.id, draft.value)
        draft.value = ''
        post.value = res.data || {}
        showToast({ type: 'success', message: '已回复' })
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '回复失败' })
      } finally {
        sending.value = false
      }
    }

    const like = async () => {
      try {
        const res = await socialAPI.likeHelp(route.params.id)
        post.value = res.data || {}
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '点赞失败' })
      }
    }

    const removePost = async () => {
      await showConfirmDialog({ title: '删除帖子', message: '回复会一起删掉。' })
      try {
        await socialAPI.deleteHelp(route.params.id)
        showToast({ type: 'success', message: '已删除' })
        router.replace('/community/help')
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '删除失败' })
      }
    }

    const removeReply = async (id) => {
      await showConfirmDialog({ title: '删除回复', message: '确定删掉这条回复？' })
      try {
        const res = await socialAPI.deleteReply(route.params.id, id)
        post.value = res.data || {}
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '删除失败' })
      }
    }

    onMounted(load)
    return { post, draft, sending, send, like, removePost, removeReply }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: calc(176px + var(--safe)); }
.card {
  background: var(--paper); margin: 12px 16px; padding: 16px; border-radius: var(--r-lg);
  border: var(--edge);
}
.meta { display: flex; justify-content: space-between; font-size: var(--caption); color: var(--muted); }
em { font-style: normal; color: var(--brand); font-weight: 700; }
h1 { margin: 8px 0; font-size: 20px; color: var(--ink); }
.body { margin: 0; line-height: 1.7; color: var(--ink); }
.snippet {
  margin: 12px 0 0; padding: 8px 12px; background: var(--desk); border-radius: var(--r-lg);
  font-size: var(--small); color: var(--body); line-height: 1.6;
}
.actions { display: flex; gap: 8px; margin-top: 12px; }
.ghost, .link, .tiny {
  border: none; background: var(--wash); color: var(--brand); font-weight: 700;
  border-radius: var(--r-lg); height: 32px; padding: 0 12px; font-size: var(--caption);
}
.link { margin-top: 12px; }
.danger { background: var(--wash); color: var(--danger); }
.tiny { margin-top: 8px; height: 28px; }
.section-head { margin: 8px 20px; font-weight: 700; }
.reply p { margin: 8px 0 0; line-height: 1.6; }
.reply b { color: var(--ink); }
.empty { text-align: center; color: var(--muted); }
.composer {
  position: fixed; left: 0; right: 0; bottom: 0; padding: 8px 16px 20px;
  background: var(--paper); border-top: var(--edge); max-width: var(--reading); margin-inline: auto; padding-bottom: calc(12px + var(--safe));
}
textarea {
  width: 100%; min-height: 64px; border: none; background: var(--desk); border-radius: var(--r-lg);
  padding: 8px 12px; resize: none;
}
.primary {
  margin-top: 8px; width: 100%;
}
</style>

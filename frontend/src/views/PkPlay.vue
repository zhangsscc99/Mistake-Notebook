<template>
  <div class="page">
    <van-nav-bar title="答题 PK" left-arrow @click-left="$router.push('/community/pk')" />

    <div v-if="card.id" class="card vs">
      <div>
        <b>{{ card.challenger?.nickName }}</b>
        <span>发起</span>
      </div>
      <em>{{ scoreText }}</em>
      <div>
        <b>{{ card.opponent?.nickName }}</b>
        <span>应战</span>
      </div>
    </div>
    <p class="status">{{ card.result }} · {{ modeText }}</p>

    <div v-if="card.status === 'PENDING'" class="card">
      <p v-if="card.incoming">对方用错题本抽了 {{ play.questionCount || card.questionCount || 0 }} 道题。应战后开始作答。</p>
      <p v-else>等待对方应战。应战后双方各自作答，先交卷的人等对方。</p>
      <button v-if="card.incoming" class="primary" :disabled="acting" @click="accept">{{ acting ? '进入中…' : '应战并开始答题' }}</button>
    </div>

    <div v-if="play.canSubmit" class="quiz">
      <article v-for="(q, i) in play.questions || []" :key="q.id" class="card">
        <div class="q-head">第 {{ i + 1 }} 题 · {{ q.category || '错题' }}</div>
        <p class="stem">{{ q.content }}</p>
        <textarea v-model="answers[q.id]" maxlength="400" placeholder="写下你的答案或关键步骤"></textarea>
      </article>
      <button class="primary bottom" :disabled="sending" @click="submit">{{ sending ? '交卷中…' : '交卷' }}</button>
    </div>

    <div v-else-if="card.status !== 'PENDING' && (play.questions || []).length">
      <article v-for="(q, i) in play.questions" :key="q.id" class="card">
        <div class="q-head">第 {{ i + 1 }} 题 · {{ q.category || '错题' }}</div>
        <p class="stem">{{ q.content }}</p>
        <p v-if="play.submitted" class="mine" :class="{ ok: q.myCorrect, bad: q.myCorrect === false }">
          我的作答：{{ q.myAnswer || '（空）' }}
        </p>
        <p v-if="card.status === 'DONE'" class="ans">参考：{{ q.answer || '本题暂无标准答案' }}</p>
        <p v-if="card.status === 'DONE'" class="mine">对方：{{ q.opponentAnswer || '（空）' }}</p>
      </article>
      <p v-if="play.submitted && card.status === 'ACTIVE'" class="empty">已交卷，等待对方。</p>
    </div>

    <div v-if="card.mode === 'POWER' && card.status === 'DONE'" class="card">
      <p>双方错题本里还抽不出题目，所以按打卡、错题量和掌握度结算战力。</p>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import socialAPI from '../api/social'

export default {
  name: 'PkPlay',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const card = ref({})
    const play = ref({})
    const answers = reactive({})
    const sending = ref(false)
    const acting = ref(false)

    const apply = (d) => {
      card.value = d || {}
      play.value = d?.play || {}
      ;(play.value.questions || []).forEach((q) => {
        if (answers[q.id] == null) answers[q.id] = q.myAnswer || ''
      })
    }

    const load = async () => {
      try {
        const res = await socialAPI.pkDetail(route.params.id)
        apply(res.data || {})
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '对战不存在' })
        router.replace('/community/pk')
      }
    }

    const accept = async () => {
      acting.value = true
      try {
        const res = await socialAPI.acceptPk(route.params.id)
        apply(res.data || {})
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '应战失败' })
      } finally {
        acting.value = false
      }
    }

    const submit = async () => {
      sending.value = true
      try {
        const payload = {}
        Object.keys(answers).forEach((k) => { payload[k] = answers[k] })
        const res = await socialAPI.submitPk(route.params.id, payload)
        apply(res.data || {})
        showToast({ type: 'success', message: res.data?.result || '已交卷' })
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '交卷失败' })
      } finally {
        sending.value = false
      }
    }

    const scoreText = computed(() => {
      if (card.value.status === 'DONE') return (card.value.challengerScore || 0) + ' : ' + (card.value.opponentScore || 0)
      return 'VS'
    })
    const modeText = computed(() => card.value.mode === 'QUIZ' ? '错题答题' : '战力对决')

    onMounted(load)
    return { card, play, answers, sending, acting, accept, submit, scoreText, modeText }
  }
}
</script>

<style scoped>
.page { min-height: 100vh; padding-bottom: 80px; }
.card {
  background: var(--paper); margin: 12px 16px; padding: 16px; border-radius: var(--r-lg);
  border: var(--edge);
}
.vs { display: flex; justify-content: space-between; align-items: center; text-align: center; }
.vs b { display: block; color: var(--ink); }
.vs span { font-size: var(--caption); color: var(--muted); }
.vs em { font-style: normal; color: var(--brand); font-weight: 700; }
.status { text-align: center; font-size: var(--small); color: var(--muted); }
.q-head { font-size: var(--caption); color: var(--brand); font-weight: 700; }
.stem { margin: 8px 0; line-height: 1.7; color: var(--ink); white-space: pre-wrap; }
textarea {
  width: 100%; min-height: 72px; border: none; background: var(--desk); border-radius: var(--r-lg);
  padding: 8px 12px; resize: none;
}
.mine { margin: 8px 0 0; font-size: var(--small); color: var(--body); }
.mine.ok { color: var(--success); }
.mine.bad { color: var(--danger); }
.ans { margin: 8px 0 0; padding: 8px 8px; background: var(--desk); border-radius: var(--r-md); font-size: var(--small); }
.primary {
  width: 100%;
}
.primary.bottom { margin: 8px 16px 0; width: calc(100% - 32px); }
.empty { text-align: center; color: var(--muted); padding: 8px 16px; }
</style>

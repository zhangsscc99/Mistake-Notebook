<template>
  <div class="page">
    <div class="hero">
      <h1>学习社区</h1>
      <p>和同学一起解题，交流思路。</p>
    </div>

    <div class="stats">
      <button class="stat" @click="$router.push('/community/help')">
        <b>{{ home.helpCount || 0 }}</b><span>互助帖</span>
      </button>
      <button class="stat" @click="$router.push('/plaza')">
        <b>{{ home.plazaCount || 0 }}</b><span>打卡动态</span>
      </button>
      <button class="stat" @click="$router.push('/community/pk')">
        <b>{{ home.friendCount || 0 }}</b><span>好友</span>
      </button>
    </div>

    <div class="grid">
      <button class="tile" @click="$router.push('/community/help')">
        <AppIcon name="chat" />
        <b>互助答疑</b>
        <span>卡住的题发出来，同学按步骤回。</span>
      </button>
      <button class="tile" @click="$router.push('/community/pk')">
        <AppIcon name="people" />
        <b>好友 PK</b>
        <span>{{ home.pendingPkCount ? home.pendingPkCount + ' 场待应战' : '错题互抽作答，也可比战力' }}</span>
      </button>
      <button class="tile" @click="$router.push('/plaza')">
        <AppIcon name="calendar" />
        <b>打卡广场</b>
        <span>把今日打卡晒给同学看。</span>
      </button>
      <button class="tile" @click="$router.push('/leaderboard')">
        <AppIcon name="rank" />
        <b>学习排行</b>
        <span>公开连续打卡与错题量。</span>
      </button>
    </div>

    <div class="section-head">最新互助</div>
    <article v-for="post in home.recentHelp || []" :key="post.id" class="card post" @click="$router.push('/community/help/' + post.id)">
      <div class="meta">
        <em v-if="post.subject">{{ post.subject }}</em>
        <span>{{ post.nickName }} · {{ post.createdAt }}</span>
      </div>
      <b>{{ post.title }}</b>
      <p>{{ post.preview }}</p>
      <i>{{ post.likeCount || 0 }} 赞 · {{ post.replyCount }} 条回复</i>
    </article>
    <p v-if="!(home.recentHelp || []).length" class="empty">还没有互助帖。</p>

    <div class="section-head">最近对战</div>
    <article v-for="m in home.recentPk || []" :key="m.id" class="card pk" @click="$router.push(m.playable || m.mode === 'QUIZ' ? '/community/pk/' + m.id : '/community/pk')">
      <b>{{ (m.challenger && m.challenger.nickName) || '同学' }} vs {{ (m.opponent && m.opponent.nickName) || '同学' }}</b>
      <span>{{ m.result }} · {{ m.createdAt }}</span>
    </article>
    <p v-if="!(home.recentPk || []).length" class="empty">加好友后就能发起 PK。</p>

    <AppTabBar />
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { showToast } from 'vant'
import AppTabBar from '../components/AppTabBar.vue'
import socialAPI from '../api/social'

export default {
  name: 'CommunityHub',
  components: { AppTabBar },
  setup() {
    const home = ref({})
    const load = async () => {
      try {
        const res = await socialAPI.home()
        home.value = res.data || {}
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '社区加载失败' })
      }
    }
    onMounted(load)
    return { home }
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 20px 16px 90px;
}
.hero h1 { margin: 4px 0; }
.hero p { margin: 0; font-size: var(--small); line-height: 1.6; }
.stats { display: flex; margin: 12px 0; background: var(--paper); border-radius: var(--r-lg); border: var(--edge); }
.stat {
  flex: 1; border: none; background: none; padding: 12px 0;
  border-left: var(--edge);
  cursor: pointer;
  border-radius: var(--r-lg);
  transition: background-color 0.18s ease;
}
.stat:first-child { border-left: none; }
.stat b { display: block; color: var(--ink); font-size: 18px; }
.stat span { font-size: var(--caption); color: var(--muted); }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; overflow: visible; }
.tile {
  text-align: left;
  background: var(--paper);
  border: var(--edge);
  border-radius: var(--r-lg);
  padding: 16px 12px;
  cursor: pointer;
}
.tile b { display: block; margin: 8px 0 4px; color: var(--ink); font-size: var(--copy); }
.tile span { display: block; font-size: var(--small); color: var(--muted); font-weight: 400; line-height: 1.5; }
.section-head { margin: 20px 2px 8px; font-weight: 700; color: var(--ink); }
.card {
  background: var(--paper);
  border-radius: var(--r-lg);
  padding: 16px;
  margin-bottom: 8px;
  border: var(--edge);
  cursor: pointer;
}
.post .meta { display: flex; justify-content: space-between; font-size: var(--caption); color: var(--muted); }
.post em { font-style: normal; color: var(--brand); font-weight: 700; }
.post b { display: block; margin: 8px 0 4px; color: var(--ink); }
.post p { margin: 0; font-size: var(--small); color: var(--body); line-height: 1.5; }
.post i { display: block; margin-top: 8px; font-style: normal; font-size: var(--caption); color: var(--muted); }
.pk { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.pk span { font-size: var(--caption); color: var(--muted); white-space: nowrap; }
.empty { font-size: var(--small); color: var(--muted); padding: 4px 2px 8px; }
.tile .app-icon { color: var(--brand); }
@media (min-width: 740px) { .grid { grid-template-columns: repeat(4, 1fr); } }
</style>

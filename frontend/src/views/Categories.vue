<template>
  <div class="categories-page">
    <!-- 组卷选题模式提示 -->
    <div v-if="isPaperBuilderMode" class="paper-mode-banner">
      <div class="paper-mode-text">
        <span class="paper-mode-title">组建新卷</span>
        <span class="paper-mode-desc">请选择分类，勾选题目后点击「确认组卷」</span>
      </div>
      <span class="paper-mode-cancel" @click="exitPaperBuilderMode">取消</span>
    </div>

    <h1>错题分类</h1>
    <div class="search-section">
      <van-search
        v-model="searchText"
        placeholder="搜索错题分类"
        @search="onSearch"
        show-action
        clearable
        class="category-search"
      >
        <template #left-icon><AppIcon name="search" size="18" /></template>
        <template #action>
          <button @click="onSearch">搜索</button>
        </template>
      </van-search>
    </div>

    <!-- 分类统计卡片 -->
    <div class="stats-section">
          <div class="stats-card">

      <div class="stat-item">
        <span class="stat-number">{{ totalQuestions }}</span>
        <span class="stat-label">总题数</span>
      </div>
      <div class="stat-item">
        <span class="stat-number">{{ totalCategories }}</span>
        <span class="stat-label">分类数</span>
      </div>
      <div class="stat-item">
        <span class="stat-number">{{ todayAdded }}</span>
        <span class="stat-label">今日新增</span>
      </div>
    </div>
    </div>

    <!-- 解析中提示卡片（对齐小程序） -->
    <div v-if="analyzingCount > 0" class="pending-card" @click="goToAnalyzing">
      <div class="pending-card-header">
        <div class="pending-card-left">
          <span class="pending-card-title">解析中</span>
          <span class="pending-card-count">· {{ analyzingCount }} 道题</span>
        </div>
        <span class="pending-card-arrow"><AppIcon name="arrow" size="18" /></span>
      </div>
      <div class="pending-indeterminate-bar">
        <div class="pending-indeterminate-fill"></div>
      </div>
      <span class="pending-card-hint">点击查看 AI 解析进度</span>
    </div>

    <!-- 解析失败：不会自己恢复，要用户去重试或删除 -->
    <div v-if="failedCount > 0" class="failed-card" @click="goToAnalyzing">
      <div class="pending-card-header">
        <div class="pending-card-left">
          <span class="failed-card-title">解析失败</span>
          <span class="pending-card-count">· {{ failedCount }} 道题</span>
        </div>
        <span class="pending-card-arrow"><AppIcon name="arrow" size="18" /></span>
      </div>
      <span class="pending-card-hint">点击查看并重试或删除</span>
    </div>

    <!-- 分类列表 -->
    <div class="categories-section">
      <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
        <van-list
          v-model:loading="loading"
          :finished="finished"
          finished-text="没有更多了"
          @load="onLoadMore"
        >
          <button type="button"
            v-for="category in filteredCategories"
            :key="category.id"
            class="category-card"
            @click="viewCategory(category)"
          >
            <div class="category-header">
              <div class="category-icon">
                <span class="category-mark">{{ category.mark }}</span>
              </div>
              <div class="category-info">
                <h3 class="category-title">{{ category.name }}</h3>
                <p class="category-description">{{ category.description }}</p>
              </div>
              <div class="category-count">
                <span class="count-number">{{ category.count }}</span>
                <span class="count-label">题</span>
              </div>
            </div>

            <div class="category-tags" v-if="category.tags && category.tags.length">
              <van-tag
                v-for="tag in category.tags.slice(0, 3)"
                :key="tag"
                size="mini"
                class="custom-tag"
              >
                {{ tag }}
              </van-tag>
              <span v-if="category.tags.length > 3" class="more-tags">
                +{{ category.tags.length - 3 }}
              </span>
            </div>

            <div class="category-footer">
              <span class="last-updated">
                更新于 {{ formatTime(category.lastUpdated) }}
              </span>
              <AppIcon name="arrow" size="18" />
            </div>
          </button>

          <!-- 空状态 -->
          <van-empty v-if="!loading && filteredCategories.length === 0"
                     description="暂无分类数据">
            <template #image><AppIcon name="search" size="48" /></template>
            <van-button type="primary" @click="$router.push('/homepage')">
              去拍照录入
            </van-button>
          </van-empty>
        </van-list>
      </van-pull-refresh>
    </div>



    <!-- 底部导航 -->
    <AppTabBar />
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import categoryAPI from '../api/category'
import { startPendingPoll, fetchPendingQuestions, splitPending } from '../utils/pendingQuestions'
import { categoryMark } from '../utils/categoryMark'
import AppTabBar from '../components/AppTabBar.vue'

export default {
  name: 'Categories',
  components: { AppTabBar },
  setup() {
    const router = useRouter()
    const route = useRoute()

    const isPaperBuilderMode = computed(() => route.query.mode === 'paper-builder')
    const exitPaperBuilderMode = () => {
      router.replace('/categories')
    }

    const searchText = ref('')
    const refreshing = ref(false)
    const loading = ref(false)
    const finished = ref(false)


    const categories = reactive([])
    const stats = reactive({
      totalQuestions: 0,
      totalCategories: 0,
      todayAdded: 0
    })
    const analyzingCount = ref(0)
    const failedCount = ref(0)
    let stopPendingPoll = null

    // 计算属性
    const filteredCategories = computed(() => {
      if (!searchText.value) return categories
      return categories.filter(cat =>
        cat.name.includes(searchText.value) ||
        cat.description.includes(searchText.value) ||
        (cat.tags && cat.tags.some(tag => tag.includes(searchText.value)))
      )
    })

    const totalQuestions = computed(() => stats.totalQuestions)
    const totalCategories = computed(() => stats.totalCategories)
    const todayAdded = computed(() => stats.todayAdded)

    // 搜索功能
    const onSearch = () => {
      // 搜索逻辑已通过计算属性实现
      console.log('搜索:', searchText.value)
    }

    // 刷新数据
    const onRefresh = async () => {
      refreshing.value = true
      try {
        await Promise.all([loadCategories(), loadStats(), loadPending()])
      } finally {
        refreshing.value = false
      }
    }

    // 加载更多 - 当前版本不需要分页，直接标记为完成
    const onLoadMore = async () => {
      if (finished.value) return

      loading.value = true
      try {
        // 当前版本一次性加载所有分类，无需分页
        finished.value = true
      } finally {
        loading.value = false
      }
    }

    const viewCategory = (category) => {
      // 检查是否是组卷模式
      const mode = route.query.mode
      if (mode === 'paper-builder') {
        // 组卷模式：跳转到分类详情页并自动开启编辑模式
        router.push({
          path: `/category/${category.id}`,
          query: { mode: 'paper-select' }
        })
      } else {
        // 正常模式：查看分类详情
        router.push(`/category/${category.id}`)
      }
    }

    // 格式化时间
    const formatTime = (timestamp) => {
      const date = new Date(timestamp)
      const now = new Date()
      const diff = now - date

      if (diff < 60000) return '刚刚'
      if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
      if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
      return `${Math.floor(diff / 86400000)}天前`
    }

        // 加载分类数据
    const loadCategories = async () => {
      try {
        console.log('开始调用分类API...')
        const response = await categoryAPI.getCategories()
        console.log('API响应:', response)

        if (response.success && response.data && response.data.data) {
          // 处理API返回的数据，转换为前端需要的格式
          const apiCategories = response.data.data.map(cat => ({
            id: cat.id,
            name: cat.name,
            description: cat.description || '暂无描述',
            mark: categoryMark(cat.name),
            color: cat.color || '#2459ff',
            count: cat.questionCount || 0,
            tags: (() => {
              if (!cat.tags) return []
              if (Array.isArray(cat.tags)) return cat.tags
              if (typeof cat.tags === 'string') return cat.tags.split(',').map(t => t.trim()).filter(Boolean)
              return []
            })(),
            lastUpdated: cat.updatedAt || cat.lastUpdated || cat.createdAt || Date.now()
          }))

          categories.splice(0, categories.length, ...apiCategories)
          console.log('成功加载分类数据:', apiCategories)
        } else {
          console.error('API返回格式错误:', response)
        }
      } catch (error) {
        console.error('加载分类失败:', error)
        // 不使用模拟数据，保持categories为空数组
        categories.splice(0, categories.length)
      }
    }

        // 加载统计数据
    const loadStats = async () => {
      try {
        console.log('开始调用统计API...')
        const response = await categoryAPI.getCategoryStats()
        console.log('统计API响应:', response)

        if (response.success && response.data && response.data.data) {
          const apiStats = {
            totalQuestions: response.data.data.totalQuestions || 0,
            totalCategories: response.data.data.totalCategories || 0,
            todayAdded: response.data.data.todayAdded || 0
          }
          Object.assign(stats, apiStats)
          console.log('成功加载统计数据:', apiStats)
        } else {
          console.error('统计API返回格式错误:', response)
        }
      } catch (error) {
        console.error('加载统计失败:', error)
        // 不使用模拟数据，保持统计数据为0
        Object.assign(stats, {
          totalQuestions: 0,
          totalCategories: 0,
          todayAdded: 0
        })
      }
    }

    const goToAnalyzing = () => {
      router.push('/analyzing')
    }

    const loadPending = async () => {
      try {
        const { analyzing, failed } = splitPending(await fetchPendingQuestions())
        analyzingCount.value = analyzing.length
        failedCount.value = failed.length
      } catch {
        analyzingCount.value = 0
        failedCount.value = 0
      }
    }

    // 组件挂载时加载数据
    onMounted(() => {
      loadCategories()
      loadStats()
      loadPending()
      stopPendingPoll = startPendingPoll((list) => {
        const prev = analyzingCount.value
        const { analyzing, failed } = splitPending(list)
        analyzingCount.value = analyzing.length
        failedCount.value = failed.length
        // 解析跑完（解析中归零）时，自动刷新分类与统计
        if (prev > 0 && analyzing.length === 0) {
          loadCategories()
          loadStats()
        }
      }, 5000)
    })

    onBeforeUnmount(() => {
      if (stopPendingPoll) stopPendingPoll()
    })

    return {
      searchText,
      refreshing,
      loading,
      finished,
      filteredCategories,
      totalQuestions,
      totalCategories,
      todayAdded,
      analyzingCount,
      failedCount,
      isPaperBuilderMode,
      exitPaperBuilderMode,
      onSearch,
      onRefresh,
      onLoadMore,
      viewCategory,
      formatTime,
      goToAnalyzing
    }
  }
}
</script>

<style scoped>
.categories-page { width: min(100%, var(--workspace)); margin: auto; padding: var(--section) var(--gutter); }
.search-section { margin-top: 20px; }
.category-search { padding: 0; border-radius: var(--r-md); border: var(--edge); }
.category-search :deep(.van-search__content) { background: none; align-items: center; }
.category-search :deep(.van-search__action) { padding: 0; color: var(--brand); }
.stats-card, .stat-item, .category-header, .category-footer, .pending-card-header, .paper-mode-banner { display: flex; align-items: center; }
.stats-card { margin: 20px 0 16px; gap: 20px; }
.stat-item { gap: 8px; color: var(--muted); font-size: var(--small); flex-direction: row-reverse; }
.stat-number { font-size: 18px; font-weight: 700; color: var(--ink); }
.category-card {
  width: 100%; display: block; text-align: left; font-weight: 400; line-height: 1.5; padding: 12px 16px;
  color: var(--ink); background: var(--paper); border-radius: 0; border-bottom: var(--edge);
}
.categories-section :deep(.van-list) { background: var(--paper); border: var(--edge); border-radius: var(--r-lg); overflow: hidden; }
.category-header { gap: 16px; }
.category-card { position: relative; }
.category-card:focus-visible { outline-offset: -3px; }
.category-card .category-count { padding-right: 24px; }
.category-footer svg { position: absolute; top: 50%; right: 12px; transform: translateY(-50%); }
.categories-section :deep(.van-list__finished-text) { background: var(--desk); }
.category-info { flex: 1; }
.category-description, .category-footer, .count-label, .more-tags { font-size: var(--caption); color: var(--muted); }
.category-title { font-size: 17px; }
.category-count { display: flex; align-items: baseline; gap: 4px; }
.count-number { font-size: 20px; font-weight: 700; }
.category-tags { margin: 8px 0 0 60px; }
.category-footer { margin: 4px 0 0 60px; justify-content: space-between; }
.pending-card, .failed-card, .paper-mode-banner { padding: 12px 16px; border-radius: var(--r-md); margin-bottom: 16px; background: var(--wash); color: var(--brand); }
.failed-card { color: var(--danger); background: var(--paper); border: 1px solid currentColor; }
.pending-card-header, .paper-mode-banner { justify-content: space-between; font-weight: 600; }
.pending-card-hint, .paper-mode-desc { display: block; font-size: var(--small); font-weight: 400; }
.paper-mode-cancel { flex: none; padding-left: 12px; }
@media (min-width: 740px) {
  .categories-page { display: grid; grid-template-columns: 1fr 1fr; align-items: center; }
  .categories-page > :not(h1, .search-section) { grid-column: 1/-1; }
  .search-section { margin-top: 0; }
  .categories-section :deep(.van-list) { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); column-gap: 0; }
  .category-card:nth-of-type(odd) { border-right: var(--edge); }
  .categories-section :deep(.van-list > :not(button)) { grid-column: 1/-1; }
}
</style>

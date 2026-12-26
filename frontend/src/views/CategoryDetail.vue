<template>
  <div class="category-detail-page">
    <!-- 顶部导航 -->
    <AppNavBar
      :title="categoryInfo.name"
      left-arrow
      @click-left="$router.back()"
      fixed
      placeholder
    >
      <template #right>
        <div class="nav-actions">
          <span
            v-if="editMode"
            class="nav-action"
            @click="toggleSelectAll"
          >
            {{ isAllSelected ? '取消全选' : '全选' }}
          </span>
          <span class="nav-action" @click="toggleEditMode">{{ editMode ? '完成' : '编辑' }}</span>
          <button class="icon-button" aria-label="分享分类" @click="shareCategory"><AppIcon name="share" size="20" /></button>
        </div>
      </template>
    </AppNavBar>

    <!-- 分类信息卡片 -->
    <div class="category-info-section">
      <div class="category-info-card sheet">
        <div class="info-header">
          <div class="category-icon">
            <span class="category-mark">{{ categoryInfo.mark }}</span>
          </div>
          <div class="info-details">
            <h2 class="category-name page-title">{{ categoryInfo.name }}</h2>
            <p class="category-desc">{{ categoryInfo.description }}</p>
            <div class="category-stats">
              <span class="stat">{{ questions.length }} 道题目</span>
              <span class="stat">正确率 {{ accuracy }}%</span>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <van-button v-if="!isPaperSelectMode" type="primary" size="small" @click="startPractice">
            开始练习
          </van-button>
          <van-button :type="isPaperSelectMode ? 'primary' : 'default'" size="small" @click="addToExam">
            {{ isPaperSelectMode ? '确认组卷' : '加入组卷' }}
          </van-button>
        </div>
        <div class="history-links">
          <span @click="$router.push('/report-list')">错因分析历史</span>
          <span @click="$router.push('/variant-list')">已保存变式题</span>
        </div>
      </div>
    </div>

    <!-- 筛选和排序 -->
    <div class="filter-section">
      <van-dropdown-menu>
        <van-dropdown-item v-model="sortBy" :options="sortOptions" />
        <van-dropdown-item v-model="filterBy" :options="filterOptions" />
        <van-dropdown-item v-model="knowledgePointFilter" :options="knowledgePointOptions" />
      </van-dropdown-menu>
      <div class="group-toggle">
        <span class="group-toggle-label">按知识点分组</span>
        <van-switch v-model="groupByKnowledgePoint" size="24px" />
      </div>
    </div>

    <!-- 知识点分组展示 -->
    <div v-if="groupByKnowledgePoint && knowledgePointGroups.length > 0" class="knowledge-points-section">
      <div v-for="group in knowledgePointGroups" :key="group.name" class="knowledge-point-group">
        <div class="group-header" @click="toggleGroup(group.name)">
          <AppIcon :name="group.expanded ? 'arrow-down' : 'arrow'" />
          <span class="group-title">{{ group.name }}</span>
          <span class="group-count">{{ group.questions.length }}题</span>
        </div>

        <div v-show="group.expanded" class="group-questions">
          <div
            v-for="question in group.questions"
            :key="question.id"
            class="question-card sheet"
            @click="editMode ? toggleSelection(question) : viewQuestion(question)"
          >
            <div class="question-top">
              <span class="q-index">第 {{ question.displayIndex }} 题</span>
              <van-button v-if="!editMode" size="mini" type="primary" plain class="ai-toggle-btn"
                          @click.stop="openExplain(question)">
                <AppIcon name="book" size="18" />错题讲解
              </van-button>
            </div>
            <!-- 题目内容 -->
            <div class="question-content">
              <!-- 题目图片 - 只在有有效图片URL时显示 -->
              <div v-if="question.imageUrl && question.imageUrl.trim() && !question.imageUrl.includes('placeholder')" class="question-image-container">
                <img
                  :src="resolveUploadUrl(question.imageUrl)"
                  alt="题目图片"
                  class="question-image"
                  @click.stop="previewImage(question.imageUrl)"
                  @error="onImageError"
                />
              </div>

              <!-- 识别的文字 -->
              <div class="question-text">
                <QuestionText :segments="question.displaySegments" />
              </div>

              <!-- 标签 -->
              <div class="question-tags" v-if="question.tags && question.tags.length">
                <van-tag
                  v-for="tag in question.tags"
                  :key="tag"
                  size="mini"
                  class="custom-tag"
                >
                  {{ tag }}
                </van-tag>
              </div>
            </div>

            <!-- 题目元信息 -->
            <div class="question-meta">
              <div class="meta-left">
                <span class="q-difficulty" :class="'diff-' + question.difficulty">{{ getDifficultyText(question.difficulty) }}</span>
                <span v-if="!question.paperReady" class="parse-flag">未解析</span>
                <span class="add-time">{{ formatTime(question.createdAt) }}</span>
                <span v-if="question.hasNote" class="note-flag"><AppIcon name="edit" size="16" /></span>
              </div>
              <div class="meta-right" v-if="editMode">
                <van-checkbox
                  v-model="question.selected"
                  @click.stop="toggleSelection(question)"
                />
              </div>
              <div class="meta-right" v-else>
                <button class="mark-btn text" :class="{ on: question.mastered }" @click.stop="toggleMastered(question)">
                  {{ question.mastered ? '已掌握' : '掌握' }}
                </button>
                <button class="mark-btn" :aria-label="question.favorite ? '取消收藏' : '收藏'" :class="{ on: question.favorite }" @click.stop="toggleFavorite(question)"><AppIcon name="star" :filled="!!question.favorite" size="20" /></button>
                <button class="mark-btn text" :class="{ on: question.pinned }" @click.stop="togglePin(question)">{{ question.pinned ? '已置顶' : '置顶' }}</button>
              </div>
            </div>
            <QuestionStudyTools
              :question="question"
              :edit-mode="editMode"
              @explain="openExplain"
              @mistake="openMistake"
              @variants="openVariants"
              @note="openNote"
              @help="openHelp"
            />
            <div v-if="question.showAI && !editMode" class="ai-box">
              <div class="ai-title">AI 标准答案与解析</div>
              <div class="ai-subtitle">标准答案：</div>
              <p class="ai-content" :class="{ 'detail-placeholder': question.aiPending && !question.hasAiAnswer }">
                {{ question.displayAiAnswer }}
              </p>
              <div class="ai-subtitle ai-subtitle-gap">智能解析：</div>
              <p class="ai-content" :class="{ 'detail-placeholder': question.aiPending && !question.hasAiAnalysis }">
                {{ question.displayAiAnalysis }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 题目列表 - 只在非分组模式下显示 -->
    <div v-if="!groupByKnowledgePoint || knowledgePointGroups.length === 0" class="questions-section">
      <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
        <van-list
          v-model:loading="loading"
          :finished="finished"
          @load="onLoadMore"
        >
          <div
            v-for="question in filteredQuestions"
            :key="question.id"
            class="question-card sheet"
            @click="editMode ? toggleSelection(question) : viewQuestion(question)"
          >
            <div class="question-top">
              <span class="q-index">第 {{ question.displayIndex }} 题</span>
              <van-button v-if="!editMode" size="mini" type="primary" plain class="ai-toggle-btn"
                          @click.stop="openExplain(question)">
                <AppIcon name="book" size="18" />错题讲解
              </van-button>
            </div>
            <!-- 题目内容 -->
            <div class="question-content">
              <!-- 题目图片 - 只在有有效图片URL时显示 -->
              <div v-if="question.imageUrl && question.imageUrl.trim() && !question.imageUrl.includes('placeholder')" class="question-image-container">
                <img
                  :src="resolveUploadUrl(question.imageUrl)"
                  alt="题目图片"
                  class="question-image"
                  @click.stop="previewImage(question.imageUrl)"
                  @error="onImageError"
                />
              </div>

              <!-- 识别的文字 -->
              <div class="question-text">
                <QuestionText :segments="question.displaySegments" />
              </div>

              <!-- 标签 -->
              <div class="question-tags" v-if="question.tags && question.tags.length">
                <van-tag
                  v-for="tag in question.tags"
                  :key="tag"
                  size="mini"
                  class="custom-tag"
                >
                  {{ tag }}
                </van-tag>
              </div>
            </div>

            <!-- 题目元信息 -->
            <div class="question-meta">
              <div class="meta-left">
                <span class="q-difficulty" :class="'diff-' + question.difficulty">{{ getDifficultyText(question.difficulty) }}</span>
                <span v-if="!question.paperReady" class="parse-flag">未解析</span>
                <span class="add-time">{{ formatTime(question.createdAt) }}</span>
                <span v-if="question.hasNote" class="note-flag"><AppIcon name="edit" size="16" /></span>
              </div>
              <div class="meta-right" v-if="editMode">
                <van-checkbox
                  v-model="question.selected"
                  @click.stop="toggleSelection(question)"
                />
              </div>
              <div class="meta-right" v-else>
                <button class="mark-btn text" :class="{ on: question.mastered }" @click.stop="toggleMastered(question)">
                  {{ question.mastered ? '已掌握' : '掌握' }}
                </button>
                <button class="mark-btn" :aria-label="question.favorite ? '取消收藏' : '收藏'" :class="{ on: question.favorite }" @click.stop="toggleFavorite(question)"><AppIcon name="star" :filled="!!question.favorite" size="20" /></button>
                <button class="mark-btn text" :class="{ on: question.pinned }" @click.stop="togglePin(question)">{{ question.pinned ? '已置顶' : '置顶' }}</button>
              </div>
            </div>
            <QuestionStudyTools
              :question="question"
              :edit-mode="editMode"
              @explain="openExplain"
              @mistake="openMistake"
              @variants="openVariants"
              @note="openNote"
              @help="openHelp"
            />
            <div v-if="question.showAI && !editMode" class="ai-box">
              <div class="ai-title">AI 标准答案与解析</div>
              <div class="ai-subtitle">标准答案：</div>
              <p class="ai-content" :class="{ 'detail-placeholder': question.aiPending && !question.hasAiAnswer }">
                {{ question.displayAiAnswer }}
              </p>
              <div class="ai-subtitle ai-subtitle-gap">智能解析：</div>
              <p class="ai-content" :class="{ 'detail-placeholder': question.aiPending && !question.hasAiAnalysis }">
                {{ question.displayAiAnalysis }}
              </p>
            </div>
          </div>

          <!-- 空状态 -->
          <van-empty
            v-if="!loading && filteredQuestions.length === 0"
            :description="filterBy === 'favorite' ? '还没有收藏的错题，点题目旁的星形图标即可收藏' : '该分类暂无题目'">
            <template #image><AppIcon name="book" size="48" /></template>
          </van-empty>
        </van-list>
      </van-pull-refresh>
    </div>

    <!-- 批量操作栏 -->
    <div v-if="editMode && selectedQuestions.length > 0" class="batch-actions">
      <div class="batch-info">
        已选择 {{ selectedQuestions.length }} 道题
      </div>
      <div class="batch-buttons">
        <van-button size="small" type="primary" @click="savePaper">保存为试卷</van-button>
        <van-button v-if="!isPaperSelectMode" size="small" @click="batchMistake">深度分析</van-button>
        <van-button v-if="!isPaperSelectMode" size="small" @click="batchVariants">变式题</van-button>
        <van-button size="small" type="danger" @click="batchDelete">删除</van-button>
      </div>
    </div>

    <!-- 题目详情弹窗（对齐小程序） -->
    <van-popup v-model:show="showDetailModal" position="bottom" round :style="{ height: '75%' }">
      <div v-if="detailQuestion" class="detail-modal">
        <div class="detail-modal-header">
          <span class="detail-modal-title">题目 #{{ detailQuestion.displayIndex }}</span>
          <button class="icon-button" aria-label="关闭" @click="showDetailModal = false"><AppIcon name="cross" size="20" /></button>
        </div>
        <div class="detail-modal-body">
          <img
            v-if="detailQuestion.imageUrl"
            :src="resolveUploadUrl(detailQuestion.imageUrl)"
            class="detail-img"
            alt="题目图片"
            @click="previewImage(detailQuestion.imageUrl)"
          />
          <div class="detail-section">
            <div class="detail-section-title">题目内容</div>
            <div
              v-for="(para, idx) in detailQuestion.contentParas"
              :key="idx"
              class="detail-para"
            >
              <span v-if="para.sub" class="detail-para-label">（{{ para.label }}）</span>
              <QuestionText :text="para.text" preformatted class="detail-section-body" />
            </div>
          </div>
          <div class="detail-section detail-section-ai">
            <div class="detail-section-title">AI 答案</div>
            <p
              class="detail-section-body"
              :class="{ 'detail-placeholder': detailQuestion.aiPending && !detailQuestion.hasAiAnswer }"
            >
              {{ detailQuestion.aiAnswer }}
            </p>
          </div>
          <div class="detail-section detail-section-ai">
            <div class="detail-section-title">AI 解析</div>
            <p
              class="detail-section-body"
              :class="{ 'detail-placeholder': detailQuestion.aiPending && !detailQuestion.hasAiAnalysis }"
            >
              {{ detailQuestion.aiAnalysis }}
            </p>
          </div>
          <div class="detail-section">
            <div class="detail-section-title">批注与笔记</div>
            <p class="detail-section-body">{{ detailQuestion.noteContent || '还没有笔记' }}</p>
            <van-button size="small" plain type="primary" @click="openNote(detailQuestion)">编辑笔记</van-button>
          </div>
          <div v-if="detailQuestion.tags?.length" class="detail-section">
            <div class="detail-section-title">标签</div>
            <van-tag v-for="tag in detailQuestion.tags" :key="tag" size="mini" class="custom-tag">{{ tag }}</van-tag>
          </div>
          <div class="detail-section">
            <div class="detail-section-title">添加时间</div>
            <p class="detail-section-body">{{ detailQuestion.formattedDate }}</p>
          </div>
        </div>
        <div class="detail-modal-footer">
          <van-button type="primary" block @click="openExplain(detailQuestion)">错题讲解</van-button>
          <van-button block class="ghost-btn" @click="openAIChat(detailQuestion)">问对话助手</van-button>
          <van-button block class="ghost-btn" @click="openMistake(detailQuestion)">错因分析</van-button>
          <van-button block class="ghost-btn" @click="openVariants(detailQuestion)">变式题</van-button>
          <van-button block class="ghost-btn" @click="openHelp(detailQuestion)">发到互助答疑</van-button>
        </div>
      </div>
    </van-popup>

    <van-popup v-model:show="showNoteModal" position="bottom" round :style="{ height: '46%' }">
      <div class="note-modal">
        <div class="detail-modal-header">
          <span class="detail-modal-title">错题批注与笔记</span>
          <button class="icon-button" aria-label="关闭" @click="showNoteModal = false"><AppIcon name="cross" size="20" /></button>
        </div>
        <textarea v-model="noteDraft" class="note-input" maxlength="2000" placeholder="写下这道题的错因、思路或提醒…"></textarea>
        <van-button type="primary" block @click="saveNote">保存笔记</van-button>
      </div>
    </van-popup>


  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showDialog, showConfirmDialog, ImagePreview, Dialog } from 'vant'
import categoryAPI from '../api/category'
import paperAPI from '../api/paper'
import { apiClient, resolveUploadUrl } from '../api/config'
import {
  formatQuestionText,
  getQuestionSegments,
  parseQuestionParas,
  buildAiDisplayText,
  isPendingQuestion,
  canAddToPaper,
  partitionPaperQuestions
} from '../utils/questionFormat'
import QuestionText from '../components/QuestionText.vue'
import QuestionStudyTools from '../components/QuestionStudyTools.vue'
import studyAPI from '../api/study'
import { categoryMark } from '../utils/categoryMark'

export default {
  name: 'CategoryDetail',
  components: { QuestionText, QuestionStudyTools },
  setup() {
    const route = useRoute()
    const router = useRouter()

    const categoryId = route.params.id
    const refreshing = ref(false)
    const loading = ref(false)
    const finished = ref(false)
    const sortBy = ref('latest')
    const filterBy = ref('all')
    const knowledgePointFilter = ref('all')
    const groupByKnowledgePoint = ref(true)
    const expandedGroups = reactive(new Set())
    const editMode = ref(false)
    const isAllSelected = computed(() => questions.length > 0 && questions.every(q => q.selected))
    const isPaperSelectMode = computed(() => route.query.mode === 'paper-select')
    const showDetailModal = ref(false)
    const detailQuestion = ref(null)
    const showNoteModal = ref(false)
    const noteDraft = ref('')
    const noteQuestionId = ref(null)


    const categoryInfo = reactive({
      id: '',
      name: '',
      description: '',
      mark: '题',
      color: '#1976d2'
    })

    const questions = reactive([])

    // 排序选项
    const sortOptions = [
      { text: '最新添加', value: 'latest' },
      { text: '最早添加', value: 'earliest' },
      { text: '置信度高', value: 'confidence' },
      { text: '难度高', value: 'difficulty' }
    ]

    // 筛选选项
    const filterOptions = [
      { text: '全部', value: 'all' },
      { text: '收藏', value: 'favorite' },
      { text: '未掌握', value: 'unmastered' },
      { text: '已掌握', value: 'mastered' },
      { text: '简单', value: 'easy' },
      { text: '中等', value: 'medium' },
      { text: '困难', value: 'hard' }
    ]

    // 知识点筛选选项（动态生成）
    const knowledgePointOptions = computed(() => {
      const knowledgePoints = new Set()
      questions.forEach(question => {
        if (question.tags && question.tags.length > 0) {
          question.tags.forEach(tag => knowledgePoints.add(tag))
        }
      })

      const options = [{ text: '全部知识点', value: 'all' }]
      Array.from(knowledgePoints).forEach(point => {
        options.push({ text: point, value: point })
      })
      return options
    })

    // 计算属性
    const filteredQuestions = computed(() => {
      let filtered = [...questions]

      // 筛选
      if (filterBy.value === 'favorite') {
        filtered = filtered.filter(q => q.favorite)
      } else if (filterBy.value === 'mastered') {
        filtered = filtered.filter(q => q.mastered)
      } else if (filterBy.value === 'unmastered') {
        filtered = filtered.filter(q => !q.mastered)
      } else if (filterBy.value !== 'all') {
        filtered = filtered.filter(q => q.difficulty === filterBy.value)
      }

      // 知识点筛选
      if (knowledgePointFilter.value !== 'all') {
        filtered = filtered.filter(q =>
          q.tags && q.tags.includes(knowledgePointFilter.value)
        )
      }

      // 排序
      switch (sortBy.value) {
        case 'latest':
          filtered.sort((a, b) => b.createdAt - a.createdAt)
          break
        case 'earliest':
          filtered.sort((a, b) => a.createdAt - b.createdAt)
          break
        case 'confidence':
          filtered.sort((a, b) => b.confidence - a.confidence)
          break
        case 'difficulty':
          const difficultyOrder = { 'hard': 3, 'medium': 2, 'easy': 1 }
          filtered.sort((a, b) => difficultyOrder[b.difficulty] - difficultyOrder[a.difficulty])
          break
      }

      filtered.sort((a, b) => Number(!!b.pinned) - Number(!!a.pinned))

      return filtered
    })

    // 知识点分组
    const knowledgePointGroups = computed(() => {
      if (!groupByKnowledgePoint.value) return []

      const groups = new Map()
      const filtered = filteredQuestions.value

      filtered.forEach(question => {
        let knowledgePoints = []

        // 从标签中提取知识点
        if (question.tags && question.tags.length > 0) {
          knowledgePoints = question.tags
        } else {
          // 如果没有标签，尝试从题目内容中智能提取知识点
          knowledgePoints = extractKnowledgePointsFromContent(question.recognizedText)
        }

        // 如果仍然没有知识点，归类到"其他"
        if (knowledgePoints.length === 0) {
          knowledgePoints = ['其他']
        }

        // 为每个知识点创建分组
        knowledgePoints.forEach(point => {
          if (!groups.has(point)) {
            groups.set(point, {
              name: point,
              questions: [],
              expanded: expandedGroups.has(point)
            })
          }
          groups.get(point).questions.push(question)
        })
      })

      // 转换为数组并排序
      const result = Array.from(groups.values())
      result.sort((a, b) => b.questions.length - a.questions.length) // 按题目数量排序

      // 确保所有分组都有正确的展开状态
      result.forEach(group => {
        group.expanded = expandedGroups.has(group.name)
      })

      // 默认展开前3个分组（如果还没有任何展开的分组）
      if (expandedGroups.size === 0) {
        result.slice(0, 3).forEach(group => {
          expandedGroups.add(group.name)
          group.expanded = true
        })
      }

      return result
    })

    const selectedQuestions = computed(() => {
      return questions.filter(q => q.selected)
    })

    const accuracy = computed(() => {
      if (questions.length === 0) return 0
      const correctCount = questions.filter(q => q.isCorrect).length
      return Math.round((correctCount / questions.length) * 100)
    })

    // 获取难度文本
    const getDifficultyText = (difficulty) => {
      const difficultyMap = {
        'easy': '简单',
        'medium': '中等',
        'hard': '困难'
      }
      return difficultyMap[difficulty] || '未知'
    }

    // 格式化时间
    const formatTime = (timestamp) => {
      const date = new Date(timestamp)
      return date.toLocaleDateString() + ' ' + date.toLocaleTimeString().slice(0, 5)
    }

    // 刷新数据
    const onRefresh = async () => {
      refreshing.value = true
      try {
        await loadCategoryInfo()
        await loadQuestions()
      } finally {
        refreshing.value = false
      }
    }

    // 加载更多
    const onLoadMore = async () => {
      if (finished.value) return

      loading.value = true
      try {
        await new Promise(resolve => setTimeout(resolve, 1000))
        finished.value = true
      } finally {
        loading.value = false
      }
    }

    const buildDetailQuestion = (question, index) => {
      const pending = isPendingQuestion(question)
      const paperReady = canAddToPaper(question)
      const hasAiAnswer = !!(question.sourceAiAnswer || (question.aiAnswer && question.aiAnswer.trim() && question.aiAnswer !== '待补充'))
      const hasAiAnalysis = !!(question.sourceAiAnalysis || (question.aiAnalysis && question.aiAnalysis.trim() && question.aiAnalysis !== 'AI暂未给出解析'))
      const rawContent = question.recognizedText || question.content || '暂无内容'
      const formattedContent = formatQuestionText(rawContent)
      const contentParas = parseQuestionParas(formattedContent)
      return {
        ...question,
        displayIndex: index + 1,
        content: formattedContent,
        displayContent: formattedContent,
        displaySegments: getQuestionSegments(rawContent),
        contentParas: contentParas.length ? contentParas : [{ label: '', text: formattedContent, sub: false }],
        hasAiAnswer,
        hasAiAnalysis,
        aiPending: pending,
        displayAiAnswer: buildAiDisplayText(
          question.aiAnswer,
          pending,
          hasAiAnalysis ? '见下方解析' : '暂无 AI 答案',
          'AI 答案生成中…'
        ),
        displayAiAnalysis: buildAiDisplayText(
          question.aiAnalysis,
          pending,
          '暂无 AI 解析',
          'AI 解析生成中…'
        ),
        aiAnswer: buildAiDisplayText(
          question.aiAnswer,
          pending,
          hasAiAnalysis ? '见下方解析' : '暂无 AI 答案',
          'AI 答案生成中…'
        ),
        aiAnalysis: buildAiDisplayText(
          question.aiAnalysis,
          pending,
          '暂无 AI 解析',
          'AI 解析生成中…'
        ),
        formattedDate: formatTime(question.createdAt),
        paperReady,
        sourceAiAnswer: question.sourceAiAnswer || question.aiAnswer || '',
        sourceAiAnalysis: question.sourceAiAnalysis || question.aiAnalysis || ''
      }
    }

    // 查看题目详情（打开时拉取最新数据，确保 AI 答案/解析是最新的）
    const viewQuestion = async (question) => {
      const idx = questions.findIndex(q => q.id === question.id)
      detailQuestion.value = buildDetailQuestion(question, idx >= 0 ? idx : 0)
      showDetailModal.value = true

      try {
        const res = await apiClient.get(`/questions/${question.id}`)
        const fresh = res.data?.data
        if (fresh && showDetailModal.value && detailQuestion.value?.id === question.id) {
          const merged = {
            ...question,
            aiAnswer: fresh.aiAnswer || question.aiAnswer,
            aiAnalysis: fresh.aiAnalysis || question.aiAnalysis,
            aiStatus: fresh.aiStatus || question.aiStatus,
            tags: Array.isArray(fresh.tags) && fresh.tags.length ? fresh.tags : question.tags,
            difficulty: fresh.difficulty || question.difficulty
          }
          detailQuestion.value = buildDetailQuestion(merged, idx >= 0 ? idx : 0)
          // 同步更新列表中的题目，便于卡片内 AI 区域刷新
          if (idx >= 0) {
            questions[idx] = { ...questions[idx], ...merged }
          }
        }
      } catch (e) {
        // 忽略，沿用已有数据
      }
    }

    const openAIChat = (question) => {
      const content = question.content || question.recognizedText || question.displayContent || ''
      showDetailModal.value = false
      router.push({
        path: '/ai-chat',
        query: { context: encodeURIComponent(content) }
      })
    }

    const openMistake = async (question) => {
      if (!question?.id) return
      showDetailModal.value = false
      try {
        showToast('正在做错因分析…')
        const res = await studyAPI.generateDeepMistakeReport([question.id])
        router.push('/mistake-report/' + res.data.id)
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '生成失败' })
      }
    }

    const openVariants = (question) => {
      showDetailModal.value = false
      if (!question?.id) return
      router.push({ path: '/variants', query: { ids: String(question.id) } })
    }

    const openHelp = (question) => {
      showDetailModal.value = false
      if (!question) return
      router.push({
        path: '/community/help',
        query: {
          title: (question.category || '错题') + '互助',
          snippet: (question.content || '').slice(0, 120),
          questionId: question.id
        }
      })
    }

    const toggleShowAI = (question) => {
      question.showAI = !question.showAI
    }

    const previewImage = (imageUrl) => {
      ImagePreview([resolveUploadUrl(imageUrl)])
    }

    // 图片加载错误处理
    const onImageError = (event) => {
      console.log('图片加载失败:', event.target.src)
      // 隐藏失败的图片容器
      event.target.parentElement.style.display = 'none'
    }

    // 从题目内容中智能提取知识点
    const extractKnowledgePointsFromContent = (content) => {
      if (!content) return []

      const knowledgePointKeywords = {
        '函数': ['函数', 'f(x)', 'y='],
        '圆锥曲线': ['抛物线', '椭圆', '双曲线', '圆', '焦点', '顶点'],
        '三角函数': ['sin', 'cos', 'tan', '正弦', '余弦', '正切'],
        '数列': ['数列', '等差', '等比', 'a_n', 'an'],
        '导数': ['导数', '导函数', '切线', '极值', '最值'],
        '概率': ['概率', '随机', '分布', '期望', '方差'],
        '立体几何': ['立体', '几何体', '体积', '表面积', '空间'],
        '平面几何': ['三角形', '四边形', '圆形', '角度', '面积']
      }

      const extractedPoints = []
      Object.entries(knowledgePointKeywords).forEach(([point, keywords]) => {
        if (keywords.some(keyword => content.includes(keyword))) {
          extractedPoints.push(point)
        }
      })

      return extractedPoints
    }

    // 切换分组展开/收缩
    const toggleGroup = (groupName) => {
      console.log('toggleGroup called:', groupName)

      if (expandedGroups.has(groupName)) {
        expandedGroups.delete(groupName)
      } else {
        expandedGroups.add(groupName)
      }

      console.log('expandedGroups after toggle:', Array.from(expandedGroups))

      // 强制更新响应式数据
      knowledgePointGroups.value.forEach(group => {
        if (group.name === groupName) {
          group.expanded = expandedGroups.has(groupName)
        }
      })
    }

    // 切换选择
    const toggleSelection = (question) => {
      if (isPaperSelectMode.value && !question.paperReady && !question.selected) {
        showToast('未解析完成的题目不能加入组卷')
        return
      }
      question.selected = !question.selected
    }

    const toggleEditMode = () => {
      editMode.value = !editMode.value
      if (!editMode.value) {
        questions.forEach(q => (q.selected = false))
      }
    }

    const toggleSelectAll = () => {
      const target = !isAllSelected.value
      questions.forEach(q => {
        if (isPaperSelectMode.value && !q.paperReady) {
          q.selected = false
          return
        }
        q.selected = target
      })
    }
    // 开始练习
    const startPractice = () => {
      if (questions.length === 0) {
        showToast('该分类暂无题目')
        return
      }
      router.push({ path: '/practice', query: { categoryId } })
    }

    // 加入组卷
    const addToExam = () => {
      const { ready, blocked } = partitionPaperQuestions(selectedQuestions.value)
      if (!ready.length) {
        showToast(blocked.length ? '未解析完成的题目不能加入组卷' : '请先选择题目')
        return
      }
      if (blocked.length) {
        showToast(`已跳过 ${blocked.length} 道未解析完成的题`)
      }

      // 组卷选题模式：确认组卷 → 直接保存为试卷（对齐小程序一步式确认）
      if (isPaperSelectMode.value) {
        savePaper(ready)
        return
      }

      // 把选中题目的完整数据写入 sessionStorage，由 PaperBuilder 读取合并
      const incoming = ready.map(q => ({
        id: q.id,
        content: q.recognizedText || q.content || '',
        answer: q.sourceAiAnswer || q.aiAnswer || '待补充',
        analysis: q.sourceAiAnalysis || q.aiAnalysis || 'AI暂未给出解析',
        aiStatus: q.aiStatus || '',
        aiAnswer: q.sourceAiAnswer || q.aiAnswer || '',
        aiAnalysis: q.sourceAiAnalysis || q.aiAnalysis || '',
        categoryId: categoryId,
        categoryName: categoryInfo.name,
        difficulty: q.difficulty || 'medium',
        tags: q.tags || []
      }))
      const existing = JSON.parse(sessionStorage.getItem('pendingPaperQuestions') || '[]')
      const merged = [...existing]
      incoming.forEach(q => {
        if (!merged.find(e => e.id === q.id)) merged.push(q)
      })
      sessionStorage.setItem('pendingPaperQuestions', JSON.stringify(merged))

      // 退出编辑模式后跳转
      editMode.value = false
      questions.forEach(q => (q.selected = false))
      showToast({ message: `已加入组卷 ${merged.length} 道`, type: 'success' })
      setTimeout(() => router.push('/paper-builder'), 800)
    }

    // 批量加入组卷
    const batchAddToExam = () => {
      addToExam()
    }

    // 批量删除
    const batchDelete = async () => {
      try {
        await showConfirmDialog({
          title: '确认删除',
          message: `确定要删除选中的 ${selectedQuestions.value.length} 道题目吗？`,
        })

        const selectedIds = selectedQuestions.value.map(q => q.id)
        const response = await categoryAPI.batchDeleteQuestions(selectedIds)
        if (!response.success) {
          showToast(response.message || '删除失败')
          return
        }
        questions.splice(0, questions.length, ...questions.filter(q => !selectedIds.includes(q.id)))

        showToast({ message: '删除成功', type: 'success' })
      } catch (error) {
        // 用户取消删除
      }
    }

    // 保存为试卷
    const savePaper = (picked) => {
      const source = picked || selectedQuestions.value
      const { ready, blocked } = partitionPaperQuestions(source)
      if (!ready.length) {
        showToast(blocked.length ? '未解析完成的题目不能加入组卷' : '请先选择题目')
        return
      }
      if (blocked.length) {
        showToast(`已跳过 ${blocked.length} 道未解析完成的题`)
      }

      console.log('===== savePaper 开始执行 =====')
      console.log('ready questions:', ready.length)

      // 创建输入框元素
      let inputValue = ''

      console.log('准备调用 showConfirmDialog...')

      try {
        const dialog = showConfirmDialog({
        title: '保存试卷',
        message: `
          <div style="text-align: left; padding: 20px 0;">
            <div style="margin-bottom: 8px; color: var(--muted); font-size: 14px;">请输入试卷名称</div>
            <input
              id="paper-title-input"
              type="text"
              value="数学练习卷"
              placeholder="例如：数学第一次月考"
              style="
                width: 100%;
                padding: 12px;
                border: var(--edge);
                border-radius: 8px;
                font-size: 14px;
                background: rgba(255, 255, 255, 0.05);
                color: var(--ink);

                box-sizing: border-box;
              "
            />
          </div>
        `,
        allowHtml: true,
        confirmButtonText: '保存',
        cancelButtonText: '取消',
        className: 'save-paper-dialog',
        beforeClose: (action) => {
          if (action === 'confirm') {
            const input = document.getElementById('paper-title-input')
            inputValue = input ? input.value : ''
            console.log('beforeClose - 获取到的值:', inputValue)
          }
          return true
        }
      })

      // 等待 DOM 渲染完成后聚焦输入框
      setTimeout(() => {
        const input = document.getElementById('paper-title-input')
        if (input) {
          input.focus()
          input.select()
        }
      }, 100)

      dialog.then(async () => {
        // 用户点击确定
        if (!inputValue || !inputValue.trim()) {
          showToast('请输入试卷名称')
          return
        }

        // 保存试卷（云端优先，失败回退本地）
        try {
          const { localOnly } = await paperAPI.savePaper(
            ready.map(q => ({
              id: q.id,
              content: q.recognizedText || q.content,
              answer: q.sourceAiAnswer || q.aiAnswer || '待补充',
              analysis: q.sourceAiAnalysis || q.aiAnalysis || 'AI暂未给出解析',
              aiStatus: q.aiStatus || '',
              aiAnswer: q.sourceAiAnswer || q.aiAnswer || '',
              aiAnalysis: q.sourceAiAnalysis || q.aiAnalysis || '',
              categoryId: categoryId,
              categoryName: categoryInfo.name,
              tags: q.tags || [],
              difficulty: q.difficulty
            })),
            inputValue.trim()
          )
          showToast({ message: localOnly ? '已本地保存' : '试卷保存成功', type: 'success' })
        } catch (e) {
          showToast(e.response?.data?.message || e.message || '保存失败')
          return
        }

        // 根据模式决定是否跳转
        if (isPaperSelectMode.value) {
          // 从"组建新卷"进来的，跳转回组卷页面
          setTimeout(() => {
            console.log('跳转到组卷页面')
            router.push('/paper-builder')
          }, 800)
        } else {
          // 正常浏览分类的，提示可以到组卷页面查看
          setTimeout(() => {
            showToast('可到组卷页面查看试卷')
            // 取消选中状态
            questions.forEach(q => q.selected = false)
            // 退出编辑模式
            editMode.value = false
          }, 800)
        }

      }).catch((error) => {
        // 用户点击取消
        console.log('用户点击了取消按钮或发生错误:', error)
      })

      console.log('showConfirmDialog 调用完成')

      } catch (error) {
        console.error('showConfirmDialog 调用失败:', error)
        showToast('弹窗显示失败：' + error.message)
      }
    }

    // 分享分类
    const shareCategory = async () => {
      const url = window.location.href
      const text = `我在智卷错题通整理了「${categoryInfo.name}」${questions.length} 道错题`
      try {
        if (navigator.share) {
          await navigator.share({ title: categoryInfo.name, text, url })
          return
        }
        await navigator.clipboard.writeText(text + '\n' + url)
        showToast({ type: 'success', message: '链接已复制，可以发给同学' })
      } catch (e) {
        if (e?.name === 'AbortError') return
        try {
          await navigator.clipboard.writeText(url)
          showToast({ type: 'success', message: '链接已复制' })
        } catch {
          showToast({ type: 'fail', message: '分享失败' })
        }
      }
    }

    // 加载分类信息
    const loadCategoryInfo = async () => {
      try {
        const response = await categoryAPI.getCategoryDetail(categoryId)
        if (response.success && response.data && response.data.data) {
          const category = response.data.data
          Object.assign(categoryInfo, {
            id: category.id,
            name: category.name || '未知分类',
            description: category.description || '暂无描述',
            mark: categoryMark(category.name),
            color: category.color || '#2459ff'
          })
        } else {
          showToast('获取分类信息失败')
        }
      } catch (error) {
        console.error('加载分类信息失败:', error)
        showToast('加载分类信息失败')
      }
    }

    // 加载题目列表
    const loadQuestions = async () => {
      try {
        console.log('开始加载分类题目，categoryId:', categoryId)
        // 调用API获取特定分类的题目
        const response = await categoryAPI.getCategoryQuestions(categoryId)
        console.log('题目API响应:', response)

        if (response.success && response.data && response.data.data) {
          const apiQuestions = response.data.data.map((question, index) => {
            const base = {
              id: question.id,
              recognizedText: question.content || question.recognizedText || '暂无内容',
              content: question.content || question.recognizedText || '暂无内容',
              imageUrl: question.imageUrl || '',
              aiAnswer: question.aiAnswer || '待补充',
              aiAnalysis: question.aiAnalysis || 'AI暂未给出解析',
              tags: (() => {
                if (!question.tags) return []
                if (typeof question.tags === 'string') {
                  return question.tags.split(',').filter(tag => tag.trim())
                }
                if (Array.isArray(question.tags)) return question.tags
                return []
              })(),
              difficulty: question.difficulty || 'medium',
              confidence: question.aiConfidence || 0.85,
              createdAt: new Date(question.createdAt).getTime(),
              isCorrect: question.isCorrect || false,
              selected: false,
              showAI: false,
              favorite: false,
              pinned: false,
              mastered: false,
              hasNote: false,
              noteContent: '',
              aiStatus: question.aiStatus || '',
              sourceAiAnswer: question.aiAnswer || '',
              sourceAiAnalysis: question.aiAnalysis || '',
              paperReady: canAddToPaper(question)
            }
            return buildDetailQuestion(base, index)
          })

          questions.splice(0, questions.length, ...apiQuestions)
          await applyMarksAndNotes()
          console.log('成功加载题目数据:', apiQuestions)
        } else {
          console.log('该分类暂无题目，响应:', response)
          questions.splice(0, questions.length) // 清空数组
        }
      } catch (error) {
        console.error('加载题目失败:', error)
        showToast('加载题目失败')
        questions.splice(0, questions.length) // 清空数组
      }
    }

    const applyMarksAndNotes = async () => {
      const ids = questions.map(q => q.id).filter(Boolean)
      if (!ids.length) return
      try {
        const [marksRes, notesRes] = await Promise.all([
          studyAPI.listMarks(ids),
          studyAPI.listNotes(ids)
        ])
        const marks = marksRes.data || []
        const notes = notesRes.data || []
        const markMap = {}
        marks.forEach(m => { markMap[m.questionId] = m })
        const noteMap = {}
        notes.forEach(n => { noteMap[n.questionId] = n.content || '' })
        questions.forEach(q => {
          const m = markMap[q.id]
          q.favorite = !!m?.favorite
          q.pinned = !!m?.pinned
          q.mastered = !!m?.mastered
          q.noteContent = noteMap[q.id] || ''
          q.hasNote = !!q.noteContent.trim()
        })
      } catch (e) {
        console.warn('加载收藏/笔记失败', e)
      }
    }

    const applyMark = async (question, field, value) => {
      question[field] = value
      try {
        await studyAPI.updateMark({ questionId: question.id, [field]: value })
      } catch (e) {
        question[field] = !value
        showToast({ type: 'fail', message: e.response?.data?.message || '操作失败' })
      }
    }

    const toggleFavorite = (question) => applyMark(question, 'favorite', !question.favorite)
    const togglePin = (question) => applyMark(question, 'pinned', !question.pinned)

    const openNote = (question) => {
      noteQuestionId.value = question.id
      noteDraft.value = question.noteContent || ''
      showNoteModal.value = true
    }

    const saveNote = async () => {
      const id = noteQuestionId.value
      if (!id) return
      try {
        await studyAPI.saveNote(id, noteDraft.value)
        const q = questions.find(item => item.id === id)
        if (q) {
          q.noteContent = noteDraft.value
          q.hasNote = !!noteDraft.value.trim()
        }
        if (detailQuestion.value?.id === id) {
          detailQuestion.value.noteContent = noteDraft.value
          detailQuestion.value.hasNote = !!noteDraft.value.trim()
        }
        showNoteModal.value = false
        showToast({ type: 'success', message: '笔记已保存' })
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '保存失败' })
      }
    }

    // 错因深度分析：多道题合成一份报告
    const batchMistake = async () => {
      const selected = selectedQuestions.value
      if (!selected.length) {
        showToast('请先勾选至少 1 道题')
        return
      }
      try {
        showToast('正在做深度分析…')
        const res = await studyAPI.generateDeepMistakeReport(selected.map(q => q.id))
        router.push('/mistake-report/' + res.data.id)
      } catch (e) {
        showToast({ type: 'fail', message: e.response?.data?.message || '生成失败' })
      }
    }

    const toggleMastered = (question) => applyMark(question, 'mastered', !question.mastered)

    const openExplain = (question) => {
      showDetailModal.value = false
      router.push('/explain/' + question.id)
    }

    const batchVariants = () => {
      const ids = selectedQuestions.value.map(q => q.id)
      if (!ids.length) {
        showToast('请先勾选至少 1 道题')
        return
      }
      router.push({ path: '/variants', query: { ids: ids.join(',') } })
    }

    // 组件挂载时加载数据
    onMounted(() => {
      loadCategoryInfo()
      loadQuestions()

      // 检查是否是组卷选题模式
      if (route.query.mode === 'paper-select') {
        editMode.value = true
      }
    })

    return {
      categoryInfo,
      questions,
      filteredQuestions,
      selectedQuestions,
      accuracy,
      refreshing,
      loading,
      finished,
      sortBy,
      filterBy,
      knowledgePointFilter,
      groupByKnowledgePoint,
      sortOptions,
      filterOptions,
      knowledgePointOptions,
      knowledgePointGroups,
      editMode,
      isAllSelected,
      getDifficultyText,
      formatTime,
      onRefresh,
      onLoadMore,
      viewQuestion,
      resolveUploadUrl,
      previewImage,
      onImageError,
      toggleSelection,
      toggleEditMode,
      toggleSelectAll,
      toggleGroup,
      startPractice,
      addToExam,
      batchAddToExam,
      batchDelete,
      shareCategory,
      isPaperSelectMode,
      savePaper,
      showDetailModal,
      detailQuestion,
      openAIChat,
      openMistake,
      openVariants,
      openHelp,
      toggleShowAI,
      toggleFavorite,
      togglePin,
      toggleMastered,
      openExplain,
      openNote,
      saveNote,
      showNoteModal,
      noteDraft,
      batchMistake,
      batchVariants
    }
  }
}
</script>

<style scoped>
.category-detail-page { padding: 0 var(--gutter) 32px; }
.category-detail-page:has(.batch-actions) { padding-bottom: calc(156px + var(--safe)); }
.nav-actions, .info-header, .action-buttons, .history-links, .group-header, .group-toggle, .question-meta,
.meta-left, .meta-right, .batch-buttons, .detail-modal-header { display: flex; align-items: center; gap: 8px; }
.nav-actions { gap: 4px; margin-right: -12px; }
.nav-action { min-width: var(--target); font-size: var(--small); }
.category-info-card { margin: 16px 0; padding: 16px 16px 0; }
.info-header { gap: 16px; }
.category-name { font-size: 22px; }
.category-desc, .category-stats { color: var(--muted); font-size: var(--small); }
.stat + .stat { margin-left: 16px; }
.action-buttons { margin-top: 16px; }
.action-buttons > *, .history-links > * { flex: 1; }
.history-links { font-size: var(--small); color: var(--brand); }
.filter-section { border-radius: var(--r-lg); border: var(--edge); background: var(--paper); }
.filter-section :deep(.van-dropdown-menu__bar) { border-radius: var(--r-lg); }
.group-toggle { justify-content: space-between; padding: 12px 16px; border-top: var(--edge); font-size: var(--small); }
.group-header { margin-top: 12px; font-size: 16px; font-weight: 700; }
.group-count { margin-left: auto; font-size: var(--small); color: var(--muted); }
.questions-section { margin-top: 16px; }
.question-card { padding: 16px; margin-bottom: 12px; }
.question-image, .detail-img { max-height: 320px; object-fit: contain; }
.question-tags { margin-block: 8px; }
.question-meta, .meta-left, .batch-buttons { flex-wrap: wrap; }
.question-meta { justify-content: space-between; gap: 4px; margin-top: 8px; border-bottom: var(--edge); padding-bottom: 8px; }
.meta-left { font-size: var(--caption); color: var(--muted); }
.parse-flag { color: var(--danger); }
.mark-btn { padding: 0 8px; color: var(--muted); font-size: var(--small); }
.mark-btn.on { background: var(--wash); color: var(--brand); }
.question-top { display: flex; align-items: center; justify-content: space-between; margin: -8px 0 8px; color: var(--muted); font-size: var(--small); }
.ai-toggle-btn.van-button { border: none; padding: 0; }
.ai-box, .detail-section { margin: 16px 0; line-height: 1.8; }
.ai-title, .detail-section-title, .ai-subtitle { font-weight: 700; margin-top: 12px; }
.detail-placeholder { color: var(--muted); }
.batch-actions { position: fixed; inset: auto 0 0; z-index: 5; border-top: var(--edge); background: var(--paper);
  width: min(100%, var(--reading)); margin: auto; padding: 12px 12px calc(12px + var(--safe)); }
.batch-info { margin-bottom: 8px; font-size: var(--small); }
.batch-buttons .van-button { flex: 1 0 auto; padding-inline: 6px; }
.detail-modal, .note-modal { padding: 0 var(--gutter) 24px; }
.detail-section .van-button { margin-top: 12px; }
.detail-modal-header { position: sticky; top: 0; background: var(--paper); z-index: 1; justify-content: space-between; font-weight: 700; padding: 8px 0; border-bottom: var(--edge); }
.detail-modal-footer { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.detail-modal-footer > :first-child { grid-column: span 2; }
.note-input { width: 100%; min-height: 128px; margin: 16px 0; }
</style>

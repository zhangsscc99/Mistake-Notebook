<template>
  <div class="question-selector">
    <!-- 头部导航 -->
    <div class="header">
      <AppNavBar
        title="确认题目"
        left-arrow
        @click-left="goBack"
        :safe-area-inset-top="true"
      >
        <template #right>
          <span class="nav-action" @click="adjustImage">调整图片</span>
        </template>
      </AppNavBar>
    </div>

    <div v-if="pages.length > 1" class="page-tabs">
      <button
        v-for="(_, i) in pages"
        :key="i"
        type="button"
        :class="{ on: i === pageIndex }"
        @click="switchPage(i)"
      >第 {{ i + 1 }} 页</button>
    </div>

    <!-- 提示区域 -->
    <div class="tips-section">
      <div class="tips-content">
        <AppIcon name="info" size="18" class="tips-icon" />
        <span class="tips-text">已自动选中疑难题目，点击</span>
        <AppIcon name="plus" size="16" />
        <span class="tips-text">继续选择</span>
      </div>
      <button class="icon-button close-tips" aria-label="关闭" @click="hideTips"><AppIcon name="cross" size="20" /></button>
    </div>

    <!-- 图片和题目识别区域 -->
    <div class="main-content">
        <div class="image-container">
        <img :src="originalImage" alt="原图" class="original-image" />
        <div
          v-if="showCrop"
          class="crop-box"
          :style="{
            top: crop.top + '%',
            left: crop.left + '%',
            width: crop.width + '%',
            height: crop.height + '%'
          }"
        ></div>

        <!-- 题目选择框 -->
        <div class="questions-overlay">
          <button type="button" :aria-pressed="question.selected"
            v-for="(question, index) in questions"
            :key="index"
            class="question-box"
            :class="{ 'selected': question.selected }"
            :style="{
              top: question.bounds.top + '%',
              left: question.bounds.left + '%',
              width: question.bounds.width + '%',
              height: question.bounds.height + '%'
            }"
            @click="toggleQuestion(index)"
          >
            <div class="question-number">
              {{ index + 1 }}
              <span v-if="question.crossPage" class="cross-flag">跨页</span>
            </div>
            <div class="select-indicator">
              <AppIcon
                :name="question.selected ? 'checked' : 'plus'"
                :class="question.selected ? 'selected-icon' : 'add-icon'"
              />
            </div>
          </button>
        </div>
      </div>
    </div>

    <!-- 底部分类和保存区域 -->
    <div class="bottom-section">
      <div class="category-selector">
        <div class="category-tags">
          <van-tag
            v-for="category in categories"
            :key="category.id"
            :type="selectedCategory === category.id ? 'primary' : 'default'"
            @click="selectCategory(category.id)"
            class="category-tag"
          >
            {{ category.name }}
          </van-tag>
        </div>
        <div class="selection-meta">
          <van-tag type="default" class="category-tag">
            {{ selectedDifficulty }}
          </van-tag>
          <van-tag type="default" class="category-tag">
            {{ selectedPeriod }}
          </van-tag>
        </div>
        <span class="modify-btn" @click="showCategoryPicker">修改 <AppIcon name="arrow" size="16" /></span>
      </div>

      <!-- 保存按钮 -->
      <van-button
        type="primary"
        size="large"
        block
        class="save-btn"
        :loading="saving"
        @click="saveSelectedQuestions"
      >
        保存到错题本 ({{ selectedCount }})
      </van-button>
    </div>

    <!-- 分类选择弹窗 -->
    <van-popup
      v-model:show="showCategoryModal"
      position="bottom"
      :style="{ height: '60%' }"
      closeable
      close-icon-position="top-right"
    >
      <div class="category-modal">
        <h3>编辑分类信息</h3>

        <div class="form-section">
          <label>学科分类</label>
          <van-radio-group v-model="tempCategory">
            <div class="radio-grid">
              <van-radio
                v-for="cat in categories"
                :key="cat.id"
                :name="cat.id"
                class="radio-item"
              >
                {{ cat.name }}
              </van-radio>
            </div>
          </van-radio-group>
        </div>

        <div class="form-section">
          <label>难度等级</label>
          <van-radio-group v-model="tempDifficulty">
            <div class="radio-grid">
              <van-radio name="简单" class="radio-item">简单</van-radio>
              <van-radio name="中等" class="radio-item">中等</van-radio>
              <van-radio name="困难" class="radio-item">困难</van-radio>
            </div>
          </van-radio-group>
        </div>

        <div class="form-section">
          <label>学习阶段</label>
          <van-radio-group v-model="tempPeriod">
            <div class="radio-grid">
              <van-radio name="小学" class="radio-item">小学</van-radio>
              <van-radio name="初中" class="radio-item">初中</van-radio>
              <van-radio name="高中" class="radio-item">高中</van-radio>
              <van-radio name="大学" class="radio-item">大学</van-radio>
            </div>
          </van-radio-group>
        </div>

        <div class="modal-actions">
          <van-button @click="cancelCategoryEdit" class="cancel-btn">取消</van-button>
          <van-button type="primary" @click="confirmCategoryEdit" class="confirm-btn">确认</van-button>
        </div>
      </div>
    </van-popup>

    <van-popup v-model:show="showCrop" position="bottom" round :style="{ height: '58%' }">
      <div class="crop-panel">
        <h3>调整图片</h3>
        <p>拖动边距，裁掉无关区域后再识别。</p>
        <label>上 {{ crop.top }}%<input v-model.number="crop.top" type="range" min="0" max="40" /></label>
        <label>左 {{ crop.left }}%<input v-model.number="crop.left" type="range" min="0" max="40" /></label>
        <label>宽 {{ crop.width }}%<input v-model.number="crop.width" type="range" min="40" max="100" /></label>
        <label>高 {{ crop.height }}%<input v-model.number="crop.height" type="range" min="40" max="100" /></label>
        <van-button type="primary" block :loading="cropping" @click="confirmCrop">裁剪并重新识别</van-button>
      </div>
    </van-popup>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { imageRecognitionAPI } from '../api/recognition'
import categoryAPI from '../api/category'
import { API_BASE_URL } from '../api/config'
import { inferPeriodFromQuestions } from '../utils/stageGuess'

function isDifficultQuestion(segment) {
  const type = segment.type || ''
  const confidence = typeof segment.confidence === 'number' ? segment.confidence : 1
  return type.includes('解答') || confidence < 0.85
}

function resolveImageUrl(url) {
  if (!url) return ''
  if (url.startsWith('http') || url.startsWith('blob:') || url.startsWith('data:')) return url
  const base = API_BASE_URL.replace(/\/api\/?$/, '')
  return `${base}${url.startsWith('/') ? url : '/' + url}`
}

export default {
  name: 'QuestionSelector',
  setup() {
    const router = useRouter()

    const originalImage = ref('')
    const serverImageUrl = ref('')
    const questions = reactive([])
    const pages = reactive([])
    const pageIndex = ref(0)
    const showCrop = ref(false)
    const cropping = ref(false)
    const crop = reactive({ top: 4, left: 4, width: 92, height: 92 })
    const saving = ref(false)
    const showCategoryModal = ref(false)

    // 分类相关（从 API 动态加载）
    const categories = reactive([])
    const selectedCategory = ref('')
    const selectedDifficulty = ref('中等')
    const selectedPeriod = ref('高中')

    // 临时分类数据（用于弹窗编辑）
    const tempCategory = ref('math')
    const tempDifficulty = ref('中等')
    const tempPeriod = ref('高中')

    // 计算属性
    const selectedCount = computed(() => {
      let n = questions.filter(q => q.selected).length
      pages.forEach((p, i) => {
        if (i === pageIndex.value) return
        n += (p.questions || []).filter(q => q.selected).length
      })
      return n
    })

    const mapSegments = (segments) => {
      return (segments || []).map((segment, index) => {
        const conf = segment.confidence || 0
        return {
          id: String(segment.id || index + 1),
          selected: segment.isDifficult !== undefined ? !!segment.isDifficult : isDifficultQuestion(segment),
          bounds: segment.bounds || { top: 15 + index * 12, left: 10, width: 80, height: 12 },
          text: segment.text || segment.content || '',
          type: segment.type || '',
          confidence: conf,
          crossPage: !!segment.crossPage,
          difficulty: getDifficultyByConfidence(conf)
        }
      }).filter(q => q.text)
    }

    const applyPage = (index) => {
      const page = pages[index]
      if (!page) return
      pageIndex.value = index
      originalImage.value = page.tempFilePath || resolveImageUrl(page.imageUrl)
      serverImageUrl.value = page.imageUrl || ''
      const mapped = page.questions || mapSegments(page.segments)
      page.questions = mapped
      questions.splice(0, questions.length, ...mapped)
      const defaultSubject = (page.segments || [])[0]?.subject
      if (defaultSubject && categories.length) {
        const match = categories.find(c => c.name === defaultSubject)
        if (match) selectedCategory.value = match.id
      }
    }

    const persistCurrentPage = () => {
      if (!pages[pageIndex.value]) return
      pages[pageIndex.value].questions = questions.map(q => ({ ...q }))
    }

    const switchPage = (index) => {
      persistCurrentPage()
      applyPage(index)
    }

    // 初始化数据
    const initializeData = () => {
      const draftRaw = sessionStorage.getItem('recognitionDraft')
      if (!draftRaw) {
        showToast('无识别结果')
        setTimeout(() => router.back(), 800)
        return
      }

      let draft
      try {
        draft = JSON.parse(draftRaw)
      } catch {
        showToast('识别数据无效')
        setTimeout(() => router.back(), 800)
        return
      }

      const list = Array.isArray(draft.pages) && draft.pages.length
        ? draft.pages
        : [{ tempFilePath: draft.tempFilePath, imageUrl: draft.imageUrl, segments: draft.segments || [] }]
      pages.splice(0, pages.length, ...list.map((p) => ({ ...p, questions: null })))
      const start = Math.max(0, Math.min(draft.pageIndex || 0, pages.length - 1))
      applyPage(start)
      const allQs = pages.flatMap((p, i) => {
        if (i === start) return questions
        return p.questions || mapSegments(p.segments)
      })
      const inferred = inferPeriodFromQuestions(allQs, '')
      if (inferred) {
        selectedPeriod.value = inferred
        tempPeriod.value = inferred
      }
      if (!questions.length) {
        showToast('无识别结果')
        setTimeout(() => router.back(), 800)
      }
    }

    // 根据置信度判断难度
    const getDifficultyByConfidence = (confidence) => {
      if (confidence >= 0.9) return '简单'
      if (confidence >= 0.8) return '中等'
      return '困难'
    }

    // 方法
    const goBack = () => {
      router.back()
    }

    const adjustImage = () => {
      showCrop.value = true
    }

    const confirmCrop = async () => {
      if (crop.width + crop.left > 100) crop.width = 100 - crop.left
      if (crop.height + crop.top > 100) crop.height = 100 - crop.top
      cropping.value = true
      try {
        const img = new Image()
        img.crossOrigin = 'anonymous'
        await new Promise((resolve, reject) => {
          img.onload = resolve
          img.onerror = reject
          img.src = originalImage.value
        })
        const sx = img.width * crop.left / 100
        const sy = img.height * crop.top / 100
        const sw = img.width * crop.width / 100
        const sh = img.height * crop.height / 100
        const canvas = document.createElement('canvas')
        canvas.width = Math.max(1, Math.round(sw))
        canvas.height = Math.max(1, Math.round(sh))
        canvas.getContext('2d').drawImage(img, sx, sy, sw, sh, 0, 0, canvas.width, canvas.height)
        const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.92))
        const file = new File([blob], 'crop.jpg', { type: 'image/jpeg' })
        const url = URL.createObjectURL(blob)
        originalImage.value = url
        const results = await imageRecognitionAPI.recognizeImages([{ file, url }])
        const payload = results.data || {}
        const segments = payload.questions || []
        const mapped = mapSegments(segments)
        questions.splice(0, questions.length, ...mapped)
        if (pages[pageIndex.value]) {
          pages[pageIndex.value].tempFilePath = url
          pages[pageIndex.value].imageUrl = payload.imageUrl || url
          pages[pageIndex.value].segments = segments
          pages[pageIndex.value].questions = mapped
        }
        serverImageUrl.value = payload.imageUrl || url
        showCrop.value = false
        showToast(mapped.length ? '已按裁剪图重新识别' : '裁剪完成，未识别到题目')
      } catch (e) {
        showToast('裁剪失败，请换一张图再试')
      } finally {
        cropping.value = false
      }
    }

    const hideTips = () => {
      // 隐藏提示
    }

    const toggleQuestion = (index) => {
      questions[index].selected = !questions[index].selected
    }

    const selectCategory = (categoryId) => {
      selectedCategory.value = categoryId
    }

    const showCategoryPicker = () => {
      tempCategory.value = selectedCategory.value
      tempDifficulty.value = selectedDifficulty.value
      tempPeriod.value = selectedPeriod.value
      showCategoryModal.value = true
    }

    const cancelCategoryEdit = () => {
      showCategoryModal.value = false
    }

    const confirmCategoryEdit = () => {
      selectedCategory.value = tempCategory.value
      selectedDifficulty.value = tempDifficulty.value
      selectedPeriod.value = tempPeriod.value
      showCategoryModal.value = false
    }

    const saveSelectedQuestions = async () => {
      persistCurrentPage()
      const groups = pages.map((p) => ({
        imageUrl: p.imageUrl || p.tempFilePath || originalImage.value,
        selected: (p.questions || []).filter(q => q.selected)
      })).filter(g => g.selected.length)

      if (!groups.length) {
        showToast('请至少选择一道题目')
        return
      }

      saving.value = true

      try {
        let count = 0
        for (const group of groups) {
          const result = await imageRecognitionAPI.saveSelectedQuestions(
            group.selected,
            getCategoryName(selectedCategory.value),
            selectedDifficulty.value,
            group.imageUrl
          )
          count += result?.data?.savedCount || group.selected.length
        }
        sessionStorage.removeItem('recognitionDraft')
        showToast(`已保存${count}道，AI解析中`)
        setTimeout(() => router.push('/categories'), 800)
      } catch (error) {
        console.error('保存失败:', error)
        showToast('保存失败，请重试')
      } finally {
        saving.value = false
      }
    }

    // 获取分类名称
    const getCategoryName = (categoryId) => {
      const category = categories.find(cat => cat.id === categoryId)
      return category ? category.name : '数学'
    }

    // 加载分类列表
    const loadCategories = async () => {
      try {
        const response = await categoryAPI.getCategories()
        if (response.success && response.data && response.data.data) {
          const list = response.data.data.map(cat => ({ id: cat.id, name: cat.name }))
          categories.splice(0, categories.length, ...list)
          if (!selectedCategory.value && list.length > 0) {
            selectedCategory.value = list[0].id
            tempCategory.value = list[0].id
          }
        }
      } catch (e) {
        // 降级：用常见学科
        const fallback = [
          { id: 'math', name: '数学' }, { id: 'chinese', name: '语文' },
          { id: 'english', name: '英语' }, { id: 'physics', name: '物理' },
          { id: 'chemistry', name: '化学' }, { id: 'biology', name: '生物' }
        ]
        categories.splice(0, categories.length, ...fallback)
        if (!selectedCategory.value) {
          selectedCategory.value = 'math'
          tempCategory.value = 'math'
        }
      }
    }

    // 生命周期
    onMounted(async () => {
      await loadCategories()
      initializeData()
    })

    return {
      originalImage,
      questions,
      pages,
      pageIndex,
      showCrop,
      cropping,
      crop,
      saving,
      showCategoryModal,
      categories,
      selectedCategory,
      selectedDifficulty,
      selectedPeriod,
      tempCategory,
      tempDifficulty,
      tempPeriod,
      selectedCount,
      goBack,
      adjustImage,
      confirmCrop,
      switchPage,
      hideTips,
      toggleQuestion,
      selectCategory,
      showCategoryPicker,
      cancelCategoryEdit,
      confirmCategoryEdit,
      saveSelectedQuestions,
      getCategoryName
    }
  }
}
</script>

<style scoped>
.question-selector { display: flex; flex-direction: column; min-height: 100dvh; }
.tips-section, .tips-content, .category-selector, .category-tags, .modal-actions, .page-tabs { display: flex; align-items: center; gap: 8px; }
.tips-section { justify-content: space-between; padding: 8px 8px 8px 16px; color: var(--body); font-size: var(--small); }
.tips-content { gap: 4px; }
.tips-icon, .modify-btn { color: var(--brand); }
.page-tabs { padding: 12px 16px 0; overflow: auto; }
.page-tabs button { flex: none; }
.page-tabs .on { background: var(--brand); color: var(--paper); }
.main-content { flex: 1; display: grid; align-items: center; grid-template-columns: minmax(0, 1fr); padding: 0 16px 20px; }
.image-container { position: relative; border: var(--edge); }
.original-image { display: block; width: 100%; }
.questions-overlay { position: absolute; inset: 0; }
.question-box, .crop-box { position: absolute; padding: 0; background: transparent; border: 1px dashed var(--muted); }
.question-box.selected { border: 2px solid var(--brand); background: rgb(23 75 181 / 5%); }
.question-box:hover:enabled, .question-box:active:enabled { background: rgb(23 75 181 / 10%); }
.crop-box { border: 2px dashed var(--danger); }
.question-number, .select-indicator {
  position: absolute; top: 50%; transform: translateY(-50%); min-width: 24px; height: 24px; border: var(--edge);
  display: grid; place-items: center; background: var(--paper); color: var(--brand); font-size: var(--caption); border-radius: var(--r-sm);
}
.question-number { left: -12px; }
.select-indicator { right: -12px; }
.selected :is(.select-indicator,.question-number) { background: var(--brand); color: var(--paper); border-color: transparent; }
.cross-flag { position: absolute; bottom: 100%; white-space: nowrap; background: var(--brand); }
.bottom-section { background: var(--paper); border-top: var(--edge); padding: 12px 16px calc(16px + var(--safe)); }
.category-tags { flex-wrap: wrap; gap: 4px; }
.category-tag { min-width: 44px; justify-content: center; padding: 4px; text-align: center; line-height: 1.4; border-radius: var(--r-sm); font-size: var(--small); }
.category-tags .category-tag { font-size: var(--caption); padding-inline: 1px; text-wrap: balance; }
.category-tag.van-tag--default { background: var(--desk); color: var(--body); }
.category-selector { display: grid; grid-template-columns: 1fr auto; margin-bottom: 8px; }
.category-tags { grid-column: span 2; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); }
.selection-meta { display: flex; align-items: center; gap: 8px; }
.selection-meta .category-tag { font-weight: 600; background: transparent; padding: 0; min-width: 0; }
.modify-btn { flex: none; font-size: var(--small); }
.category-modal, .crop-panel { padding: 20px; }
.form-section, .modal-actions, .crop-panel label { margin-top: 16px; }
.radio-grid { display: grid; grid-template-columns: repeat(auto-fit,minmax(96px,1fr)); gap: 4px; }
.modal-actions > * { flex: 1; }
.crop-panel label { display: flex; gap: 16px; align-items: center; }
.crop-panel input { flex: 1; }
</style>

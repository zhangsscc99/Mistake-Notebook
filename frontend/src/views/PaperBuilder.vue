<template>
  <div class="paper-builder-page">
    <!-- 顶部操作栏 -->
    <div class="page-header">
      <h2 class="page-title">智能组卷</h2>
      <van-button 
        type="primary" 
        size="small" 
        class="create-paper-btn"
        @click="createNewPaper"
      >
        <AppIcon name="plus" size="18" />组建新卷
      </van-button>
    </div>

    <!-- 统计卡片（试卷数 / 总题数，对齐小程序） -->
    <div class="paper-stats-card">
      <div class="paper-stat">
        <div class="paper-stat-num">{{ paperStats.paperCount }}</div>
        <div class="paper-stat-label">试卷数</div>
      </div>
      <div class="paper-stat-divider"></div>
      <div class="paper-stat">
        <div class="paper-stat-num">{{ paperStats.totalQuestions }}</div>
        <div class="paper-stat-label">总题数</div>
      </div>
    </div>

    <div class="similar-search">
      <input v-model="similarQuery" class="similar-input" placeholder="搜索知识点，如抛物线" @keyup.enter="searchSimilar" />
      <button class="similar-btn secondary" type="button" @click="searchSimilar">加入组卷</button>
    </div>
    <p v-if="similarHint" class="similar-hint">{{ similarHint }}</p>

    <!-- 当前组卷草稿 -->
    <div class="pending-section" v-if="pendingQuestions.length > 0">
      <div class="section-header">
        <h3>当前组卷 <span class="pending-count">{{ pendingQuestions.length }}题</span></h3>
        <div class="pending-actions">
          <van-button size="mini" type="danger" plain @click="clearPending">清空</van-button>
          <van-button size="mini" type="primary" @click="savePendingAsPaper">保存为试卷</van-button>
        </div>
      </div>
      <div class="pending-question-list">
        <div
          v-for="(q, idx) in pendingQuestions"
          :key="q.id"
          class="pending-question-item"
        >
          <span class="pq-index">{{ idx + 1 }}</span>
          <span class="pq-content"><QuestionText :text="q.content" /></span>
          <button class="icon-button pq-remove" aria-label="移除题目" @click="removePending(q)"><AppIcon name="cross" size="20" /></button>
        </div>
      </div>
      <van-button
        type="default"
        size="small"
        block
        class="add-more-btn"
        @click="createNewPaper"
      >继续添加题目</van-button>
    </div>

    <!-- 已保存的试卷列表 -->
    <div class="saved-papers-section" v-if="savedPapers.length > 0">
      <div class="section-header">
        <h3>我的试卷</h3>
      </div>
      
      <div 
        v-for="paper in savedPapers" 
        :key="paper.id"
        class="paper-card"
        @click="viewPaper(paper)"
      >
        <div class="paper-header">
          <div class="paper-icon"><AppIcon name="paper" /></div>
          <div class="paper-info">
            <h4 class="paper-title">{{ paper.title }}</h4>
            <p class="paper-meta">{{ paper.questionCount }} 道题 · {{ paper.createdAt }}</p>
          </div>
          <button class="icon-button paper-delete-icon" aria-label="删除试卷" @click.stop="deletePaperItem(paper)"><AppIcon name="trash" size="20" /></button>
          <AppIcon name="arrow" size="18" color="var(--muted)" />
        </div>
      </div>
    </div>

    <!-- 空状态提示 -->
    <van-empty 
      v-if="savedPapers.length === 0"
      description="还没有组建试卷"
      
      class="empty-state"
    >
      <template #image><AppIcon name="paper" size="42" /></template>
      <p>从分类里选题，保存后就能导出练习卷。</p>
      <van-button 
        type="primary" 
        @click="createNewPaper"
        class="create-paper-btn-large"
      >
        立即组建新卷
      </van-button>
    </van-empty>


    <!-- 底部导航 -->
    <AppTabBar />
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showLoadingToast, showDialog, showConfirmDialog } from 'vant'
import categoryAPI from '../api/category'
import paperAPI from '../api/paper'
import answerAPI from '../api/answer'
import { apiClient } from '../api/config'
import { formatQuestionText, formatQuestionHtml, partitionPaperQuestions } from '../utils/questionFormat'
import QuestionText from '../components/QuestionText.vue'
import AppTabBar from '../components/AppTabBar.vue'

export default {
  name: 'PaperBuilder',
  components: { QuestionText, AppTabBar },
  setup() {
    const route = useRoute()
    const router = useRouter()


    // 状态管理
    const showDurationPicker = ref(false)
    const showScorePicker = ref(false)
    const showCategorySelector = ref(false)
    const tempSelectedCategories = ref([])

    // 试卷信息
    const paperInfo = reactive({
      title: '数学练习试卷',
      description: '',
      duration: 90,
      totalScore: 100
    })

    // 分类和题目数据
    const availableCategories = reactive([])
    const selectedCategories = reactive([])
    const allSelectedQuestions = reactive([])
    
    // 已保存的试卷列表
    const savedPapers = reactive([])

    // 选择器选项
    const durationOptions = [
      { text: '30分钟', value: 30 },
      { text: '45分钟', value: 45 },
      { text: '60分钟', value: 60 },
      { text: '90分钟', value: 90 },
      { text: '120分钟', value: 120 },
      { text: '150分钟', value: 150 }
    ]

    const scoreOptions = [
      { text: '50分', value: 50 },
      { text: '80分', value: 80 },
      { text: '100分', value: 100 },
      { text: '120分', value: 120 },
      { text: '150分', value: 150 }
    ]

    // 计算属性
    const calculateTotalScore = () => {
      return allSelectedQuestions.reduce((total, q) => total + (q.score || 5), 0)
    }

    // 获取难度标签类名
    const getDifficultyTagClass = (difficulty) => {
      const classMap = {
        'easy': 'custom-tag-easy',
        'medium': 'custom-tag-medium', 
        'hard': 'custom-tag-hard'
      }
      return classMap[difficulty] || 'custom-tag-default'
    }

    // 获取难度文本
    const getDifficultyText = (difficulty) => {
      const textMap = {
        'easy': '简单',
        'medium': '中等',
        'hard': '困难'
      }
      return textMap[difficulty] || '未知'
    }

    // 检查分类是否已选择
    const isCategorySelected = (categoryId) => {
      return tempSelectedCategories.value.includes(categoryId)
    }

    // 切换分类选择
    const toggleCategorySelection = (category) => {
      const index = tempSelectedCategories.value.indexOf(category.id)
      if (index > -1) {
        tempSelectedCategories.value.splice(index, 1)
      } else {
        tempSelectedCategories.value.push(category.id)
      }
    }

    // 确认分类选择
    const confirmCategorySelection = () => {
      const newCategories = availableCategories.filter(cat => 
        tempSelectedCategories.value.includes(cat.id) && 
        !selectedCategories.find(selected => selected.id === cat.id)
      )
      
      newCategories.forEach(cat => {
        selectedCategories.push({
          ...cat,
          selectedCount: 0,
          selectedQuestions: []
        })
      })
      
      showCategorySelector.value = false
    }

    // 移除分类
    const removeCategory = (category) => {
      const index = selectedCategories.findIndex(cat => cat.id === category.id)
      if (index > -1) {
        // 移除该分类下的所有题目
        const categoryQuestions = category.selectedQuestions || []
        categoryQuestions.forEach(question => {
          const questionIndex = allSelectedQuestions.findIndex(q => q.id === question.id)
          if (questionIndex > -1) {
            allSelectedQuestions.splice(questionIndex, 1)
          }
        })
        
        selectedCategories.splice(index, 1)
      }
    }

    // 选择题目
    const selectQuestions = (category) => {
      router.push({
        path: `/category/${category.id}`,
        query: { mode: 'select', returnTo: '/paper-builder' }
      })
    }

    // 移除题目
    const removeQuestion = (question) => {
      const index = allSelectedQuestions.findIndex(q => q.id === question.id)
      if (index > -1) {
        allSelectedQuestions.splice(index, 1)
        
        // 更新分类计数
        const category = selectedCategories.find(cat => cat.id === question.categoryId)
        if (category) {
          category.selectedCount = Math.max(0, category.selectedCount - 1)
          const questionIndex = category.selectedQuestions?.findIndex(q => q.id === question.id)
          if (questionIndex > -1) {
            category.selectedQuestions.splice(questionIndex, 1)
          }
        }
      }
    }

    // 清空所有题目
    const clearAllQuestions = async () => {
      try {
        await Dialog.confirm({
          title: '确认清空',
          message: '确定要清空所有已选题目吗？'
        })
        
        allSelectedQuestions.splice(0)
        selectedCategories.forEach(cat => {
          cat.selectedCount = 0
          cat.selectedQuestions = []
        })
        
        showToast({ message: '已清空所有题目', type: 'success' })
      } catch (error) {
        // 用户取消
      }
    }

    // 编辑题目分数
    const editQuestionScore = (question) => {
      const score = prompt('请输入题目分数', question.score || 5)
      
      if (score === null) {
        return // 用户取消
      }
      
      const parsedScore = parseInt(score)
      if (parsedScore && parsedScore > 0) {
        question.score = parsedScore
        showToast({ message: '分数设置成功', type: 'success' })
      } else {
        showToast({ message: '请输入有效的分数', type: 'fail' })
      }
    }

    // 时长确认
    const onDurationConfirm = ({ selectedOptions }) => {
      paperInfo.duration = selectedOptions[0].value
      showDurationPicker.value = false
    }

    // 分数确认
    const onScoreConfirm = ({ selectedOptions }) => {
      paperInfo.totalScore = selectedOptions[0].value
      showScorePicker.value = false
    }

    // 预览试卷
    const previewPaper = () => {
      if (allSelectedQuestions.length === 0) {
        showToast('请先选择题目')
        return
      }
      
      showToast('预览功能开发中...')
    }

    // 导出试卷
    const exportPaper = async () => {
      if (allSelectedQuestions.length === 0) {
        showToast('请先选择题目')
        return
      }
      
      if (!paperInfo.title.trim()) {
        showToast('请输入试卷标题')
        return
      }
      
      try {
        showLoadingToast({ message: '正在生成PDF...', forbidClick: true, duration: 0 })
        
        // 模拟导出过程
        await new Promise(resolve => setTimeout(resolve, 2000))
        
        showToast({ message: 'PDF导出成功!', type: 'success' })
        
      } catch (error) {
        console.error('导出失败:', error)
        showToast({ message: '导出失败，请重试', type: 'fail' })
      }
    }

    // 创建新试卷
    const createNewPaper = () => {
      // 跳转到分类选择页面，带上组卷模式标记
      router.push({
        path: '/categories',
        query: { mode: 'paper-builder' }
      })
    }

    // 查看试卷详情
    const viewPaper = (paper) => {
      // 显示试卷详情对话框
      const questionsList = paper.questions.map((q, index) => `
        <div style="padding: 12px; margin-bottom: 8px; background: rgba(255, 255, 255, 0.03); border: 1px solid var(--line); border-radius: 8px; text-align: left;">
          <div style="display: flex; align-items: flex-start; gap: 8px;">
            <span style="color: var(--brand); font-weight: 600; min-width: 30px;">${index + 1}.</span>
            <span style="color: var(--ink); flex: 1;">${formatQuestionHtml(q.content)}</span>
          </div>
        </div>
      `).join('')
      
      // 先显示试卷详情
      showDialog({
        title: paper.title,
        message: `
          <div style="text-align: left;">
            <div style="margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid var(--line);">
              <div style="color: var(--muted); font-size: 14px; margin-bottom: 4px;">
                共 ${paper.questionCount} 道题
              </div>
              <div style="color: var(--muted); font-size: 12px;">
                创建时间：${paper.createdAt}
              </div>
            </div>
            <div style="max-height: 400px; overflow-y: auto;">
              ${questionsList}
            </div>
          </div>
        `,
        allowHtml: true,
        confirmButtonText: '导出选项',
        className: 'paper-detail-dialog'
      }).then(() => {
        // 用户点击"导出选项"，显示导出方式选择
        showExportOptions(paper)
      }).catch(() => {
        // 用户关闭对话框
      })
    }
    
    // 显示导出选项
    const showExportOptions = (paper) => {
      showConfirmDialog({
        title: '选择导出方式',
        message: '请选择导出PDF的方式',
        confirmButtonText: '带解析版',
        cancelButtonText: '不带解析',
        className: 'export-options-dialog'
      }).then(() => {
        // 导出带解析的PDF
        exportPaperPDF(paper, true)
      }).catch(() => {
        // 导出不带解析的PDF
        exportPaperPDF(paper, false)
      })
    }
    
    // 导出试卷PDF
    const exportPaperPDF = async (paper, withAnalysis) => {
      const mode = withAnalysis ? '带解析' : '不带解析'
      showLoadingToast({ message: `正在生成${mode}PDF...`, forbidClick: true, duration: 0 })
      
      try {
        const [{ default: jsPDF }, { default: html2canvas }] = await Promise.all([
          import(/* webpackChunkName: "pdf-export" */ 'jspdf'),
          import(/* webpackChunkName: "pdf-export" */ 'html2canvas')
        ])

        // 等待一下让loading显示出来
        await new Promise(resolve => setTimeout(resolve, 300))

        // 带解析版导出前，刷新最新 AI 答案/解析
        if (withAnalysis) {
          const freshQuestions = await refreshPaperAnalysis(paper)
          paper = { ...paper, questions: freshQuestions }
        }

        // 创建临时容器用于渲染HTML
        const container = document.createElement('div')
        container.style.cssText = `
          position: fixed;
          left: -9999px;
          top: 0;
          width: 800px;
          background: white;
          padding: 40px;
          font-family: "SimSun", "宋体", serif;
          line-height: 1.8;
          color: #333;
        `
        
        // 生成HTML内容
        let htmlContent = `
          <div style="text-align: center; margin-bottom: 40px; border-bottom: 2px solid #174bb5; padding-bottom: 20px;">
            <div style="font-size: 24px; font-weight: bold; margin-bottom: 10px;">${paper.title}</div>
            <div style="font-size: 14px; color: #666;">共 ${paper.questionCount} 道题 · 创建时间：${paper.createdAt}</div>
          </div>
          <div>
        `
        
        // 添加题目内容
        paper.questions.forEach((q, index) => {
          htmlContent += `
            <div style="margin-bottom: ${withAnalysis ? '40px' : '30px'};">
              <div style="font-weight: bold; color: #174bb5; margin-bottom: 8px;">第 ${index + 1} 题</div>
              <div style="margin-bottom: 15px; padding: 15px; background: #f9f9f9; border-left: 4px solid #174bb5; border-radius: 8px;">
                ${formatQuestionHtml(q.content)}
              </div>
          `
          
          // 只有带解析版才显示答案和解析
          if (withAnalysis) {
            htmlContent += `
              <div style="margin-top: 15px; padding: 15px; background: #f4f7fb; border-left: 4px solid #166748; border-radius: 8px;">
                <div style="font-weight: bold; color: #166748; margin-bottom: 8px;">参考答案</div>
                <div>${formatQuestionHtml(q.answer) || 'A'}</div>
              </div>
              <div style="margin-top: 10px; padding: 15px; background: #e9f0ff; border-left: 4px solid #174bb5; border-radius: 8px;">
                <div style="font-weight: bold; color: #174bb5; margin-bottom: 8px;">详细解析</div>
                <div>${formatQuestionHtml(q.analysis) || 'AI暂未给出解析'}</div>
              </div>
            `
          } else {
            // 不带解析版：添加空白答题区域
            htmlContent += `
              <div style="margin-top: 15px; padding: 40px; background: #fafafa; border: 1px dashed #ddd; border-radius: 8px; min-height: 80px;">
                <div style="color: #526278; font-size: 12px;">答题区域（请在此处作答）</div>
              </div>
            `
          }
          
          htmlContent += `</div>`
        })
        
        htmlContent += `
          </div>
          <div style="margin-top: 60px; text-align: center; color: #526278; font-size: 12px; border-top: 1px solid #eee; padding-top: 20px;">
            本试卷由智能组卷系统生成
          </div>
        `
        
        container.innerHTML = htmlContent
        document.body.appendChild(container)
        
        // 使用html2canvas转换为图片
        const canvas = await html2canvas(container, {
          scale: 2,
          useCORS: true,
          backgroundColor: '#ffffff'
        })
        
        // 移除临时容器
        document.body.removeChild(container)
        
        // 创建PDF
        const pdf = new jsPDF({
          orientation: 'portrait',
          unit: 'mm',
          format: 'a4'
        })
        
        const imgData = canvas.toDataURL('image/png')
        const imgWidth = 210 // A4宽度
        const pageHeight = 297 // A4高度
        const imgHeight = (canvas.height * imgWidth) / canvas.width
        let heightLeft = imgHeight
        let position = 0
        
        // 添加第一页
        pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight)
        heightLeft -= pageHeight
        
        // 如果内容超过一页，添加更多页面
        while (heightLeft > 0) {
          position = heightLeft - imgHeight
          pdf.addPage()
          pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight)
          heightLeft -= pageHeight
        }
        
        // 下载PDF
        pdf.save(`${paper.title}_${mode}.pdf`)
        
        showToast({ message: `${mode}PDF已下载!`, type: 'success' })
        console.log('导出试卷:', paper.title, '模式:', mode)
        
      } catch (error) {
        console.error('导出失败:', error)
        showToast({ message: '导出失败：' + error.message, type: 'fail' })
      }
    }

    // 统计：试卷数 / 总题数
    const paperStats = computed(() => ({
      paperCount: savedPapers.length,
      totalQuestions: savedPapers.reduce((sum, p) => sum + (p.questionCount || (p.questions ? p.questions.length : 0)), 0)
    }))

    // 导出带解析版前，刷新题目的最新 AI 答案/解析（对齐小程序 question.batch）
    const refreshPaperAnalysis = async (paper) => {
      const ids = (paper.questions || [])
        .map(q => q.id)
        .filter(id => id !== undefined && id !== null && !Number.isNaN(Number(id)))
        .map(Number)
      if (!ids.length) return paper.questions
      try {
        const res = await apiClient.post('/questions/batch', ids)
        const fresh = res.data?.data || []
        const map = new Map(fresh.map(q => [String(q.id), q]))
        return (paper.questions || []).map(q => {
          const f = map.get(String(q.id))
          if (!f) return q
          return {
            ...q,
            answer: (f.aiAnswer && f.aiAnswer !== '待补充') ? f.aiAnswer : q.answer,
            analysis: (f.aiAnalysis && f.aiAnalysis !== 'AI暂未给出解析') ? f.aiAnalysis : q.analysis
          }
        })
      } catch (e) {
        console.warn('刷新试卷解析失败，使用已保存内容', e)
        return paper.questions
      }
    }

    // 加载已保存的试卷（云端优先）
    const loadSavedPapers = async () => {
      try {
        const papers = await paperAPI.listPapers()
        savedPapers.splice(0, savedPapers.length, ...papers)
      } catch (e) {
        console.error('加载试卷失败:', e)
      }
    }

    // 删除试卷
    const deletePaperItem = async (paper) => {
      try {
        await showConfirmDialog({ title: '确认删除', message: `确定要删除试卷「${paper.title}」吗？` })
      } catch {
        return
      }
      await paperAPI.deletePaper(paper.id)
      const idx = savedPapers.findIndex(p => String(p.id) === String(paper.id))
      if (idx > -1) savedPapers.splice(idx, 1)
      showToast({ message: '已删除', type: 'success' })
    }

    // 加载可用分类
    const loadAvailableCategories = async () => {
      try {
        const result = await categoryAPI.getCategories()
        console.log('PaperBuilder - 分类API响应:', result)
        if (result.success && result.data && result.data.data) {
          const categories = result.data.data.map(cat => ({
            id: cat.id,
            name: cat.name,
            description: cat.description || '暂无描述',
            icon: cat.icon || 'apps-o',
            color: cat.color || '#174bb5',
            count: cat.questionCount || 0
          }))
          availableCategories.splice(0, availableCategories.length, ...categories)
          console.log('PaperBuilder - 成功加载分类:', categories)
        }
      } catch (error) {
        console.error('加载分类失败:', error)
        // 使用 mock 数据作为后备
        const mockCategories = [
          {
            id: 1,
            name: '数学 - 二次函数',
            description: '关于二次函数的图像、性质等问题',
            icon: 'chart-trending-o',
            color: '#174bb5',
            count: 15
          },
          {
            id: 2,
            name: '物理 - 力学',
            description: '牛顿定律、受力分析相关题目',
            icon: 'fire-o',
            color: '#F4BE7E',
            count: 8
          },
          {
            id: 3,
            name: '化学 - 有机化学',
            description: '有机物的结构、反应机制等',
            icon: 'experiment-o',
            color: '#F8D5A8',
            count: 12
          }
        ]
        availableCategories.splice(0, availableCategories.length, ...mockCategories)
      }
    }

    // 当前草稿题目（从分类详情页「加入组卷」带来）
    const pendingQuestions = reactive([])
    const similarQuery = ref('')
    const similarHint = ref('')

    const searchSimilar = async () => {
      const query = similarQuery.value.trim()
      if (!query) return
      similarHint.value = '正在检索…'
      try {
        const result = await answerAPI.similar(query)
        const found = result.questions || []
        let added = 0
        found.forEach(question => {
          if (!pendingQuestions.some(item => item.id === question.id)) {
            pendingQuestions.push({ ...question, score: question.score || 5 })
            added += 1
          }
        })
        sessionStorage.setItem('pendingPaperQuestions', JSON.stringify(pendingQuestions))
        similarHint.value = added ? `已加入 ${added} 道同类题` : '没有检索到新的错题'
      } catch (error) {
        similarHint.value = '检索失败'
      }
    }

    // 加载草稿题目（从 sessionStorage）
    const loadPendingQuestions = () => {
      const json = sessionStorage.getItem('pendingPaperQuestions')
      if (json) {
        try {
          const list = JSON.parse(json)
          const { ready, blocked } = partitionPaperQuestions(list)
          if (blocked.length) {
            sessionStorage.setItem('pendingPaperQuestions', JSON.stringify(ready))
          }
          pendingQuestions.splice(0, pendingQuestions.length, ...ready.map(q => ({ ...q, score: q.score || 5 })))
        } catch (e) {
          console.error('解析草稿题目失败:', e)
        }
      }
    }

    // 清空草稿
    const clearPending = async () => {
      try {
        await showConfirmDialog({ title: '确认清空', message: '确定要清空当前组卷的所有题目吗？' })
        pendingQuestions.splice(0)
        sessionStorage.removeItem('pendingPaperQuestions')
        showToast({ message: '已清空', type: 'success' })
      } catch (e) { /* 取消 */ }
    }

    // 从草稿中移除单题
    const removePending = (question) => {
      const idx = pendingQuestions.findIndex(q => q.id === question.id)
      if (idx > -1) {
        pendingQuestions.splice(idx, 1)
        sessionStorage.setItem('pendingPaperQuestions', JSON.stringify(pendingQuestions))
      }
    }

    // 将草稿保存为试卷
    const savePendingAsPaper = () => {
      const { ready, blocked } = partitionPaperQuestions(pendingQuestions)
      if (!ready.length) {
        showToast(blocked.length ? '未解析完成的题目不能加入组卷' : '当前组卷没有题目')
        return
      }
      if (blocked.length) {
        pendingQuestions.splice(0, pendingQuestions.length, ...ready.map(q => ({ ...q, score: q.score || 5 })))
        sessionStorage.setItem('pendingPaperQuestions', JSON.stringify(pendingQuestions))
        showToast(`已跳过 ${blocked.length} 道未解析完成的题`)
      }
      let inputValue = '数学练习卷'
      showConfirmDialog({
        title: '保存试卷',
        message: `
          <div style="text-align:left;padding:20px 0;">
            <div style="margin-bottom:8px;color:var(--muted);font-size:14px;">请输入试卷名称</div>
            <input id="pending-paper-title" type="text" value="数学练习卷"
              style="width:100%;padding:12px;border:1px solid var(--line);border-radius:8px;
                     font-size:14px;background:rgba(255,255,255,0.05);color:var(--ink);
                     box-sizing:border-box;" />
          </div>`,
        allowHtml: true,
        confirmButtonText: '保存',
        cancelButtonText: '取消',
        beforeClose: (action) => {
          if (action === 'confirm') {
            const input = document.getElementById('pending-paper-title')
            inputValue = input ? input.value : '数学练习卷'
          }
          return true
        }
      }).then(async () => {
        if (!inputValue || !inputValue.trim()) { showToast('请输入试卷名称'); return }
        try {
          const { paper, localOnly } = await paperAPI.savePaper(
            pendingQuestions.map(q => ({ ...q })),
            inputValue.trim()
          )
          savedPapers.unshift(paper)
          pendingQuestions.splice(0)
          sessionStorage.removeItem('pendingPaperQuestions')
          showToast({ message: localOnly ? '已本地保存' : '试卷保存成功', type: 'success' })
        } catch (e) {
          showToast(e.response?.data?.message || e.message || '保存失败')
        }
      }).catch(() => {})
      setTimeout(() => {
        const input = document.getElementById('pending-paper-title')
        if (input) { input.focus(); input.select() }
      }, 100)
    }

    // 组件挂载
    onMounted(async () => {
      await loadAvailableCategories()
      loadSavedPapers()
      loadPendingQuestions()
    })

    return {
      paperInfo,
      paperStats,
      formatQuestionText,
      formatQuestionHtml,
      selectedCategories,
      allSelectedQuestions,
      availableCategories,
      savedPapers,
      pendingQuestions,
      similarQuery,
      similarHint,
      searchSimilar,
      showDurationPicker,
      showScorePicker,
      showCategorySelector,
      tempSelectedCategories,
      durationOptions,
      scoreOptions,
      calculateTotalScore,
      getDifficultyTagClass,
      getDifficultyText,
      isCategorySelected,
      toggleCategorySelection,
      confirmCategorySelection,
      removeCategory,
      selectQuestions,
      removeQuestion,
      clearAllQuestions,
      clearPending,
      removePending,
      savePendingAsPaper,
      editQuestionScore,
      onDurationConfirm,
      onScoreConfirm,
      previewPaper,
      exportPaper,
      createNewPaper,
      viewPaper,
      exportPaperPDF,
      showExportOptions,
      deletePaperItem
    }
  }
}
</script>

<style scoped>
.paper-builder-page { width: min(100%, var(--reading)); margin: auto; padding: var(--section) var(--gutter); }
.page-header, .paper-stats-card, .paper-stat, .similar-search, .section-header, .paper-header, .pending-question-item, .pending-actions {
  display: flex; align-items: center; gap: 8px;
}
.page-header, .section-header { justify-content: space-between; flex-wrap: wrap; }
.paper-stats-card { margin-block: 16px; gap: 20px; }
.paper-stat { flex-direction: row-reverse; }
.paper-stat-num { font-weight: 700; font-size: 18px; }
.paper-stat-label, .similar-hint, .paper-meta, .pending-count { font-size: var(--small); color: var(--muted); }
.similar-input { flex: 1; }
.similar-btn { padding-inline: 16px; }
.saved-papers-section, .pending-section { margin-top: 24px; }
.pending-section, .paper-card { padding: 16px; border: var(--edge); border-radius: var(--r-lg); background: var(--paper); }
.pending-question-item { border-top: var(--edge); margin-top: 8px; padding-block: 8px; }
.pq-index, .paper-icon { color: var(--brand); font-weight: 700; }
.pq-content, .paper-info { flex: 1; min-width: 0; }
.paper-card { margin-top: 12px; }
.paper-delete-icon { color: var(--danger); }
.empty-state { padding-block: clamp(40px, 10vh, 96px); }
.empty-state :deep(.van-empty__image) { width: 72px; height: 72px; display: grid; place-items: center; color: var(--brand); background: var(--wash); border-radius: var(--r-lg); }
.empty-state :deep(.van-empty__description) { color: var(--ink); font-size: 18px; font-weight: 700; }
.empty-state :deep(.van-empty__bottom) { margin-top: 8px; }
.empty-state p { font-size: var(--small); margin-bottom: 20px; }
</style>

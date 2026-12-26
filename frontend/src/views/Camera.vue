<template>
  <div class="camera-page">
    <button class="web-topbar" @click="$router.push('/profile')">
      <img v-if="avatarUrl" class="web-avatar" :src="avatarUrl" alt="" />
      <AppIcon v-else name="user" size="20" />
      <span>{{ greeting || '智卷错题通' }}</span>
      <AppIcon name="arrow" size="16" />
    </button>
    <div class="content-container sheet">
        <div v-if="!selectedImages.length" class="product-guide">
          <h1 class="guide-title">错题本整理助手</h1>
          <p class="guide-subtitle">拍下试卷，选出想要订正的题目。</p>
          <WorkbookArt scan class="scan" />
        </div>
        <!-- 已选择的图片预览 -->
        <div v-else class="image-preview-area">
          <h2>待识别照片 <span>{{ selectedImages.length }} / 10</span></h2>
          <div class="image-grid">
            <div
              v-for="(image, index) in selectedImages"
              :key="index"
              class="image-item card-interactive"
            >
              <img :src="image.url" alt="错题照片" class="preview-image" />
              <div class="image-overlay">
                <button class="icon-button" aria-label="移除照片" @click="removeImage(index)"><AppIcon name="cross" /></button>
              </div>
            </div>
            <button
              v-if="selectedImages.length < 10"
              class="image-item add-tile"
              type="button"
              @click="selectFromGallery"
            >
              <AppIcon name="plus" /> 继续添加
            </button>
          </div>
        </div>

        <!-- 操作按钮区域 -->
        <div class="action-area">
          <div class="action-buttons">
            <van-button
              :type="selectedImages.length ? 'default' : 'primary'"
              size="large"
              @click="takePhoto"
              :disabled="processing"
            >
              <AppIcon name="camera" />开始拍照
            </van-button>

            <van-button
              type="default"
              size="large"
              @click="selectFromGallery"
              :disabled="processing"
            >
              <AppIcon name="photo" />从相册选择
            </van-button>
          </div>

          <!-- 处理按钮 -->
          <van-button
            v-if="selectedImages.length > 0"
            type="primary"
            size="large"
            block
            :loading="processing"
            @click="processImages"
            class="process-btn"
          >
            {{ processing ? '正在识别中...' : (selectedImages.length > 1 ? `开始识别 (${selectedImages.length}张 · 自动合并跨页题)` : '开始识别') }}
          </van-button>
        </div>
    </div>
    <div v-if="!selectedImages.length" class="guide-features">
      <div><AppIcon name="camera" /><h4>拍照识别</h4><p>一次最多 10 张</p></div>
      <div><AppIcon name="grid" /><h4>智能分类</h4><p>按学科整理</p></div>
      <div><AppIcon name="paper" /><h4>组卷练习</h4><p>支持导出打印</p></div>
    </div>

    <!-- 最近处理记录 -->
    <div v-if="recentRecords.length > 0" class="recent-section">
      <h3>最近处理</h3>
      <div class="recent-list sheet">
        <div
          v-for="record in recentRecords"
          :key="record.id"
          class="recent-item"
          @click="viewRecord(record)"
        >
          <div class="recent-info">
            <p class="recent-title">{{ record.title }}</p>
            <p class="recent-time">{{ formatTime(record.createdAt) }}</p>
          </div>
          <AppIcon name="arrow" />
        </div>
      </div>
    </div>

    <!-- 文件上传组件（隐藏） -->
    <input
      ref="fileInput"
      type="file"
      accept="image/*"
      :multiple="!captureMode"
      :capture="captureMode ? 'environment' : undefined"
      style="display: none"
      @change="handleFileSelect"
    />

    <!-- 底部导航 -->
    <AppTabBar />
  </div>
</template>

<script>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { imageRecognitionAPI } from '../api/recognition'
import { apiClient, resolveUploadUrl } from '../api/config'
import categoryAPI from '../api/category'
import { isPendingQuestion } from '../utils/questionFormat'
import AppTabBar from '../components/AppTabBar.vue'
import { getProfile } from '../utils/auth'

export default {
  name: 'Homepage',
  components: { AppTabBar },
  setup() {
    const router = useRouter()
    const greeting = ref('')
    const avatarUrl = ref('')

    const processing = ref(false)
    const selectedImages = reactive([])
    const recentRecords = reactive([])
    const fileInput = ref(null)
    const captureMode = ref(false)

    // 读取设置里的图片质量（对齐小程序：高清/标准/省流）
    const getImageQuality = () => {
      try {
        const s = JSON.parse(localStorage.getItem('app_settings') || '{}')
        return s.imageQuality || 'high'
      } catch {
        return 'high'
      }
    }

    // 按质量压缩图片，加快上传与识别
    const compressImage = (file) => {
      const quality = getImageQuality()
      const presets = {
        high: { quality: 0.92, maxWidth: 2400 },
        medium: { quality: 0.75, maxWidth: 1600 },
        low: { quality: 0.55, maxWidth: 1080 }
      }
      const preset = presets[quality] || presets.high
      return new Promise((resolve) => {
        try {
          import(/* webpackChunkName: "image-compressor" */ 'compressorjs')
            .then(({ default: Compressor }) => {
              new Compressor(file, {
                quality: preset.quality,
                maxWidth: preset.maxWidth,
                convertSize: Infinity,
                success: (result) => resolve(result),
                error: () => resolve(file)
              })
            })
            .catch(() => resolve(file))
        } catch {
          resolve(file)
        }
      })
    }

    // 确保所有响应式数据都有初始值
    if (!selectedImages) {
      selectedImages.splice(0, selectedImages.length)
    }
    if (!recentRecords) {
      recentRecords.splice(0, recentRecords.length)
    }

    // 拍照功能（移动端唤起摄像头，桌面端退化为文件选择）
    const takePhoto = async () => {
      captureMode.value = true
      await nextTick()
      fileInput.value.click()
    }

    // 从相册选择
    const selectFromGallery = async () => {
      captureMode.value = false
      await nextTick()
      fileInput.value.click()
    }

    const MAX_IMAGES = 10

    // 处理文件选择（最多 10 张）
    const handleFileSelect = (event) => {
      const files = Array.from(event.target.files || []).filter((f) => f.type.startsWith('image/'))
      if (!files.length) return
      const room = MAX_IMAGES - selectedImages.length
      if (room <= 0) {
        showToast('一次最多选 10 张')
        event.target.value = ''
        return
      }
      files.slice(0, room).forEach((file) => {
        selectedImages.push({
          file,
          url: URL.createObjectURL(file),
          name: file.name
        })
      })
      if (files.length > room) showToast('一次最多选 10 张')
      event.target.value = ''
    }

    // 移除图片
    const removeImage = (index) => {
      selectedImages.splice(index, 1)
    }

    // 处理图片识别
    const processImages = async () => {
      if (selectedImages.length === 0) {
        showToast('请先选择图片')
        return
      }

      processing.value = true

      try {
        // 按图片质量设置压缩后再识别
        const compressed = await Promise.all(
          selectedImages.map(async (img) => ({
            ...img,
            file: await compressImage(img.file)
          }))
        )
        // 多张图一次进多模态模型，跨页题目由服务端合并
        const results = await imageRecognitionAPI.recognizeImages(compressed)
        const payload = results.data || {}
        const segments = payload.questions || []
        if (!segments.length) {
          showToast('未识别到题目')
          return
        }

        const serverUrls = payload.imageUrls || (payload.imageUrl ? [payload.imageUrl] : [])
        const pages = compressed.map((img, i) => ({
          tempFilePath: img.url,
          imageUrl: serverUrls[i] || payload.imageUrl || img.url,
          segments: segments.filter((s) => (s.pageIndex || 0) === i)
        }))
        const firstIndex = Math.max(0, pages.findIndex((p) => p.segments.length))

        sessionStorage.setItem('recognitionDraft', JSON.stringify({
          tempFilePath: pages[firstIndex].tempFilePath,
          imageUrl: pages[firstIndex].imageUrl,
          segments: pages[firstIndex].segments,
          pages,
          pageIndex: firstIndex,
          crossPageCount: payload.crossPageCount || 0,
          elapsedMs: payload.elapsedMs || 0
        }))

        if (payload.crossPageCount > 0) {
          showToast(`已合并 ${payload.crossPageCount} 道跨页题目`)
        }

        selectedImages.splice(0)
        await router.push('/question-selector')
        loadRecentRecords()
      } catch (error) {
        console.error('图像识别失败:', error)
        showToast('识别失败，请重试')
      } finally {
        processing.value = false
      }
    }

    // 查看记录
    const viewRecord = (record) => {
      if (record.categoryId) {
        router.push(`/category/${record.categoryId}`)
      } else {
        showToast('未找到该题目的分类')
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

    // 生成最近记录标题
    const buildRecentTitle = (question) => {
      const categoryName = question.category || '未分类'
      const plainContent = (question.content || '').replace(/\s+/g, ' ').trim()
      if (!plainContent) {
        return `${categoryName}题`
      }
      const shortContent = plainContent.length > 22
        ? `${plainContent.slice(0, 22)}...`
        : plainContent
      return `${categoryName}题 - ${shortContent}`
    }

    // 加载最近记录（真实数据）
    const loadRecentRecords = async () => {
      try {
        const [categoriesResponse, questionsResponse] = await Promise.all([
          categoryAPI.getCategories(),
          apiClient.get('/questions')
        ])

        const categories = categoriesResponse?.data?.data || []
        const questions = questionsResponse?.data?.data || []

        if (!Array.isArray(questions) || questions.length === 0) {
          recentRecords.splice(0)
          return
        }

        const categoryIdMap = new Map()
        categories.forEach((category) => {
          if (category?.name) {
            categoryIdMap.set(String(category.name).trim(), category.id)
          }
        })

        const records = questions
          .filter(q => !isPendingQuestion(q))
          .slice(0, 10)
          .map((question) => ({
          id: question.id,
          title: buildRecentTitle(question),
          createdAt: question.createdAt,
          categoryId: categoryIdMap.get(String(question.category || '').trim()) || null
        }))

        recentRecords.splice(0, recentRecords.length, ...records)
      } catch (error) {
        console.error('加载最近记录失败:', error)
        recentRecords.splice(0)
      }
    }



    // 组件挂载时加载数据
    onMounted(async () => {
      const p = getProfile() || {}
      avatarUrl.value = resolveUploadUrl(p.avatarUrl)
      const h = new Date().getHours()
      const prefix = h < 6 ? '夜深了' : h < 12 ? '早上好' : h < 18 ? '下午好' : '晚上好'
      greeting.value = p.nickName ? prefix + '，' + p.nickName : prefix
      await loadRecentRecords()
    })

    return {
      greeting,
      avatarUrl,
      processing,
      selectedImages,
      recentRecords,
      fileInput,
      captureMode,
      takePhoto,
      selectFromGallery,
      handleFileSelect,
      removeImage,
      processImages,
      viewRecord,
      formatTime
    }
  }
}
</script>

<style scoped>
.camera-page { max-width: var(--workspace); margin: auto; padding: 12px var(--gutter); }
.web-topbar { display: flex; gap: 8px; align-items: center; padding: 0; color: var(--body); margin-bottom: 12px; font-size: var(--small); }
.web-avatar { width: 32px; height: 32px; border-radius: 50%; object-fit: cover; }
.content-container { padding: 24px 16px 16px; }
.guide-title { text-align: center; }
.guide-subtitle { text-align: center; color: var(--muted); margin-top: 8px; }
.scan { width: min(100%, 360px); display: block; margin: 16px auto 20px; }
.action-buttons { display: flex; gap: 12px; }
.action-buttons .van-button { flex: 1; padding: 0 4px; font-size: var(--copy); }
.process-btn { margin-top: 12px; }
.guide-features { display: grid; grid-template-columns: repeat(3, 1fr); text-align: center; padding: 24px 0; }
.guide-features svg { color: var(--brand); margin-bottom: 8px; }
.guide-features p { margin-top: 4px; font-size: var(--caption); color: var(--muted); }
.recent-section { margin-top: 12px; }
.recent-list { margin-top: 12px; }
.recent-item { display: flex; align-items: center; justify-content: space-between; padding: 12px 16px; gap: 12px; }
.recent-item + .recent-item { border-top: var(--edge); }
.recent-title { font-weight: 600; }
.recent-time { margin-top: 4px; color: var(--muted); font-size: var(--small); }
.image-preview-area h2 { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 16px; }
.image-preview-area h2 span { color: var(--muted); font-size: var(--small); }
.image-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(134px, 100%), 1fr)); gap: 12px; margin-bottom: 20px; }
.image-item { position: relative; border-radius: var(--r-sm); border: var(--edge); background: var(--desk); }
.preview-image { display: block; width: 100%; height: 168px; object-fit: contain; }
.image-overlay { position: absolute; right: 4px; top: 4px; }
.icon-button { background: var(--paper); border: var(--edge); }
.add-tile { border-style: dashed; border-color: var(--brand); }
@media (min-width: 860px) {
  .camera-page { padding-top: 32px; }
  .content-container:has(.image-preview-area) { display: grid; grid-template-columns: 1fr 280px; align-items: center; gap: 32px; padding: 32px; }
  .image-grid { grid-template-columns: repeat(2, 1fr); margin-bottom: 0; }
  .preview-image { height: 204px; }
  .content-container:has(.scan) { display: grid; grid-template-columns: 1fr 1fr; align-items: end; padding: 40px 48px; gap: 32px; }
  .product-guide { display: contents; }
  .guide-title, .guide-subtitle { grid-column: 1; text-align: left; }
  .guide-subtitle { align-self: start; font-size: 16px; margin-top: -16px; }
  .scan { grid-area: 1 / 2 / 4; width: 100%; margin: 0; }
  .action-area { align-self: start; }
  .image-preview-area + .action-area { align-self: center; }
  .guide-features > div { display: grid; grid-template-columns: auto auto; justify-content: center; text-align: left; column-gap: 16px; }
  .guide-features svg { grid-row: span 2; align-self: center; margin: 0; width: 28px; height: 28px; }
  .guide-features p { font-size: var(--small); }
}
</style>

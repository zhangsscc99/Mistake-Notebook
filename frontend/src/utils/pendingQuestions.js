import { apiClient } from '../api/config'
import { decoratePendingItem, isPendingQuestion } from './questionFormat'

export async function fetchPendingQuestions() {
  // 后端 /questions/pending 直接返回待解析/处理中/失败的题目（基于真实 aiStatus）
  try {
    const res = await apiClient.get('/questions/pending')
    const list = res.data?.data || res.data || []
    if (Array.isArray(list)) {
      return list.filter(isPendingQuestion).map((q, i) => decoratePendingItem(q, i))
    }
  } catch (e) {
    // 回退到全量查询 + 启发式过滤（兼容旧后端）
    const res = await apiClient.get('/questions')
    const list = res.data?.data || res.data || []
    if (Array.isArray(list)) {
      return list.filter(isPendingQuestion).map((q, i) => decoratePendingItem(q, i))
    }
  }
  return []
}

/**
 * 解析中和解析失败是两种状态，不能混在一个「解析中」里给用户看。
 * 失败的题不会自己好转，得让用户去重试或删除。
 */
export function splitPending(list) {
  const all = list || []
  return {
    analyzing: all.filter((q) => q.isAnalyzing),
    failed: all.filter((q) => q.isFailed)
  }
}

export function startPendingPoll(onUpdate, intervalMs = 5000) {
  let timer = null
  let stopped = false
  let polling = false

  const tick = async () => {
    if (stopped || polling) return
    polling = true
    try {
      const list = await fetchPendingQuestions()
      if (!stopped) onUpdate(list)
    } catch (e) {
      console.warn('pending poll error', e)
    } finally {
      polling = false
    }
  }

  tick()
  timer = setInterval(tick, intervalMs)

  return () => {
    stopped = true
    if (timer) clearInterval(timer)
  }
}

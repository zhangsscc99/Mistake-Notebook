import { apiClient } from './config'

const CLIENT_ID_KEY = 'ai_chat_client_id'

// 生成/读取稳定的客户端标识，作为后端 SQL 记忆的主键维度
function getClientId() {
  try {
    let id = localStorage.getItem(CLIENT_ID_KEY)
    if (!id) {
      id = 'web-' + (crypto?.randomUUID ? crypto.randomUUID() : (Date.now().toString(36) + Math.random().toString(36).slice(2)))
      localStorage.setItem(CLIENT_ID_KEY, id)
    }
    return id
  } catch {
    return 'web-anonymous'
  }
}

const answerAPI = {
  getClientId,

  async similar(query) {
    const res = await apiClient.post('/answer/similar', { query })
    const body = res.data
    if (body?.success) {
      return {
        questions: Array.isArray(body.data?.questions) ? body.data.questions : [],
        trace: body.data?.trace || null
      }
    }
    return { questions: [], trace: null }
  },

  async chat(messages, questionContext = '') {
    try {
      const res = await apiClient.post('/answer/chat', {
        messages,
        questionContext,
        clientId: getClientId()
      })
      const body = res.data
      if (body?.success && body?.data?.reply) {
        return {
          success: true,
          reply: body.data.reply,
          remaining: body.data.remaining,
          isVip: body.data.isVip === 'true' || body.data.isVip === true,
          citations: Array.isArray(body.data.citations) ? body.data.citations : [],
          trace: body.data.trace && typeof body.data.trace === 'object' ? body.data.trace : null
        }
      }
      return {
        success: false,
        quota: body?.errorCode === 'QUOTA_EXCEEDED',
        reply: body?.message || '抱歉，我这边出了点问题，请稍后再试。'
      }
    } catch (e) {
      const body = e.response?.data
      if (e.response?.status === 429 || body?.errorCode === 'QUOTA_EXCEEDED') {
        return {
          success: false,
          quota: true,
          reply: body?.message || '今日免费对话次数已用完，开通会员可不限量'
        }
      }
      throw e
    }
  },

  async getQuota() {
    try {
      const res = await apiClient.get('/answer/quota')
      return res.data?.data || { remaining: -1, isVip: false, allowed: true }
    } catch {
      return { remaining: -1, isVip: false, allowed: true }
    }
  },

  // 从后端 SQL 读取记忆状态，用于个性化问候
  async getMemoryStatus() {
    try {
      const res = await apiClient.get('/answer/memory-status', {
        params: { clientId: getClientId() }
      })
      const data = res.data?.data
      if (data) {
        return {
          hasMemory: !!data.hasMemory,
          lastQuestions: data.lastQuestions || [],
          topics: data.topics || [],
          summary: data.summary || '',
          profile: data.profile || {},
          preferences: data.preferences || [],
          weaknesses: data.weaknesses || [],
          mistakePatterns: data.mistakePatterns || []
        }
      }
    } catch (e) {
      // ignore
    }
    return {
      hasMemory: false,
      lastQuestions: [],
      topics: [],
      summary: '',
      profile: {},
      preferences: [],
      weaknesses: [],
      mistakePatterns: []
    }
  },

  // 对话结束后让后端异步总结并持久化记忆（离开页面时调用）
  async persistSessionMemory(messages, questionContext) {
    const apiMessages = (messages || [])
      .filter(m => (m.role === 'user' || m.role === 'assistant') && m.content)
      .map(m => ({ role: m.role, content: String(m.content) }))
    if (!apiMessages.some(m => m.role === 'user')) return
    try {
      await apiClient.post('/answer/summarize', {
        messages: apiMessages,
        questionContext: questionContext || '',
        clientId: getClientId()
      })
    } catch (e) {
      // ignore
    }
  }
}

export default answerAPI

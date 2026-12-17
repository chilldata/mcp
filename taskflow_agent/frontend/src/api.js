const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')

async function request(path, options = {}) {
  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: { 'Content-Type': 'application/json', ...options.headers },
    })
  } catch {
    throw new Error('서버에 연결할 수 없습니다. 백엔드가 실행 중인지 확인해 주세요.')
  }

  const data = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(data?.detail || `요청에 실패했습니다. (HTTP ${response.status})`)
  }
  return data
}

export const fetchTasks = () => request('/tasks')

export const createTask = (title) =>
  request('/tasks', { method: 'POST', body: JSON.stringify({ title }) })

export const completeTask = (taskId) =>
  request(`/tasks/${taskId}/complete`, { method: 'PATCH' })

// 자연어 요청을 백엔드 Agent 연동 API로 전달한다. (LLM 호출은 백엔드에서만 수행)
export const sendAgentMessage = (message) =>
  request('/agent/chat', { method: 'POST', body: JSON.stringify({ message }) })

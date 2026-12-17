import { useCallback, useEffect, useState } from 'react'
import { completeTask, createTask, fetchTasks } from './api.js'
import ChatPanel from './ChatPanel.jsx'

const dateFormatter = new Intl.DateTimeFormat('ko-KR', {
  dateStyle: 'medium',
  timeStyle: 'short',
})

export default function App() {
  const [tasks, setTasks] = useState([])
  const [title, setTitle] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [completingId, setCompletingId] = useState(null)
  const [error, setError] = useState('')

  const loadTasks = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setTasks(await fetchTasks())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadTasks()
  }, [loadTasks])

  const handleSubmit = async (event) => {
    event.preventDefault()
    const trimmed = title.trim()
    if (!trimmed) {
      setError('할 일 제목을 입력해 주세요.')
      return
    }
    setSubmitting(true)
    setError('')
    try {
      const created = await createTask(trimmed)
      setTasks((prev) => [...prev, created])
      setTitle('')
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleComplete = async (taskId) => {
    setCompletingId(taskId)
    setError('')
    try {
      const updated = await completeTask(taskId)
      setTasks((prev) => prev.map((task) => (task.id === updated.id ? updated : task)))
    } catch (err) {
      setError(err.message)
    } finally {
      setCompletingId(null)
    }
  }

  const completedCount = tasks.filter((task) => task.completed).length

  return (
    <div className="layout">
      <main className="container">
        <header className="header">
          <h1>TaskFlow</h1>
          <p className="subtitle">오늘 할 일을 관리하세요</p>
        </header>

        <section className="stats" aria-label="할 일 통계">
          <div className="stat">
            <span className="stat-label">전체</span>
            <span className="stat-value">{tasks.length}</span>
          </div>
          <div className="stat">
            <span className="stat-label">완료</span>
            <span className="stat-value done">{completedCount}</span>
          </div>
          <div className="stat">
            <span className="stat-label">남은 일</span>
            <span className="stat-value">{tasks.length - completedCount}</span>
          </div>
        </section>

        <form className="add-form" onSubmit={handleSubmit}>
          <input
            type="text"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="새로운 할 일을 입력하세요"
            maxLength={200}
            disabled={submitting}
            aria-label="새로운 할 일"
          />
          <button type="submit" disabled={submitting || !title.trim()}>
            {submitting ? '추가 중…' : '추가'}
          </button>
        </form>

        {error && (
          <div className="alert" role="alert">
            <span>{error}</span>
            <button type="button" className="link-button" onClick={loadTasks}>
              다시 불러오기
            </button>
          </div>
        )}

        <section className="list-section">
          <div className="list-header">
            <h2>할 일 목록</h2>
            <button type="button" className="ghost-button" onClick={loadTasks} disabled={loading}>
              {loading ? '불러오는 중…' : '새로고침'}
            </button>
          </div>

          {loading && tasks.length === 0 ? (
            <p className="empty">할 일을 불러오는 중입니다…</p>
          ) : tasks.length === 0 ? (
            <p className="empty">등록된 할 일이 없습니다. 첫 번째 할 일을 추가해 보세요.</p>
          ) : (
            <ul className="task-list">
              {tasks.map((task) => (
                <li key={task.id} className={`task ${task.completed ? 'completed' : ''}`}>
                  <div className="task-body">
                    <span className="task-title">{task.title}</span>
                    <span className="task-date">{dateFormatter.format(new Date(task.created_at))}</span>
                  </div>
                  {task.completed ? (
                    <span className="badge">완료됨</span>
                  ) : (
                    <button
                      type="button"
                      className="complete-button"
                      onClick={() => handleComplete(task.id)}
                      disabled={completingId === task.id}
                    >
                      {completingId === task.id ? '처리 중…' : '완료'}
                    </button>
                  )}
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>

      {/* Agent 실행 성공 후 할 일 목록을 서버에서 다시 불러온다. */}
      <ChatPanel onAgentSuccess={loadTasks} />
    </div>
  )
}

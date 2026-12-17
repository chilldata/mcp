import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { sendAgentMessage } from './api.js'

const MESSAGE_MAX_LENGTH = 1000

const EXAMPLES = ['할 일 목록 보여 줘', '오늘 할 일에 운동하기 추가해 줘', '3번 할 일 완료해 줘']

export default function ChatPanel({ onAgentSuccess }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [pending, setPending] = useState(false)
  const nextId = useRef(1)
  const listRef = useRef(null)

  useEffect(() => {
    const list = listRef.current
    if (list) list.scrollTop = list.scrollHeight
  }, [messages, pending])

  const addMessage = (role, text) => {
    const id = nextId.current++
    setMessages((prev) => [...prev, { id, role, text }])
  }

  const send = async (text) => {
    const message = text.trim()
    if (!message || pending) return
    addMessage('user', message)
    setInput('')
    setPending(true)
    try {
      const { answer } = await sendAgentMessage(message)
      addMessage('agent', answer)
      onAgentSuccess?.()
    } catch (err) {
      addMessage('error', err.message)
    } finally {
      setPending(false)
    }
  }

  const handleSubmit = (event) => {
    event.preventDefault()
    send(input)
  }

  const handleKeyDown = (event) => {
    // 한글 조합 중 Enter는 무시해 마지막 글자가 중복 전송되지 않게 한다.
    if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault()
      send(input)
    }
  }

  return (
    <aside className="chat-panel" aria-label="AI 채팅">
      <div className="chat-header">
        <h2>AI 어시스턴트</h2>
        <p className="chat-subtitle">자연어로 할 일을 조회·추가·완료하세요</p>
      </div>

      <div className="chat-messages" ref={listRef} aria-live="polite">
        {messages.length === 0 && !pending ? (
          <div className="chat-empty">
            <p>이렇게 요청해 보세요</p>
            <div className="chat-examples">
              {EXAMPLES.map((example) => (
                <button key={example} type="button" className="chip" onClick={() => setInput(example)}>
                  {example}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <div key={msg.id} className={`bubble ${msg.role}`} role={msg.role === 'error' ? 'alert' : undefined}>
              {msg.role === 'agent' ? (
                // Agent 응답은 마크다운(표·굵게·목록)으로 렌더링한다.
                <div className="markdown">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.text}</ReactMarkdown>
                </div>
              ) : (
                msg.text
              )}
            </div>
          ))
        )}
        {pending && (
          <div className="bubble agent pending" aria-label="응답 대기 중">
            응답을 기다리는 중<span className="dots" aria-hidden="true" />
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="메시지를 입력하세요 (Shift+Enter 줄바꿈)"
          maxLength={MESSAGE_MAX_LENGTH}
          rows={2}
          disabled={pending}
          aria-label="AI에게 보낼 메시지"
        />
        <button type="submit" disabled={pending || !input.trim()}>
          {pending ? '전송 중…' : '전송'}
        </button>
      </form>
    </aside>
  )
}

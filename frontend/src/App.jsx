import { useState } from 'react'
import './App.css'
import { getStats, sendChatMessage } from './services/api'

function App() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([])
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState('')
  const [stats, setStats] = useState({ total: 0, resolved: 0, escalated: 0 })
  const [currentCategory, setCurrentCategory] = useState('—')

  async function refreshStats() {
    try { setStats(await getStats()) } catch { }
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const trimmedMessage = message.trim()
    if (!trimmedMessage || isSending) return

    setMessages((current) => [...current, { role: 'customer', text: trimmedMessage }])
    setMessage('')
    setError('')
    setIsSending(true)

    try {
      const response = await sendChatMessage(trimmedMessage)
      setMessages((current) => [...current, { role: 'ai', text: response.answer, metadata: response }])
      setCurrentCategory(response.category.replace('_', ' '))
      refreshStats()
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setIsSending(false)
    }
  }

  return (
    <main className="app-shell">
      <header className="app-header">
        <div className="brand-lockup"><div className="brand-mark">S</div><div><strong>SupportAI</strong><span>Customer Support AI Employee</span></div></div>
        <div className="eyebrow"><span className="status-dot" /> AI Online</div>
      </header>
      <section className="chat-layout">
        <div className="chat-panel">
          <div className="chat-intro"><span className="overline">CloudDesk support workspace</span><h1>How can we help?</h1><p>Ask a support question and our AI employee will guide you.</p></div>
          <div className="suggestions"><span>Try asking</span>{['How do I reset my password?', 'Why was I charged twice?', 'My application is showing a blank screen.', 'How can I update my payment method?'].map((suggestion) => <button type="button" key={suggestion} onClick={() => setMessage(suggestion)}>{suggestion}</button>)}</div>
          <div className="messages" aria-live="polite">
            {messages.length === 0 && <div className="empty-state">Your conversation will appear here.</div>}
            {messages.map((item, index) => <div className={`message ${item.role}`} key={`${item.role}-${index}`}><span className="message-label">{item.role === 'customer' ? 'You' : 'SupportAI'}</span>{item.text && <p>{item.text}</p>}{item.metadata && <div className="metadata"><span><b>Category</b>{item.metadata.category.replace('_', ' ')}</span><span><b>Confidence</b>{Math.round(item.metadata.confidence * 100)}%</span><span><b>Status</b>{item.metadata.status}</span>{item.metadata.source && <span><b>Source</b>{item.metadata.source}</span>}</div>}{item.metadata?.reason && <div className="escalation-reason"><strong>Human support required</strong><span>{item.metadata.reason}</span></div>}</div>)}
            {isSending && <div className="message ai"><span className="message-label">SupportAI</span><p className="typing">Thinking<span>.</span><span>.</span><span>.</span></p></div>}
          </div>
          {error && <div className="error-message" role="alert">{error}</div>}
          <form className="chat-input" onSubmit={handleSubmit}><input value={message} onChange={(event) => setMessage(event.target.value)} placeholder="Ask a CloudDesk support question..." aria-label="Support question" maxLength={2000} /><button type="submit" disabled={isSending || !message.trim()}>Send <span aria-hidden="true">→</span></button></form>
        </div>
        <aside className="info-panel"><div><span className="overline">At a glance</span><h2>Support desk</h2></div><div className="stat"><strong>{stats.total}</strong><span>Conversations</span></div><div className="stat"><strong>{stats.resolved}</strong><span>Resolved</span></div><div className="stat"><strong>{stats.escalated}</strong><span>Escalated</span></div><div className="stat"><strong className="category-value">{currentCategory}</strong><span>Current category</span></div><div className="aside-note">Answers are grounded in CloudDesk support documentation. Uncertain questions are routed for human review.</div></aside>
      </section>
    </main>
  )
}

export default App

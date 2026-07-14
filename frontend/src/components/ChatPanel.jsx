import { Bot, Send, UserRound } from "lucide-react"
import React, { useState } from "react"

export default function ChatPanel({ selectedProviderId, onAsk }) {
  const [message, setMessage] = useState("Why was Dr. John Smith rejected?")
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(false)

  async function submit(event) {
    event.preventDefault()
    const trimmed = message.trim()
    if (!trimmed || loading) return
    setLoading(true)
    setHistory((items) => [...items, { role: "user", content: trimmed }])
    setMessage("")
    try {
      const response = await onAsk(trimmed, selectedProviderId)
      setHistory((items) => [...items, { role: "assistant", content: response.answer }])
    } catch (error) {
      setHistory((items) => [...items, { role: "assistant", content: error.message || "Request failed." }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="flex min-h-[520px] flex-col rounded-xl border border-line/70 bg-surface/85 shadow-[0_24px_60px_-36px_rgba(0,0,0,0.85)]">
      <div className="border-b border-line/70 p-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-white">
          <Bot size={18} className="text-mint" />
          Credentialing Chat
        </div>
      </div>
      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto p-4">
        {history.length === 0 && (
          <div className="rounded-lg border border-line/60 bg-ink/70 p-4 text-sm leading-6 text-slate-300">
            Ask about rejections, expired licenses, hospital affiliation, payer participation, OIG flags, NPDB reports, specialties, or pending approvals.
          </div>
        )}
        {history.map((item, index) => (
          <div key={`${item.role}-${index}`} className={`flex gap-3 ${item.role === "user" ? "justify-end" : "justify-start"}`}>
            {item.role === "assistant" && <Bot className="mt-2 shrink-0 text-mint" size={18} />}
            <div
              className={`max-w-[86%] rounded-lg border px-4 py-3 text-sm leading-6 shadow-[0_12px_30px_-24px_rgba(0,0,0,0.8)] ${
                item.role === "user" ? "border-mint/60 bg-mint/10 text-slate-100" : "border-line/60 bg-ink/85 text-slate-300"
              }`}
            >
              {item.content}
            </div>
            {item.role === "user" && <UserRound className="mt-2 shrink-0 text-mint" size={18} />}
          </div>
        ))}
      </div>
      <form onSubmit={submit} className="flex gap-2 border-t border-line/70 p-4">
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Ask a graph-grounded question"
          className="h-11 min-w-0 flex-1 rounded-lg border border-line/70 bg-ink px-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-mint focus:ring-2 focus:ring-mint/20"
        />
        <button className="flex h-11 w-11 items-center justify-center rounded-lg bg-mint text-ink transition hover:bg-mint/90 disabled:opacity-60" type="submit" disabled={loading} title="Send">
          <Send size={18} />
        </button>
      </form>
    </section>
  )
}

import { Clock3 } from "lucide-react"
import React from "react"
import { shortDate } from "../lib/format"

export default function Timeline({ credentialing }) {
  return (
    <section className="rounded-xl border border-line/70 bg-surface/80 p-5 shadow-[0_22px_60px_-36px_rgba(0,0,0,0.8)]">
      <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
        <Clock3 size={18} className="text-ember" />
        Credentialing Timeline
      </div>
      <div className="space-y-3">
        {(credentialing?.timeline || []).map((event) => (
          <div key={event.id} className="grid grid-cols-[104px_1fr] gap-4 rounded-lg border border-line/60 bg-ink/70 p-3">
            <div className="text-xs text-slate-400">{shortDate(event.event_date)}</div>
            <div className="min-w-0">
              <div className="truncate text-sm font-semibold text-slate-100">{event.title}</div>
              <div className="mt-1 text-sm leading-6 text-slate-400">{event.description}</div>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

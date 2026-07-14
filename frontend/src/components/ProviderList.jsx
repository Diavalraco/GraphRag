import { Building2, IdCard, Search } from "lucide-react"
import React from "react"
import StatusBadge from "./StatusBadge"

export default function ProviderList({ providers, selectedId, query, onQuery, onSelect }) {
  return (
    <section className="relative flex min-h-0 flex-col border-r border-line/70 bg-[#060812]/85 backdrop-blur-sm">
      <div className="border-b border-line/70 p-4">
        <div className="mb-4 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-line/60 bg-ink/70 text-mint">
            <IdCard size={21} />
          </div>
          <div>
            <h1 className="text-sm font-semibold uppercase tracking-[0.12em] text-slate-300">Credentialing Graph</h1>
            <p className="text-sm text-slate-500">Search and compare providers</p>
          </div>
        </div>
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-2.5 text-slate-500" size={18} />
          <input
            value={query}
            onChange={(event) => onQuery(event.target.value)}
            placeholder="Search providers, NPI, status"
            className="h-11 w-full rounded-lg border border-line/70 bg-ink px-10 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-mint focus:ring-2 focus:ring-mint/20"
          />
        </div>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto p-3">
        <div className="space-y-2">
          {providers.map((provider) => (
            <button
              key={provider.id}
              onClick={() => onSelect(provider.id)}
              className={`w-full rounded-xl border p-3.5 text-left transition shadow-[0_18px_40px_-32px_rgba(0,0,0,0.8)] ${
                selectedId === provider.id
                  ? "border-mint/70 bg-mint/10 ring-1 ring-mint/30"
                  : "border-line/70 bg-surface/80 hover:border-slate-500/80 hover:-translate-y-[1px]"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="truncate text-sm font-semibold text-white">{provider.name}</div>
                  <div className="mt-1 text-xs text-slate-500">{provider.npi} · {provider.state}</div>
                </div>
                <StatusBadge value={provider.credentialing_status} />
              </div>
              <div className="mt-3 flex items-center gap-2 text-xs text-slate-400">
                <Building2 size={14} className="text-slate-500" />
                <span className="truncate">{provider.primary_hospital || "No hospital"}</span>
              </div>
              <div className="mt-2 flex flex-wrap gap-2">
                <StatusBadge value={provider.license_status} />
                <StatusBadge value={provider.oig_status} />
              </div>
            </button>
          ))}
        </div>
      </div>
    </section>
  )
}

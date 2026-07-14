import { GitBranch } from "lucide-react"
import React from "react"

export default function RelationshipViewer({ graph }) {
  if (!graph?.nodes?.length) {
    return <div className="rounded-xl border border-line/70 bg-surface/80 p-5 text-sm text-slate-400 shadow-[0_20px_50px_-32px_rgba(0,0,0,0.75)]">No relationship graph loaded.</div>
  }

  const provider = graph.nodes.find((node) => node.type === "provider")
  const edges = graph.edges.filter((edge) => edge.source === provider?.id)

  return (
    <section className="rounded-xl border border-line/70 bg-surface/80 p-5 shadow-[0_22px_60px_-36px_rgba(0,0,0,0.8)]">
      <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
        <GitBranch size={18} className="text-mint" />
        Relationship Viewer
      </div>
      <div className="overflow-x-auto">
        <div className="flex min-w-max items-center gap-3">
          <div className="rounded-lg border border-mint/40 bg-mint/10 px-4 py-3 text-sm font-semibold text-white">{provider?.label}</div>
          <div className="text-slate-500">→</div>
          <div className="grid gap-3">
            {edges.map((edge) => {
              const target = graph.nodes.find((node) => node.id === edge.target)
              return (
                <div key={edge.id} className="flex items-center gap-3">
                  <span className="w-32 rounded-md border border-line/60 bg-ink px-3 py-2 text-xs text-slate-300">{edge.label}</span>
                  <span className="text-slate-500">→</span>
                  <span className="rounded-lg border border-line/60 bg-ink/80 px-4 py-3 text-sm text-slate-200">{target?.type}: {target?.label}</span>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}

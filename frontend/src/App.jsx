import { Activity, AlertTriangle, CheckCircle2, Loader2, Search } from "lucide-react"
import React, { useEffect, useMemo, useState } from "react"
import { getCredentialingStatus, getProvider, getProviders, getRelationships, searchProviders, sendChat } from "./api/client"
import ChatPanel from "./components/ChatPanel"
import ProviderDetails from "./components/ProviderDetails"
import ProviderList from "./components/ProviderList"
import RelationshipViewer from "./components/RelationshipViewer"
import StatusBadge from "./components/StatusBadge"
import Timeline from "./components/Timeline"

function Metric({ icon: Icon, label, value, tone }) {
  return (
    <div className="rounded-xl border border-line/70 bg-surface/80 p-4 shadow-[0_10px_40px_-24px_rgba(0,0,0,0.7)]">
      <div className="flex items-center justify-between gap-3">
        <div className="min-w-0">
          <div className="text-[11px] uppercase tracking-[0.14em] text-slate-500">{label}</div>
          <div className="mt-2 text-2xl font-semibold text-white">{value}</div>
        </div>
        <div className={`flex h-11 w-11 items-center justify-center rounded-lg border border-line/60 bg-ink/70 ${tone}`}>
          <Icon size={20} />
        </div>
      </div>
    </div>
  )
}

export default function App() {
  const [providers, setProviders] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [selectedProvider, setSelectedProvider] = useState(null)
  const [graph, setGraph] = useState(null)
  const [credentialing, setCredentialing] = useState(null)
  const [query, setQuery] = useState("")
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    loadProviders()
  }, [])

  useEffect(() => {
    if (selectedId) loadProvider(selectedId)
  }, [selectedId])

  useEffect(() => {
    const handle = setTimeout(async () => {
      try {
        const data = query.trim() ? await searchProviders({ q: query.trim() }) : await getProviders()
        setProviders(data)
        if (!selectedId && data.length) setSelectedId(data[0].id)
      } catch (err) {
        setError(err.message)
      }
    }, 250)
    return () => clearTimeout(handle)
  }, [query])

  async function loadProviders() {
    setLoading(true)
    setError("")
    try {
      const data = await getProviders()
      setProviders(data)
      if (data.length) setSelectedId(data[0].id)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function loadProvider(id) {
    setError("")
    try {
      const [providerData, graphData, credentialingData] = await Promise.all([
        getProvider(id),
        getRelationships(id),
        getCredentialingStatus(id)
      ])
      setSelectedProvider(providerData)
      setGraph(graphData)
      setCredentialing(credentialingData)
    } catch (err) {
      setError(err.message)
    }
  }

  async function ask(message, providerId) {
    return sendChat(message, providerId)
  }

  const metrics = useMemo(() => {
    const approved = providers.filter((provider) => provider.credentialing_status === "Approved").length
    const pending = providers.filter((provider) => provider.credentialing_status === "Pending").length
    const rejected = providers.filter((provider) => provider.credentialing_status === "Rejected").length
    const flagged = providers.filter((provider) => provider.oig_status === "Flagged").length
    return { approved, pending, rejected, flagged }
  }, [providers])

  return (
    <main className="min-h-screen bg-ink text-slate-100">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_20%,rgba(76,195,255,0.06),transparent_30%),radial-gradient(circle_at_80%_10%,rgba(125,211,252,0.05),transparent_32%)]" aria-hidden />
      <div className="relative grid h-screen grid-cols-1 overflow-hidden lg:grid-cols-[360px_1fr]">
        <ProviderList providers={providers} selectedId={selectedId} query={query} onQuery={setQuery} onSelect={setSelectedId} />
        <section className="relative min-h-0 overflow-y-auto border-l border-line/70 bg-[#060812]/70 backdrop-blur-sm">
          <div className="border-b border-line/70 bg-[#0b0f18]/90 px-6 py-4 shadow-[0_12px_40px_-28px_rgba(0,0,0,0.75)]">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-2 rounded-full border border-line/60 bg-ink/70 px-3 py-1 text-[11px] uppercase tracking-[0.14em] text-slate-400">
                  <CheckCircle2 size={14} className="text-mint" />
                  Credentialing Graph
                </div>
                <h2 className="mt-2 text-xl font-semibold text-white">Provider Intelligence Console</h2>
                <p className="mt-1 text-sm text-slate-400">High-contrast monochrome with electric blue signal</p>
              </div>
              <div className="flex flex-wrap gap-2">
                <StatusBadge value={selectedProvider?.license?.status} />
                <StatusBadge value={selectedProvider?.oig_record?.status} />
                <StatusBadge value={selectedProvider?.npdb_record?.status} />
              </div>
            </div>
          </div>
          {error && (
            <div className="m-5 rounded-lg border border-rose-400/40 bg-[#1a0d12] p-4 text-sm text-rose-200 shadow-[0_20px_50px_-30px_rgba(0,0,0,0.75)]">
              {error}
            </div>
          )}
          {loading ? (
            <div className="flex h-[70vh] items-center justify-center text-slate-400">
              <Loader2 className="mr-2 animate-spin" size={20} />
              Loading
            </div>
          ) : (
            <div className="space-y-6 p-6">
              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <Metric icon={CheckCircle2} label="Approved" value={metrics.approved} tone="text-mint" />
                <Metric icon={Activity} label="Pending" value={metrics.pending} tone="text-ember" />
                <Metric icon={AlertTriangle} label="Rejected" value={metrics.rejected} tone="text-rose-300" />
                <Metric icon={Search} label="OIG Flags" value={metrics.flagged} tone="text-aqua" />
              </div>
              <div className="grid gap-6 xl:grid-cols-[minmax(0,1.22fr)_minmax(360px,0.78fr)]">
                <div className="space-y-6">
                  <ProviderDetails provider={selectedProvider} />
                  <RelationshipViewer graph={graph} />
                  <Timeline credentialing={credentialing} />
                </div>
                <ChatPanel selectedProviderId={selectedId} onAsk={ask} />
              </div>
            </div>
          )}
        </section>
      </div>
    </main>
  )
}

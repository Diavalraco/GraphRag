import { BadgeCheck, Building2, CircleAlert, HeartPulse, ShieldCheck } from "lucide-react"
import React from "react"
import { shortDate } from "../lib/format"
import StatusBadge from "./StatusBadge"

function Field({ label, value }) {
  return (
    <div className="min-w-0">
      <div className="text-[11px] uppercase tracking-[0.14em] text-slate-500">{label}</div>
      <div className="mt-1 truncate text-sm text-slate-200">{value || "Unavailable"}</div>
    </div>
  )
}

export default function ProviderDetails({ provider }) {
  if (!provider) {
    return <div className="rounded-xl border border-line/70 bg-surface/80 p-6 text-sm text-slate-400 shadow-[0_20px_50px_-32px_rgba(0,0,0,0.75)]">Select a provider.</div>
  }

  return (
    <section className="rounded-xl border border-line/70 bg-surface/80 shadow-[0_24px_60px_-36px_rgba(0,0,0,0.85)]">
      <div className="border-b border-line/70 p-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <h2 className="truncate text-2xl font-semibold text-white">{provider.name}</h2>
            <p className="mt-1 text-sm text-slate-400">{provider.npi} · {provider.state}</p>
          </div>
          <StatusBadge value={provider.credentialing_status?.status} />
        </div>
      </div>
      <div className="grid gap-4 p-5 md:grid-cols-2 xl:grid-cols-4">
        <Field label="Email" value={provider.email} />
        <Field label="Phone" value={provider.phone} />
        <Field label="License" value={provider.license?.number} />
        <Field label="Expiration" value={shortDate(provider.license?.expiration_date)} />
      </div>
      <div className="grid gap-4 border-t border-line/60 p-5 lg:grid-cols-2">
        <div className="rounded-lg border border-line/60 bg-ink/60 p-4">
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
            <ShieldCheck size={17} className="text-mint" />
            License and Screening
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            <StatusBadge value={provider.license?.status} />
            <StatusBadge value={provider.oig_record?.status} />
            <StatusBadge value={provider.npdb_record?.status} />
          </div>
          <p className="mt-4 text-sm leading-6 text-slate-300">{provider.credentialing_status?.verification_summary}</p>
        </div>
        <div className="rounded-lg border border-line/60 bg-ink/60 p-4">
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
            <CircleAlert size={17} className="text-ember" />
            Decision
          </div>
          <p className="text-sm leading-6 text-slate-300">{provider.credentialing_status?.decision_reason}</p>
        </div>
      </div>
      <div className="grid gap-4 border-t border-line/60 p-5 lg:grid-cols-3">
        <div>
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
            <HeartPulse size={17} className="text-aqua" />
            Specialties
          </div>
          <div className="space-y-2">
            {provider.specialties.map((item) => (
              <div key={item.id} className="rounded-lg border border-line/60 bg-ink/60 p-3 text-sm text-slate-300">
                {item.name} · Board certified {item.board_certified}
              </div>
            ))}
          </div>
        </div>
        <div>
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
            <Building2 size={17} className="text-aqua" />
            Hospitals
          </div>
          <div className="space-y-2">
            {provider.hospitals.map((item) => (
              <div key={item.id} className="rounded-lg border border-line/60 bg-ink/60 p-3 text-sm text-slate-300">
                {item.name} · {item.city}, {item.state}
              </div>
            ))}
          </div>
        </div>
        <div>
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
            <BadgeCheck size={17} className="text-mint" />
            Insurance
          </div>
          <div className="space-y-2">
            {provider.insurances.map((item) => (
              <div key={item.id} className="flex items-center justify-between gap-3 rounded-lg border border-line/60 bg-ink/60 p-3 text-sm text-slate-300">
                <span className="truncate">{item.name}</span>
                <StatusBadge value={item.network_status} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}

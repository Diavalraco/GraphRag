export function statusClass(status) {
  const value = (status || "").toLowerCase()
  if (value.includes("approved") || value.includes("active") || value.includes("clear")) return "border-mint/50 bg-mint/10 text-mint"
  if (value.includes("pending") || value.includes("review")) return "border-ember/50 bg-ember/10 text-ember"
  if (value.includes("rejected") || value.includes("expired") || value.includes("suspended") || value.includes("flagged")) return "border-rose-400/60 bg-rose-500/10 text-rose-200"
  return "border-slate-500/60 bg-slate-600/10 text-slate-200"
}

export function shortDate(value) {
  if (!value) return "None"
  return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" }).format(new Date(value))
}

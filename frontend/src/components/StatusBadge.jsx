import React from "react"
import { statusClass } from "../lib/format"

export default function StatusBadge({ value }) {
  return (
    <span className={`inline-flex max-w-full items-center rounded-md border px-2.5 py-1 text-[11px] font-medium uppercase tracking-[0.08em] ${statusClass(value)}`}>
      <span className="truncate">{value || "Unknown"}</span>
    </span>
  )
}

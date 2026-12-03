import { priorityTone, label, scenarioLabel, statusTone } from "@/lib/format";

import { Badge } from "./ui";

export function StatusBadge({ status }: { status: string | null | undefined }) {
  if (!status) return <Badge>—</Badge>;
  return <Badge tone={statusTone[status] ?? "neutral"}>{label(status)}</Badge>;
}

export function PriorityBadge({ priority }: { priority: string | null | undefined }) {
  if (!priority) return <Badge tone="neutral">Unassigned</Badge>;
  return <Badge tone={priorityTone[priority] ?? "neutral"}>{label(priority)}</Badge>;
}

export function SosBadge({ text = "SOS" }: { text?: string }) {
  return (
    <span className="inline-flex items-center gap-1 whitespace-nowrap rounded-md bg-red-600 px-2 py-0.5 text-xs font-bold tracking-wide text-white shadow-xs ring-1 ring-red-700/20">
      <span aria-hidden>🚨</span> {text}
    </span>
  );
}

export function ScenarioText({ scenario, isSos }: { scenario: string | null | undefined; isSos?: boolean | null }) {
  if (isSos) {
    return (
      <span className="inline-flex flex-wrap items-center gap-1.5">
        <SosBadge />
        <span className="rounded bg-critical-soft px-1.5 py-0.5 text-xs font-bold text-critical">
          Urgent Distress Broadcast
        </span>
      </span>
    );
  }
  if (!scenario) return <>—</>;
  return <>{scenarioLabel[scenario] ?? label(scenario)}</>;
}

/** AI output is always visibly labelled as advisory, never styled like a human decision. */
export function AiBadge({ children = "AI advisory" }: { children?: React.ReactNode }) {
  return (
    <Badge tone="ai">
      <span aria-hidden>✦</span> {children}
    </Badge>
  );
}

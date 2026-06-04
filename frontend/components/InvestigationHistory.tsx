import type { InvestigationItem } from "@/types/investigation";

export function InvestigationHistory({ items }: { items: InvestigationItem[] }) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <h2 className="mb-4 text-sm font-semibold uppercase tracking-[0.25em] text-slate-400">Recent Investigations</h2>
      <div className="space-y-3 text-sm text-slate-200">
        {items.length === 0 ? <p className="text-slate-500">No investigations yet.</p> : null}
        {items.map((item) => (
          <div key={item.id} className="grid grid-cols-2 gap-2 rounded-xl border border-slate-800 px-4 py-3 sm:grid-cols-5">
            <div>{new Date(item.created_at).toLocaleDateString()}</div>
            <div>{item.namespace ?? "default"}</div>
            <div>{item.root_cause ?? "-"}</div>
            <div>{item.confidence ?? "-"}%</div>
            <div>{item.status}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

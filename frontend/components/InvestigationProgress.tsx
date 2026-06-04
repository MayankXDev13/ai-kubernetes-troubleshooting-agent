export function InvestigationProgress({ steps }: { steps: Array<{ step: string; status: string }> }) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <h2 className="mb-4 text-sm font-semibold uppercase tracking-[0.25em] text-slate-400">
        Investigation Status
      </h2>
      <div className="space-y-3 text-sm text-slate-200">
        {steps.length === 0 ? <p className="text-slate-500">No progress yet.</p> : null}
        {steps.map((item, index) => (
          <div key={`${item.step}-${index}`} className="flex items-start gap-3">
            <span className="mt-0.5 text-cyan-300">✓</span>
            <div>
              <p>{item.step}</p>
              <p className="text-xs uppercase tracking-[0.2em] text-slate-500">{item.status}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

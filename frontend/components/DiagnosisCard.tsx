import type { Diagnosis } from "@/types/investigation";

export function DiagnosisCard({ diagnosis }: { diagnosis?: Diagnosis | null }) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <h2 className="mb-4 text-sm font-semibold uppercase tracking-[0.25em] text-slate-400">Diagnosis</h2>
      {!diagnosis ? (
        <p className="text-sm text-slate-500">No root cause identified.</p>
      ) : (
        <div className="space-y-4 text-sm text-slate-200">
          <div><p className="text-xs uppercase tracking-[0.2em] text-slate-500">Root Cause</p><p>{diagnosis.root_cause}</p></div>
          <div><p className="text-xs uppercase tracking-[0.2em] text-slate-500">Explanation</p><p>{diagnosis.explanation}</p></div>
          <div><p className="text-xs uppercase tracking-[0.2em] text-slate-500">Suggested Fix</p><p>{diagnosis.fix}</p></div>
          <div><p className="text-xs uppercase tracking-[0.2em] text-slate-500">kubectl Command</p><p className="font-mono">{diagnosis.kubectl_command}</p></div>
          <div><p className="text-xs uppercase tracking-[0.2em] text-slate-500">Confidence Score</p><p>{diagnosis.confidence}%</p></div>
        </div>
      )}
    </section>
  );
}

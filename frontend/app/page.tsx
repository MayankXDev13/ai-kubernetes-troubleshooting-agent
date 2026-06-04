export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-50">
      <div className="mx-auto flex min-h-screen w-full max-w-5xl flex-col justify-center px-6 py-16 sm:px-10 lg:px-12">
        <div className="max-w-2xl rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl shadow-cyan-950/20 backdrop-blur">
          <p className="mb-3 text-sm font-medium uppercase tracking-[0.3em] text-cyan-300">
            AI Kubernetes Agent
          </p>
          <h1 className="text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            Troubleshoot Kubernetes with AI
          </h1>          
          <p className="mt-4 max-w-xl text-base leading-7 text-slate-300 sm:text-lg">
            Trigger an investigation when something looks wrong and get a clear
            diagnosis from the backend orchestration layer.
          </p>

          <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:items-center">
            <button className="inline-flex items-center justify-center rounded-full bg-cyan-400 px-6 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-300">
              Investigate Cluster
            </button>
            <div className="rounded-full border border-emerald-400/30 bg-emerald-400/10 px-4 py-2 text-sm text-emerald-200">
              System Status: Ready
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}

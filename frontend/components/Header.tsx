"use client";

import { signOut } from "@/lib/auth";

export function Header() {
  return (
    <header className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
      <div>
        <p className="text-xs uppercase tracking-[0.3em] text-cyan-300">AI Kubernetes Agent</p>
        <h1 className="text-lg font-semibold text-slate-50">Dashboard</h1>
      </div>
      <button
        onClick={() => signOut()}
        className="rounded-full border border-slate-700 px-4 py-2 text-sm text-slate-200 hover:bg-slate-800"
      >
        Logout
      </button>
    </header>
  );
}

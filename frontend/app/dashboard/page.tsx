"use client";

import { useState } from "react";
import { Header } from "@/components/Header";
import { InvestigateButton } from "@/components/InvestigateButton";
import { InvestigationProgress } from "@/components/InvestigationProgress";
import { DiagnosisCard } from "@/components/DiagnosisCard";
import { InvestigationHistory } from "@/components/InvestigationHistory";
import { investigateCluster } from "@/lib/api";
import type { Diagnosis, InvestigationItem } from "@/types/investigation";

export default function DashboardPage() {
  const [loading, setLoading] = useState(false);
  const [steps, setSteps] = useState<Array<{ step: string; status: string }>>([]);
  const [diagnosis, setDiagnosis] = useState<Diagnosis | null>(null);
  const [history] = useState<InvestigationItem[]>([]);
  const [error, setError] = useState("");

  async function handleInvestigate() {
    setLoading(true);
    setError("");
    try {
      const result = await investigateCluster();
      setDiagnosis(result.diagnosis);
      setSteps([
        { step: "Checking Pods", status: "running" },
        { step: "Reading Logs", status: "running" },
        { step: "Analyzing Events", status: "running" },
        { step: "Inspecting Deployments", status: "running" },
        { step: "Checking Networking", status: "running" },
        { step: "AI Reasoning", status: "running" },
        { step: "Root Cause Found", status: "completed" },
      ]);
    } catch {
      setError("Unable to complete investigation. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 text-slate-50">
      <Header />
      <div className="mx-auto grid max-w-6xl gap-6 px-6 py-8 lg:grid-cols-2">
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
            <InvestigateButton loading={loading} onClick={handleInvestigate} />
            {error ? <p className="mt-4 text-sm text-red-400">{error}</p> : null}
          </div>
          <InvestigationProgress steps={steps} />
          <DiagnosisCard diagnosis={diagnosis} />
        </div>
        <InvestigationHistory items={history} />
      </div>
    </main>
  );
}

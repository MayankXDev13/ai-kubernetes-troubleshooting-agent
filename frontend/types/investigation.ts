export type Diagnosis = {
  root_cause: string;
  explanation: string;
  fix: string;
  kubectl_command: string;
  prevention_recommendation?: string;
  confidence: number;
};

export type InvestigationItem = {
  id: string;
  created_at: string;
  namespace: string | null;
  root_cause: string | null;
  confidence: number | null;
  status: string;
};

from app.ai.reasoner import reason_about_cluster
from app.kubernetes.kubectl_executor import KubectlExecutor
from app.services.supabase import SupabaseService


def run_investigation(user_id: str = "", namespace: str | None = None, supabase: SupabaseService | None = None, context: str | None = None):
    supabase = supabase or SupabaseService()
    executor = KubectlExecutor(context=context)
    service = InvestigationService(executor=executor)
    investigation_row = supabase.insert_investigation(user_id=user_id, namespace=namespace)
    investigation_id = investigation_row["id"] if investigation_row else None
    if investigation_id:
        supabase.insert_event(investigation_id, "Checking Pods", "running")
    investigation = service.run()
    if investigation_id:
        supabase.insert_event(investigation_id, "Reading Logs", "running")
        supabase.insert_event(investigation_id, "Analyzing Events", "running")
        supabase.insert_event(investigation_id, "Inspecting Deployments", "running")
        supabase.insert_event(investigation_id, "Checking Networking", "running")
        supabase.insert_event(investigation_id, "AI Reasoning", "running")
    return reason_about_cluster(investigation)

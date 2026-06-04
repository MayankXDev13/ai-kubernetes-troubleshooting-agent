from app.ai.reasoner import reason_about_cluster
from app.kubernetes.inspectors import InvestigationService


def run_investigation():
    service = InvestigationService()
    investigation = service.run()
    return reason_about_cluster(investigation)

from fastapi import APIRouter, HTTPException, status

from src.models.conversation import ConversationRequest
from src.models.audit import AuditResult
from src.services.audit_service import AuditService
from src.storage.sqlite_store import SQLiteAuditStore


def create_router(
    audit_service: AuditService,
    audit_store: SQLiteAuditStore,
) -> APIRouter:

    router = APIRouter()

    @router.get("/health")
    def health_check():
        return {
            "status": "healthy",
            "service": "VoiceGuard AI",
        }

    @router.post(
        "/audit",
        response_model=AuditResult,
        status_code=status.HTTP_201_CREATED,
    )
    def submit_audit(
        conversation: ConversationRequest,
    ):
        result = audit_service.audit(conversation)

        audit_store.save(result)

        return result

    @router.get(
        "/audit/{call_id}",
        response_model=AuditResult,
    )
    def retrieve_audit(call_id: str):

        result = audit_store.get_latest(call_id)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Audit record not found",
            )

        return result

    @router.get("/stats")
    def audit_statistics():
        return audit_store.get_stats()

    return router
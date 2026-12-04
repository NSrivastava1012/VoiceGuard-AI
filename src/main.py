from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.routes import create_router
from src.services.audit_service import AuditService
from src.storage.sqlite_store import SQLiteAuditStore


def create_app(database_path: str = "data/voiceguard.db"):

    audit_service = AuditService()
    audit_store = SQLiteAuditStore(database_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.audit_service = audit_service
        app.state.audit_store = audit_store
        yield

    app = FastAPI(
        title="VoiceGuard AI",
        description=(
            "AI Voice Agent Safety and Invariant "
            "Verification System"
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.include_router(
        create_router(audit_service, audit_store)
    )

    return app


app = create_app()
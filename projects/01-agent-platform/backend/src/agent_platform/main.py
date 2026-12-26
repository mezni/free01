from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.api.exception_handlers import register_exception_handlers
from agent_platform.api.middleware.correlation_id import CorrelationIdMiddleware
from agent_platform.api.routes.identity import router as identity_router
from agent_platform.bootstrap.lifespan import application_lifespan
from agent_platform.config import get_settings
from agent_platform.agents.api.router import router as agents_router
from agent_platform.agents.api.access_router import router as agent_access_router
from agent_platform.executions.api.router import router as executions_router

settings = get_settings()

app = FastAPI(
    title="Agent Platform API",
    version=settings.app_version,
    description="Enterprise Agent Platform Control Plane",
    lifespan=application_lifespan,
)
app.include_router(agents_router, prefix="/api/v1")
app.include_router(identity_router, prefix=settings.api_prefix)
app.include_router(agent_access_router, prefix="/api/v1")
app.include_router(executions_router)

app.add_middleware(
    CorrelationIdMiddleware,
    header_name=settings.correlation_id_header,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID", "X-Tenant-ID"],
)

register_exception_handlers(app)


@app.get("/health/live", tags=["health"])
async def liveness() -> dict[str, str]:
    return {
        "status": "alive",
        "service": settings.app_name,
    }


@app.get("/health/ready", tags=["health"])
async def readiness(request: Request) -> dict[str, str]:
    database = request.app.state.database

    if not await database.check_connection():
        raise HTTPException(
            status_code=503,
            detail="Database is not ready",
        )

    return {
        "status": "ready",
        "service": settings.app_name,
    }

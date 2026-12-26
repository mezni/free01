from fastapi import APIRouter

from agent_platform.security.dependencies import CurrentPrincipal

router = APIRouter(prefix="/identity", tags=["identity"])


@router.get("/me")
async def get_identity(
    principal: CurrentPrincipal,
) -> dict[str, object]:
    return {
        "user_id": str(principal.user_id),
        "tenant_id": str(principal.tenant_id),
        "subject": principal.subject,
        "email": principal.email,
        "roles": sorted(principal.roles),
        "team_ids": sorted(str(team_id) for team_id in principal.team_ids),
    }

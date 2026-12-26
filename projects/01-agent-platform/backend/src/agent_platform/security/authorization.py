from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from agent_platform.security.dependencies import CurrentPrincipal
from agent_platform.security.principal import Principal


def require_roles(*allowed_roles: str) -> Callable:
    async def dependency(
        principal: CurrentPrincipal,
    ) -> Principal:
        if not principal.roles.intersection(allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return principal

    return dependency

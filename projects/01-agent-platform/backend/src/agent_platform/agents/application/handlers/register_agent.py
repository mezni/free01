import re
from uuid import uuid4

from agent_platform.agents.domain.agent import Agent
from agent_platform.agents.application.ports import AgentRepository
from agent_platform.core.errors import ConflictError


def make_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        raise ValueError("Agent name cannot produce a valid slug")
    return slug


class RegisterAgentHandler:
    def __init__(self, agents: AgentRepository) -> None:
        self.agents = agents

    async def execute(
        self,
        *,
        tenant_id,
        owner_user_id,
        name: str,
        description: str = "",
    ) -> Agent:
        slug = make_slug(name)

        if await self.agents.get_by_slug(tenant_id=tenant_id, slug=slug):
            raise ConflictError("An agent with this name already exists")

        agent = Agent(
            id=uuid4(),
            tenant_id=tenant_id,
            owner_user_id=owner_user_id,
            name=name.strip(),
            slug=slug,
            description=description.strip(),
        )
        await self.agents.add(agent)
        return agent

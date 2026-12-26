import pytest

from agent_platform.worker.bootstrap import build_worker


@pytest.mark.asyncio
async def test_worker_fails_fast_until_postgres_composition_is_ready() -> None:
    with pytest.raises(RuntimeError, match="worker is not operational"):
        await build_worker()

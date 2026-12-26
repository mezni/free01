import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from agent_platform.infrastructure.persistence.unit_of_work import (
    SqlAlchemyUnitOfWork,
)


@pytest.mark.asyncio
async def test_unit_of_work_commits() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        assert uow.session is not None

        await uow.session.execute(text("CREATE TABLE test (id INTEGER)"))
        await uow.session.execute(text("INSERT INTO test (id) VALUES (1)"))
        await uow.commit()

    async with session_factory() as session:
        result = await session.execute(text("SELECT COUNT(*) FROM test"))
        assert result.scalar_one() == 1

    await engine.dispose()


@pytest.mark.asyncio
async def test_unit_of_work_rolls_back_on_exception() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with engine.begin() as connection:
        await connection.execute(text("CREATE TABLE test (id INTEGER)"))

    with pytest.raises(RuntimeError):
        async with SqlAlchemyUnitOfWork(session_factory) as uow:
            assert uow.session is not None

            await uow.session.execute(text("INSERT INTO test (id) VALUES (1)"))
            raise RuntimeError("Simulated failure")

    async with session_factory() as session:
        result = await session.execute(text("SELECT COUNT(*) FROM test"))
        assert result.scalar_one() == 0

    await engine.dispose()

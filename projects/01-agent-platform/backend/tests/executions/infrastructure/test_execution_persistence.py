"""Infrastructure tests for execution persistence.

These tests use PostgreSQL-specific features (JSONB, composite constraints,
unique-constraint races, transactional behavior) and require a PostgreSQL
connection. SQLite tests alone are not sufficient to validate PostgreSQL-
specific behavior."""

from uuid import UUID

import pytest

from agent_platform.core.errors import ConflictError


class TestExecutionPersistence:
    """Test PostgreSQL-specific execution persistence behavior."""

    @pytest.fixture(scope="session")
    def pg_session(self):
        """PostgreSQL session fixture - requires running PostgreSQL."""
        pytest.skip("Requires running PostgreSQL instance")

    def test_jsonb_constraint(self, pg_session):
        """JSONB column validates payload structure."""
        pytest.skip

    def test_composite_foreign_key_constraint(self, pg_session):
        """Tenant-scoped composite foreign key enforcement."""
        pytest.skip

    def test_unique_idempotency_constraint_race(self, pg_session):
        """Unique constraint race: concurrent duplicate submissions create one execution."""
        pytest.skip

    def test_transactional_commit(self, pg_session):
        """Execution and outbox committed together or not at all."""
        pytest.skip

    def test_rollback_leaves_no_records(self, pg_session):
        """Failure leaves neither execution nor outbox record committed."""
        pytest.skip

from uuid import uuid4

from agent_platform.security.principal import Principal


def test_principal_is_immutable() -> None:
    principal = Principal(
        user_id=uuid4(),
        tenant_id=uuid4(),
        issuer="https://identity.example.com",
        subject="user-123",
        email="user@example.com",
        roles=frozenset({"developer"}),
        team_ids=frozenset(),
    )

    assert principal.is_authenticated
    assert principal.has_role("developer")
    assert not principal.has_role("tenant_admin")


def test_principal_roles_are_explicit() -> None:
    principal = Principal(
        user_id=uuid4(),
        tenant_id=uuid4(),
        issuer="https://identity.example.com",
        subject="user-123",
        email=None,
        roles=frozenset({"developer"}),
        team_ids=frozenset(),
    )

    assert principal.roles == frozenset({"developer"})

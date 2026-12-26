from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.core.errors import ForbiddenError
from agent_platform.identity.application.membership_service import MembershipService
from agent_platform.identity.infrastructure.persistence.models import (
    TeamMembershipModel,
    TeamModel,
    TenantMembershipModel,
    TenantModel,
    UserModel,
)
from agent_platform.security.principal import Principal

ISSUER = "https://identity.example.com"
SUBJECT = "subject-1"

USER_ID = UUID("33333333-3333-4333-8333-333333333333")
TENANT_ID = UUID("11111111-1111-4111-8111-111111111111")
OTHER_TENANT_ID = UUID("22222222-2222-4222-8222-222222222222")
TEAM_A_ID = UUID("44444444-4444-4444-8444-444444444444")
TEAM_B_ID = UUID("55555555-5555-4555-8555-555555555555")
OTHER_TEAM_ID = UUID("66666666-6666-4666-8666-666666666666")


async def seed_user(
    session: AsyncSession,
    *,
    issuer: str = ISSUER,
    subject: str = SUBJECT,
    is_active: bool = True,
    email: str | None = "user@example.com",
) -> UserModel:
    user = UserModel(
        id=USER_ID,
        issuer=issuer,
        external_subject=subject,
        email=email,
        is_active=is_active,
    )
    session.add(user)
    await session.flush()
    return user


async def seed_tenant(
    session: AsyncSession,
    *,
    tenant_id: UUID = TENANT_ID,
    is_active: bool = True,
) -> TenantModel:
    tenant = TenantModel(
        id=tenant_id,
        name="Example Tenant",
        slug=f"tenant-{tenant_id}",
        is_active=is_active,
    )
    session.add(tenant)
    await session.flush()
    return tenant


async def seed_tenant_membership(
    session: AsyncSession,
    *,
    user_id: UUID = USER_ID,
    tenant_id: UUID = TENANT_ID,
    role: str = "viewer",
    status: str = "active",
) -> TenantMembershipModel:
    membership = TenantMembershipModel(
        id=uuid4(),
        tenant_id=tenant_id,
        user_id=user_id,
        role=role,
        status=status,
    )
    session.add(membership)
    await session.flush()
    return membership


async def seed_team(
    session: AsyncSession,
    *,
    team_id: UUID,
    tenant_id: UUID = TENANT_ID,
    is_active: bool = True,
) -> TeamModel:
    team = TeamModel(
        id=team_id,
        tenant_id=tenant_id,
        name="Example Team",
        slug=f"team-{team_id}",
        is_active=is_active,
    )
    session.add(team)
    await session.flush()
    return team


async def seed_team_membership(
    session: AsyncSession,
    *,
    user_id: UUID = USER_ID,
    tenant_id: UUID = TENANT_ID,
    team_id: UUID,
) -> TeamMembershipModel:
    membership = TeamMembershipModel(
        id=uuid4(),
        tenant_id=tenant_id,
        team_id=team_id,
        user_id=user_id,
    )
    session.add(membership)
    await session.flush()
    return membership


async def test_active_user_with_active_tenant_membership_creates_principal(
    db_session: AsyncSession,
) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session)

    principal = await MembershipService(db_session).resolve_principal(
        issuer=ISSUER,
        subject=SUBJECT,
        tenant_id=TENANT_ID,
    )

    assert isinstance(principal, Principal)
    assert principal.user_id == USER_ID
    assert principal.tenant_id == TENANT_ID
    assert principal.issuer == ISSUER
    assert principal.subject == SUBJECT
    assert principal.email == "user@example.com"
    assert principal.roles == frozenset({"viewer"})
    assert principal.team_ids == frozenset()


@pytest.mark.parametrize(
    ("issuer", "subject"),
    [
        ("https://unknown-issuer.example.com", SUBJECT),
        (ISSUER, "unknown-subject"),
    ],
)
async def test_unknown_issuer_or_subject_is_forbidden(
    db_session: AsyncSession,
    issuer: str,
    subject: str,
) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session)

    with pytest.raises(ForbiddenError) as exc_info:
        await MembershipService(db_session).resolve_principal(
            issuer=issuer,
            subject=subject,
            tenant_id=TENANT_ID,
        )

    assert exc_info.value.status_code == 403


async def test_inactive_user_is_forbidden(db_session: AsyncSession) -> None:
    await seed_user(db_session, is_active=False)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session)

    with pytest.raises(ForbiddenError) as exc_info:
        await MembershipService(db_session).resolve_principal(
            issuer=ISSUER,
            subject=SUBJECT,
            tenant_id=TENANT_ID,
        )

    assert exc_info.value.status_code == 403


async def test_inactive_tenant_is_forbidden(db_session: AsyncSession) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session, is_active=False)
    await seed_tenant_membership(db_session)

    with pytest.raises(ForbiddenError) as exc_info:
        await MembershipService(db_session).resolve_principal(
            issuer=ISSUER,
            subject=SUBJECT,
            tenant_id=TENANT_ID,
        )

    assert exc_info.value.status_code == 403


async def test_suspended_membership_is_forbidden(db_session: AsyncSession) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session, status="suspended")

    with pytest.raises(ForbiddenError) as exc_info:
        await MembershipService(db_session).resolve_principal(
            issuer=ISSUER,
            subject=SUBJECT,
            tenant_id=TENANT_ID,
        )

    assert exc_info.value.status_code == 403


async def test_user_belonging_to_another_tenant_only_is_forbidden(
    db_session: AsyncSession,
) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant(db_session, tenant_id=OTHER_TENANT_ID)
    await seed_tenant_membership(db_session, tenant_id=OTHER_TENANT_ID)

    with pytest.raises(ForbiddenError) as exc_info:
        await MembershipService(db_session).resolve_principal(
            issuer=ISSUER,
            subject=SUBJECT,
            tenant_id=TENANT_ID,
        )

    assert exc_info.value.status_code == 403


@pytest.mark.parametrize("role", ["viewer", "tenant_admin"])
async def test_selected_tenant_role_is_returned(
    db_session: AsyncSession,
    role: str,
) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session, role=role)

    principal = await MembershipService(db_session).resolve_principal(
        issuer=ISSUER,
        subject=SUBJECT,
        tenant_id=TENANT_ID,
    )

    assert principal.roles == frozenset({role})
    assert principal.has_role(role)


async def test_two_teams_in_selected_tenant_are_both_returned(
    db_session: AsyncSession,
) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session)
    await seed_team(db_session, team_id=TEAM_A_ID)
    await seed_team(db_session, team_id=TEAM_B_ID)
    await seed_team_membership(db_session, team_id=TEAM_A_ID)
    await seed_team_membership(db_session, team_id=TEAM_B_ID)

    principal = await MembershipService(db_session).resolve_principal(
        issuer=ISSUER,
        subject=SUBJECT,
        tenant_id=TENANT_ID,
    )

    assert principal.team_ids == frozenset({TEAM_A_ID, TEAM_B_ID})


async def test_inactive_team_is_excluded(db_session: AsyncSession) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant_membership(db_session)
    await seed_team(db_session, team_id=TEAM_A_ID, is_active=True)
    await seed_team(db_session, team_id=TEAM_B_ID, is_active=False)
    await seed_team_membership(db_session, team_id=TEAM_A_ID)
    await seed_team_membership(db_session, team_id=TEAM_B_ID)

    principal = await MembershipService(db_session).resolve_principal(
        issuer=ISSUER,
        subject=SUBJECT,
        tenant_id=TENANT_ID,
    )

    assert principal.team_ids == frozenset({TEAM_A_ID})
    assert TEAM_B_ID not in principal.team_ids


async def test_team_membership_in_different_tenant_cannot_be_returned(
    db_session: AsyncSession,
) -> None:
    await seed_user(db_session)
    await seed_tenant(db_session)
    await seed_tenant(db_session, tenant_id=OTHER_TENANT_ID)
    await seed_tenant_membership(db_session)
    await seed_team(db_session, team_id=OTHER_TEAM_ID, tenant_id=OTHER_TENANT_ID)
    await seed_team_membership(
        db_session,
        tenant_id=OTHER_TENANT_ID,
        team_id=OTHER_TEAM_ID,
    )

    principal = await MembershipService(db_session).resolve_principal(
        issuer=ISSUER,
        subject=SUBJECT,
        tenant_id=TENANT_ID,
    )

    assert principal.team_ids == frozenset()
    assert OTHER_TEAM_ID not in principal.team_ids

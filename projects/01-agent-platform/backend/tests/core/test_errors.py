from agent_platform.core.errors import (
    ConflictError,
    ForbiddenError,
    ResourceNotFoundError,
)


def test_not_found_error() -> None:
    error = ResourceNotFoundError()

    assert error.status_code == 404
    assert error.code == "RESOURCE_NOT_FOUND"


def test_conflict_error() -> None:
    error = ConflictError("Already exists")

    assert error.status_code == 409
    assert error.message == "Already exists"


def test_forbidden_error() -> None:
    error = ForbiddenError()

    assert error.status_code == 403

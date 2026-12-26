import ast
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[2] / "src" / "agent_platform"

FORBIDDEN_DOMAIN_IMPORTS = (
    "fastapi",
    "sqlalchemy",
    "pydantic",
    "agent_platform.infrastructure",
    "agent_platform.api",
    "agent_platform.shared_kernel.application",
)

FORBIDDEN_APPLICATION_IMPORTS = (
    "fastapi",
    "sqlalchemy",
    "agent_platform.infrastructure",
    "agent_platform.api",
)


def imported_modules(source_file: Path) -> list[str]:
    tree = ast.parse(source_file.read_text(encoding="utf-8"))
    modules: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)

        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.append(node.module)

    return modules


def violates_boundary(
    modules: list[str],
    forbidden_prefixes: tuple[str, ...],
) -> list[str]:
    return [
        module
        for module in modules
        if any(module == prefix or module.startswith(f"{prefix}.") for prefix in forbidden_prefixes)
    ]


def test_domain_does_not_depend_on_outer_layers() -> None:
    domain_path = SOURCE_ROOT / "shared_kernel" / "domain"

    for source_file in domain_path.rglob("*.py"):
        violations = violates_boundary(
            imported_modules(source_file),
            FORBIDDEN_DOMAIN_IMPORTS,
        )

        assert not violations, f"{source_file} has forbidden imports: {violations}"


def test_application_does_not_depend_on_infrastructure() -> None:
    application_path = SOURCE_ROOT / "shared_kernel" / "application"

    for source_file in application_path.rglob("*.py"):
        violations = violates_boundary(
            imported_modules(source_file),
            FORBIDDEN_APPLICATION_IMPORTS,
        )

        assert not violations, f"{source_file} has forbidden imports: {violations}"

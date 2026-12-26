from enum import StrEnum


class AgentStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class VersionStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    DEPRECATED = "deprecated"


class AccessLevel(StrEnum):
    VIEW = "view"
    EXECUTE = "execute"
    MANAGE = "manage"

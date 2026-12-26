from enum import StrEnum


class HookPoint(StrEnum):
    BEFORE_EXECUTION = "before_execution"
    AFTER_EXECUTION = "after_execution"
    BEFORE_STEP = "before_step"
    AFTER_STEP = "after_step"


class HookFailurePolicy(StrEnum):
    FAIL_EXECUTION = "fail_execution"
    CONTINUE = "continue"


class HookStatus(StrEnum):
    ACTIVE = "active"
    DISABLED = "disabled"

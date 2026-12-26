from dataclasses import dataclass

from agent_platform.hooks.domain.enums import HookFailurePolicy


@dataclass(frozen=True, slots=True)
class HookExecutionPolicy:
    max_hooks_per_point: int = 10
    max_timeout_seconds: int = 10
    allow_continue_on_failure: bool = False

    def validate(self, failure_policy: HookFailurePolicy) -> None:
        if failure_policy == HookFailurePolicy.CONTINUE and not self.allow_continue_on_failure:
            raise ValueError("Continue-on-failure is not permitted by platform policy")

from agent_platform.runtime.domain.contracts import (
    RuntimeContext,
    RuntimeResult,
)


async def execute_invoice_review(
    context: RuntimeContext,
    payload: dict,
) -> RuntimeResult:
    """Trusted demo handler for invoice review.

    Deterministic: returns accepted_for_review for any valid invoice_id.
    Does not access GitHub, databases, or external business systems.
    """
    invoice_id = payload.get("invoice_id")

    if not isinstance(invoice_id, str) or not invoice_id:
        raise ValueError("invoice_id is required")

    return RuntimeResult(
        output={
            "invoice_id": invoice_id,
            "review_status": "accepted_for_review",
        },
        metadata={
            "execution_id": str(context.execution_id),
        },
    )

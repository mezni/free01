from agent_platform.hooks.domain.contracts import (
    HookRequest,
    HookResult,
)


async def validate_invoice(request: HookRequest) -> HookResult:
    """Validate invoice input before execution.

    Checks that invoice_id is present and non-empty.
    Returns enriched input with stripped invoice_id, or rejection.
    """
    invoice_id = request.input_payload.get("invoice_id")

    if not isinstance(invoice_id, str) or not invoice_id.strip():
        return HookResult(
            allowed=False,
            rejection_code="invoice_id_required",
        )

    return HookResult(
        input_payload={
            **request.input_payload,
            "invoice_id": invoice_id.strip(),
        }
    )


async def sanitize_result(request: HookRequest) -> HookResult:
    """Sanitize/shape output before returning to caller.

    Only passes through approved fields; drops everything else.
    """
    output = request.output_payload or {}

    allowed_fields = {
        "invoice_id",
        "review_status",
    }

    sanitized = {key: value for key, value in output.items() if key in allowed_fields}

    return HookResult(output_payload=sanitized)

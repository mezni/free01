from uuid import UUID, uuid4

import structlog
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class CorrelationIdMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        header_name: str = "X-Correlation-ID",
    ) -> None:
        self.app = app
        self.header_name = header_name.lower().encode("ascii")

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        incoming_id = headers.get(self.header_name.decode("ascii"))

        try:
            correlation_id = str(UUID(incoming_id)) if incoming_id else str(uuid4())
        except (ValueError, TypeError, AttributeError):
            correlation_id = str(uuid4())

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            correlation_id=correlation_id,
        )

        async def send_with_correlation_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                response_headers = [
                    (name, value)
                    for name, value in message.get("headers", [])
                    if name.lower() != self.header_name
                ]
                response_headers.append((self.header_name, correlation_id.encode("ascii")))
                message = {**message, "headers": response_headers}

            await send(message)

        try:
            await self.app(scope, receive, send_with_correlation_id)
        finally:
            structlog.contextvars.clear_contextvars()

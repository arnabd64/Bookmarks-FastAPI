import logging
import time
import uuid
from collections.abc import Sequence

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from logger.filter import corr_id_var

logger = logging.getLogger("app.access")


class CorrelationId(BaseHTTPMiddleware):
    """Add this middleware to app after adding LoggingMiddleware"""

    async def dispatch(self, request: Request, call_next) -> Response:
        # fetch or generate correlation ID
        corr_id: str = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())

        # set it
        token = corr_id_var.set(corr_id)

        # get response
        try:
            response = await call_next(request)
        finally:
            corr_id_var.reset(token)

        # add to header
        response.headers["X-Correlation-ID"] = corr_id

        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app: ASGIApp,
        *,
        included: Sequence[str] | None = None,
        excluded: Sequence[str] | None = None,
    ) -> None:
        super().__init__(app)
        self.included = included or list()
        self.excluded = excluded or list()

    def _should_log(self, path: str) -> bool:
        if any(path.startswith(p) for p in self.excluded):
            return False
        return not self.included or any(path.startswith(p) for p in self.included)

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        response: Response = await call_next(request)
        latency = round(time.perf_counter() - start, 5)

        if not self._should_log(request.url.path):
            return response

        labels = {
            "method": request.method,
            "endpoint": request.url.path,
            "status": response.status_code,
            "latency_ms": 1000 * latency,
        }
        level = logging.ERROR if response.status_code >= 500 else logging.INFO
        logger.log(
            level,
            "%s %s %s",
            labels["method"],
            labels["endpoint"],
            labels["status"],
            extra=labels,
        )
        return response

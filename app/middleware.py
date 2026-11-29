import ipaddress
import logging
import time
import uuid
from collections.abc import Sequence
from contextvars import ContextVar
from functools import lru_cache

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from logger.filter import corr_id_var

client_ip: ContextVar[str] = ContextVar("client_ip", default="-")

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
            "client_ip": client_ip.get(),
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


class IPDetector(BaseHTTPMiddleware):
    """Extract and store the client IP address in a request-scoped ContextVar."""

    _ACCEPTED_HEADERS: tuple[str, ...] = (
        "cf-connecting-ip",
        "true-client-ip",
        "x-real-ip",
        "x-forwarded-for",
        "forwarded",
    )

    @staticmethod
    @lru_cache(maxsize=4096)
    def _parse_ip(raw: str | None) -> str | None:
        """Validate, normalize, and cache a candidate IP address string."""
        if not raw:
            return None
        candidate = raw.strip().strip('"')
        if candidate.startswith("[") and "]" in candidate:
            candidate = candidate[1 : candidate.index("]")]
        elif candidate.count(":") == 1 and "." in candidate:
            candidate = candidate.split(":", 1)[0]
        try:
            return str(ipaddress.ip_address(candidate))
        except ValueError:
            return None

    @classmethod
    def _extract_candidates(cls, header: str, value: str) -> list[str]:
        """Yield raw candidate IP strings from a header value."""
        if header == "forwarded":
            candidates: list[str] = []
            for part in value.split(","):
                for param in part.split(";"):
                    key, _, val = param.strip().partition("=")
                    if key.strip().lower() == "for":
                        candidates.append(val)
            return candidates
        if header == "x-forwarded-for":
            return value.split(",")
        return [value]

    def _infer_ip_from_headers(self, request: Request) -> str | None:
        """Return the first valid client IP found across accepted proxy headers."""
        for header in self._ACCEPTED_HEADERS:
            value = request.headers.get(header)
            if not value:
                continue
            for raw in self._extract_candidates(header, value):
                if parsed := self._parse_ip(raw):
                    return parsed
        return None

    def _infer_from_uvicorn(self, request: Request) -> str | None:
        """Return the peer host IP from the ASGI client scope when available."""
        return self._parse_ip(request.client.host) if request.client else None

    async def dispatch(self, request: Request, call_next) -> Response:
        """Populate client_ip for the lifetime of the request and reset on exit."""
        ip = (
            self._infer_ip_from_headers(request)
            or self._infer_from_uvicorn(request)
            or "-"
        )
        token = client_ip.set(ip)
        try:
            return await call_next(request)
        finally:
            client_ip.reset(token)

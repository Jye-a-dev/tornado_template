import json
from datetime import UTC, datetime
from typing import Any, TypeVar

import tornado.web
from pydantic import BaseModel, ValidationError

from common.constants.http_status import HttpStatus
from common.exceptions.app_error import AppError, BadRequestError, ValidationAppError
from common.middlewares.request_id import assign_request_id
from common.middlewares.security import apply_security_headers, enforce_rate_limit
from common.utils.logger import logger
from config.env import env

T = TypeVar("T", bound=BaseModel)


def utc_timestamp() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(UTC).isoformat()


def format_validation_errors(exc: ValidationError) -> list[dict[str, str]]:
    """Convert Pydantic v2 ValidationError into a clean list of field errors."""
    errors: list[dict[str, str]] = []
    for err in exc.errors():
        loc = ".".join(str(part) for part in err.get("loc", ()))
        errors.append(
            {
                "field": loc or "body",
                "message": str(err.get("msg", "Invalid value")),
            }
        )
    return errors


class BaseHandler(tornado.web.RequestHandler):
    """Base async RequestHandler with security headers, rate limiting, and centralized errors."""

    request_id: str = ""

    def set_default_headers(self) -> None:
        apply_security_headers(self)
        self.set_header("Content-Type", "application/json; charset=utf-8")

    def prepare(self) -> None:
        self.request_id = assign_request_id(self)
        if self.request.method != "OPTIONS":
            enforce_rate_limit(self)

    async def options(self, *_args: str, **_kwargs: str) -> None:
        self.set_status(HttpStatus.NO_CONTENT)
        await self.finish()

    def parse_json_body(self, schema: type[T]) -> T:
        """Decode JSON request body and validate against a Pydantic v2 model."""
        raw_body = self.request.body.decode("utf-8") if self.request.body else ""
        if not raw_body.strip():
            raise BadRequestError("Request body cannot be empty")
        try:
            payload = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise BadRequestError(f"Invalid JSON payload: {exc.msg}") from exc

        if not isinstance(payload, dict):
            raise BadRequestError("JSON payload must be an object")

        try:
            return schema.model_validate(payload)
        except ValidationError as exc:
            raise ValidationAppError(details=format_validation_errors(exc)) from exc

    def parse_query(self, schema: type[T]) -> T:
        """Validate query string parameters against a Pydantic v2 model."""
        query_data: dict[str, str] = {
            key: self.get_argument(key) for key in self.request.query_arguments
        }
        try:
            return schema.model_validate(query_data)
        except ValidationError as exc:
            raise ValidationAppError(
                message="Invalid query parameters",
                details=format_validation_errors(exc),
            ) from exc

    async def send_success(
        self,
        data: Any = None,
        message: str = "Success",
        status_code: int = HttpStatus.OK,
        meta: dict[str, Any] | None = None,
    ) -> None:
        """Write a standardized JSON success response."""
        self.set_status(status_code)
        body: dict[str, Any] = {
            "success": True,
            "data": data,
            "message": message,
            "timestamp": utc_timestamp(),
        }
        if meta is not None:
            body["meta"] = meta
        await self.finish(json.dumps(body, default=str, ensure_ascii=False))

    def write_error(self, status_code: int, **kwargs: Any) -> None:
        """Centralized JSON error serializer for AppError, HTTPError, and unexpected errors."""
        exc_info = kwargs.get("exc_info")
        code = "HTTP_ERROR"
        message = self._reason
        details: list[dict[str, str]] | None = None
        resolved_status = status_code

        if exc_info is not None:
            _, exc, _ = exc_info
            if isinstance(exc, AppError):
                resolved_status = exc.status_code
                code = exc.code
                message = exc.message
                details = exc.details
            elif isinstance(exc, tornado.web.HTTPError):
                resolved_status = exc.status_code
                message = exc.log_message or self._reason
            else:
                logger.exception("Unhandled server exception", exc_info=exc_info)
                resolved_status = HttpStatus.INTERNAL_SERVER_ERROR
                code = "INTERNAL_ERROR"
                message = str(exc) if env.APP_DEBUG else "Internal server error"

        self.set_status(resolved_status)
        error_obj: dict[str, Any] = {
            "code": code,
            "message": message,
        }
        if details is not None:
            error_obj["details"] = details

        payload: dict[str, Any] = {
            "success": False,
            "error": error_obj,
            "requestId": self.request_id,
            "timestamp": utc_timestamp(),
        }
        self.finish(json.dumps(payload, ensure_ascii=False))

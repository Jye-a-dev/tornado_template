from common.constants.http_status import HttpStatus


class AppError(Exception):
    """Base application error carrying HTTP status, error code, and optional details."""

    def __init__(
        self,
        message: str,
        status_code: int = HttpStatus.INTERNAL_SERVER_ERROR,
        code: str = "INTERNAL_ERROR",
        details: list[dict[str, str]] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details


class BadRequestError(AppError):
    """400 Bad Request."""

    def __init__(
        self,
        message: str = "Bad request",
        details: list[dict[str, str]] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=HttpStatus.BAD_REQUEST,
            code="BAD_REQUEST",
            details=details,
        )


class ValidationAppError(AppError):
    """422 Unprocessable Entity."""

    def __init__(
        self,
        message: str = "Validation failed",
        details: list[dict[str, str]] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=HttpStatus.UNPROCESSABLE_ENTITY,
            code="VALIDATION_ERROR",
            details=details,
        )


class NotFoundError(AppError):
    """404 Not Found."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(
            message=message,
            status_code=HttpStatus.NOT_FOUND,
            code="NOT_FOUND",
        )


class ConflictError(AppError):
    """409 Conflict."""

    def __init__(self, message: str = "Resource already exists") -> None:
        super().__init__(
            message=message,
            status_code=HttpStatus.CONFLICT,
            code="CONFLICT",
        )


class TooManyRequestsError(AppError):
    """429 Too Many Requests."""

    def __init__(self, message: str = "Too many requests, please try again later") -> None:
        super().__init__(
            message=message,
            status_code=HttpStatus.TOO_MANY_REQUESTS,
            code="RATE_LIMIT_EXCEEDED",
        )

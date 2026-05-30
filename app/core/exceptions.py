class AppError(Exception):
    def __init__(self, detail: str, code: str, status_code: int) -> None:
        self.detail = detail
        self.code = code
        self.status_code = status_code


class UnauthorizedError(AppError):
    def __init__(self, detail: str = "Authentication required") -> None:
        super().__init__(detail, "UNAUTHORIZED", 401)


class ForbiddenError(AppError):
    def __init__(self, detail: str = "Forbidden") -> None:
        super().__init__(detail, "FORBIDDEN", 403)


class NotFoundError(AppError):
    def __init__(self, detail: str = "Resource not found") -> None:
        super().__init__(detail, "NOT_FOUND", 404)


class DuplicateAliasError(AppError):
    def __init__(self) -> None:
        super().__init__("Custom alias is already in use", "DUPLICATE_ALIAS", 409)


class ExpiredLinkError(AppError):
    def __init__(self) -> None:
        super().__init__("Link has expired", "EXPIRED_LINK", 410)


class DisabledLinkError(AppError):
    def __init__(self) -> None:
        super().__init__("Link is disabled", "DISABLED_LINK", 403)


class RateLimitError(AppError):
    def __init__(self) -> None:
        super().__init__("Rate limit exceeded", "RATE_LIMIT_EXCEEDED", 429)

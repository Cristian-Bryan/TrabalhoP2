class BusinessRuleError(ValueError):
    error_code = "BUSINESS_RULE_ERROR"
    status_code = 400

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(LookupError):
    error_code = "NOT_FOUND"
    status_code = 404

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class DuplicateError(BusinessRuleError):
    error_code = "DUPLICATE_ERROR"
    status_code = 409


class InvalidStateError(BusinessRuleError):
    error_code = "INVALID_STATE"
    status_code = 409

"""Custom exceptions raised by the MirAIe client layer."""


class AuthException(Exception):
    """Raised when authentication with the MirAIe API fails."""


class ConnectionException(Exception):
    """Raised when the MirAIe API returns an unexpected error response."""


class MobileNotRegisteredException(Exception):
    """Raised when the supplied mobile number is not registered with MirAIe."""

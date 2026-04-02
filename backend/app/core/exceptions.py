"""
Global exception definitions and handlers.
"""
from enum import Enum
from typing import Any, Dict, Optional
from fastapi import HTTPException, status


class ErrorCode(str, Enum):
    """Standardized error codes."""
    AUTH_INVALID_CREDENTIALS = "AUTH_001"
    AUTH_TOKEN_EXPIRED = "AUTH_002"
    AUTH_TOKEN_INVALID = "AUTH_003"
    AUTH_UNAUTHORIZED = "AUTH_004"
    
    USER_NOT_FOUND = "USER_001"
    USER_ALREADY_EXISTS = "USER_002"
    USER_VALIDATION_ERROR = "USER_003"
    
    STORY_NOT_FOUND = "STORY_001"
    STORY_VALIDATION_ERROR = "STORY_002"
    STORY_PROCESSING_ERROR = "STORY_003"
    
    DATABASE_ERROR = "DB_001"
    DATABASE_CONNECTION_ERROR = "DB_002"
    
    EXTERNAL_API_ERROR = "API_001"
    RATE_LIMIT_ERROR = "API_002"
    
    INTERNAL_SERVER_ERROR = "SERVER_001"
    SERVICE_UNAVAILABLE = "SERVER_002"


class AppException(HTTPException):
    """Base application exception."""
    
    def __init__(
        self,
        error_code: ErrorCode,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        super().__init__(
            status_code=status_code,
            detail={
                "error_code": error_code.value,
                "message": message,
                "details": self.details,
            },
        )


class AuthenticationException(AppException):
    """Authentication/Authorization errors."""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict] = None):
        super().__init__(
            error_code=ErrorCode.AUTH_INVALID_CREDENTIALS,
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            details=details,
        )


class TokenExpiredException(AppException):
    """JWT token expired."""
    
    def __init__(self):
        super().__init__(
            error_code=ErrorCode.AUTH_TOKEN_EXPIRED,
            message="Token has expired",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class UnauthorizedException(AppException):
    """Access denied."""
    
    def __init__(self, message: str = "Access denied"):
        super().__init__(
            error_code=ErrorCode.AUTH_UNAUTHORIZED,
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class UserNotFoundException(AppException):
    """User not found."""
    
    def __init__(self, user_id: str = ""):
        details = {"user_id": user_id} if user_id else {}
        super().__init__(
            error_code=ErrorCode.USER_NOT_FOUND,
            message="User not found",
            status_code=status.HTTP_404_NOT_FOUND,
            details=details,
        )


class UserAlreadyExistsException(AppException):
    """User already registered."""
    
    def __init__(self, email: str = ""):
        details = {"email": email} if email else {}
        super().__init__(
            error_code=ErrorCode.USER_ALREADY_EXISTS,
            message="User already exists",
            status_code=status.HTTP_409_CONFLICT,
            details=details,
        )


class StoryNotFoundException(AppException):
    """Story not found."""
    
    def __init__(self, story_id: str = ""):
        details = {"story_id": story_id} if story_id else {}
        super().__init__(
            error_code=ErrorCode.STORY_NOT_FOUND,
            message="Story not found",
            status_code=status.HTTP_404_NOT_FOUND,
            details=details,
        )


class DatabaseException(AppException):
    """Database operation error."""
    
    def __init__(self, message: str = "Database error", details: Optional[Dict] = None):
        super().__init__(
            error_code=ErrorCode.DATABASE_ERROR,
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details,
        )


class DatabaseConnectionException(AppException):
    """Database connection error."""
    
    def __init__(self):
        super().__init__(
            error_code=ErrorCode.DATABASE_CONNECTION_ERROR,
            message="Failed to connect to database",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


class ExternalAPIException(AppException):
    """External API error."""
    
    def __init__(self, service: str = "external", message: str = "External service error"):
        super().__init__(
            error_code=ErrorCode.EXTERNAL_API_ERROR,
            message=message,
            status_code=status.HTTP_502_BAD_GATEWAY,
            details={"service": service},
        )


class ValidationException(AppException):
    """Validation error."""
    
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(
            error_code=ErrorCode.USER_VALIDATION_ERROR,
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
        )
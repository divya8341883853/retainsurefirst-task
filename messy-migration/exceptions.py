from typing import Dict, Any

class APIException(Exception):
    """Base exception for API errors."""
    
    def __init__(self, message: str, status_code: int = 400, details: Dict[str, Any] = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}

class ValidationError(APIException):
    """Exception for validation errors."""
    
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, 400, details)

class UserNotFoundError(APIException):
    """Exception for when a user is not found."""
    
    def __init__(self, user_id: int = None):
        message = f"User not found"
        if user_id:
            message = f"User with ID {user_id} not found"
        super().__init__(message, 404)

class UserAlreadyExistsError(APIException):
    """Exception for when a user already exists."""
    
    def __init__(self, email: str):
        super().__init__(f"User with email {email} already exists", 409)

class AuthenticationError(APIException):
    """Exception for authentication failures."""
    
    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message, 401)

class DatabaseError(APIException):
    """Exception for database errors."""
    
    def __init__(self, message: str = "Database error occurred"):
        super().__init__(message, 500)

class InvalidInputError(APIException):
    """Exception for invalid input data."""
    
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, 400, details) 
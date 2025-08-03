import re
from typing import Dict, Any, Optional, Tuple
from marshmallow import Schema, fields, ValidationError, validate

class UserSchema(Schema):
    """Schema for user data validation."""
    
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6, max=128))

class UserUpdateSchema(Schema):
    """Schema for user update data validation."""
    
    name = fields.Str(validate=validate.Length(min=1, max=100))
    email = fields.Email()

class LoginSchema(Schema):
    """Schema for login data validation."""
    
    email = fields.Email(required=True)
    password = fields.Str(required=True)

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password_strength(password: str) -> Tuple[bool, str]:
    """Validate password strength."""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    if len(password) > 128:
        return False, "Password must be less than 128 characters"
    
    # Check for at least one letter and one number
    if not re.search(r'[a-zA-Z]', password):
        return False, "Password must contain at least one letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    return True, "Password is valid"

def sanitize_string(input_str: str) -> str:
    """Sanitize string input to prevent injection attacks."""
    if not isinstance(input_str, str):
        return ""
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\']', '', input_str)
    return sanitized.strip()

def validate_user_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
    """Validate user creation data."""
    try:
        schema = UserSchema()
        validated_data = schema.load(data)
        
        # Additional password strength validation
        is_valid, message = validate_password_strength(validated_data['password'])
        if not is_valid:
            return False, message, {}
        
        # Sanitize string inputs
        validated_data['name'] = sanitize_string(validated_data['name'])
        validated_data['email'] = validated_data['email'].lower().strip()
        
        return True, None, validated_data
    
    except ValidationError as e:
        return False, str(e.messages), {}

def validate_user_update_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
    """Validate user update data."""
    try:
        schema = UserUpdateSchema()
        validated_data = schema.load(data)
        
        # Sanitize string inputs
        if 'name' in validated_data:
            validated_data['name'] = sanitize_string(validated_data['name'])
        
        if 'email' in validated_data:
            validated_data['email'] = validated_data['email'].lower().strip()
        
        return True, None, validated_data
    
    except ValidationError as e:
        return False, str(e.messages), {}

def validate_login_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
    """Validate login data."""
    try:
        schema = LoginSchema()
        validated_data = schema.load(data)
        
        # Sanitize email
        validated_data['email'] = validated_data['email'].lower().strip()
        
        return True, None, validated_data
    
    except ValidationError as e:
        return False, str(e.messages), {}

def validate_user_id(user_id: str) -> Tuple[bool, Optional[int]]:
    """Validate and convert user ID."""
    try:
        user_id_int = int(user_id)
        if user_id_int <= 0:
            return False, None
        return True, user_id_int
    except (ValueError, TypeError):
        return False, None 
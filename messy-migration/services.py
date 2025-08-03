import bcrypt
import logging
from typing import Dict, Any, List, Optional
from database import DatabaseManager
from validators import (
    validate_user_data, validate_user_update_data, validate_login_data, validate_user_id
)
from exceptions import (
    ValidationError, UserNotFoundError, UserAlreadyExistsError, 
    AuthenticationError, DatabaseError, InvalidInputError
)
from config import Config

logger = logging.getLogger(__name__)

class UserService:
    """Service class for user-related business logic."""
    
    def __init__(self, db_manager: DatabaseManager = None):
        self.db_manager = db_manager or DatabaseManager()
    
    def get_all_users(self) -> List[Dict[str, Any]]:
        """Get all users."""
        try:
            users = self.db_manager.get_all_users()
            logger.info(f"Retrieved {len(users)} users")
            return users
        except Exception as e:
            logger.error(f"Error retrieving users: {e}")
            raise DatabaseError("Failed to retrieve users")
    
    def get_user_by_id(self, user_id: str) -> Dict[str, Any]:
        """Get a user by ID."""
        # Validate user ID
        is_valid, user_id_int = validate_user_id(user_id)
        if not is_valid:
            raise InvalidInputError("Invalid user ID")
        
        try:
            user = self.db_manager.get_user_by_id(user_id_int)
            if not user:
                raise UserNotFoundError(user_id_int)
            
            logger.info(f"Retrieved user with ID {user_id_int}")
            return user
        except UserNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error retrieving user {user_id_int}: {e}")
            raise DatabaseError("Failed to retrieve user")
    
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user."""
        # Validate input data
        is_valid, error_message, validated_data = validate_user_data(user_data)
        if not is_valid:
            raise ValidationError(error_message)
        
        try:
            # Check if user already exists
            existing_user = self.db_manager.get_user_by_email(validated_data['email'])
            if existing_user:
                raise UserAlreadyExistsError(validated_data['email'])
            
            # Hash password
            password_hash = bcrypt.hashpw(
                validated_data['password'].encode('utf-8'), 
                bcrypt.gensalt(Config.BCRYPT_ROUNDS)
            )
            
            # Create user
            user_id = self.db_manager.create_user(
                validated_data['name'],
                validated_data['email'],
                password_hash.decode('utf-8')
            )
            
            # Get the created user
            user = self.db_manager.get_user_by_id(user_id)
            
            logger.info(f"Created user with ID {user_id}")
            return user
        except UserAlreadyExistsError:
            raise
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise DatabaseError("Failed to create user")
    
    def update_user(self, user_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update a user."""
        # Validate user ID
        is_valid, user_id_int = validate_user_id(user_id)
        if not is_valid:
            raise InvalidInputError("Invalid user ID")
        
        # Validate update data
        is_valid, error_message, validated_data = validate_user_update_data(update_data)
        if not is_valid:
            raise ValidationError(error_message)
        
        if not validated_data:
            raise InvalidInputError("No valid data provided for update")
        
        try:
            # Check if user exists
            existing_user = self.db_manager.get_user_by_id(user_id_int)
            if not existing_user:
                raise UserNotFoundError(user_id_int)
            
            # Check if email is being updated and if it already exists
            if 'email' in validated_data:
                email_user = self.db_manager.get_user_by_email(validated_data['email'])
                if email_user and email_user['id'] != user_id_int:
                    raise UserAlreadyExistsError(validated_data['email'])
            
            # Update user
            success = self.db_manager.update_user(
                user_id_int,
                validated_data.get('name'),
                validated_data.get('email')
            )
            
            if not success:
                raise DatabaseError("Failed to update user")
            
            # Get updated user
            updated_user = self.db_manager.get_user_by_id(user_id_int)
            
            logger.info(f"Updated user with ID {user_id_int}")
            return updated_user
        except (UserNotFoundError, UserAlreadyExistsError):
            raise
        except Exception as e:
            logger.error(f"Error updating user {user_id_int}: {e}")
            raise DatabaseError("Failed to update user")
    
    def delete_user(self, user_id: str) -> Dict[str, Any]:
        """Delete a user."""
        # Validate user ID
        is_valid, user_id_int = validate_user_id(user_id)
        if not is_valid:
            raise InvalidInputError("Invalid user ID")
        
        try:
            # Check if user exists
            existing_user = self.db_manager.get_user_by_id(user_id_int)
            if not existing_user:
                raise UserNotFoundError(user_id_int)
            
            # Delete user
            success = self.db_manager.delete_user(user_id_int)
            
            if not success:
                raise DatabaseError("Failed to delete user")
            
            logger.info(f"Deleted user with ID {user_id_int}")
            return {"message": "User deleted successfully"}
        except UserNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deleting user {user_id_int}: {e}")
            raise DatabaseError("Failed to delete user")
    
    def search_users(self, name: str) -> List[Dict[str, Any]]:
        """Search users by name."""
        if not name or not name.strip():
            raise InvalidInputError("Search name is required")
        
        try:
            users = self.db_manager.search_users_by_name(name.strip())
            logger.info(f"Found {len(users)} users matching '{name}'")
            return users
        except Exception as e:
            logger.error(f"Error searching users: {e}")
            raise DatabaseError("Failed to search users")
    
    def authenticate_user(self, login_data: Dict[str, Any]) -> Dict[str, Any]:
        """Authenticate a user."""
        # Validate login data
        is_valid, error_message, validated_data = validate_login_data(login_data)
        if not is_valid:
            raise ValidationError(error_message)
        
        try:
            # Verify credentials
            user = self.db_manager.verify_user_credentials(
                validated_data['email'],
                validated_data['password']
            )
            
            if not user:
                raise AuthenticationError("Invalid email or password")
            
            logger.info(f"User {user['id']} authenticated successfully")
            return {
                "status": "success",
                "user_id": user['id'],
                "user": user
            }
        except AuthenticationError:
            raise
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            raise DatabaseError("Failed to authenticate user") 
import logging
import json
from flask import Flask, request, jsonify
from services import UserService
from exceptions import APIException
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize services
user_service = UserService()

def create_error_response(error: APIException) -> tuple:
    """Create a standardized error response."""
    response = {
        "error": {
            "message": error.message,
            "status_code": error.status_code
        }
    }
    
    if error.details:
        response["error"]["details"] = error.details
    
    return jsonify(response), error.status_code

@app.errorhandler(APIException)
def handle_api_exception(error):
    """Handle custom API exceptions."""
    logger.error(f"API Exception: {error.message}")
    return create_error_response(error)

@app.errorhandler(Exception)
def handle_generic_exception(error):
    """Handle generic exceptions."""
    logger.error(f"Unexpected error: {str(error)}")
    return jsonify({
        "error": {
            "message": "Internal server error",
            "status_code": 500
        }
    }), 500

@app.route('/')
def home():
    """Health check endpoint."""
    return jsonify({
        "message": "User Management System API",
        "status": "healthy",
        "version": "1.0.0"
    })

@app.route('/users', methods=['GET'])
def get_all_users():
    """Get all users."""
    try:
        users = user_service.get_all_users()
        return jsonify({
            "users": users,
            "count": len(users)
        }), 200
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in get_all_users: {e}")
        raise APIException("Failed to retrieve users", 500)

@app.route('/user/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user by ID."""
    try:
        user = user_service.get_user_by_id(user_id)
        return jsonify({"user": user}), 200
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in get_user: {e}")
        raise APIException("Failed to retrieve user", 500)

@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user."""
    try:
        # Get JSON data from request
        if not request.is_json:
            raise APIException("Content-Type must be application/json", 400)
        
        user_data = request.get_json()
        if not user_data:
            raise APIException("Request body is required", 400)
        
        user = user_service.create_user(user_data)
        return jsonify({
            "message": "User created successfully",
            "user": user
        }), 201
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in create_user: {e}")
        raise APIException("Failed to create user", 500)

@app.route('/user/<user_id>', methods=['PUT'])
def update_user(user_id):
    """Update a user."""
    try:
        # Get JSON data from request
        if not request.is_json:
            raise APIException("Content-Type must be application/json", 400)
        
        update_data = request.get_json()
        if not update_data:
            raise APIException("Request body is required", 400)
        
        user = user_service.update_user(user_id, update_data)
        return jsonify({
            "message": "User updated successfully",
            "user": user
        }), 200
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in update_user: {e}")
        raise APIException("Failed to update user", 500)

@app.route('/user/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user."""
    try:
        result = user_service.delete_user(user_id)
        return jsonify(result), 200
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in delete_user: {e}")
        raise APIException("Failed to delete user", 500)

@app.route('/search', methods=['GET'])
def search_users():
    """Search users by name."""
    try:
        name = request.args.get('name')
        if not name:
            raise APIException("Name parameter is required", 400)
        
        users = user_service.search_users(name)
        return jsonify({
            "users": users,
            "count": len(users),
            "search_term": name
        }), 200
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in search_users: {e}")
        raise APIException("Failed to search users", 500)

@app.route('/login', methods=['POST'])
def login():
    """User login."""
    try:
        # Get JSON data from request
        if not request.is_json:
            raise APIException("Content-Type must be application/json", 400)
        
        login_data = request.get_json()
        if not login_data:
            raise APIException("Request body is required", 400)
        
        result = user_service.authenticate_user(login_data)
        return jsonify(result), 200
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error in login: {e}")
        raise APIException("Failed to authenticate user", 500)

if __name__ == '__main__':
    logger.info("Starting User Management System API")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
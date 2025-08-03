import pytest
import json
import uuid
from app import app
from database import DatabaseManager
import tempfile
import os

@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    app.config['DATABASE_PATH'] = ':memory:'  # Use in-memory database for testing
    
    with app.test_client() as client:
        yield client

@pytest.fixture
def db_manager():
    """Create a database manager for testing."""
    return DatabaseManager(':memory:')

def test_home_endpoint(client):
    """Test the home endpoint."""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['message'] == "User Management System API"
    assert data['status'] == "healthy"

def test_create_user(client):
    """Test creating a new user."""
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "testpass123"
    }
    
    response = client.post('/users', 
                          data=json.dumps(user_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['message'] == "User created successfully"
    assert data['user']['name'] == "Test User"
    assert data['user']['email'] == unique_email

def test_create_user_invalid_data(client):
    """Test creating a user with invalid data."""
    user_data = {
        "name": "",  # Invalid: empty name
        "email": "invalid-email",  # Invalid email
        "password": "123"  # Invalid: too short
    }
    
    response = client.post('/users',
                          data=json.dumps(user_data),
                          content_type='application/json')
    
    assert response.status_code == 400

def test_get_all_users(client):
    """Test getting all users."""
    # First create a user
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "testpass123"
    }
    client.post('/users',
                data=json.dumps(user_data),
                content_type='application/json')
    
    # Then get all users
    response = client.get('/users')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'users' in data
    assert 'count' in data

def test_get_user_by_id(client):
    """Test getting a user by ID."""
    # First create a user
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "testpass123"
    }
    create_response = client.post('/users',
                                data=json.dumps(user_data),
                                content_type='application/json')
    create_data = json.loads(create_response.data)
    user_id = create_data['user']['id']
    
    # Then get the user by ID
    response = client.get(f'/user/{user_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['user']['id'] == user_id
    assert data['user']['name'] == "Test User"

def test_get_user_not_found(client):
    """Test getting a non-existent user."""
    response = client.get('/user/999')
    assert response.status_code == 404

def test_login_success(client):
    """Test successful login."""
    # First create a user
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "testpass123"
    }
    client.post('/users',
                data=json.dumps(user_data),
                content_type='application/json')
    
    # Then login
    login_data = {
        "email": unique_email,
        "password": "testpass123"
    }
    response = client.post('/login',
                          data=json.dumps(login_data),
                          content_type='application/json')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == "success"

def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "wrongpassword"
    }
    response = client.post('/login',
                          data=json.dumps(login_data),
                          content_type='application/json')
    
    assert response.status_code == 401

def test_search_users(client):
    """Test searching users by name."""
    # First create a user
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "John Doe",
        "email": unique_email,
        "password": "testpass123"
    }
    client.post('/users',
                data=json.dumps(user_data),
                content_type='application/json')
    
    # Then search
    response = client.get('/search?name=John')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'users' in data
    assert 'count' in data
    assert 'search_term' in data

def test_search_users_no_name(client):
    """Test search without providing a name."""
    response = client.get('/search')
    assert response.status_code == 400

def test_update_user(client):
    """Test updating a user."""
    # First create a user
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "testpass123"
    }
    create_response = client.post('/users',
                                data=json.dumps(user_data),
                                content_type='application/json')
    create_data = json.loads(create_response.data)
    user_id = create_data['user']['id']
    
    # Then update the user
    update_data = {
        "name": "Updated User",
        "email": f"updated{uuid.uuid4().hex[:8]}@example.com"
    }
    response = client.put(f'/user/{user_id}',
                         data=json.dumps(update_data),
                         content_type='application/json')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['message'] == "User updated successfully"
    assert data['user']['name'] == "Updated User"

def test_delete_user(client):
    """Test deleting a user."""
    # First create a user
    unique_email = f"test{uuid.uuid4().hex[:8]}@example.com"
    user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "testpass123"
    }
    create_response = client.post('/users',
                                data=json.dumps(user_data),
                                content_type='application/json')
    create_data = json.loads(create_response.data)
    user_id = create_data['user']['id']
    
    # Then delete the user
    response = client.delete(f'/user/{user_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['message'] == "User deleted successfully"

def test_invalid_json_content_type(client):
    """Test endpoints with invalid content type."""
    response = client.post('/users', data="not json")
    assert response.status_code == 400

if __name__ == '__main__':
    pytest.main([__file__]) 
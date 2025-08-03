import requests
import json

BASE_URL = "http://localhost:5000"

def test_api():
    print("Testing User Management System API")
    print("=" * 40)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 2: Get all users
    print("\n2. Testing get all users...")
    response = requests.get(f"{BASE_URL}/users")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {data['count']} users")
    
    # Test 3: Create a new user
    print("\n3. Testing create user...")
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "securepass123"
    }
    response = requests.post(f"{BASE_URL}/users", json=user_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 201:
        print("User created successfully!")
        user = response.json()['user']
        user_id = user['id']
        
        # Test 4: Get specific user
        print(f"\n4. Testing get user by ID ({user_id})...")
        response = requests.get(f"{BASE_URL}/user/{user_id}")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("User retrieved successfully!")
        
        # Test 5: Update user
        print(f"\n5. Testing update user...")
        update_data = {
            "name": "Updated Test User",
            "email": "updated@example.com"
        }
        response = requests.put(f"{BASE_URL}/user/{user_id}", json=update_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("User updated successfully!")
        
        # Test 6: Search users
        print(f"\n6. Testing search users...")
        response = requests.get(f"{BASE_URL}/search?name=Test")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Found {data['count']} users matching 'Test'")
        
        # Test 7: Login
        print(f"\n7. Testing login...")
        login_data = {
            "email": "updated@example.com",
            "password": "securepass123"
        }
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Login successful!")
        
        # Test 8: Delete user
        print(f"\n8. Testing delete user...")
        response = requests.delete(f"{BASE_URL}/user/{user_id}")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("User deleted successfully!")
    
    # Test 9: Test invalid data
    print(f"\n9. Testing invalid data...")
    invalid_data = {
        "name": "",
        "email": "invalid-email",
        "password": "123"
    }
    response = requests.post(f"{BASE_URL}/users", json=invalid_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 400:
        print("Invalid data properly rejected!")
    
    print("\n" + "=" * 40)
    print("API testing completed!")

if __name__ == "__main__":
    test_api() 
# Refactored User Management System API

## Overview
This is a refactored version of the legacy user management API with significant security and architectural improvements.

## Key Improvements

### Security Enhancements
- ✅ SQL injection prevention with parameterized queries
- ✅ Password hashing with bcrypt
- ✅ Comprehensive input validation
- ✅ Proper error handling with HTTP status codes
- ✅ Input sanitization

### Architectural Improvements
- ✅ Separation of concerns (API → Service → Database)
- ✅ Proper project structure
- ✅ Configuration management
- ✅ Comprehensive logging
- ✅ Test coverage

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize the database**
   ```bash
   python init_db.py
   ```

3. **Start the application**
   ```bash
   python app.py
   ```

4. **Test the API**
   ```bash
   pytest test_app.py -v
   ```

## API Endpoints

### Health Check
```http
GET /
```

### User Management
```http
GET /users                    # Get all users
GET /user/<id>               # Get specific user
POST /users                  # Create new user
PUT /user/<id>               # Update user
DELETE /user/<id>            # Delete user
```

### Search and Authentication
```http
GET /search?name=<name>      # Search users by name
POST /login                  # User login
```

## Example Usage

### Create a User
```bash
curl -X POST http://localhost:5000/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

### Get All Users
```bash
curl http://localhost:5000/users
```

## Configuration

The application uses environment variables for configuration. Create a `.env` file:

```env
# Database Configuration
DATABASE_PATH=users.db

# Security Configuration
SECRET_KEY=your-super-secret-key-change-in-production

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=5000
```

## Project Structure

```
messy-migration/
├── app.py              # Main Flask application
├── config.py           # Configuration management
├── database.py         # Database operations
├── services.py         # Business logic
├── validators.py       # Input validation
├── exceptions.py       # Custom exceptions
├── test_app.py         # Test suite
├── init_db.py          # Database initialization
├── requirements.txt    # Dependencies
└── CHANGES.md         # Detailed changes documentation
```

## Security Features

### Password Requirements
- Minimum 6 characters
- Maximum 128 characters
- Must contain at least one letter and one number

### Input Validation
- Email format validation
- String length limits
- SQL injection prevention
- Input sanitization

### Error Handling
- Proper HTTP status codes
- Detailed error messages
- Security-conscious error responses

## Testing

Run the test suite:
```bash
pytest test_app.py -v
```

The test suite covers:
- All API endpoints
- Security vulnerabilities
- Input validation
- Error handling
- Database operations

## Migration from Legacy Version

1. **Backup existing data** (if any)
2. **Install new dependencies**: `pip install -r requirements.txt`
3. **Initialize new database**: `python init_db.py`
4. **Start the application**: `python app.py`

**Note**: Existing passwords will need to be re-created due to the new hashing system.

## Production Deployment

### Security Checklist
- [ ] Change default SECRET_KEY
- [ ] Set DEBUG=False
- [ ] Use HTTPS
- [ ] Configure proper logging
- [ ] Set up monitoring
- [ ] Use production database (PostgreSQL recommended)

### Performance Considerations
- Use a proper WSGI server (Gunicorn, uWSGI)
- Consider database connection pooling
- Implement caching for frequently accessed data
- Monitor application performance

## Troubleshooting

### Common Issues

1. **Import errors**: Ensure all dependencies are installed
2. **Database errors**: Run `python init_db.py` to initialize the database
3. **Port conflicts**: Change PORT in configuration
4. **Permission errors**: Check file permissions for database file

### Logs
The application logs to stdout. Check logs for:
- Database connection issues
- Validation errors
- Security events
- Performance metrics

## Support

For issues or questions:
1. Check the logs for error messages
2. Review the test suite for examples
3. Consult the CHANGES.md for detailed explanations
4. Ensure all dependencies are correctly installed

## License

This project is part of a code refactoring challenge. 
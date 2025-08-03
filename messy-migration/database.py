import sqlite3
import logging
from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from config import Config

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager for handling SQLite operations with proper security."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or Config.DATABASE_PATH
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable column access by name
            yield conn
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def init_database(self):
        """Initialize the database with the users table."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            logger.info("Database initialized successfully")
    
    def insert_sample_data(self):
        """Insert sample data for testing."""
        import bcrypt
        
        sample_users = [
            ('John Doe', 'john@example.com', 'password123'),
            ('Jane Smith', 'jane@example.com', 'secret456'),
            ('Bob Johnson', 'bob@example.com', 'qwerty789')
        ]
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            for name, email, password in sample_users:
                password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(Config.BCRYPT_ROUNDS))
                cursor.execute(
                    "INSERT OR IGNORE INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, password_hash.decode('utf-8'))
                )
            conn.commit()
            logger.info("Sample data inserted successfully")
    
    def get_all_users(self) -> List[Dict[str, Any]]:
        """Get all users from the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email, created_at, updated_at FROM users")
            users = cursor.fetchall()
            return [dict(user) for user in users]
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get a user by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, created_at, updated_at FROM users WHERE id = ?",
                (user_id,)
            )
            user = cursor.fetchone()
            return dict(user) if user else None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get a user by email."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, password_hash, created_at, updated_at FROM users WHERE email = ?",
                (email,)
            )
            user = cursor.fetchone()
            return dict(user) if user else None
    
    def create_user(self, name: str, email: str, password_hash: str) -> int:
        """Create a new user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash)
            )
            conn.commit()
            return cursor.lastrowid
    
    def update_user(self, user_id: int, name: str = None, email: str = None) -> bool:
        """Update a user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Build dynamic update query
            update_fields = []
            params = []
            
            if name is not None:
                update_fields.append("name = ?")
                params.append(name)
            
            if email is not None:
                update_fields.append("email = ?")
                params.append(email)
            
            if not update_fields:
                return False
            
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            params.append(user_id)
            
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
            
            return cursor.rowcount > 0
    
    def delete_user(self, user_id: int) -> bool:
        """Delete a user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def search_users_by_name(self, name: str) -> List[Dict[str, Any]]:
        """Search users by name."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, created_at, updated_at FROM users WHERE name LIKE ?",
                (f'%{name}%',)
            )
            users = cursor.fetchall()
            return [dict(user) for user in users]
    
    def verify_user_credentials(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Verify user credentials for login."""
        user = self.get_user_by_email(email)
        if not user:
            return None
        
        import bcrypt
        stored_hash = user['password_hash'].encode('utf-8')
        if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
            # Remove password hash from response
            user.pop('password_hash', None)
            return user
        return None 
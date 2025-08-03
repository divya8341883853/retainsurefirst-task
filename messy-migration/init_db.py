import logging
from database import DatabaseManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Initialize the database with the new schema and sample data."""
    try:
        # Initialize database manager
        db_manager = DatabaseManager()
        
        # Initialize database schema
        logger.info("Initializing database schema...")
        db_manager.init_database()
        
        # Insert sample data
        logger.info("Inserting sample data...")
        db_manager.insert_sample_data()
        
        logger.info("Database initialization completed successfully!")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

if __name__ == '__main__':
    main()
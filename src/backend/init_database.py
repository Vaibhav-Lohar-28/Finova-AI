"""
Initialize Database
Create all tables directly (for development)
"""
import sys
from pathlib import Path

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import engine, Base, init_db, check_db_connection
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    print("=" * 60)
    print("FINOVA DATABASE INITIALIZATION")
    print("=" * 60)
    
    # Check database URL
    db_url = settings.DATABASE_URL
    print(f"\nDatabase URL: {db_url}")
    
    if "sqlite" in db_url:
        print("Using SQLite (Development Mode)")
    else:
        print("Using PostgreSQL (Production Mode)")
    
    # Test connection
    print("\nTesting database connection...")
    if check_db_connection():
        print("Database connection successful!")
    else:
        print("Database connection failed!")
        print("\nTroubleshooting:")
        print("- For SQLite: Ensure the directory exists")
        print("- For PostgreSQL: Ensure server is running")
        return 1
    
    # Create tables
    print("\nCreating database tables...")
    try:
        init_db()
        print("All tables created successfully!")
    except Exception as e:
        print(f"Error creating tables: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # List created tables
    print("\nCreated tables:")
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    for table in tables:
        print(f"  [OK] {table}")
    
    print("\n" + "=" * 60)
    print("DATABASE INITIALIZATION COMPLETE!")
    print("=" * 60)
    print(f"\nDatabase location: {db_url}")
    print(f"Total tables: {len(tables)}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

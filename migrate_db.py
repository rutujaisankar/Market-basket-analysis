"""
Database Migration Script - Add missing 'image' column to products table
This script fixes the "no such column: products.image" error
"""

import sqlite3
import os

def migrate_database():
    """Add missing image column to products table"""
    
    # Find the database file
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'instamart.db')
    
    # Fallback paths in case instance folder is elsewhere
    if not os.path.exists(db_path):
        db_path = os.path.join(os.path.dirname(__file__), 'instamart.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        print("This script will be run automatically on first startup.")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if the image column already exists
        cursor.execute("PRAGMA table_info(products)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'image' in columns:
            print("✅ Image column already exists - no migration needed")
            conn.close()
            return True
        
        # Add the missing image column
        print("🔧 Adding 'image' column to products table...")
        cursor.execute("""
            ALTER TABLE products 
            ADD COLUMN image TEXT DEFAULT 'default.jpg'
        """)
        conn.commit()
        
        print("✅ Successfully added 'image' column to products table")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(products)")
        columns = [column[1] for column in cursor.fetchall()]
        print(f"✅ Current columns: {columns}")
        
        conn.close()
        return True
        
    except sqlite3.OperationalError as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("Starting database migration...")
    success = migrate_database()
    if success:
        print("\n✅ Migration completed successfully!")
        print("You can now restart your Flask application.")
    else:
        print("\n❌ Migration failed. Please check the error messages above.")

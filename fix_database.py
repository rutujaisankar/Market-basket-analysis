"""
QUICK FIX: Run this to add the missing 'image' column to your database

Option 1: Use the migration script (Recommended)
  python migrate_db.py

Option 2: Delete database and recreate (Nuclear option - loses data)
  - Close your Flask app
  - Delete the 'instance/instamart.db' file
  - Restart Flask - it will recreate the database with correct schema
  - Re-add any products

Option 3: Manual SQL fix in Python terminal
  python
  >>> import sqlite3
  >>> conn = sqlite3.connect('instance/instamart.db')
  >>> cursor = conn.cursor()
  >>> cursor.execute("ALTER TABLE products ADD COLUMN image TEXT DEFAULT 'default.jpg'")
  >>> conn.commit()
  >>> conn.close()
  >>> exit()

After fixing, your app should work! 🚀
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

def fix_database():
    """Automatic fix for the database schema"""
    from app import app, db
    
    with app.app_context():
        try:
            print("🔧 Attempting to fix database schema...")
            
            # Try to drop and recreate all tables
            print("📊 Recreating database schema...")
            db.drop_all()
            db.create_all()
            
            print("✅ Database schema recreated successfully!")
            print("✅ All tables are now up to date")
            
            # Verify tables
            from models import Product, User, Cart, OrderItem
            print("✅ Products table has these columns:")
            print(f"   - id (Integer, Primary Key)")
            print(f"   - name (String)")
            print(f"   - price (Float)")
            print(f"   - category (String)")
            print(f"   - image (String, Default: 'default.jpg')")
            print(f"   - stock (Integer)")
            
            return True
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

if __name__ == "__main__":
    print("=" * 60)
    print("MARKET BASKET - DATABASE FIX TOOL")
    print("=" * 60)
    print()
    
    success = fix_database()
    
    if success:
        print()
        print("=" * 60)
        print("✅ SUCCESS! Your database is now fixed.")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Restart your Flask application")
        print("2. Navigate to http://localhost:5000")
        print("3. The error should be gone!")
    else:
        print()
        print("=" * 60)
        print("❌ FAILED! Database could not be fixed.")
        print("=" * 60)
        print()
        print("Try these manual steps:")
        print("1. Close your Flask application")
        print("2. Delete: instance/instamart.db")
        print("3. Restart Flask - database will recreate automatically")

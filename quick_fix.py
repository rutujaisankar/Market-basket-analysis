#!/usr/bin/env python
"""
SIMPLEST FIX: Just run this script!
python quick_fix.py
"""

import os
import shutil

def quick_fix():
    """Delete old database - Flask will recreate it with correct schema"""
    
    print("🚀 QUICK DATABASE FIX")
    print("=" * 50)
    print()
    
    # Possible database locations
    db_locations = [
        "instance/instamart.db",
        "instamart.db",
        "./instance/instamart.db",
        "./instamart.db"
    ]
    
    found_db = False
    
    for db_path in db_locations:
        if os.path.exists(db_path):
            try:
                print(f"✅ Found database: {db_path}")
                print(f"🗑️  Deleting old database...")
                
                if os.path.isfile(db_path):
                    os.remove(db_path)
                elif os.path.isdir(db_path):
                    shutil.rmtree(db_path)
                
                print(f"✅ Deleted successfully!")
                found_db = True
                break
            except Exception as e:
                print(f"❌ Error deleting {db_path}: {e}")
                continue
    
    if not found_db:
        print("❌ Could not find database file")
        print("   Tried locations:")
        for loc in db_locations:
            print(f"   - {loc}")
        return False
    
    print()
    print("=" * 50)
    print("✅ FIX COMPLETE!")
    print("=" * 50)
    print()
    print("📋 Next steps:")
    print("1. Restart your Flask application")
    print("2. Flask will automatically create a new database")
    print("3. The error will be gone!")
    print()
    print("💡 Your new database will include:")
    print("   ✓ image column")
    print("   ✓ stock column")
    print("   ✓ description column")
    print()
    
    return True

if __name__ == "__main__":
    try:
        success = quick_fix()
        if not success:
            print("\n⚠️  Manual fix needed:")
            print("   1. Close your Flask app")
            print("   2. Delete the 'instance' folder manually")
            print("   3. Restart Flask")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print("\nManual fix:")
        print("   1. Close Flask")
        print("   2. Delete 'instance' folder")
        print("   3. Restart Flask")

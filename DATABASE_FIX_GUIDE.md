# 🔧 Database Schema Fix Guide

## Problem
You're getting this error:
```
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such column: products.image
```

This means your database table `products` is missing columns that your Python model expects.

---

## Solution

### ✅ **QUICK FIX (Recommended)** 
Delete the old database and let Flask recreate it with the correct schema:

1. **Close your Flask application** (stop the server)

2. **Delete the database file:**
   - Navigate to: `c:\Users\HP\OneDrive\Documents\Desktop\annette\market_basket25\`
   - Delete the folder: `instance/` (or find `instamart.db`)
   - Or in terminal:
     ```bash
     cd c:\Users\HP\OneDrive\Documents\Desktop\annette\market_basket25\
     rmdir /s instance
     ```

3. **Restart your Flask application**
   - The app will automatically create a new database with the correct schema

4. **The new database will have:**
   - ✅ id (Primary Key)
   - ✅ name (String)
   - ✅ price (Float)
   - ✅ category (String)
   - ✅ image (String) - **NEW**
   - ✅ stock (Integer) - **NEW**
   - ✅ description (String) - **NEW**

---

### Alternative: Manual Database Migration

If you want to keep your existing data:

**Option A - Using migration script:**
```bash
python migrate_db.py
```

**Option B - Python terminal:**
```python
python
>>> import sqlite3
>>> conn = sqlite3.connect('instance/instamart.db')
>>> cursor = conn.cursor()
>>> cursor.execute("ALTER TABLE products ADD COLUMN image TEXT DEFAULT 'default.jpg'")
>>> cursor.execute("ALTER TABLE products ADD COLUMN stock INTEGER DEFAULT 0")
>>> cursor.execute("ALTER TABLE products ADD COLUMN description TEXT")
>>> conn.commit()
>>> conn.close()
>>> exit()
```

**Option C - Using fix_database.py script:**
```bash
python fix_database.py
```

---

## What Changed

### Product Model Updated
File: `models/product_model.py`

```python
class Product(db.Model):
    __tablename__ = "products"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(100))
    image = db.Column(db.String(255), nullable=True, default='default.jpg')    # ✅ NEW
    stock = db.Column(db.Integer, nullable=True, default=0)                     # ✅ NEW
    description = db.Column(db.String(500), nullable=True)                      # ✅ NEW
```

---

## Verification

After fixing, check if it works:

1. Start Flask: `python app.py`
2. Go to: `http://localhost:5000`
3. If no error appears, ✅ **Database is fixed!**

---

## Common Issues

**Q: Still getting the same error?**
- Make sure you closed Flask before deleting the database
- Try step 1-3 again

**Q: Where is the database file?**
- Check: `instance/instamart.db`
- Check: `c:\Users\HP\OneDrive\Documents\Desktop\annette\market_basket25\instamart.db`
- Check your Flask app config for `SQLALCHEMY_DATABASE_URI`

**Q: Lost all my data!**
- That's expected when creating a fresh database
- Re-add products via the admin panel

---

## Files Provided

- `migrate_db.py` - Adds missing columns without losing data
- `fix_database.py` - Recreates entire schema (easier but loses data)
- This guide file

Choose the option that works best for you!

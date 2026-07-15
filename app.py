from email import utils
import matplotlib.pyplot as plt
import os 
from flask import Blueprint, Flask, render_template, request, redirect, session, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
import pandas as pd
from psutil import net_connections
from utils.db_utils import get_db_connection
import models
from models.cart_model import Cart
from models.product_model import Product
from models.user_model import User
import utils.recommendation
from models import db
import utils.payment_utils
from models.order_model import Order, OrderItem
from config import Config
from flask import jsonify
from flask import Blueprint


#search = request.args.get("search")
#category = request.args.get("category")

# Create Flask app
app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecretkey"

# Removed duplicate instamart.db config - using marketbasket.db

# App configuration
app.config['SECRET_KEY'] = 'marketbasketsecret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instamart.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ✅ Image Upload Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize extensions
db.init_app(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

with app.app_context():
    db.create_all()

    # ✅ Create admin if not exists
    if not User.query.filter_by(email="admin@gmail.com").first():

        admin = User(
            username="Admin",
            email="admin@gmail.com",
            password=bcrypt.generate_password_hash("admin123").decode("utf-8"),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

        print("✅ Admin user created")
def is_admin():
    return session.get("role") == "admin"

@login_manager.user_loader
def load_user(user_id):
    return models.User.query.get(int(user_id))


# Home Page
@app.route('/')
def home():
    products = models.Product.query.all()
    return render_template("index.html", products=products)


# Register
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        new_user = models.User(username=name, email=email, password=hashed_password)

        models.db.session.add(new_user)
        models.db.session.commit()

        flash("Account created successfully", "success")

        return redirect(url_for('login'))

    return render_template('register.html')

# Login
#@app.route('/login', methods=['GET', 'POST'])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["role"] = user.role

            print("LOGIN SUCCESS:", session)   # DEBUG

            return redirect(url_for("dashboard"))  # or user_dashboard
        else:
            flash("Invalid login", "danger")

    return render_template("login.html")
@app.route('/forgot_password')
def forgot_password():
    return "Forgot Password Page"

#product
@app.route("/products")
def products():
    # ✅ Get filter parameters
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "").strip()

    # ✅ Initialize base query
    query = Product.query

    # ✅ Apply search filter
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    # ✅ Apply category filter
    if category:
        query = query.filter(Product.category == category)

    # ✅ Apply sorting
    if sort == "low":
        query = query.order_by(Product.price.asc())
    elif sort == "high":
        query = query.order_by(Product.price.desc())

    products = query.all()
    
    # ✅ Get categories
    categories = models.db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]

    return render_template("dashboard.html", products=products, categories=categories)


# Dashboard  

@app.route("/dashboard")
#@login_required
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    # ✅ Get filter parameters
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "").strip()

    # ✅ Initialize base query
    query = models.Product.query

    # ✅ Apply search filter
    if search:
        query = query.filter(models.Product.name.ilike(f"%{search}%"))

    # ✅ Apply category filter
    if category:
        query = query.filter(models.Product.category == category)

    # ✅ Apply sorting
    if sort == "low":
        query = query.order_by(models.Product.price.asc())
    elif sort == "high":
        query = query.order_by(models.Product.price.desc())

    products = query.all()

    # ✅ Get categories
    categories = models.db.session.query(models.Product.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]

    # ✅ Get recommendations
    recommended = utils.recommendation.get_recommendations()
    with app.app_context():
        models.db.create_all()
    if not models.Product.query.first():
        p1 = models.Product(name="Milk", price=50, category="Grocery")
        p2 = models.Product(name="Onion", price=30, category="Vegetables")
        p3 = models.Product(name="Popcorn", price=100, category="Snacks")
        p4 = models.Product(name="Apple", price=120, category="Fruits")
        p5 = models.Product(name="Bread", price=40, category="Snacks")
        p6 = models.Product(name="potato", price=60, category="Vegetables")
        p7 = models.Product(name="chips", price=20, category="Snacks")
        p8 = models.Product(name="banana", price=30, category="Fruits")
        models.db.session.add_all([p1, p2, p3, p4, p5, p6, p7, p8])
        models.db.session.commit()
    
    # ✅ ALWAYS return
    return render_template(
        "dashboard.html",
        products=products,
        categories=categories,
        recommended=recommended
    )


@app.route("/admin_dashboard")
def admin_dashboard():

    if not is_admin():
        return redirect(url_for("login"))

    total_users = User.query.count()
    total_products = Product.query.count()

    return render_template(
        "admin/admin_dashboard.html",
        users=total_users,
        products=total_products
    )






# Add to Cart
'''@app.route('/add_to_cart/<int:product_id>')
@login_required
def add_to_cart(product_id):

    cart_item = Cart(user_id=current_user.id, product_id=product_id)

    db.session.add(cart_item)
    db.session.commit()

    flash("Product added to cart", "success")

    return redirect(url_for('dashboard'))'''

@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    item = models.Cart.query.filter_by(user_id=user_id, product_id=product_id).first()

    if item:
        item.quantity += 1
    else:
        new_item = models.Cart(user_id=user_id, product_id=product_id, quantity=1)
        models.db.session.add(new_item)

    models.db.session.commit()

    flash("Added to cart!", "success")
    return redirect(url_for("dashboard"))

'''
@app.route("/add-to-cart/<int:product_id>")
#@login_required
def add_to_cart(product_id):
    user_id = session.get("user_id")

    item = Cart.query.filter_by(
        user_id=user_id,
        product_id=product_id
    ).first()

    if item:
        item.quantity += 1
    else:
        item = Cart(user_id=user_id, product_id=product_id, quantity=1)
        db.session.add(item)

    db.session.commit()

    return redirect(url_for("dashboard"))'''


# View Cart
@app.route("/cart")
def cart():
    user_id = session.get("user_id")

    items = models.db.session.query(models.Cart, models.Product).join( models.Product, models.Cart.product_id == models.Product.id).filter(models.Cart.user_id == user_id).all()

    return render_template("user/cart.html", items=items)

#remove item
@app.route("/remove/<int:id>")
def remove_item(id):
    item = models.Cart.query.get(id)
    models.db.session.delete(item)
    models.db.session.commit()

    return redirect(url_for("cart"))

@app.route("/update/<int:id>/<int:qty>")
def update_qty(id, qty):
    item = models.Cart.query.get(id)
    item.quantity = qty
    models.db.session.commit()

    return redirect(url_for("cart"))


# Checkout
@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    from models.cart_model import Cart
    from models.product_model import Product
    items = db.session.query(Cart, Product).join(
        Product, Cart.product_id == Product.id
    ).filter(Cart.user_id == user_id).all()

    total = sum(product.price * cart.quantity for cart, product in items)

    if request.method == "POST":
        address = request.form.get('address')
        payment = request.form.get('payment')
        if payment == 'cod':
            order = Order.create_order(user_id, total, address, 'cod')
            OrderItem.create_items(order.id, items)
            Cart.query.filter_by(user_id=user_id).delete()
            db.session.commit()
            flash("Order placed successfully via COD!", "success")
            return redirect(url_for('dashboard'))  # or order_success

    return render_template("user/checkout.html", items=items, total=total)

@app.route('/api/create-razorpay-order', methods=['POST'])
def api_create_razorpay_order():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({'error': 'Login required'}), 401

    data = request.get_json()
    total = float(data['total'])
    address = data['address']

    # Create pending order
    order = Order.create_order(user_id, total, address, 'razorpay')

    # Create Razorpay order
    rz_order = utils.payment_utils.create_razorpay_order(total)
    order.razorpay_order_id = rz_order['id']
    order.payment_status = 'pending'
    db.session.commit()

    return jsonify({
        'id': rz_order['id'],
        'amount': rz_order['amount'],
        'currency': 'INR',
        'key': Config.RAZORPAY_KEY_ID,
        'name': 'Market Basket',
        'description': f'Pay Rs. {total}',
        'image': '/static/logo.png',  # optional
        'prefill': {
            'name': session.get('username', 'Customer'),
            'email': session.get('email', ''),
        },
        'theme': {'color': '#3399cc'}
    })

@app.route('/api/payments/verify', methods=['POST'])
def api_verify_payment():
    data = request.get_json()
    rz_order_id = data['razorpay_order_id']
    payment_id = data['razorpay_payment_id']
    signature = data['razorpay_signature']

    # Get pending order
    order = Order.query.filter_by(razorpay_order_id=rz_order_id, payment_status='pending').first()
    if not order:
        return jsonify({'status': 'failed', 'error': 'Order not found'}), 400

    # Verify signature
    if utils.payment_utils.verify_payment_signature(rz_order_id, payment_id, signature):
        # Add items from cart
        user_id = order.user_id
        from models.cart_model import Cart
        from models.product_model import Product
        items = db.session.query(Cart, Product).join(Product, Cart.product_id == Product.id).filter(Cart.user_id == user_id).all()
        OrderItem.create_items(order.id, items)

        # Update status and clear cart
        order.payment_status = 'paid'
        db.session.commit()
        Cart.query.filter_by(user_id=user_id).delete()
        db.session.commit()

        flash("Payment successful! Order placed.", "success")
        return jsonify({'status': 'success', 'message':'payment successful! Order placed.', 'redirect': url_for('dashboard')})
    else:
        order.payment_status = 'failed'
        db.session.commit()
        return jsonify({'status': 'failed', 'error': 'Signature mismatch'}), 400

from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            return "Access Denied ❌"
        return f(*args, **kwargs)
    return decorated_function
# Market Basket Analytics

from flask import session, redirect, url_for
'''
@app.route('/analytics')
@admin_required
def analytics():

    # Check login
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Check admin role
    if session.get('role') != 'admin':
        return "Access Denied ❌ (Admin Only)"

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT product_name, COUNT(*) as total FROM orders GROUP BY product_name")
    data = cursor.fetchall()

    products = [row['product_name'] for row in data]
    totals = [row['total'] for row in data]

    import matplotlib.pyplot as plt
    import os

    plt.figure(figsize=(8,5))
    plt.bar(products, totals)
    plt.xticks(rotation=30)
    plt.title("Product Sales Analytics")

    if not os.path.exists('static'):
        os.makedirs('static')

    chart_path = 'static/chart.png'
    plt.savefig(chart_path)
    plt.close()

    return render_template('analytics.html', chart=chart_path)

'''
import matplotlib.pyplot as plt
import os

@app.route('/analytics')
@admin_required
def analytics():

    conn = get_db_connection()
    if not conn:
        return "❌ Database not connected"

    cursor = conn.cursor()

    # 📊 Get product prices (for histogram)
    cursor.execute("SELECT price FROM products")
    prices = [row[0] for row in cursor.fetchall()]

    # 🥧 Get category count (for pie chart)
    cursor.execute("SELECT category, COUNT(*) FROM products GROUP BY category")
    data = cursor.fetchall()

    categories = [row[0] for row in data]
    counts = [row[1] for row in data]

    conn.close()

    # 📁 Ensure static folder
    if not os.path.exists('static'):
        os.makedirs('static')

    # 📊 HISTOGRAM (Price Distribution)
    plt.figure()
    plt.hist(prices)
    plt.title("Product Price Distribution")
    plt.xlabel("Price")
    plt.ylabel("Frequency")
    hist_path = "static/histogram.png"
    plt.savefig(hist_path)
    plt.close()

    # 🥧 PIE CHART (Category Distribution)
    plt.figure()
    plt.pie(counts, labels=categories, autopct='%1.1f%%')
    plt.title("Sales by Category")
    pie_path = "static/pie.png"
    plt.savefig(pie_path)
    plt.close()

    return render_template("admin/analytics.html",
                           hist=hist_path,
                           pie=pie_path)


# Backwards-compatible admin link: /admin/analytics -> /analytics
@app.route('/admin/analytics')
@admin_required
def admin_analytics():
    return redirect(url_for('analytics'))
# Logout
@app.route('/logout')
@login_required
def logout():

    logout_user()

    flash("Logged out successfully", "info")

    return redirect(url_for('login'))


# ✅ Helper function to handle image uploads
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_upload_file(file):
    """Save uploaded file and return filename"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to prevent filename conflicts
        timestamp = int(__import__('time').time())
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return filename
    return None


# Template filter to resolve product image URL from DB value
@app.template_filter('product_image')
def product_image(image):
    """Return a URL for a product image stored in the DB.

    - If `image` is falsy, return default image path in `static/uploads`.
    - If `image` looks like an absolute path (starts with '/' or 'http'), return it as-is.
    - Otherwise assume it's a filename stored in `static/uploads`.
    """
    from flask import url_for

    if not image:
        return url_for('static', filename='uploads/default.svg')

    # Already an absolute URL or path
    if isinstance(image, str) and (image.startswith('/') or image.startswith('http')):
        return image

    # Otherwise treat as filename in uploads
    return url_for('static', filename='uploads/' + image)


@app.route("/admin/manage_products")
def admin_products():

    if not is_admin():
        return redirect(url_for("login"))

    products = Product.query.all()

    return render_template("admin/manage_products.html", products=products)

@app.route("/admin/add-product", methods=["GET", "POST"])
def add_product():

    if not is_admin():
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        category = request.form["category"]
        stock = request.form.get("stock", 0)
        description = request.form.get("description", "")
        
        # ✅ Handle image upload
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                saved_filename = save_upload_file(file)
                if saved_filename:
                    image_filename = saved_filename

        product = Product(name=name, price=price, category=category, stock=stock, description=description, image=image_filename)

        db.session.add(product)
        db.session.commit()
        
        flash(f"Product '{name}' added successfully!", "success")
        return redirect(url_for("admin_products"))

    return render_template("admin/add_product.html")

@app.route("/admin/edit-product/<int:id>", methods=["GET", "POST"])
def edit_product(id):

    if not is_admin():
        return redirect(url_for("login"))

    product = Product.query.get(id)

    if request.method == "POST":
        product.name = request.form["name"]
        product.price = request.form["price"]
        product.category = request.form["category"]
        product.stock = request.form.get("stock", 0)
        product.description = request.form.get("description", "")
        
        # ✅ Handle image upload (optional - user can keep old image)
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                saved_filename = save_upload_file(file)
                if saved_filename:
                    product.image = saved_filename

        db.session.commit()
        
        flash(f"Product '{product.name}' updated successfully!", "success")
        return redirect(url_for("admin_products"))

    return render_template("admin/edit_product.html", product=product)
@app.route("/admin/delete-product/<int:id>")
def delete_product(id):

    if not is_admin():
        return redirect(url_for("login"))

    product = Product.query.get(id)

    db.session.delete(product)
    db.session.commit()

    return redirect(url_for("admin_products"))
@app.route("/admin/manage_users")
def admin_users():

    if not is_admin():
        return redirect(url_for("login"))

    users = User.query.all()

    return render_template("admin/manage_users.html", users=users)
@app.route('/recommend')
@admin_required
def recommend():
    recs = utils.recommendation.get_recommendations()
    return render_template('admin/recommend.html', recs=recs)

@app.route('/buy/<product_name>')
def buy(product_name):
    from utils.db_utils import execute_query

    import random
    order_id = random.randint(1000, 9999)

    execute_query(
        "INSERT INTO orders (order_id, product_name) VALUES (%s, %s)",
        (order_id, product_name)
    )

    return "Order placed!"


admin = Blueprint('admin', __name__)

@admin.route('/admin/mba_dashboard')
def mba_dashboard():
    return render_template('mba_dashboard.html')

'''
from utils.db_utils import execute_query

def init_db():
    execute_query("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price REAL,
        image TEXT
    )
    """)

    execute_query("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'user'
    )
    """)

    execute_query("""
    CREATE TABLE IF NOT EXISTS cart (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        product_id INTEGER,
        quantity INTEGER DEFAULT 1
    )
    """)

    execute_query("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_name TEXT
    )
    """)

# 👇 CALL THIS ONCE
init_db()
'''

# Run app
if __name__ == "__main__":

    with app.app_context():
        models.db.create_all()

    app.run(debug=True)
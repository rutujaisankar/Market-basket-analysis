import os
import sys
sys.path.insert(0, os.path.join(os.getcwd(), 'market_basket25'))
from app import app
from models.product_model import Product
from models import db

with app.app_context():
    milk = Product.query.filter_by(name='Milk').first()
    if milk is None:
        print('Milk product not found')
        sys.exit(1)
    milk.image = 'product.image.jpg'
    db.session.commit()
    print('Milk image set to', milk.image)

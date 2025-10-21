from flask import Blueprint, render_template, jsonify, redirect, url_for
from flask_login import login_required, current_user
from models import db, Product, RetailerProduct, Order, User
from datetime import datetime

user_bp = Blueprint('user', __name__)

@user_bp.route('/store')
def store():
    # Simpler approach: Get products with inventory and preload manufacturer
    products_with_inventory = db.session.query(Product, RetailerProduct).join(
        RetailerProduct, Product.id == RetailerProduct.product_id
    ).filter(RetailerProduct.stock > 0).all()
    
    # Preload manufacturer names to avoid N+1 query
    product_manufacturers = {}
    for product, retailer_product in products_with_inventory:
        if product.manufacturer_id not in product_manufacturers:
            manufacturer = User.query.get(product.manufacturer_id)
            product_manufacturers[product.manufacturer_id] = manufacturer.username
    
    return render_template('store.html', 
                         products=products_with_inventory,
                         product_manufacturers=product_manufacturers)

@user_bp.route('/product/<int:product_id>/purchase', methods=['POST'])
@login_required
def purchase_product(product_id):
    if current_user.role != 'user':
        return jsonify({'error': 'Unauthorized'}), 403
    
    quantity = 1  # Simulate single item purchase
    
    # Find retailer with this product in stock
    retailer_product = RetailerProduct.query.filter_by(
        product_id=product_id
    ).filter(RetailerProduct.stock >= quantity).first()
    
    if not retailer_product:
        return jsonify({'error': 'Product out of stock'}), 400
    
    # Create order
    order = Order(
        customer_id=current_user.id,
        retailer_id=retailer_product.retailer_id,
        product_id=product_id,
        quantity=quantity
    )
    
    # Update retailer inventory
    retailer_product.stock -= quantity
    retailer_product.sales_count += quantity
    
    db.session.add(order)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Purchase successful'})
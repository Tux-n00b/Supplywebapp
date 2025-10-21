from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Product, RetailerProduct, Message

manufacturer_bp = Blueprint('manufacturer', __name__)

@manufacturer_bp.route('/manufacturer/dashboard')
@login_required
def dashboard():
    if current_user.role != 'manufacturer':
        return redirect(url_for('index'))
    
    # Get retailers in same category
    retailers = User.query.filter_by(role='retailer', category=current_user.category).all()
    
    # Get products
    products = Product.query.filter_by(manufacturer_id=current_user.id).all()
    
    # Get low stock alerts
    low_stock_alerts = []
    for product in products:
        low_stock_items = db.session.query(RetailerProduct, User).join(
            User, RetailerProduct.retailer_id == User.id
        ).filter(
            RetailerProduct.product_id == product.id,
            RetailerProduct.stock <= RetailerProduct.low_stock_threshold
        ).all()
        
        for rp, retailer in low_stock_items:
            low_stock_alerts.append({
                'product': product.name,
                'retailer': retailer.username,
                'retailer_id': retailer.id,
                'stock': rp.stock,
                'threshold': rp.low_stock_threshold
            })
    
    return render_template('manufacturer_dashboard.html', 
                         retailers=retailers, 
                         products=products,
                         low_stock_alerts=low_stock_alerts)

@manufacturer_bp.route('/manufacturer/add-product', methods=['GET', 'POST'])
@login_required
def add_product():
    if current_user.role != 'manufacturer':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        category = current_user.category  # Use manufacturer's category
        price = request.form.get('price')
        
        if not name or not price:
            flash('Please fill in all fields', 'error')
            return redirect(url_for('manufacturer.add_product'))
        
        try:
            price = float(price)
            product = Product(
                name=name,
                category=category,
                manufacturer_id=current_user.id,
                price=price
            )
            db.session.add(product)
            db.session.commit()
            flash('Product added successfully!', 'success')
            return redirect(url_for('manufacturer.dashboard'))
        except ValueError:
            flash('Please enter a valid price', 'error')
    
    return render_template('manufacturer_add_product.html')

@manufacturer_bp.route('/manufacturer/update-availability/<int:product_id>', methods=['POST'])
@login_required
def update_availability(product_id):
    if current_user.role != 'manufacturer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    product = Product.query.filter_by(id=product_id, manufacturer_id=current_user.id).first_or_404()
    
    available = request.form.get('available')
    if available == 'true':
        # Mark product as available
        # In a real system, you might have an 'available' field
        # For now, we'll just acknowledge the action
        flash(f'{product.name} marked as available', 'success')
    else:
        # Mark product as unavailable
        flash(f'{product.name} marked as unavailable', 'warning')
    
    return redirect(url_for('manufacturer.dashboard'))

@manufacturer_bp.route('/manufacturer/messages/<int:retailer_id>', methods=['GET', 'POST'])
@login_required
def messages(retailer_id):
    if current_user.role != 'manufacturer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    retailer = User.query.get_or_404(retailer_id)
    
    if request.method == 'POST':
        content = request.form.get('content')
        if content and content.strip():
            message = Message(sender_id=current_user.id, receiver_id=retailer_id, content=content.strip())
            db.session.add(message)
            db.session.commit()
        return redirect(url_for('manufacturer.messages', retailer_id=retailer_id))
    
    # Get conversation
    conversation = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == retailer_id)) |
        ((Message.sender_id == retailer_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.asc()).all()
    
    return render_template('manufacturer_messages.html', 
                         retailer=retailer, 
                         messages=conversation)
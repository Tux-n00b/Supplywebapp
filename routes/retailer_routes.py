from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Product, RetailerProduct, Message

retailer_bp = Blueprint('retailer', __name__)

@retailer_bp.route('/retailer/dashboard')
@login_required
def dashboard():
    if current_user.role != 'retailer':
        return redirect(url_for('index'))
    
    # Get inventory with product details
    inventory_results = db.session.query(RetailerProduct, Product).join(
        Product, RetailerProduct.product_id == Product.id
    ).filter(RetailerProduct.retailer_id == current_user.id).all()
    
    # Convert to list of dictionaries for easier template handling
    inventory = []
    for rp, product in inventory_results:
        inventory.append({
            'retailer_product': rp,
            'product': product
        })
    
    # Get manufacturers in same category
    manufacturers = User.query.filter_by(role='manufacturer', category=current_user.category).all()
    
    # Best selling products
    best_selling_results = db.session.query(RetailerProduct, Product).join(
        Product, RetailerProduct.product_id == Product.id
    ).filter(
        RetailerProduct.retailer_id == current_user.id
    ).order_by(RetailerProduct.sales_count.desc()).limit(5).all()
    
    best_selling = []
    for rp, product in best_selling_results:
        best_selling.append({
            'retailer_product': rp,
            'product': product
        })
    
    # Low stock items
    low_stock_results = db.session.query(RetailerProduct, Product).join(
        Product, RetailerProduct.product_id == Product.id
    ).filter(
        RetailerProduct.retailer_id == current_user.id,
        RetailerProduct.stock <= RetailerProduct.low_stock_threshold
    ).all()
    
    low_stock = []
    for rp, product in low_stock_results:
        low_stock.append({
            'retailer_product': rp,
            'product': product
        })
    
    return render_template('retailer_dashboard.html',
                         inventory=inventory,
                         manufacturers=manufacturers,
                         best_selling=best_selling,
                         low_stock=low_stock)

@retailer_bp.route('/retailer/add-to-inventory', methods=['GET', 'POST'])
@login_required
def add_to_inventory():
    if current_user.role != 'retailer':
        return redirect(url_for('index'))
    
    # Get available products from manufacturers in same category
    available_products = Product.query.join(
        User, Product.manufacturer_id == User.id
    ).filter(
        User.role == 'manufacturer',
        User.category == current_user.category
    ).all()
    
    # Get products already in inventory to exclude them
    existing_inventory = RetailerProduct.query.filter_by(retailer_id=current_user.id).all()
    existing_product_ids = [rp.product_id for rp in existing_inventory]
    
    # Filter out products already in inventory
    new_products = [p for p in available_products if p.id not in existing_product_ids]
    
    if request.method == 'POST':
        product_id = request.form.get('product_id')
        initial_stock = request.form.get('initial_stock', 0)
        
        try:
            initial_stock = int(initial_stock)
            if initial_stock < 0:
                flash('Stock cannot be negative', 'error')
                return redirect(url_for('retailer.add_to_inventory'))
            
            # Check if product already in inventory
            existing = RetailerProduct.query.filter_by(
                retailer_id=current_user.id, 
                product_id=product_id
            ).first()
            
            if existing:
                flash('Product is already in your inventory', 'error')
                return redirect(url_for('retailer.add_to_inventory'))
            
            # Add to inventory
            retailer_product = RetailerProduct(
                retailer_id=current_user.id,
                product_id=product_id,
                stock=initial_stock,
                sales_count=0
            )
            db.session.add(retailer_product)
            db.session.commit()
            
            product = Product.query.get(product_id)
            flash(f'{product.name} added to inventory with {initial_stock} units', 'success')
            return redirect(url_for('retailer.dashboard'))
            
        except ValueError:
            flash('Please enter a valid stock number', 'error')
    
    return render_template('retailer_add_inventory.html', products=new_products)

@retailer_bp.route('/retailer/confirm-restock/<int:product_id>', methods=['POST'])
@login_required
def confirm_restock(product_id):
    if current_user.role != 'retailer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    retailer_product = RetailerProduct.query.filter_by(
        retailer_id=current_user.id, product_id=product_id
    ).first_or_404()
    
    restock_quantity = request.form.get('quantity')
    
    try:
        quantity = int(restock_quantity)
        if quantity <= 0:
            flash('Restock quantity must be positive', 'error')
            return redirect(url_for('retailer.dashboard'))
        
        # Update stock
        retailer_product.stock += quantity
        db.session.commit()
        
        product = Product.query.get(product_id)
        flash(f'Restock confirmed! Added {quantity} units of {product.name}. New stock: {retailer_product.stock}', 'success')
        
    except ValueError:
        flash('Please enter a valid quantity', 'error')
    
    return redirect(url_for('retailer.dashboard'))

@retailer_bp.route('/retailer/update-stock/<int:product_id>', methods=['POST'])
@login_required
def update_stock(product_id):
    if current_user.role != 'retailer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    retailer_product = RetailerProduct.query.filter_by(
        retailer_id=current_user.id, product_id=product_id
    ).first_or_404()
    
    new_stock = request.form.get('new_stock')
    
    try:
        stock = int(new_stock)
        if stock < 0:
            flash('Stock cannot be negative', 'error')
            return redirect(url_for('retailer.dashboard'))
        
        # Update stock
        retailer_product.stock = stock
        db.session.commit()
        
        product = Product.query.get(product_id)
        flash(f'Stock updated for {product.name}. New stock: {stock}', 'success')
        
    except ValueError:
        flash('Please enter a valid stock number', 'error')
    
    return redirect(url_for('retailer.dashboard'))

@retailer_bp.route('/retailer/restock/<int:product_id>', methods=['POST'])
@login_required
def request_restock(product_id):
    if current_user.role != 'retailer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    retailer_product = RetailerProduct.query.filter_by(
        retailer_id=current_user.id, product_id=product_id
    ).first_or_404()
    
    quantity = request.form.get('quantity', 50)
    product = Product.query.get(product_id)
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
        
    manufacturer = User.query.get(product.manufacturer_id)
    
    # Create restock message
    message = Message(
        sender_id=current_user.id,
        receiver_id=manufacturer.id,
        content=f"Restock request for {product.name}: {quantity} units. Current stock: {retailer_product.stock}"
    )
    db.session.add(message)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Restock request sent'})

@retailer_bp.route('/retailer/messages/<int:manufacturer_id>', methods=['GET', 'POST'])
@login_required
def messages(manufacturer_id):
    if current_user.role != 'retailer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    manufacturer = User.query.get_or_404(manufacturer_id)
    
    if request.method == 'POST':
        content = request.form.get('content')
        if content and content.strip():
            message = Message(sender_id=current_user.id, receiver_id=manufacturer_id, content=content.strip())
            db.session.add(message)
            db.session.commit()
        return redirect(url_for('retailer.messages', manufacturer_id=manufacturer_id))
    
    conversation = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == manufacturer_id)) |
        ((Message.sender_id == manufacturer_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.asc()).all()
    
    return render_template('retailer_messages.html',
                         manufacturer=manufacturer,
                         messages=conversation)
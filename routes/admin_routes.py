from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import User, Product, Order

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    users = User.query.all()
    products = Product.query.all()
    orders = Order.query.all()
    
    # Calculate stats
    stats = {
        'total_users': len(users),
        'total_products': len(products),
        'total_orders': len(orders),
        'manufacturers': len([u for u in users if u.role == 'manufacturer']),
        'retailers': len([u for u in users if u.role == 'retailer']),
        'customers': len([u for u in users if u.role == 'user'])
    }
    
    return render_template('admin_dashboard.html', users=users, stats=stats)
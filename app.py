from flask import Flask, render_template, redirect, url_for
from config import Config
from models import db
from flask_login import LoginManager, current_user
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)
    
    from models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        # Fixed SQLAlchemy 2.0 compatibility
        return db.session.get(User, int(user_id))
    
    # Import and register blueprints
    try:
        from routes.auth_routes import auth_bp
        from routes.manufacturer_routes import manufacturer_bp
        from routes.retailer_routes import retailer_bp
        from routes.user_routes import user_bp
        from routes.admin_routes import admin_bp
        
        app.register_blueprint(auth_bp)
        app.register_blueprint(manufacturer_bp)
        app.register_blueprint(retailer_bp)
        app.register_blueprint(user_bp)
        app.register_blueprint(admin_bp)
    except ImportError as e:
        print(f"Warning: Could not import all blueprints: {e}")
    
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.role == 'manufacturer':
                return redirect(url_for('manufacturer.dashboard'))
            elif current_user.role == 'retailer':
                return redirect(url_for('retailer.dashboard'))
            elif current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('user.store'))
        return redirect(url_for('user.store'))
    
    return app

def init_db():
    """Initialize the database with demo data"""
    from models import User, Product, RetailerProduct
    
    # Create all tables
    db.create_all()
    
    # Check if we already have data
    if User.query.first():
        print("Database already populated with demo data")
        return
    
    print("Creating demo data...")
    
    # Create admin user
    admin = User(username='admin', email='admin@supplylink.com', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create manufacturers
    m1 = User(username='tech_manufacturer', email='tech@manufacturer.com', role='manufacturer', category='electronics')
    m1.set_password('password')
    m2 = User(username='furniture_manufacturer', email='furniture@manufacturer.com', role='manufacturer', category='furniture')
    m2.set_password('password')
    
    # Create retailers
    r1 = User(username='tech_retailer', email='tech@retailer.com', role='retailer', category='electronics')
    r1.set_password('password')
    r2 = User(username='furniture_retailer', email='furniture@retailer.com', role='retailer', category='furniture')
    r2.set_password('password')
    
    # Create end users
    u1 = User(username='customer1', email='customer1@email.com', role='user')
    u1.set_password('password')
    u2 = User(username='customer2', email='customer2@email.com', role='user')
    u2.set_password('password')
    
    db.session.add_all([m1, m2, r1, r2, u1, u2])
    db.session.commit()
    
    # Create products
    p1 = Product(name='Smartphone X', category='electronics', manufacturer_id=m1.id, price=699.99)
    p2 = Product(name='Laptop Pro', category='electronics', manufacturer_id=m1.id, price=1299.99)
    p3 = Product(name='Wireless Earbuds', category='electronics', manufacturer_id=m1.id, price=149.99)
    p4 = Product(name='Office Chair', category='furniture', manufacturer_id=m2.id, price=199.99)
    p5 = Product(name='Desk', category='furniture', manufacturer_id=m2.id, price=299.99)
    p6 = Product(name='Bookshelf', category='furniture', manufacturer_id=m2.id, price=149.99)
    
    db.session.add_all([p1, p2, p3, p4, p5, p6])
    db.session.commit()
    
    # Create retailer inventory
    rp1 = RetailerProduct(retailer_id=r1.id, product_id=p1.id, stock=15, sales_count=25)
    rp2 = RetailerProduct(retailer_id=r1.id, product_id=p2.id, stock=5, sales_count=12)
    rp3 = RetailerProduct(retailer_id=r1.id, product_id=p3.id, stock=20, sales_count=8)
    rp4 = RetailerProduct(retailer_id=r2.id, product_id=p4.id, stock=3, sales_count=8)
    rp5 = RetailerProduct(retailer_id=r2.id, product_id=p5.id, stock=8, sales_count=15)
    rp6 = RetailerProduct(retailer_id=r2.id, product_id=p6.id, stock=12, sales_count=5)
    
    db.session.add_all([rp1, rp2, rp3, rp4, rp5, rp6])
    db.session.commit()
    
    print("Demo data created successfully!")
    print("Available accounts:")
    print("Admin: admin / admin123")
    print("Manufacturer: tech_manufacturer / password")
    print("Retailer: tech_retailer / password") 
    print("Customer: customer1 / password")

if __name__ == '__main__':
    app = create_app()
    
    with app.app_context():
        init_db()
    
    print("SupplyLink is running on http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    app.run(debug=True, host='0.0.0.0', port=5000)
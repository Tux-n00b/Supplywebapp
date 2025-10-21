# SupplyLink - Supply Chain Management Platform

A modern Flask-based web application that connects manufacturers, retailers, and end users in a streamlined supply chain ecosystem with real-time inventory management and communication.

## 🌟 Features

### Manufacturer
- View linked retailers in same product category
- Monitor real-time low stock alerts from retailers  
- Direct messaging with retailers
- Product catalog management
- Sales analytics and insights

### Retailer
- Comprehensive inventory management with stock tracking
- View best-selling products with sales analytics
- Automated restock requests to manufacturers
- Direct communication with manufacturers
- Low stock threshold alerts

### End User
- Browse available products from retailers
- Simulate purchases (influences sales statistics)
- View real-time product availability
- Clean, responsive shopping experience

### Admin
- User management dashboard
- System-wide statistics and analytics
- Role-based access control

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with password hashing
- **Frontend**: Bootstrap 5 + Dark Mode Theme
- **Icons**: Bootstrap Icons
- **Templates**: Jinja2 with template inheritance

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone or download the project**
   ```bash
   cd supplylink
   ```

2. **Create a virtual environment in python**
    ```python
    python -m venv myenv
    source myenv/bin/activate  # On Windows: myenv\Scripts\activate
    ```
3. **Install dependencies**
    ```python
    pip install -r requirements.txt
    ```
4. **Run the application**

    ```python
    python app.py
    ```
5. **Access the application**
    Open: http://localhost:5000

6. **Use the demo accounts below ;**
    >Demo Accounts
    >Admin: admin / admin123
    >
    >Manufacturer: tech_manufacturer / password
    >
    >Retailer: tech_retailer / password
    >
    >Customer: customer1 / password

---
Project Structure.
---

```python
supplylink/
├── app.py                 # Main application entry point
├── wsgi.py               # Production WSGI entry point
├── config.py             # Configuration settings
├── models.py             # Database models and relationships
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables (create this)
├── reset_db.py          # Database reset utility
├── routes/               # Route blueprints
│   ├── auth_routes.py
│   ├── manufacturer_routes.py
│   ├── retailer_routes.py
│   ├── user_routes.py
│   └── admin_routes.py
├── templates/            # Jinja2 templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── manufacturer_dashboard.html
│   ├── retailer_dashboard.html
│   ├── store.html
│   ├── admin_dashboard.html
│   └── *messages.html
├── static/              # CSS/JS assets
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
└── README.md
```
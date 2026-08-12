from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager


# Roles are stored as a column on the users table (not a separate roles table).
# These constants keep role names consistent across the app.
ROLE_ADMIN = "Admin"
ROLE_MANAGER = "Manager"
ROLE_CASHIER = "Cashier"
ROLE_STOREKEEPER = "Storekeeper"
ROLES = [ROLE_ADMIN, ROLE_MANAGER, ROLE_CASHIER, ROLE_STOREKEEPER]


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    # Role lives here as a plain column, per project requirement.
    role = db.Column(db.String(30), nullable=False, default=ROLE_CASHIER)
    is_active_user = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sales = db.relationship("Sale", backref="user", lazy=True)

    # --- password helpers ---
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # --- role helpers ---
    def has_role(self, *roles):
        return self.role in roles

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    @property
    def initials(self):
        parts = self.name.split()
        return "".join(p[0].upper() for p in parts[:2]) if parts else "U"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Customer(db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    email = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sales = db.relationship("Sale", backref="customer", lazy=True)

    @property
    def total_spent(self):
        return sum(s.total_amount for s in self.sales if s.status == "completed")

    @property
    def transaction_count(self):
        return len([s for s in self.sales if s.status == "completed"])


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))

    products = db.relationship("Product", backref="category", lazy=True)


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"))
    sku = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False, default=0.0)
    stock_qty = db.Column(db.Integer, nullable=False, default=0)
    reorder_level = db.Column(db.Integer, nullable=False, default=10)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sale_items = db.relationship("SaleItem", backref="product", lazy=True)

    @property
    def stock_status(self):
        if self.stock_qty <= 0:
            return "out"
        if self.stock_qty <= self.reorder_level:
            return "low"
        return "ok"

    @property
    def units_sold(self):
        return sum(i.quantity for i in self.sale_items if i.sale and i.sale.status == "completed")


class Sale(db.Model):
    __tablename__ = "sales"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    status = db.Column(db.String(20), default="completed")  # completed / voided

    items = db.relationship("SaleItem", backref="sale", lazy=True, cascade="all, delete-orphan")
    payment = db.relationship("Payment", backref="sale", uselist=False, cascade="all, delete-orphan")

    @property
    def receipt_no(self):
        return f"RC-{self.id:05d}"

    @property
    def item_count(self):
        return sum(i.quantity for i in self.items)


class SaleItem(db.Model):
    __tablename__ = "sale_items"

    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey("sales.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    subtotal = db.Column(db.Float, nullable=False, default=0.0)


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey("sales.id"), nullable=False)
    method = db.Column(db.String(30), default="Cash")  # Cash / M-Pesa / Card
    amount = db.Column(db.Float, nullable=False, default=0.0)
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)

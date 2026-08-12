from datetime import datetime

from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.models import Category, Customer, Payment, Product, Sale, SaleItem

sales_bp = Blueprint("sales", __name__, url_prefix="/sales")


@sales_bp.route("/pos")
@login_required
def pos():
    """Point of sale / checkout screen."""
    products = Product.query.filter(Product.is_active == True, Product.stock_qty > 0).order_by(  # noqa: E712
        Product.name
    ).all()
    categories = Category.query.order_by(Category.name).all()
    customers = Customer.query.order_by(Customer.name).all()
    return render_template(
        "sales/pos.html", products=products, categories=categories, customers=customers
    )


@sales_bp.route("/checkout", methods=["POST"])
@login_required
def checkout():
    """Process a sale from the POS cart (JSON payload)."""
    data = request.get_json(silent=True) or {}
    cart = data.get("items", [])
    if not cart:
        return jsonify({"ok": False, "error": "Cart is empty."}), 400

    method = data.get("method", "Cash")
    customer_id = data.get("customer_id") or None

    sale = Sale(user_id=current_user.id, customer_id=customer_id, status="completed")
    db.session.add(sale)

    total = 0.0
    for line in cart:
        product = Product.query.get(int(line["id"]))
        if not product:
            continue
        qty = max(1, int(line["qty"]))
        if qty > product.stock_qty:
            db.session.rollback()
            return (
                jsonify({"ok": False, "error": f"Only {product.stock_qty} of {product.name} in stock."}),
                400,
            )
        subtotal = round(product.price * qty, 2)
        sale.items.append(
            SaleItem(
                product_id=product.id,
                quantity=qty,
                unit_price=product.price,
                subtotal=subtotal,
            )
        )
        product.stock_qty -= qty  # automatic stock deduction
        total += subtotal

    sale.total_amount = round(total, 2)
    db.session.flush()  # assign sale.id
    db.session.add(Payment(sale_id=sale.id, method=method, amount=sale.total_amount))
    db.session.commit()

    return jsonify({"ok": True, "sale_id": sale.id, "receipt_no": sale.receipt_no})


@sales_bp.route("/")
@login_required
def history():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    query = Sale.query
    if status:
        query = query.filter_by(status=status)
    sales = query.order_by(Sale.sale_date.desc()).all()
    if q:
        sales = [s for s in sales if q.lower() in s.receipt_no.lower()]
    return render_template("sales/history.html", sales=sales, q=q, status=status)


@sales_bp.route("/<int:sale_id>")
@login_required
def detail(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    return render_template("sales/detail.html", sale=sale)


@sales_bp.route("/<int:sale_id>/void", methods=["POST"])
@login_required
def void(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    if sale.status == "completed":
        # restore stock
        for item in sale.items:
            if item.product:
                item.product.stock_qty += item.quantity
        sale.status = "voided"
        db.session.commit()
        flash(f"Sale {sale.receipt_no} voided and stock restored.", "warning")
    return redirect(url_for("sales.detail", sale_id=sale.id))

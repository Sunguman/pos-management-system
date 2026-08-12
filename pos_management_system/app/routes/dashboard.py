from datetime import datetime, timedelta

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from app import db
from app.models import Customer, Payment, Product, Sale, SaleItem

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def index():
    today = datetime.utcnow().date()
    start_today = datetime(today.year, today.month, today.day)

    completed = Sale.query.filter_by(status="completed")

    total_sales = db.session.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
        Sale.status == "completed"
    ).scalar()

    todays_sales = db.session.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
        Sale.status == "completed", Sale.sale_date >= start_today
    ).scalar()

    todays_txns = completed.filter(Sale.sale_date >= start_today).count()
    total_txns = completed.count()
    total_products = Product.query.filter_by(is_active=True).count()
    total_customers = Customer.query.count()

    low_stock = Product.query.filter(
        Product.is_active == True, Product.stock_qty <= Product.reorder_level  # noqa: E712
    ).all()

    recent_sales = Sale.query.order_by(Sale.sale_date.desc()).limit(6).all()

    # Top products by units sold
    top_rows = (
        db.session.query(Product, func.sum(SaleItem.quantity).label("sold"))
        .join(SaleItem, SaleItem.product_id == Product.id)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .filter(Sale.status == "completed")
        .group_by(Product.id)
        .order_by(func.sum(SaleItem.quantity).desc())
        .limit(5)
        .all()
    )

    # Sales trend — last 7 days
    trend_labels, trend_values = [], []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime(day.year, day.month, day.day)
        day_end = day_start + timedelta(days=1)
        total = db.session.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
            Sale.status == "completed",
            Sale.sale_date >= day_start,
            Sale.sale_date < day_end,
        ).scalar()
        trend_labels.append(day.strftime("%a"))
        trend_values.append(round(total, 2))

    # Payment method breakdown
    pay_rows = (
        db.session.query(Payment.method, func.sum(Payment.amount))
        .join(Sale, Sale.id == Payment.sale_id)
        .filter(Sale.status == "completed")
        .group_by(Payment.method)
        .all()
    )
    pay_labels = [r[0] for r in pay_rows] or ["No data"]
    pay_values = [round(r[1], 2) for r in pay_rows] or [0]

    return render_template(
        "dashboard/index.html",
        total_sales=total_sales,
        todays_sales=todays_sales,
        todays_txns=todays_txns,
        total_txns=total_txns,
        total_products=total_products,
        total_customers=total_customers,
        low_stock=low_stock,
        recent_sales=recent_sales,
        top_products=top_rows,
        trend_labels=trend_labels,
        trend_values=trend_values,
        pay_labels=pay_labels,
        pay_values=pay_values,
    )

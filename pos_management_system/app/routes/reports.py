from datetime import datetime, timedelta

from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy import func

from app import db
from app.models import (
    ROLE_ADMIN,
    ROLE_MANAGER,
    Customer,
    Payment,
    Product,
    Sale,
    SaleItem,
)
from app.routes.decorators import role_required

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/")
@login_required
@role_required(ROLE_ADMIN, ROLE_MANAGER)
def index():
    # date range (default: last 30 days)
    end = datetime.utcnow()
    start_str = request.args.get("start")
    end_str = request.args.get("end")
    start = datetime.utcnow() - timedelta(days=30)
    if start_str:
        try:
            start = datetime.strptime(start_str, "%Y-%m-%d")
        except ValueError:
            pass
    if end_str:
        try:
            end = datetime.strptime(end_str, "%Y-%m-%d") + timedelta(days=1)
        except ValueError:
            pass

    base = Sale.query.filter(
        Sale.status == "completed", Sale.sale_date >= start, Sale.sale_date <= end
    )
    sales = base.all()
    total_revenue = sum(s.total_amount for s in sales)
    txn_count = len(sales)
    avg_sale = (total_revenue / txn_count) if txn_count else 0
    items_sold = sum(s.item_count for s in sales)

    # top products in range
    top_rows = (
        db.session.query(Product, func.sum(SaleItem.quantity).label("sold"),
                         func.sum(SaleItem.subtotal).label("revenue"))
        .join(SaleItem, SaleItem.product_id == Product.id)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .filter(Sale.status == "completed", Sale.sale_date >= start, Sale.sale_date <= end)
        .group_by(Product.id)
        .order_by(func.sum(SaleItem.subtotal).desc())
        .limit(8)
        .all()
    )

    # payment breakdown
    pay_rows = (
        db.session.query(Payment.method, func.sum(Payment.amount), func.count(Payment.id))
        .join(Sale, Sale.id == Payment.sale_id)
        .filter(Sale.status == "completed", Sale.sale_date >= start, Sale.sale_date <= end)
        .group_by(Payment.method)
        .all()
    )

    # daily revenue series
    days = {}
    cur = start
    while cur <= end:
        days[cur.strftime("%Y-%m-%d")] = 0
        cur += timedelta(days=1)
    for s in sales:
        key = s.sale_date.strftime("%Y-%m-%d")
        if key in days:
            days[key] += s.total_amount
    trend_labels = list(days.keys())
    trend_values = [round(v, 2) for v in days.values()]

    return render_template(
        "reports/index.html",
        start=start.strftime("%Y-%m-%d"),
        end=(end - timedelta(days=1)).strftime("%Y-%m-%d") if end_str else end.strftime("%Y-%m-%d"),
        total_revenue=total_revenue,
        txn_count=txn_count,
        avg_sale=avg_sale,
        items_sold=items_sold,
        top_products=top_rows,
        pay_rows=pay_rows,
        trend_labels=trend_labels,
        trend_values=trend_values,
    )

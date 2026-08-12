from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.models import ROLE_ADMIN, ROLE_MANAGER, ROLE_STOREKEEPER, Product
from app.routes.decorators import role_required

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")
MANAGE_ROLES = (ROLE_ADMIN, ROLE_MANAGER, ROLE_STOREKEEPER)


@inventory_bp.route("/")
@login_required
def index():
    products = Product.query.filter_by(is_active=True).order_by(Product.stock_qty).all()
    out_count = sum(1 for p in products if p.stock_status == "out")
    low_count = sum(1 for p in products if p.stock_status == "low")
    ok_count = sum(1 for p in products if p.stock_status == "ok")
    stock_value = sum(p.price * p.stock_qty for p in products)
    return render_template(
        "inventory/index.html",
        products=products,
        out_count=out_count,
        low_count=low_count,
        ok_count=ok_count,
        stock_value=stock_value,
    )


@inventory_bp.route("/<int:product_id>/restock", methods=["POST"])
@login_required
@role_required(*MANAGE_ROLES)
def restock(product_id):
    product = Product.query.get_or_404(product_id)
    qty = int(request.form.get("qty") or 0)
    if qty > 0:
        product.stock_qty += qty
        db.session.commit()
        flash(f"Added {qty} units to {product.name}.", "success")
    return redirect(url_for("inventory.index"))

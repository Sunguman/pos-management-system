from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.models import ROLE_ADMIN, ROLE_MANAGER, ROLE_STOREKEEPER, Category, Product
from app.routes.decorators import role_required

products_bp = Blueprint("products", __name__, url_prefix="/products")

MANAGE_ROLES = (ROLE_ADMIN, ROLE_MANAGER, ROLE_STOREKEEPER)


@products_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)
    view = request.args.get("view", "grid")

    query = Product.query.filter_by(is_active=True)
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%") | Product.sku.ilike(f"%{q}%"))
    if category_id:
        query = query.filter_by(category_id=category_id)

    products = query.order_by(Product.name).all()
    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "products/index.html",
        products=products,
        categories=categories,
        q=q,
        category_id=category_id,
        view=view,
    )


@products_bp.route("/<int:product_id>")
@login_required
def detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template("products/detail.html", product=product)


@products_bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE_ROLES)
def create():
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST":
        product = Product(
            name=request.form["name"].strip(),
            sku=request.form["sku"].strip(),
            price=float(request.form.get("price") or 0),
            stock_qty=int(request.form.get("stock_qty") or 0),
            reorder_level=int(request.form.get("reorder_level") or 10),
            category_id=request.form.get("category_id", type=int),
        )
        db.session.add(product)
        db.session.commit()
        flash(f"Product “{product.name}” added.", "success")
        return redirect(url_for("products.index"))
    return render_template("products/form.html", categories=categories, product=None)


@products_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(*MANAGE_ROLES)
def edit(product_id):
    product = Product.query.get_or_404(product_id)
    categories = Category.query.order_by(Category.name).all()
    if request.method == "POST":
        product.name = request.form["name"].strip()
        product.sku = request.form["sku"].strip()
        product.price = float(request.form.get("price") or 0)
        product.stock_qty = int(request.form.get("stock_qty") or 0)
        product.reorder_level = int(request.form.get("reorder_level") or 10)
        product.category_id = request.form.get("category_id", type=int)
        db.session.commit()
        flash(f"Product “{product.name}” updated.", "success")
        return redirect(url_for("products.detail", product_id=product.id))
    return render_template("products/form.html", categories=categories, product=product)


@products_bp.route("/<int:product_id>/deactivate", methods=["POST"])
@login_required
@role_required(*MANAGE_ROLES)
def deactivate(product_id):
    product = Product.query.get_or_404(product_id)
    product.is_active = False
    db.session.commit()
    flash(f"Product “{product.name}” deactivated.", "warning")
    return redirect(url_for("products.index"))

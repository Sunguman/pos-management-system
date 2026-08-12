from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.models import ROLE_ADMIN, ROLE_MANAGER, ROLE_STOREKEEPER, Category
from app.routes.decorators import role_required

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")
MANAGE_ROLES = (ROLE_ADMIN, ROLE_MANAGER, ROLE_STOREKEEPER)


@categories_bp.route("/")
@login_required
def index():
    categories = Category.query.order_by(Category.name).all()
    return render_template("categories/index.html", categories=categories)


@categories_bp.route("/new", methods=["POST"])
@login_required
@role_required(*MANAGE_ROLES)
def create():
    name = request.form["name"].strip()
    if Category.query.filter_by(name=name).first():
        flash("A category with that name already exists.", "warning")
    else:
        db.session.add(Category(name=name, description=request.form.get("description", "").strip()))
        db.session.commit()
        flash(f"Category “{name}” created.", "success")
    return redirect(url_for("categories.index"))


@categories_bp.route("/<int:category_id>/edit", methods=["POST"])
@login_required
@role_required(*MANAGE_ROLES)
def edit(category_id):
    category = Category.query.get_or_404(category_id)
    category.name = request.form["name"].strip()
    category.description = request.form.get("description", "").strip()
    db.session.commit()
    flash("Category updated.", "success")
    return redirect(url_for("categories.index"))

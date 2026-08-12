from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.models import ROLE_ADMIN, ROLES, User
from app.routes.decorators import role_required

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("/")
@login_required
@role_required(ROLE_ADMIN)
def index():
    users = User.query.order_by(User.name).all()
    return render_template("users/index.html", users=users, roles=ROLES)


@users_bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def create():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if User.query.filter_by(email=email).first():
            flash("A user with that email already exists.", "warning")
            return render_template("users/form.html", user=None, roles=ROLES)
        user = User(
            name=request.form["name"].strip(),
            email=email,
            role=request.form.get("role", "Cashier"),
        )
        user.set_password(request.form["password"])
        db.session.add(user)
        db.session.commit()
        flash(f"User “{user.name}” created as {user.role}.", "success")
        return redirect(url_for("users.index"))
    return render_template("users/form.html", user=None, roles=ROLES)


@users_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def edit(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == "POST":
        user.name = request.form["name"].strip()
        user.role = request.form.get("role", user.role)
        if request.form.get("password"):
            user.set_password(request.form["password"])
        db.session.commit()
        flash("User updated.", "success")
        return redirect(url_for("users.index"))
    return render_template("users/form.html", user=user, roles=ROLES)


@users_bp.route("/<int:user_id>/toggle", methods=["POST"])
@login_required
@role_required(ROLE_ADMIN)
def toggle(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own account.", "warning")
    else:
        user.is_active_user = not user.is_active_user
        db.session.commit()
        state = "activated" if user.is_active_user else "deactivated"
        flash(f"{user.name} {state}.", "success")
    return redirect(url_for("users.index"))

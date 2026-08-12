from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.models import Customer, Sale

customers_bp = Blueprint("customers", __name__, url_prefix="/customers")


@customers_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    query = Customer.query
    if q:
        query = query.filter(Customer.name.ilike(f"%{q}%") | Customer.phone.ilike(f"%{q}%"))
    customers = query.order_by(Customer.name).all()
    return render_template("customers/index.html", customers=customers, q=q)


@customers_bp.route("/<int:customer_id>")
@login_required
def detail(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    sales = (
        Sale.query.filter_by(customer_id=customer.id)
        .order_by(Sale.sale_date.desc())
        .all()
    )
    return render_template("customers/detail.html", customer=customer, sales=sales)


@customers_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        c = Customer(
            name=request.form["name"].strip(),
            phone=request.form.get("phone", "").strip(),
            email=request.form.get("email", "").strip(),
        )
        db.session.add(c)
        db.session.commit()
        flash(f"Customer “{c.name}” added.", "success")
        return redirect(url_for("customers.index"))
    return render_template("customers/form.html", customer=None)


@customers_bp.route("/<int:customer_id>/edit", methods=["GET", "POST"])
@login_required
def edit(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    if request.method == "POST":
        customer.name = request.form["name"].strip()
        customer.phone = request.form.get("phone", "").strip()
        customer.email = request.form.get("email", "").strip()
        db.session.commit()
        flash("Customer updated.", "success")
        return redirect(url_for("customers.detail", customer_id=customer.id))
    return render_template("customers/form.html", customer=customer)

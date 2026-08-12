"""Seed the database with sample data so the app is usable immediately.

Run:  python seed.py
"""
import random
from datetime import datetime, timedelta

from app import create_app, db
from app.models import (
    ROLE_ADMIN,
    ROLE_CASHIER,
    ROLE_MANAGER,
    ROLE_STOREKEEPER,
    Category,
    Customer,
    Payment,
    Product,
    Sale,
    SaleItem,
    User,
)

app = create_app()


def run():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # --- Users (role is a column on the users table) ---
        users = [
            ("System Admin", "admin@pos.co.ke", "admin123", ROLE_ADMIN),
            ("Grace Manager", "manager@pos.co.ke", "manager123", ROLE_MANAGER),
            ("James Cashier", "cashier@pos.co.ke", "cashier123", ROLE_CASHIER),
            ("Ann Storekeeper", "store@pos.co.ke", "store123", ROLE_STOREKEEPER),
        ]
        user_objs = []
        for name, email, pw, role in users:
            u = User(name=name, email=email, role=role)
            u.set_password(pw)
            db.session.add(u)
            user_objs.append(u)

        # --- Categories ---
        cat_data = [
            ("Beverages", "Sodas, water, juices and drinks"),
            ("Snacks", "Crisps, biscuits and confectionery"),
            ("Household", "Cleaning and home essentials"),
            ("Personal Care", "Toiletries and grooming"),
            ("Staples", "Flour, rice, sugar and cooking oil"),
        ]
        cats = {}
        for name, desc in cat_data:
            c = Category(name=name, description=desc)
            db.session.add(c)
            cats[name] = c

        # --- Products ---
        products_data = [
            ("Coca-Cola 500ml", "Beverages", 80, 120, 20),
            ("Dasani Water 1L", "Beverages", 60, 90, 20),
            ("Minute Maid Juice", "Beverages", 120, 15, 20),
            ("Lays Crisps 100g", "Snacks", 150, 40, 15),
            ("Britannia Biscuits", "Snacks", 55, 8, 15),
            ("Cadbury Chocolate", "Snacks", 200, 25, 10),
            ("Sunlight Soap 800g", "Household", 210, 30, 10),
            ("Harpic 500ml", "Household", 260, 5, 10),
            ("Colgate Toothpaste", "Personal Care", 180, 45, 15),
            ("Nivea Lotion 400ml", "Personal Care", 650, 12, 8),
            ("Pembe Flour 2kg", "Staples", 165, 60, 20),
            ("Pishori Rice 2kg", "Staples", 340, 3, 15),
            ("Kabras Sugar 2kg", "Staples", 320, 50, 20),
            ("Fresh Fri Oil 1L", "Staples", 310, 0, 15),
        ]
        prods = []
        for i, (name, cat, price, stock, reorder) in enumerate(products_data, 1):
            p = Product(
                name=name,
                sku=f"SKU-{1000 + i}",
                price=price,
                stock_qty=stock,
                reorder_level=reorder,
                category=cats[cat],
            )
            db.session.add(p)
            prods.append(p)

        # --- Customers ---
        cust_data = [
            ("Walk-in Customer", "", ""),
            ("Mary Njeri", "0722000001", "mary@example.com"),
            ("Peter Otieno", "0733000002", "peter@example.com"),
            ("Fatuma Ali", "0700000003", "fatuma@example.com"),
            ("David Kimani", "0711000004", "david@example.com"),
        ]
        custs = []
        for name, phone, email in cust_data:
            c = Customer(name=name, phone=phone, email=email)
            db.session.add(c)
            custs.append(c)

        db.session.commit()

        # --- Historical sales over the last 10 days ---
        cashiers = [u for u in user_objs if u.role in (ROLE_CASHIER, ROLE_MANAGER, ROLE_ADMIN)]
        methods = ["Cash", "M-Pesa", "Card"]
        for day_offset in range(10, -1, -1):
            for _ in range(random.randint(2, 6)):
                when = datetime.utcnow() - timedelta(
                    days=day_offset, hours=random.randint(0, 8), minutes=random.randint(0, 59)
                )
                sale = Sale(
                    user_id=random.choice(cashiers).id,
                    customer_id=random.choice(custs).id,
                    sale_date=when,
                    status="completed",
                )
                db.session.add(sale)
                total = 0
                chosen = random.sample(prods, random.randint(1, 4))
                for p in chosen:
                    qty = random.randint(1, 3)
                    sub = round(p.price * qty, 2)
                    sale.items.append(
                        SaleItem(product_id=p.id, quantity=qty, unit_price=p.price, subtotal=sub)
                    )
                    total += sub
                sale.total_amount = round(total, 2)
                db.session.flush()
                db.session.add(
                    Payment(sale_id=sale.id, method=random.choice(methods), amount=sale.total_amount,
                            payment_date=when)
                )
        db.session.commit()

        print("Database seeded.")
        print("Login accounts:")
        for name, email, pw, role in users:
            print(f"  {role:12s}  {email}  /  {pw}")


if __name__ == "__main__":
    run()

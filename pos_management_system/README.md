# PesaPoint — POS Management System

A web-based Point of Sale (POS) management system built with **Flask**, **SQLAlchemy**, and **Jinja2**, with a custom modern interface. It covers the full retail workflow: product and category management, POS checkout with automatic stock deduction, customers, inventory alerts, sales history, reports, and role-based user administration.

Built to the project proposal, with one design change: **user roles are stored as a column on the `users` table** rather than in a separate `roles` table.

---

## Features

- **Authentication & roles** — secure login with hashed passwords; four roles (Admin, Manager, Cashier, Storekeeper) with access control on each module.
- **Dashboard** — KPI cards (today's sales, revenue, products/customers, low-stock), a 7-day sales trend, payment-mix chart, recent transactions, and top products.
- **Products & categories** — add / edit / view / search / deactivate products with SKU, price, category, and stock; grid and table views.
- **Point of Sale** — searchable product picker, live cart with quantity controls, customer and payment selection, and a receipt on completion. Stock is deducted automatically.
- **Inventory** — stock levels, reorder alerts, stock value, and quick restock.
- **Customers** — profiles with total spend, purchase count, and full purchase history.
- **Sales history** — searchable, filterable transaction list; receipt detail with print and void (void restores stock).
- **Reports** — date-range revenue, transactions, average sale, items sold, daily revenue chart, payment breakdown, and top products (Admin / Manager).
- **Users & roles** — user administration with role assignment and account activation (Admin).

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Python + Flask |
| ORM | Flask-SQLAlchemy |
| Auth | Flask-Login + password hashing |
| Templating | Jinja2 |
| Charts | Chart.js (vendored locally in `app/static/js/`) |
| Database | PostgreSQL (SQLite fallback for zero-config local runs) |

---

## Getting started

### 1. Install dependencies

```bash
cd pos_management_system
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Seed the database with sample data

```bash
python seed.py
```

This creates the tables and loads demo users, categories, products, customers, and ~10 days of historical sales.

### 3. Run the app

```bash
python run.py
```

Open **http://localhost:5000**.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@pos.co.ke | admin123 |
| Manager | manager@pos.co.ke | manager123 |
| Cashier | cashier@pos.co.ke | cashier123 |
| Storekeeper | store@pos.co.ke | store123 |

---

## Using PostgreSQL

By default the app uses a local SQLite file so it runs with no setup. To use PostgreSQL (as in the proposal), set `DATABASE_URL` before seeding/running:

```bash
export DATABASE_URL="postgresql://user:password@localhost:5432/pos_db"
export SECRET_KEY="a-long-random-string"
python seed.py
python run.py
```

The app also accepts a `postgres://` URL and normalises it to `postgresql://` automatically.

---

## Project structure

```
pos_management_system/
├── app/
│   ├── __init__.py          # app factory, extensions, blueprint registration
│   ├── models.py            # User (role column), Customer, Category, Product, Sale, SaleItem, Payment
│   ├── routes/              # auth, dashboard, products, categories, sales, customers, inventory, reports, users
│   ├── templates/           # base + per-module Jinja2 templates
│   └── static/              # css/ (design system), js/ (Chart.js), images/
├── config.py                # configuration + database URL handling
├── run.py                   # entry point
├── seed.py                  # sample data loader
├── requirements.txt
└── README.md
```

## Data model

`users` (id, name, email, password_hash, **role**, is_active_user) · `customers` · `categories` · `products` (sku, price, stock_qty, reorder_level) · `sales` (user, customer, total, status) · `sale_items` (sale, product, qty, unit_price, subtotal) · `payments` (sale, method, amount).

Relationships: Categories 1:M Products · Users 1:M Sales · Customers 1:M Sales · Sales 1:M SaleItems · Products 1:M SaleItems · Sales 1:1 Payments.

---

## Notes

- Roles are a column on `users`; the `role_required` decorator guards module access and Admin always has full access.
- Voiding a completed sale restores the stock for each line item.
- Chart.js is served locally, so charts work without internet access.

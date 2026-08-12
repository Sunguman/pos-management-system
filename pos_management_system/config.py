import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

BASE_DIR = PROJECT_ROOT


class Config:
    """Base configuration for the POS Management System."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-in-production-pos-2026")

    # Use PostgreSQL when DATABASE_URL is set (as the proposal specifies),
    # otherwise fall back to a local SQLite file so the app runs with zero setup.
    #   Example:
    #   export DATABASE_URL="postgresql://user:password@localhost:5432/pos_db"
    _db_url = os.environ.get("DATABASE_URL")
    if _db_url and _db_url.startswith("postgres://"):
        # SQLAlchemy needs the postgresql:// scheme
        _db_url = _db_url.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_DATABASE_URI = _db_url or "sqlite:///" + os.path.join(BASE_DIR, "pos.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Business defaults
    CURRENCY = "KES"
    TAX_RATE = 0.16  # 16% VAT, applied at checkout where relevant
    LOW_STOCK_DEFAULT = 10

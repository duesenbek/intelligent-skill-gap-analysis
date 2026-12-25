import os

# Provide isolated non-production test values before importing app modules.
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://test_user:test_pass@localhost:5432/careerlens_test"
)
os.environ.setdefault("SECRET_KEY", "test-only-signing-key-not-for-production")


from sqlalchemy import text

from app.database import DATABASE_URL, engine


with engine.connect() as connection:
    result = connection.execute(text("SELECT 1"))
    print(
        f"Database connection successful: {result.scalar()}"
    )
    print(f"Database configured: {DATABASE_URL.split('@')[-1] if '://' in DATABASE_URL else 'local'}")


from app.database import engine
from app.models import HospitalCase


def migrate():
    HospitalCase.__table__.create(
        bind=engine,
        checkfirst=True,
    )

    print("Hospital cases table is ready.")


if __name__ == "__main__":
    migrate()

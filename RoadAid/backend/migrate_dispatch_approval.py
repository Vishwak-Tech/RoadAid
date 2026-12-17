
from app.database import engine
from app.models import DispatchApproval

def migrate():
    DispatchApproval.__table__.create(
        bind=engine,
        checkfirst=True,
    )

    print("Dispatch approval table is ready.")

if __name__ == "__main__":
    migrate()

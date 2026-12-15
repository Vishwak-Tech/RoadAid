
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Hospital
from app.schemas import HospitalResponse


router = APIRouter(prefix="/hospitals", tags=["Hospitals"])


@router.get("", response_model=list[HospitalResponse])
def list_hospitals(db: Session = Depends(get_db)):
    statement = select(Hospital).order_by(Hospital.id)
    return db.scalars(statement).all()

# backend/routes/users.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, Admin

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", summary="List admins")
def list_admins(db: Session = Depends(get_db)):
    admins = db.query(Admin).order_by(Admin.created_at.desc()).all()
    return [{"id": a.id, "email": a.email, "verified": a.verified, "created_at": a.created_at} for a in admins]
